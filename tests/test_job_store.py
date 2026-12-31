import pytest

from psf_eval.job_store import IdempotencyConflict, JobStoreError, SQLiteJobStore
from psf_eval.runtime_contracts import (
    JobEvent, JobEventType, JobLifecycle, JobSnapshot, transition_job,
)


NOW = "2026-12-31T12:00:00+00:00"


def created():
    snapshot = JobSnapshot(
        job_id="job-001", lifecycle=JobLifecycle.CREATED, last_event_sequence=1,
        created_at=NOW, updated_at=NOW,
    )
    event = JobEvent(
        event_id="evt-001", job_id="job-001", sequence=1,
        event_type=JobEventType.JOB_CREATED, occurred_at=NOW,
        idempotency_key="create-job-001",
    )
    return snapshot, event


def make_event(sequence, event_type, key=None):
    return JobEvent(
        event_id=f"evt-{sequence}", job_id="job-001", sequence=sequence,
        event_type=event_type, occurred_at=NOW, idempotency_key=key,
        metadata={"source": "test"},
    )


def test_store_creates_job_and_recovers_snapshot_after_reopen(tmp_path):
    db = tmp_path / "jobs.sqlite"
    snapshot, event = created()
    store = SQLiteJobStore(db)
    store.create_job(snapshot, event)
    reopened = SQLiteJobStore(db)
    assert reopened.get_snapshot("job-001") == snapshot
    assert reopened.list_events("job-001") == (event,)


def test_store_appends_ordered_events_and_updates_snapshot_atomically(tmp_path):
    store = SQLiteJobStore(tmp_path / "jobs.sqlite")
    current, first = created()
    store.create_job(current, first)

    event = make_event(2, JobEventType.JOB_VALIDATING)
    following = transition_job(current, JobLifecycle.VALIDATING, occurred_at=NOW)
    assert store.append_event(event, following) is True
    assert store.get_snapshot("job-001") == following
    assert [item.sequence for item in store.list_events("job-001")] == [1, 2]


def test_store_idempotent_replay_does_not_duplicate_event(tmp_path):
    store = SQLiteJobStore(tmp_path / "jobs.sqlite")
    current, first = created()
    store.create_job(current, first)
    event = make_event(2, JobEventType.JOB_VALIDATING, "validate-001")
    following = transition_job(current, JobLifecycle.VALIDATING, occurred_at=NOW)
    assert store.append_event(event, following) is True
    replay = JobEvent(
        event_id="evt-retry", job_id=event.job_id, sequence=event.sequence,
        event_type=event.event_type, occurred_at=NOW,
        idempotency_key=event.idempotency_key, metadata=event.metadata,
    )
    assert store.append_event(replay, following) is False
    assert len(store.list_events("job-001")) == 2


def test_store_rejects_idempotency_key_reuse_for_different_event(tmp_path):
    store = SQLiteJobStore(tmp_path / "jobs.sqlite")
    current, first = created()
    store.create_job(current, first)
    event = make_event(2, JobEventType.JOB_VALIDATING, "same-key")
    following = transition_job(current, JobLifecycle.VALIDATING, occurred_at=NOW)
    store.append_event(event, following)
    conflict = JobEvent(
        event_id="evt-other", job_id="job-001", sequence=2,
        event_type=JobEventType.JOB_QUEUED, occurred_at=NOW,
        idempotency_key="same-key",
    )
    with pytest.raises(IdempotencyConflict):
        store.append_event(conflict, following)


def test_store_rejects_out_of_order_sequence_and_invalid_transition(tmp_path):
    store = SQLiteJobStore(tmp_path / "jobs.sqlite")
    current, first = created()
    store.create_job(current, first)
    bad_event = make_event(3, JobEventType.JOB_COMPLETED)
    bad_snapshot = JobSnapshot(
        job_id="job-001", lifecycle=JobLifecycle.COMPLETED,
        last_event_sequence=3, created_at=NOW, updated_at=NOW,
    )
    with pytest.raises(JobStoreError, match="next expected sequence"):
        store.append_event(bad_event, bad_snapshot)


def test_store_lists_events_after_cursor(tmp_path):
    store = SQLiteJobStore(tmp_path / "jobs.sqlite")
    current, first = created()
    store.create_job(current, first)
    event = make_event(2, JobEventType.JOB_VALIDATING)
    following = transition_job(current, JobLifecycle.VALIDATING, occurred_at=NOW)
    store.append_event(event, following)
    assert [item.sequence for item in store.list_events("job-001", after_sequence=1)] == [2]


def test_store_requires_file_backed_database_for_durability():
    with pytest.raises(ValueError, match="file-backed"):
        SQLiteJobStore(":memory:")


def test_store_rejects_illegal_lifecycle_transition(tmp_path):
    store = SQLiteJobStore(tmp_path / "jobs.sqlite")
    current, first = created()
    store.create_job(current, first)
    event = make_event(2, JobEventType.JOB_COMPLETED)
    invalid = JobSnapshot(
        job_id="job-001", lifecycle=JobLifecycle.COMPLETED,
        last_event_sequence=2, created_at=NOW, updated_at=NOW,
    )
    with pytest.raises(JobStoreError, match="invalid lifecycle transition"):
        store.append_event(event, invalid)
    assert store.get_snapshot("job-001") == current
    assert len(store.list_events("job-001")) == 1
