"""Engine-neutral media interchange and specialist-stage adapter contracts.

These are metadata contracts only. They do not probe files, run engines, or schedule work.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Mapping, Protocol, runtime_checkable


@dataclass(frozen=True)
class MediaProfile:
    """Normalized facts from an independent media probe, not engine claims."""
    container: str
    video_codec: str
    width: int
    height: int
    frame_rate_num: int
    frame_rate_den: int
    pixel_format: str
    bit_depth: int
    color_primaries: str | None = None
    transfer_characteristics: str | None = None
    matrix_coefficients: str | None = None
    color_range: str | None = None
    audio_codec: str | None = None
    audio_channels: int | None = None
    audio_sample_rate: int | None = None
    duration_seconds: float | None = None
    variable_frame_rate: bool = False
    time_base: str | None = None
    sample_aspect_ratio: str | None = None
    display_aspect_ratio: str | None = None
    rotation_degrees: int | None = None
    chroma_location: str | None = None
    channel_layout: str | None = None

    @property
    def frame_rate(self) -> float:
        if self.frame_rate_den <= 0:
            return 0.0
        return self.frame_rate_num / self.frame_rate_den


@dataclass(frozen=True)
class MediaInputRequirements:
    """Declared media envelope accepted by one engine operation."""
    containers: tuple[str, ...] = ()
    video_codecs: tuple[str, ...] = ()
    pixel_formats: tuple[str, ...] = ()
    bit_depths: tuple[int, ...] = ()
    min_width: int | None = None
    max_width: int | None = None
    min_height: int | None = None
    max_height: int | None = None
    frame_rates: tuple[tuple[int, int], ...] = ()
    allow_variable_frame_rate: bool = True
    require_audio: bool = False
    audio_codecs: tuple[str, ...] = ()
    audio_channel_counts: tuple[int, ...] = ()
    audio_sample_rates: tuple[int, ...] = ()
    require_colour_metadata: bool = False


@dataclass(frozen=True)
class MediaHandoff:
    accepted: bool
    errors: tuple[str, ...]


def validate_media_profile(profile: MediaProfile) -> list[str]:
    errors: list[str] = []
    for name in ("container", "video_codec", "pixel_format"):
        value = getattr(profile, name)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{name} is required")
    for name in ("width", "height", "frame_rate_num", "frame_rate_den", "bit_depth"):
        value = getattr(profile, name)
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            errors.append(f"{name} must be a positive integer")
    if profile.duration_seconds is not None and (
        not isinstance(profile.duration_seconds, (int, float))
        or isinstance(profile.duration_seconds, bool)
        or not math.isfinite(profile.duration_seconds)
        or profile.duration_seconds <= 0
    ):
        errors.append("duration_seconds must be positive and finite when supplied")
    audio_fields = (profile.audio_codec, profile.audio_channels, profile.audio_sample_rate)
    if any(value is not None for value in audio_fields):
        if not profile.audio_codec:
            errors.append("audio_codec is required when audio metadata is present")
        if not isinstance(profile.audio_channels, int) or isinstance(profile.audio_channels, bool) or profile.audio_channels <= 0:
            errors.append("audio_channels must be a positive integer when audio metadata is present")
        if not isinstance(profile.audio_sample_rate, int) or isinstance(profile.audio_sample_rate, bool) or profile.audio_sample_rate <= 0:
            errors.append("audio_sample_rate must be a positive integer when audio metadata is present")
    return errors


def validate_media_handoff(
    profile: MediaProfile,
    requirements: MediaInputRequirements,
) -> MediaHandoff:
    """Check whether a probed asset fits a worker's declared input envelope.

    Empty accepted-value tuples mean the worker has not constrained that dimension.
    Missing required metadata is rejected rather than guessed.
    """
    errors = validate_media_profile(profile)
    if errors:
        return MediaHandoff(False, tuple(errors))

    def allowed(value: object, choices: tuple[object, ...], label: str) -> None:
        if choices and value not in choices:
            errors.append(f"{label} {value!r} is not accepted; allowed: {choices!r}")

    allowed(profile.container, requirements.containers, "container")
    allowed(profile.video_codec, requirements.video_codecs, "video_codec")
    allowed(profile.pixel_format, requirements.pixel_formats, "pixel_format")
    allowed(profile.bit_depth, requirements.bit_depths, "bit_depth")

    for value, minimum, maximum, label in (
        (profile.width, requirements.min_width, requirements.max_width, "width"),
        (profile.height, requirements.min_height, requirements.max_height, "height"),
    ):
        if minimum is not None and value < minimum:
            errors.append(f"{label} {value} is below minimum {minimum}")
        if maximum is not None and value > maximum:
            errors.append(f"{label} {value} exceeds maximum {maximum}")

    if requirements.frame_rates and (profile.frame_rate_num, profile.frame_rate_den) not in requirements.frame_rates:
        errors.append(
            f"frame rate {profile.frame_rate_num}/{profile.frame_rate_den} is not accepted"
        )
    if profile.variable_frame_rate and not requirements.allow_variable_frame_rate:
        errors.append("variable-frame-rate input is not accepted")

    has_audio = profile.audio_codec is not None
    if requirements.require_audio and not has_audio:
        errors.append("audio is required but the input has no audio stream")
    if has_audio:
        allowed(profile.audio_codec, requirements.audio_codecs, "audio_codec")
        allowed(profile.audio_channels, requirements.audio_channel_counts, "audio_channels")
        allowed(profile.audio_sample_rate, requirements.audio_sample_rates, "audio_sample_rate")

    if requirements.require_colour_metadata:
        for name in (
            "color_primaries", "transfer_characteristics",
            "matrix_coefficients", "color_range",
        ):
            if not getattr(profile, name):
                errors.append(f"{name} is required by this worker but is unknown")

    return MediaHandoff(not errors, tuple(errors))


@dataclass(frozen=True)
class MediaStageRequest:
    request_id: str
    stage_id: str
    capability_id: str
    input_asset_ids: tuple[str, ...]
    parameters: Mapping[str, object] = field(default_factory=dict)
    idempotency_key: str | None = None


@dataclass(frozen=True)
class MediaStageJob:
    request_id: str
    job_id: str
    engine_name: str
    engine_revision: str
    state: str
    output_asset_ids: tuple[str, ...] = ()
    diagnostic_ref: str | None = None


@runtime_checkable
class MediaStageAdapter(Protocol):
    """Common boundary for restoration, motion, animation and mastering workers.

    Implementations must not mutate source assets or decide rights/release policy.
    """
    engine_name: str
    engine_revision: str

    def preflight(self, request: MediaStageRequest) -> tuple[str, ...]: ...
    def submit(self, request: MediaStageRequest) -> MediaStageJob: ...
    def get_job(self, job: MediaStageJob) -> MediaStageJob: ...
    def cancel(self, job: MediaStageJob) -> MediaStageJob: ...
