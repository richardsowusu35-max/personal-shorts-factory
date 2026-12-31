"""SQLite-backed durable job/event store for local and single-node PSF pilots.

PostgreSQL is the production target. This implementation provides a replaceable
repository boundary and transactional behavior for development and pilot work.
"""
from __future__ import annotations

from contextlib import closing
import json
from pathlib import Path
import sqlite3
from typing import Sequence

from .runtime_contracts import (
    JobEvent, JobEventType, JobLifecycle, JobSnapshot,
    can_transition, validate_job_event, validate_job_snapshot,
)


class JobStoreError(RuntimeError):
    """A durable job-store operation failed."""


class IdempotencyConflict(JobStoreError):
    """An idempotency key was reused for a different event."""


class SQLiteJobStore:
    """Append-only event journal plus a transactionally updated job snapshot."""

    def __init__(self, database_path: str | Path, timeout_seconds: float = 10.0) -> None:
        self.database_path = str(database_path)
        self.timeout_seconds = timeout_seconds
        if self.database_path == ":memory:":
            raise ValueError("use a file-backed SQLite database for durable job state")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        if self.database_path != ":memory:":
            path = Path(self.database_path).expanduser()
            if not path.parent.exists():
                raise ValueError("database parent directory must already exist")
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(
            self.database_path, timeout=self.timeout_seconds, isolation_level=None,
        )
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as connection:
            connection.execute("PRAGMA journal_mode = WAL")
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    lifecycle TEXT NOT NULL,
                    last_event_sequence INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    active_stage_id TEXT,
                    active_attempt INTEGER,
                    progress_percent REAL,
                    terminal_reason TEXT
                );
                CREATE TABLE IF NOT EXISTS job_events (
                    event_id TEXT PRIMARY KEY,
                    job_id TEXT NOT NULL REFERENCES jobs(job_id),
                    sequence INTEGER NOT NULL,
                    event_type TEXT NOT NULL,
                    occurred_at TEXT NOT NULL,
                    stage_id TEXT,
                    attempt INTEGER,
                    progress_percent REAL,
                    message TEXT,
                    correlation_id TEXT,
                    idempotency_key TEXT,
                    metadata_json TEXT NOT NULL,
                    UNIQUE(job_id, sequence)
                );
                CREATE UNIQUE INDEX IF NOT EXISTS uq_job_event_idempotency
                ON job_events(job_id, idempotency_key)
                WHERE idempotency_key IS NOT NULL;
                """
            )

    @staticmethod
    def _snapshot_from_row(row: sqlite3.Row) -> JobSnapshot:
        return JobSnapshot(
            job_id=row["job_id"],
            lifecycle=JobLifecycle(row["lifecycle"]),
            last_event_sequence=row["last_event_sequence"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            active_stage_id=row["active_stage_id"],
            active_attempt=row["active_attempt"],
            progress_percent=row["progress_percent"],
            terminal_reason=row["terminal_reason"],
        )

    @staticmethod
    def _event_values(event: JobEvent) -> tuple[object, ...]:
        return (
            event.event_id, event.job_id, event.sequence, event.event_type.value,
            event.occurred_at, event.stage_id, event.attempt, event.progress_percent,
            event.message, event.correlation_id, event.idempotency_key,
            json.dumps(dict(event.metadata), sort_keys=True, separators=(",", ":")),
        )

    @staticmethod
    def _event_from_row(row: sqlite3.Row) -> JobEvent:
        return JobEvent(
            event_id=row["event_id"],
            job_id=row["job_id"],
            sequence=row["sequence"],
            event_type=JobEventType(row["event_type"]),
            occurred_at=row["occurred_at"],
            stage_id=row["stage_id"],
            attempt=row["attempt"],
            progress_percent=row["progress_percent"],
            message=row["message"],
            correlation_id=row["correlation_id"],
            idempotency_key=row["idempotency_key"],
            metadata=json.loads(row["metadata_json"]),
        )

    @staticmethod
    def _same_idempotent_operation(existing: JobEvent, incoming: JobEvent) -> bool:
        return (
            existing.sequence == incoming.sequence
            and existing.event_type == incoming.event_type
            and existing.stage_id == incoming.stage_id
            and existing.attempt == incoming.attempt
            and existing.progress_percent == incoming.progress_percent
            and existing.message == incoming.message
            and dict(existing.metadata) == dict(incoming.metadata)
        )

    def create_job(self, snapshot: JobSnapshot, event: JobEvent) -> None:
        errors = validate_job_snapshot(snapshot) + validate_job_event(event)
        if errors:
            raise JobStoreError("; ".join(errors))
        if (
            snapshot.lifecycle != JobLifecycle.CREATED
            or snapshot.last_event_sequence != 1
            or snapshot.created_at != event.occurred_at
            or snapshot.updated_at != event.occurred_at
            or event.job_id != snapshot.job_id
            or event.sequence != 1
            or event.event_type != JobEventType.JOB_CREATED
        ):
            raise JobStoreError("initial snapshot and job_created event are inconsistent")
        with self._connect() as connection:
            try:
                connection.execute("BEGIN IMMEDIATE")
                connection.execute(
                    """INSERT INTO jobs
                    (job_id,lifecycle,last_event_sequence,created_at,updated_at,
                     active_stage_id,active_attempt,progress_percent,terminal_reason)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                    (
                        snapshot.job_id, snapshot.lifecycle.value, snapshot.last_event_sequence,
                        snapshot.created_at, snapshot.updated_at, snapshot.active_stage_id,
                        snapshot.active_attempt, snapshot.progress_percent, snapshot.terminal_reason,
                    ),
                )
                connection.execute(
                    """INSERT INTO job_events
                    (event_id,job_id,sequence,event_type,occurred_at,stage_id,attempt,
                     progress_percent,message,correlation_id,idempotency_key,metadata_json)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    self._event_values(event),
                )
                connection.commit()
            except sqlite3.IntegrityError as exc:
                connection.rollback()
                raise JobStoreError(f"job already exists or initial event conflicts: {exc}") from exc

    def append_event(self, event: JobEvent, next_snapshot: JobSnapshot) -> bool:
        """Append one event and update the snapshot atomically.

        Returns False for a verified idempotent replay; conflicting key reuse fails.
        """
        errors = validate_job_event(event) + validate_job_snapshot(next_snapshot)
        if errors:
            raise JobStoreError("; ".join(errors))
        if event.job_id != next_snapshot.job_id:
            raise JobStoreError("event and snapshot job IDs differ")
        if next_snapshot.last_event_sequence != event.sequence:
            raise JobStoreError("snapshot sequence must equal event sequence")
        if next_snapshot.updated_at != event.occurred_at:
            raise JobStoreError("snapshot updated_at must equal event occurred_at")

        with self._connect() as connection:
            try:
                connection.execute("BEGIN IMMEDIATE")
                row = connection.execute(
                    "SELECT * FROM jobs WHERE job_id = ?", (event.job_id,)
                ).fetchone()
                if row is None:
                    raise JobStoreError(f"unknown job: {event.job_id}")
                current = self._snapshot_from_row(row)

                duplicate = connection.execute(
                    "SELECT * FROM job_events WHERE event_id = ?", (event.event_id,)
                ).fetchone()
                if duplicate is not None:
                    existing = self._event_from_row(duplicate)
                    if self._same_idempotent_operation(existing, event):
                        connection.commit()
                        return False
                    raise IdempotencyConflict("event_id already exists for a different event")

                if event.idempotency_key:
                    duplicate = connection.execute(
                        "SELECT * FROM job_events WHERE job_id = ? AND idempotency_key = ?",
                        (event.job_id, event.idempotency_key),
                    ).fetchone()
                    if duplicate is not None:
                        existing = self._event_from_row(duplicate)
                        if self._same_idempotent_operation(existing, event):
                            connection.commit()
                            return False
                        raise IdempotencyConflict("idempotency key reused for a different event")

                if event.sequence != current.last_event_sequence + 1:
                    raise JobStoreError("event sequence is not the next expected sequence")
                if next_snapshot.created_at != current.created_at:
                    raise JobStoreError("created_at is immutable")
                if (
                    next_snapshot.lifecycle != current.lifecycle
                    and not can_transition(current.lifecycle, next_snapshot.lifecycle)
                ):
                    raise JobStoreError(
                        f"invalid lifecycle transition: {current.lifecycle.value} -> "
                        f"{next_snapshot.lifecycle.value}"
                    )

                connection.execute(
                    """INSERT INTO job_events
                    (event_id,job_id,sequence,event_type,occurred_at,stage_id,attempt,
                     progress_percent,message,correlation_id,idempotency_key,metadata_json)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",
                    self._event_values(event),
                )
                connection.execute(
                    """UPDATE jobs SET lifecycle=?, last_event_sequence=?, updated_at=?,
                       active_stage_id=?, active_attempt=?, progress_percent=?, terminal_reason=?
                       WHERE job_id=?""",
                    (
                        next_snapshot.lifecycle.value, next_snapshot.last_event_sequence,
                        next_snapshot.updated_at, next_snapshot.active_stage_id,
                        next_snapshot.active_attempt, next_snapshot.progress_percent,
                        next_snapshot.terminal_reason, next_snapshot.job_id,
                    ),
                )
                connection.commit()
                return True
            except sqlite3.IntegrityError as exc:
                connection.rollback()
                raise JobStoreError(f"event uniqueness or foreign-key violation: {exc}") from exc
            except Exception:
                connection.rollback()
                raise

    def get_snapshot(self, job_id: str) -> JobSnapshot | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT * FROM jobs WHERE job_id = ?", (job_id,)
            ).fetchone()
        return self._snapshot_from_row(row) if row else None

    def list_events(self, job_id: str, after_sequence: int = 0) -> Sequence[JobEvent]:
        if after_sequence < 0:
            raise ValueError("after_sequence cannot be negative")
        with self._connect() as connection:
            rows = connection.execute(
                """SELECT * FROM job_events
                   WHERE job_id = ? AND sequence > ?
                   ORDER BY sequence ASC""",
                (job_id, after_sequence),
            ).fetchall()
        return tuple(self._event_from_row(row) for row in rows)
