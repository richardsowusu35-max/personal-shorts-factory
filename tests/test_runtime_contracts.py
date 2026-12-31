import pytest

from psf_eval.runtime_contracts import (
    JobEvent, JobEventType, JobLifecycle, JobSnapshot,
    can_transition, transition_job, validate_job_event, validate_job_snapshot,
)


NOW = "2026-12-31T12:00:00+00:00"


def snapshot(state=JobLifecycle.CREATED):
    return JobSnapshot(
        job_id="job-001", lifecycle=state, last_event_sequence=0,
        created_at=NOW, updated_at=NOW,
    )


def event(**overrides):
    values = dict(
        event_id="evt-001", job_id="job-001", sequence=1,
        event_type=JobEventType.STAGE_PROGRESS, occurred_at=NOW,
        stage_id="render-001", attempt=1, progress_percent=42.5,
        metadata={"worker": "ffmpeg"},
    )
    values.update(overrides)
    return JobEvent(**values)


def test_valid_stage_progress_event_and_snapshot():
    assert validate_job_event(event()) == []
    assert validate_job_snapshot(snapshot()) == []


@pytest.mark.parametrize("bad", [
    {"sequence": 0},
    {"occurred_at": "2026-12-31T12:00:00"},
    {"progress_percent": 101},
    {"progress_percent": float("nan")},
    {"attempt": 0},
    {"metadata": {"nested": {"access_token": "do-not-log"}}},
    {"metadata": {"object": object()}},
])
def test_event_rejects_invalid_or_unsafe_fields(bad):
    assert validate_job_event(event(**bad))


def test_stage_event_requires_attempt_and_progress_event_requires_progress():
    assert "stage events require an attempt number" in validate_job_event(event(attempt=None))
    assert "stage_progress events require measured progress_percent" in validate_job_event(
        event(progress_percent=None)
    )


def test_progress_is_only_valid_on_progress_events():
    errors = validate_job_event(event(event_type=JobEventType.STAGE_STARTED, progress_percent=2))
    assert "progress_percent is allowed only on stage_progress events" in errors


def test_job_lifecycle_happy_path_and_sequence_increment():
    current = snapshot()
    for following in [
        JobLifecycle.VALIDATING, JobLifecycle.QUEUED, JobLifecycle.RUNNING,
        JobLifecycle.REVIEW_REQUIRED, JobLifecycle.APPROVED, JobLifecycle.COMPLETED,
    ]:
        assert can_transition(current.lifecycle, following)
        current = transition_job(current, following, occurred_at=NOW)
    assert current.lifecycle == JobLifecycle.COMPLETED
    assert current.last_event_sequence == 6
    assert current.active_stage_id is None


def test_invalid_transition_and_terminal_failure_reason_are_rejected():
    with pytest.raises(ValueError, match="invalid job transition"):
        transition_job(snapshot(), JobLifecycle.COMPLETED, occurred_at=NOW)
    running = snapshot(JobLifecycle.RUNNING)
    with pytest.raises(ValueError, match="terminal_reason"):
        transition_job(running, JobLifecycle.FAILED, occurred_at=NOW)


def test_review_required_clears_active_stage_for_review():
    current = JobSnapshot(
        job_id="job-001", lifecycle=JobLifecycle.RUNNING, last_event_sequence=4,
        created_at=NOW, updated_at=NOW, active_stage_id="encode",
        active_attempt=1, progress_percent=100,
    )
    updated = transition_job(current, JobLifecycle.REVIEW_REQUIRED, occurred_at=NOW)
    assert updated.active_stage_id is None
    assert updated.active_attempt is None
    assert updated.progress_percent is None
