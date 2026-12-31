"""Persisted campaign batch planning before any external engine submission.

Planning is deterministic and read-only with respect to source media. It verifies
registered source bytes and produces bounded OpenShorts request specifications;
it does not submit jobs or claim that an engine is installed or running.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sqlite3
from contextlib import closing

from .campaign_workspace import CampaignWorkspaceError, SQLiteCampaignWorkspace
from .campaigns import CampaignState


class CampaignBatchError(RuntimeError):
    """A campaign batch could not be planned safely."""


@dataclass(frozen=True)
class CampaignBatchTask:
    task_id: str
    source_asset_id: str
    source_path: str
    source_sha256: str
    source_byte_size: int
    rights_record_id: str
    target_clips: int
    clip_min_seconds: int
    clip_max_seconds: int
    status: str = "planned"


@dataclass(frozen=True)
class CampaignBatchPlan:
    plan_id: str
    campaign_id: str
    created_at: str
    tasks: tuple[CampaignBatchTask, ...]
    state: str = "planned"


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class CampaignBatchPlanner:
    """Build a durable, bounded engine-request plan for all campaign sources."""

    def __init__(self, workspace: SQLiteCampaignWorkspace) -> None:
        self.workspace = workspace
        self.database_path = workspace.database_path
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database_path, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def _initialize(self) -> None:
        with closing(self._connect()) as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS campaign_batch_plans (
                plan_id TEXT PRIMARY KEY,
                campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
                state TEXT NOT NULL,
                created_at TEXT NOT NULL,
                plan_json TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS campaign_batch_tasks (
                task_id TEXT PRIMARY KEY,
                plan_id TEXT NOT NULL REFERENCES campaign_batch_plans(plan_id),
                source_asset_id TEXT NOT NULL REFERENCES media_assets(asset_id),
                status TEXT NOT NULL,
                task_json TEXT NOT NULL,
                UNIQUE(plan_id, source_asset_id)
            );
            CREATE INDEX IF NOT EXISTS ix_campaign_batch_tasks_plan
                ON campaign_batch_tasks(plan_id, status);
            """)

    @staticmethod
    def _serialize(plan: CampaignBatchPlan) -> str:
        payload = asdict(plan)
        payload["tasks"] = [asdict(task) for task in plan.tasks]
        return json.dumps(payload, sort_keys=True, separators=(",", ":"))

    @staticmethod
    def _deserialize(raw: str) -> CampaignBatchPlan:
        value = json.loads(raw)
        value["tasks"] = tuple(CampaignBatchTask(**task) for task in value["tasks"])
        return CampaignBatchPlan(**value)

    def plan(self, campaign_id: str, *, plan_id: str, target_clips_per_source: int = 5,
             clip_min_seconds: int = 15, clip_max_seconds: int = 60,
             created_at: str | None = None) -> CampaignBatchPlan:
        if not isinstance(plan_id, str) or not plan_id.strip():
            raise CampaignBatchError("plan_id is required")
        if not isinstance(target_clips_per_source, int) or isinstance(target_clips_per_source, bool) or not 1 <= target_clips_per_source <= 15:
            raise CampaignBatchError("target_clips_per_source must be between 1 and 15")
        if not isinstance(clip_min_seconds, int) or isinstance(clip_min_seconds, bool) or not 5 <= clip_min_seconds <= 175:
            raise CampaignBatchError("clip_min_seconds is outside OpenShorts bounds")
        if not isinstance(clip_max_seconds, int) or isinstance(clip_max_seconds, bool) or not 10 <= clip_max_seconds <= 180:
            raise CampaignBatchError("clip_max_seconds is outside OpenShorts bounds")
        if clip_max_seconds < clip_min_seconds + 5:
            raise CampaignBatchError("clip_max_seconds must be at least 5 seconds above minimum")
        manifest = self.workspace.get_manifest(campaign_id)
        state = CampaignState(manifest["campaign"]["state"])
        if state not in {CampaignState.READY, CampaignState.PROCESSING}:
            raise CampaignBatchError("campaign must be ready or processing before batch planning")
        brief = self.workspace.get_campaign(campaign_id)
        tasks: list[CampaignBatchTask] = []
        for asset_id in brief.source_asset_ids:
            record = self.workspace.asset_registry.get(asset_id)
            if record is None:
                raise CampaignBatchError(f"source asset {asset_id!r} is not registered")
            if record.asset.rights_record_id != brief.rights_record_id:
                raise CampaignBatchError(f"source asset {asset_id!r} has mismatched rights reference")
            source_path = Path(record.asset.storage_ref).expanduser().resolve(strict=True)
            if not source_path.is_file():
                raise CampaignBatchError(f"source asset {asset_id!r} is not a regular file")
            actual_size = source_path.stat().st_size
            if actual_size != record.asset.byte_size or _hash_file(source_path) != record.asset.sha256:
                raise CampaignBatchError(f"source asset {asset_id!r} changed after registration")
            duration = record.asset.media_probe.get("duration_seconds")
            if not isinstance(duration, (int, float)) or duration <= 0:
                raise CampaignBatchError(f"source asset {asset_id!r} lacks a valid probed duration")
            if duration < clip_min_seconds:
                raise CampaignBatchError(f"source asset {asset_id!r} is shorter than the requested minimum clip duration")
            tasks.append(CampaignBatchTask(
                task_id=f"{plan_id}:{asset_id}",
                source_asset_id=asset_id,
                source_path=str(source_path),
                source_sha256=record.asset.sha256,
                source_byte_size=record.asset.byte_size,
                rights_record_id=record.asset.rights_record_id,
                target_clips=target_clips_per_source,
                clip_min_seconds=clip_min_seconds,
                clip_max_seconds=clip_max_seconds,
            ))
        plan = CampaignBatchPlan(plan_id, campaign_id, created_at or _now(), tuple(tasks))
        payload = self._serialize(plan)
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                existing = db.execute("SELECT plan_json FROM campaign_batch_plans WHERE plan_id=?",
                                      (plan_id,)).fetchone()
                if existing:
                    if existing["plan_json"] == payload:
                        db.commit()
                        return self._deserialize(existing["plan_json"])
                    raise CampaignBatchError("plan_id already exists with different plan content")
                db.execute(
                    "INSERT INTO campaign_batch_plans(plan_id,campaign_id,state,created_at,plan_json) VALUES (?,?,?,?,?)",
                    (plan_id, campaign_id, plan.state, plan.created_at, payload),
                )
                for task in plan.tasks:
                    db.execute(
                        "INSERT INTO campaign_batch_tasks(task_id,plan_id,source_asset_id,status,task_json) VALUES (?,?,?,?,?)",
                        (task.task_id, plan_id, task.source_asset_id, task.status,
                         json.dumps(asdict(task), sort_keys=True, separators=(",", ":"))),
                    )
                self.workspace._append_event(db, campaign_id, "campaign_batch_planned",
                    occurred_at=plan.created_at,
                    payload={"plan_id": plan_id, "task_count": len(plan.tasks)})
                db.commit()
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise CampaignBatchError("batch plan source or identity constraint failed") from exc
            except Exception:
                db.rollback()
                raise
        return plan

    def get_plan(self, plan_id: str) -> CampaignBatchPlan | None:
        with self._connect() as db:
            row = db.execute("SELECT plan_json FROM campaign_batch_plans WHERE plan_id=?",
                             (plan_id,)).fetchone()
        return self._deserialize(row["plan_json"]) if row else None

    def list_plans(self, campaign_id: str) -> tuple[CampaignBatchPlan, ...]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT plan_json FROM campaign_batch_plans WHERE campaign_id=? ORDER BY created_at,plan_id",
                (campaign_id,),
            ).fetchall()
        return tuple(self._deserialize(row["plan_json"]) for row in rows)
