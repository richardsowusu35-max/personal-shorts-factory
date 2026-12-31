"""Engine-neutral job lifecycle and immutable event contracts for PSF."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import math
from typing import Mapping


class JobLifecycle(str, Enum):
    CREATED = "created"
    VALIDATING = "validating"
    QUEUED = "queued"
    RUNNING = "running"
    REVIEW_REQUIRED = "review_required"
    APPROVED = "approved"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


class JobEventType(str, Enum):
    JOB_CREATED = "job_created"
    JOB_VALIDATING = "job_validating"
    JOB_QUEUED = "job_queued"
    JOB_STARTED = "job_started"
    STAGE_STARTED = "stage_started"
    STAGE_PROGRESS = "stage_progress"
    STAGE_CHECKPOINT = "stage_checkpoint"
    STAGE_SUCCEEDED = "stage_succeeded"
    STAGE_FAILED = "stage_failed"
    JOB_REVIEW_REQUIRED = "job_review_required"
    JOB_APPROVED = "job_approved"
    JOB_REJECTED = "job_rejected"
    JOB_COMPLETED = "job_completed"
    JOB_FAILED = "job_failed"
    JOB_CANCELLED = "job_cancelled"


_ALLOWED_TRANSITIONS = {
    JobLifecycle.CREATED: {JobLifecycle.VALIDATING, JobLifecycle.CANCELLED},
    JobLifecycle.VALIDATING: {JobLifecycle.QUEUED, JobLifecycle.FAILED, JobLifecycle.CANCELLED},
    JobLifecycle.QUEUED: {JobLifecycle.RUNNING, JobLifecycle.FAILED, JobLifecycle.CANCELLED},
    JobLifecycle.RUNNING: {JobLifecycle.REVIEW_REQUIRED, JobLifecycle.FAILED, JobLifecycle.CANCELLED},
    JobLifecycle.REVIEW_REQUIRED: {JobLifecycle.APPROVED, JobLifecycle.REJECTED},
    JobLifecycle.APPROVED: {JobLifecycle.COMPLETED},
    JobLifecycle.COMPLETED: set(),
    JobLifecycle.FAILED: set(),
    JobLifecycle.CANCELLED: set(),
    JobLifecycle.REJECTED: set(),
}

_FORBIDDEN_METADATA_KEYS = {
    "api_key", "token", "access_token", "refresh_token", "secret",
    "client_secret", "password", "authorization", "cookie", "credentials",
    "private_key",
}


@dataclass(frozen=True)
class JobEvent:
    event_id: str
    job_id: str
    sequence: int
    event_type: JobEventType
    occurred_at: str
    stage_id: str | None = None
    attempt: int | None = None
    progress_percent: float | None = None
    message: str | None = None
    correlation_id: str | None = None
    idempotency_key: str | None = None
    metadata: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class JobSnapshot:
    job_id: str
    lifecycle: JobLifecycle
    last_event_sequence: int
    created_at: str
    updated_at: str
    active_stage_id: str | None = None
    active_attempt: int | None = None
    progress_percent: float | None = None
    terminal_reason: str | None = None


def _aware_iso_timestamp(value: object) -> bool:
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def _metadata_errors(value: object, prefix: str = "metadata") -> list[str]:
    errors: list[str] = []
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalized = str(key).strip().lower().replace("-", "_").replace(" ", "_")
            path = f"{prefix}.{key}"
            if normalized in _FORBIDDEN_METADATA_KEYS or normalized.endswith("_api_key") or normalized.endswith("_secret"):
                errors.append(f"{path} contains a forbidden secret-like field")
            errors.extend(_metadata_errors(child, path))
    elif isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            errors.extend(_metadata_errors(child, f"{prefix}[{index}]"))
    elif value is None or isinstance(value, (str, int, float, bool)):
        if isinstance(value, float) and not math.isfinite(value):
            errors.append(f"{prefix} contains a non-finite number")
    else:
        errors.append(f"{prefix} contains a non-JSON-compatible value")
    return errors


def validate_job_event(event: JobEvent) -> list[str]:
    errors: list[str] = []
    for name in ("event_id", "job_id"):
        value = getattr(event, name)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{name} is required")
    if not isinstance(event.sequence, int) or isinstance(event.sequence, bool) or event.sequence < 1:
        errors.append("sequence must be a positive integer")
    if not isinstance(event.event_type, JobEventType):
        errors.append("event_type must be a JobEventType")
    if not _aware_iso_timestamp(event.occurred_at):
        errors.append("occurred_at must be an ISO-8601 timestamp with timezone")
    if event.stage_id is not None and not event.stage_id.strip():
        errors.append("stage_id must be nonblank when supplied")
    if event.attempt is not None and (
        not isinstance(event.attempt, int) or isinstance(event.attempt, bool) or event.attempt < 1
    ):
        errors.append("attempt must be a positive integer when supplied")
    if event.stage_id and event.attempt is None:
        errors.append("stage events require an attempt number")
    if event.progress_percent is not None:
        if (
            not isinstance(event.progress_percent, (int, float))
            or isinstance(event.progress_percent, bool)
            or not math.isfinite(event.progress_percent)
            or not 0 <= event.progress_percent <= 100
        ):
            errors.append("progress_percent must be finite and between 0 and 100")
        if event.event_type != JobEventType.STAGE_PROGRESS:
            errors.append("progress_percent is allowed only on stage_progress events")
    if event.event_type == JobEventType.STAGE_PROGRESS and event.progress_percent is None:
        errors.append("stage_progress events require measured progress_percent")
    if event.message is not None and not isinstance(event.message, str):
        errors.append("message must be a string when supplied")
    if not isinstance(event.metadata, Mapping):
        errors.append("metadata must be a mapping")
    else:
        errors.extend(_metadata_errors(event.metadata))
    return errors


def can_transition(current: JobLifecycle, following: JobLifecycle) -> bool:
    """Return whether a lifecycle transition is permitted by the domain policy."""
    return following in _ALLOWED_TRANSITIONS[current]


def transition_job(
    snapshot: JobSnapshot,
    following: JobLifecycle,
    *,
    occurred_at: str,
    terminal_reason: str | None = None,
) -> JobSnapshot:
    """Return a new snapshot; callers persist it before publishing its event."""
    if not can_transition(snapshot.lifecycle, following):
        raise ValueError(
            f"invalid job transition: {snapshot.lifecycle.value} -> {following.value}"
        )
    if not _aware_iso_timestamp(occurred_at):
        raise ValueError("occurred_at must be an ISO-8601 timestamp with timezone")
    terminal = following in {
        JobLifecycle.COMPLETED, JobLifecycle.FAILED,
        JobLifecycle.CANCELLED, JobLifecycle.REJECTED,
    }
    if terminal and following != JobLifecycle.COMPLETED and not terminal_reason:
        raise ValueError("terminal failure/cancellation/rejection requires terminal_reason")
    return JobSnapshot(
        job_id=snapshot.job_id,
        lifecycle=following,
        last_event_sequence=snapshot.last_event_sequence + 1,
        created_at=snapshot.created_at,
        updated_at=occurred_at,
        active_stage_id=None if terminal or following == JobLifecycle.REVIEW_REQUIRED else snapshot.active_stage_id,
        active_attempt=None if terminal or following == JobLifecycle.REVIEW_REQUIRED else snapshot.active_attempt,
        progress_percent=None if terminal or following == JobLifecycle.REVIEW_REQUIRED else snapshot.progress_percent,
        terminal_reason=terminal_reason if terminal else None,
    )


def validate_job_snapshot(snapshot: JobSnapshot) -> list[str]:
    errors: list[str] = []
    if not snapshot.job_id.strip():
        errors.append("job_id is required")
    if snapshot.last_event_sequence < 0:
        errors.append("last_event_sequence cannot be negative")
    if not _aware_iso_timestamp(snapshot.created_at):
        errors.append("created_at must include a timezone")
    if not _aware_iso_timestamp(snapshot.updated_at):
        errors.append("updated_at must include a timezone")
    if snapshot.active_stage_id and (
        not isinstance(snapshot.active_attempt, int)
        or isinstance(snapshot.active_attempt, bool)
        or snapshot.active_attempt < 1
    ):
        errors.append("active stage requires a positive active_attempt")
    if snapshot.progress_percent is not None and (
        not isinstance(snapshot.progress_percent, (int, float))
        or isinstance(snapshot.progress_percent, bool)
        or not math.isfinite(snapshot.progress_percent)
        or not 0 <= snapshot.progress_percent <= 100
    ):
        errors.append("progress_percent must be finite and between 0 and 100")
    return errors
