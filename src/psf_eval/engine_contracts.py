"""Engine-neutral contracts shared by PSF video-engine adapters.

These models contain metadata and runtime references, never media bytes or secrets.
Engine-specific API payloads must be normalized at the adapter boundary.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Mapping, Protocol, Sequence


class JobState(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    UNKNOWN = "unknown"


_ALLOWED_TRANSITIONS = {
    JobState.UNKNOWN: set(JobState),
    JobState.QUEUED: {JobState.QUEUED, JobState.RUNNING, JobState.FAILED, JobState.CANCELLED, JobState.UNKNOWN},
    JobState.RUNNING: {JobState.RUNNING, JobState.PAUSED, JobState.STOPPED, JobState.COMPLETED, JobState.FAILED, JobState.CANCELLED, JobState.UNKNOWN},
    JobState.PAUSED: {JobState.PAUSED, JobState.RUNNING, JobState.STOPPED, JobState.CANCELLED, JobState.UNKNOWN},
    JobState.STOPPED: {JobState.STOPPED},
    JobState.COMPLETED: {JobState.COMPLETED},
    JobState.FAILED: {JobState.FAILED},
    JobState.CANCELLED: {JobState.CANCELLED},
}


@dataclass(frozen=True)
class SourceAsset:
    source_id: str
    source_path: str
    sha256: str
    byte_size: int
    media_type: str
    rights_record_id: str
    permission_verified: bool
    duration_seconds: float | None = None


@dataclass(frozen=True)
class OutputProfile:
    aspect_ratio: str = "9:16"
    container: str = "mp4"
    target_clip_count: int = 5
    min_clip_seconds: float = 15.0
    max_clip_seconds: float = 60.0
    captions_enabled: bool = True


@dataclass(frozen=True)
class JobRequest:
    schema_version: str
    job_id: str
    source: SourceAsset
    output_profile: OutputProfile = field(default_factory=OutputProfile)
    language: str | None = None
    engine_options: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class JobHandle:
    job_id: str
    engine_name: str
    engine_revision: str
    external_job_id: str
    state: JobState
    submitted_at: str
    updated_at: str | None = None
    idempotency_key: str | None = None
    retryable: bool | None = None


@dataclass(frozen=True)
class CandidateClip:
    clip_id: str
    job_id: str
    external_job_id: str
    source_start_seconds: float
    source_end_seconds: float
    artifact_ref: str
    title: str | None = None
    hook: str | None = None
    score: float | None = None
    score_scale: str | None = None
    transcript_ref: str | None = None
    engine_clip_index: int | None = None


@dataclass(frozen=True)
class ArtifactRecord:
    artifact_id: str
    clip_id: str
    file_path: str
    sha256: str
    engine_name: str
    engine_revision: str
    media_probe: Mapping[str, object]
    validation_errors: tuple[str, ...] = ()


class EngineAdapter(Protocol):
    """Minimal adapter boundary; implementations own transport and API details."""

    def submit(self, request: JobRequest) -> JobHandle: ...
    def get_job(self, handle: JobHandle) -> JobHandle: ...
    def get_candidates(self, handle: JobHandle) -> Sequence[CandidateClip]: ...


def _is_sha256(value: object) -> bool:
    if not isinstance(value, str) or len(value) != 64:
        return False
    try:
        int(value, 16)
    except ValueError:
        return False
    return True


def _valid_timestamp(value: object) -> bool:
    if not isinstance(value, str) or not value:
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def _secret_option_paths(value: object, prefix: str = "") -> list[str]:
    forbidden = {
        "api_key", "gemini_key", "x_gemini_key", "token", "access_token",
        "refresh_token", "secret", "client_secret", "password",
        "authorization", "cookie", "credentials", "private_key",
    }
    found: list[str] = []
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_").replace(" ", "_")
            path = f"{prefix}.{key}" if prefix else str(key)
            if normalized in forbidden or normalized.endswith("_api_key") or normalized.endswith("_secret"):
                found.append(path)
            found.extend(_secret_option_paths(child, path))
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            found.extend(_secret_option_paths(child, f"{prefix}[{index}]"))
    return found


def validate_job_request(request: JobRequest) -> list[str]:
    errors: list[str] = []
    if request.schema_version != "1.0":
        errors.append("schema_version must be '1.0'")
    if not request.job_id.strip():
        errors.append("job_id is required")
    source = request.source
    if not source.source_id.strip():
        errors.append("source.source_id is required")
    if not Path(source.source_path).is_absolute():
        errors.append("source.source_path must be an absolute runtime path")
    if not _is_sha256(source.sha256):
        errors.append("source.sha256 must be a 64-character hexadecimal digest")
    if source.byte_size <= 0:
        errors.append("source.byte_size must be positive")
    if not source.media_type.strip():
        errors.append("source.media_type is required")
    if not source.rights_record_id.strip():
        errors.append("source.rights_record_id is required")
    if source.duration_seconds is not None and source.duration_seconds <= 0:
        errors.append("source.duration_seconds must be positive when supplied")
    profile = request.output_profile
    if profile.aspect_ratio != "9:16":
        errors.append("output_profile.aspect_ratio must be '9:16' for Mission 001")
    if profile.container.lower() != "mp4":
        errors.append("output_profile.container must be 'mp4'")
    if profile.target_clip_count < 1:
        errors.append("output_profile.target_clip_count must be at least 1")
    if profile.min_clip_seconds <= 0 or profile.max_clip_seconds < profile.min_clip_seconds:
        errors.append("output_profile clip duration bounds are invalid")
    if _secret_option_paths(request.engine_options):
        errors.append("engine_options contains credential-like keys; pass secrets through runtime secret handling")
    return errors


def submission_blockers(request: JobRequest) -> list[str]:
    blockers = validate_job_request(request)
    if not request.source.permission_verified:
        blockers.append("source rights permission has not been verified")
    return blockers


def can_transition(current: JobState, following: JobState) -> bool:
    return following in _ALLOWED_TRANSITIONS[current]


def validate_job_handle(handle: JobHandle) -> list[str]:
    errors: list[str] = []
    for field_name in ("job_id", "engine_name", "engine_revision", "external_job_id"):
        if not getattr(handle, field_name).strip():
            errors.append(f"{field_name} is required")
    if not _valid_timestamp(handle.submitted_at):
        errors.append("submitted_at must be an ISO-8601 timestamp")
    if handle.updated_at is not None and not _valid_timestamp(handle.updated_at):
        errors.append("updated_at must be an ISO-8601 timestamp")
    if handle.retryable is True and handle.state not in {JobState.FAILED, JobState.UNKNOWN}:
        errors.append("retryable may only be true for failed or unknown jobs")
    return errors


def validate_candidate_clip(clip: CandidateClip, *, source_duration_seconds: float | None = None) -> list[str]:
    errors: list[str] = []
    for field_name in ("clip_id", "job_id", "external_job_id", "artifact_ref"):
        if not getattr(clip, field_name).strip():
            errors.append(f"{field_name} is required")
    if clip.source_start_seconds < 0 or clip.source_end_seconds <= clip.source_start_seconds:
        errors.append("expected 0 <= source_start_seconds < source_end_seconds")
    if source_duration_seconds is not None and clip.source_end_seconds > source_duration_seconds:
        errors.append("candidate clip ends after the source duration")
    if clip.score is not None:
        if not 0.0 <= clip.score <= 1.0:
            errors.append("score must be between 0 and 1")
        if not clip.score_scale or not clip.score_scale.strip():
            errors.append("score_scale is required when score is supplied")
    elif clip.score_scale is not None:
        errors.append("score_scale must be omitted when score is absent")
    return errors


def validate_artifact_record(artifact: ArtifactRecord) -> list[str]:
    errors: list[str] = []
    for field_name in ("artifact_id", "clip_id", "engine_name", "engine_revision"):
        if not getattr(artifact, field_name).strip():
            errors.append(f"{field_name} is required")
    if not Path(artifact.file_path).is_absolute():
        errors.append("file_path must be an absolute runtime path")
    if not _is_sha256(artifact.sha256):
        errors.append("sha256 must be a 64-character hexadecimal digest")
    if not isinstance(artifact.media_probe, Mapping) or not artifact.media_probe:
        errors.append("media_probe must contain independently probed media metadata")
    return errors
