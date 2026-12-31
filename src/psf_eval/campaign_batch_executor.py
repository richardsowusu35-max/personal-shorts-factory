"""Controlled submission of persisted campaign batches to OpenShorts.

This worker submits authorized source files and journals local job state. It does
not publish, retrieve rendered artifacts, or claim live engine execution unless
the caller actually supplies a reachable self-hosted adapter.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import sqlite3
from contextlib import closing
import uuid

from .campaign_batch import CampaignBatchError, CampaignBatchPlanner
from .campaign_workspace import CampaignWorkspaceError, SQLiteCampaignWorkspace
from .campaigns import CampaignState
from .job_store import JobStoreError
from .openshorts_adapter import OpenShortsAdapter, OpenShortsError, OpenShortsJob
from .runtime_contracts import (
    JobEvent, JobEventType, JobLifecycle, JobSnapshot, transition_job,
)


class CampaignBatchExecutionError(RuntimeError):
    """A campaign batch submission failed a rights, state or engine gate."""


@dataclass(frozen=True)
class BatchTaskSubmission:
    task_id: str
    source_asset_id: str
    local_job_id: str | None
    engine_job_id: str | None
    state: str
    diagnostic: str | None = None


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class CampaignBatchExecutor:
    """Submit each planned source once, with a durable local job per engine job."""

    def __init__(self, workspace: SQLiteCampaignWorkspace,
                 planner: CampaignBatchPlanner, adapter: OpenShortsAdapter) -> None:
        if workspace.database_path != planner.database_path:
            raise ValueError("workspace and batch planner must share a database")
        self.workspace = workspace
        self.planner = planner
        self.adapter = adapter
        self.database_path = workspace.database_path
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database_path, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def _initialize(self) -> None:
        with closing(self._connect()) as db:
            columns = {row["name"] for row in db.execute("PRAGMA table_info(campaign_batch_tasks)")}
            for name, declaration in (
                ("local_job_id", "TEXT"),
                ("engine_job_id", "TEXT"),
                ("diagnostic", "TEXT"),
                ("submitted_at", "TEXT"),
            ):
                if name not in columns:
                    db.execute(f"ALTER TABLE campaign_batch_tasks ADD COLUMN {name} {declaration}")

    def _task_status(self, task_id: str):
        with self._connect() as db:
            return db.execute("SELECT * FROM campaign_batch_tasks WHERE task_id=?",
                              (task_id,)).fetchone()

    def _update_task(self, task_id: str, *, status: str,
                     local_job_id: str | None = None,
                     engine_job_id: str | None = None,
                     diagnostic: str | None = None,
                     submitted_at: str | None = None,
                     actor_id: str | None = None) -> None:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT plan.campaign_id FROM campaign_batch_tasks task "
                "JOIN campaign_batch_plans plan ON plan.plan_id=task.plan_id WHERE task.task_id=?",
                (task_id,)
            ).fetchone()
            if row is None:
                db.rollback()
                raise CampaignBatchExecutionError("unknown campaign batch task")
            db.execute(
                """UPDATE campaign_batch_tasks SET status=?,local_job_id=?,engine_job_id=?,
                   diagnostic=?,submitted_at=? WHERE task_id=?""",
                (status, local_job_id, engine_job_id, diagnostic, submitted_at, task_id),
            )
            self.workspace._append_event(db, row["campaign_id"], "campaign_batch_task_updated",
                occurred_at=submitted_at or _now(), actor_id=actor_id,
                payload={"task_id": task_id, "status": status,
                         "local_job_id": local_job_id, "engine_job_id": engine_job_id,
                         "diagnostic": diagnostic})
            db.commit()

    @staticmethod
    def _append_job_event(store, snapshot: JobSnapshot, following: JobLifecycle,
                          event_type: JobEventType, *, message: str,
                          metadata: dict[str, object] | None = None) -> JobSnapshot:
        occurred_at = _now()
        next_snapshot = transition_job(snapshot, following, occurred_at=occurred_at,
            terminal_reason=message if following in {JobLifecycle.FAILED, JobLifecycle.CANCELLED} else None)
        event = JobEvent(
            event_id=str(uuid.uuid4()), job_id=snapshot.job_id,
            sequence=next_snapshot.last_event_sequence, event_type=event_type,
            occurred_at=occurred_at, message=message,
            idempotency_key=f"{snapshot.job_id}:{next_snapshot.last_event_sequence}:{event_type.value}",
            metadata=metadata or {},
        )
        store.append_event(event, next_snapshot)
        return next_snapshot

    def submit(self, plan_id: str, *, rights_confirmed: bool,
               rights_evidence_ref: str, actor_id: str) -> tuple[BatchTaskSubmission, ...]:
        if rights_confirmed is not True:
            raise CampaignBatchExecutionError("explicit operator rights confirmation is required")
        if not isinstance(rights_evidence_ref, str) or not rights_evidence_ref.strip():
            raise CampaignBatchExecutionError("rights evidence reference is required")
        if not isinstance(actor_id, str) or not actor_id.strip():
            raise CampaignBatchExecutionError("operator actor_id is required")
        plan = self.planner.get_plan(plan_id)
        if plan is None:
            raise CampaignBatchExecutionError("unknown campaign batch plan")
        manifest = self.workspace.get_manifest(plan.campaign_id)
        if CampaignState(manifest["campaign"]["state"]) != CampaignState.PROCESSING:
            raise CampaignBatchExecutionError("campaign must be in processing state before engine submission")
        brief = self.workspace.get_campaign(plan.campaign_id)
        if rights_evidence_ref != brief.rights_record_id:
            raise CampaignBatchExecutionError("rights evidence reference must match the campaign rights record")
        results: list[BatchTaskSubmission] = []
        for task in plan.tasks:
            existing = self._task_status(task.task_id)
            if existing is None:
                raise CampaignBatchExecutionError(f"batch task {task.task_id!r} is not persisted")
            if existing["status"] == "submitted":
                results.append(BatchTaskSubmission(
                    task.task_id, task.source_asset_id, existing["local_job_id"],
                    existing["engine_job_id"], "submitted",
                ))
                continue
            if existing["status"] in {"failed", "submitted-unverified"}:
                results.append(BatchTaskSubmission(
                    task.task_id, task.source_asset_id, existing["local_job_id"],
                    existing["engine_job_id"], existing["status"], existing["diagnostic"],
                ))
                continue
            if existing["status"] != "planned":
                raise CampaignBatchExecutionError(f"task is in unsupported state {existing['status']!r}")
            source = self.workspace.asset_registry.get(task.source_asset_id)
            if source is None or source.asset.rights_record_id != brief.rights_record_id:
                raise CampaignBatchExecutionError("registered source or rights reference is no longer valid")
            path = Path(task.source_path).expanduser().resolve(strict=True)
            if path.stat().st_size != task.source_byte_size or _sha256(path) != task.source_sha256:
                raise CampaignBatchExecutionError("source changed after batch planning")
            local_job_id = "psf-" + uuid.uuid4().hex
            created_at = _now()
            snapshot = JobSnapshot(local_job_id, JobLifecycle.CREATED, 1, created_at, created_at)
            event = JobEvent(
                event_id=str(uuid.uuid4()), job_id=local_job_id, sequence=1,
                event_type=JobEventType.JOB_CREATED, occurred_at=created_at,
                idempotency_key=f"{local_job_id}:created",
                metadata={"workflow": "campaign-batch-submission-v1",
                          "campaign_id": plan.campaign_id,
                          "source_asset_id": task.source_asset_id,
                          "plan_id": plan_id, "engine": "openshorts"},
            )
            self.workspace.job_store.create_job(snapshot, event)
            snapshot = self._append_job_event(
                self.workspace.job_store, snapshot, JobLifecycle.VALIDATING,
                JobEventType.JOB_VALIDATING, message="Campaign source and rights preflight passed",
            )
            engine_job: OpenShortsJob | None = None
            try:
                engine_job = self.adapter.submit_file(
                    path, rights_confirmed=True, rights_evidence_ref=rights_evidence_ref,
                    target_clips=task.target_clips,
                    clip_min_seconds=task.clip_min_seconds,
                    clip_max_seconds=task.clip_max_seconds,
                )
                if engine_job.state not in {"queued", "running"}:
                    raise CampaignBatchExecutionError(
                        f"OpenShorts returned unsupported submission state {engine_job.state!r}"
                    )
                snapshot = self._append_job_event(
                    self.workspace.job_store, snapshot, JobLifecycle.QUEUED,
                    JobEventType.JOB_QUEUED,
                    message="OpenShorts accepted campaign source",
                    metadata={"engine_job_id": engine_job.job_id,
                              "engine_revision": engine_job.engine_revision,
                              "engine_state": engine_job.state},
                )
                if engine_job.state == "running":
                    snapshot = self._append_job_event(
                        self.workspace.job_store, snapshot, JobLifecycle.RUNNING,
                        JobEventType.JOB_STARTED, message="OpenShorts began processing campaign source",
                    )
                self.workspace.attach_job(
                    plan.campaign_id, local_job_id, purpose="openshorts-editorial",
                    created_at=_now(),
                )
                submitted_at = _now()
                self._update_task(task.task_id, status="submitted",
                    local_job_id=local_job_id, engine_job_id=engine_job.job_id,
                    submitted_at=submitted_at, actor_id=actor_id)
                results.append(BatchTaskSubmission(
                    task.task_id, task.source_asset_id, local_job_id,
                    engine_job.job_id, "submitted",
                ))
            except Exception as exc:
                current = self.workspace.job_store.get_snapshot(local_job_id)
                diagnostic = f"{type(exc).__name__}: campaign engine submission failed"
                # If the remote accepted the request but returned an unrecognized state,
                # preserve its ID and stop retries until an operator reconciles it.
                remote_id = engine_job.job_id if engine_job is not None else None
                remote_unknown = engine_job is not None
                if current and current.lifecycle in {JobLifecycle.CREATED, JobLifecycle.VALIDATING} and not remote_unknown:
                    try:
                        self._append_job_event(
                            self.workspace.job_store, current, JobLifecycle.FAILED,
                            JobEventType.JOB_FAILED, message=diagnostic,
                        )
                    except Exception:
                        diagnostic = "submission failed and local job failure state could not be persisted"
                status = "submitted-unverified" if remote_unknown else "failed"
                self._update_task(task.task_id, status=status,
                    local_job_id=local_job_id, engine_job_id=remote_id,
                    diagnostic=diagnostic, submitted_at=_now() if remote_unknown else None,
                    actor_id=actor_id)
                results.append(BatchTaskSubmission(
                    task.task_id, task.source_asset_id, local_job_id, remote_id,
                    status, diagnostic,
                ))
        return tuple(results)

    def task_submissions(self, plan_id: str) -> tuple[BatchTaskSubmission, ...]:
        plan = self.planner.get_plan(plan_id)
        if plan is None:
            raise CampaignBatchExecutionError("unknown campaign batch plan")
        output = []
        for task in plan.tasks:
            row = self._task_status(task.task_id)
            output.append(BatchTaskSubmission(
                task.task_id, task.source_asset_id,
                row["local_job_id"], row["engine_job_id"], row["status"], row["diagnostic"],
            ))
        return tuple(output)
