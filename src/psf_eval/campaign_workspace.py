"""Persistent campaign workspace joining campaign briefs, assets, jobs and clips.

SQLite is a local/single-node pilot implementation. It does not execute media
engines, authorize public publishing, or replace the asset/job repositories.
"""
from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
from enum import Enum
import json
from pathlib import Path
import sqlite3
from contextlib import closing
from typing import Any

from .asset_registry import SQLiteAssetRegistry
from .campaigns import (
    CampaignBrief, CampaignClipCandidate, CampaignState, ClipState,
    validate_campaign_brief, validate_campaign_clip,
)
from .job_store import SQLiteJobStore


class CampaignWorkspaceError(RuntimeError):
    """A campaign workspace operation failed its validation or persistence gate."""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _json_value(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if hasattr(value, "__dataclass_fields__"):
        return {key: _json_value(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {str(key): _json_value(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_json_value(item) for item in value]
    return value


def _brief_from_json(raw: str) -> CampaignBrief:
    value = json.loads(raw)
    from .campaigns import CampaignObjective
    value["objective"] = CampaignObjective(value["objective"])
    value["platforms"] = tuple(value["platforms"])
    value["source_asset_ids"] = tuple(value["source_asset_ids"])
    value["brand_constraints"] = tuple(value.get("brand_constraints", ()))
    value["prohibited_claims"] = tuple(value.get("prohibited_claims", ()))
    return CampaignBrief(**value)


def _clip_from_json(raw: str) -> CampaignClipCandidate:
    from .campaigns import PlatformClipSpec
    value = json.loads(raw)
    value["state"] = ClipState(value["state"])
    value["platform_specs"] = tuple(PlatformClipSpec(**item) for item in value["platform_specs"])
    return CampaignClipCandidate(**value)


class SQLiteCampaignWorkspace:
    """Campaign repository sharing the asset registry and job journal database."""

    def __init__(self, database_path: str | Path, *,
                 asset_registry: SQLiteAssetRegistry,
                 job_store: SQLiteJobStore,
                 timeout_seconds: float = 10.0) -> None:
        self.database_path = str(database_path)
        self.asset_registry = asset_registry
        self.job_store = job_store
        self.timeout_seconds = timeout_seconds
        if self.database_path == ":memory:" or timeout_seconds <= 0:
            raise ValueError("a file-backed database and positive timeout are required")
        if asset_registry.database_path != self.database_path or job_store.database_path != self.database_path:
            raise ValueError("campaign, asset and job repositories must share one database")
        if not Path(self.database_path).expanduser().parent.exists():
            raise ValueError("database parent directory must already exist")
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database_path, timeout=self.timeout_seconds, isolation_level=None)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        db.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        return db

    def _initialize(self) -> None:
        with closing(self._connect()) as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS campaigns (
                campaign_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                brief_json TEXT NOT NULL,
                state TEXT NOT NULL,
                revision INTEGER NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS campaign_sources (
                campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
                asset_id TEXT NOT NULL REFERENCES media_assets(asset_id),
                position INTEGER NOT NULL,
                PRIMARY KEY(campaign_id, asset_id),
                UNIQUE(campaign_id, position)
            );
            CREATE TABLE IF NOT EXISTS campaign_jobs (
                campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
                job_id TEXT NOT NULL REFERENCES jobs(job_id),
                purpose TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY(campaign_id, job_id, purpose)
            );
            CREATE TABLE IF NOT EXISTS campaign_clips (
                campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
                clip_id TEXT NOT NULL,
                source_asset_id TEXT NOT NULL REFERENCES media_assets(asset_id),
                state TEXT NOT NULL,
                clip_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                review_notes TEXT NOT NULL DEFAULT '',
                PRIMARY KEY(campaign_id, clip_id),
                FOREIGN KEY(campaign_id, source_asset_id)
                    REFERENCES campaign_sources(campaign_id, asset_id)
            );
            CREATE TABLE IF NOT EXISTS campaign_events (
                event_id TEXT PRIMARY KEY,
                campaign_id TEXT NOT NULL REFERENCES campaigns(campaign_id),
                sequence INTEGER NOT NULL,
                event_type TEXT NOT NULL,
                occurred_at TEXT NOT NULL,
                actor_id TEXT,
                payload_json TEXT NOT NULL,
                UNIQUE(campaign_id, sequence)
            );
            """)
            columns = {row["name"] for row in db.execute("PRAGMA table_info(campaign_clips)")}
            if "review_notes" not in columns:
                db.execute("ALTER TABLE campaign_clips ADD COLUMN review_notes TEXT NOT NULL DEFAULT ''")

    @staticmethod
    def _append_event(db: sqlite3.Connection, campaign_id: str, event_type: str, *,
                      occurred_at: str, payload: dict[str, Any],
                      actor_id: str | None = None) -> None:
        sequence = db.execute(
            "SELECT COALESCE(MAX(sequence),0)+1 AS next FROM campaign_events WHERE campaign_id=?",
            (campaign_id,)
        ).fetchone()["next"]
        db.execute(
            """INSERT INTO campaign_events
            (event_id,campaign_id,sequence,event_type,occurred_at,actor_id,payload_json)
            VALUES (?,?,?,?,?,?,?)""",
            (f"{campaign_id}:event:{sequence}", campaign_id, sequence, event_type,
             occurred_at, actor_id, json.dumps(payload, sort_keys=True, separators=(",", ":"))),
        )

    def create_campaign(self, brief: CampaignBrief, *, created_at: str | None = None) -> bool:
        created_at = created_at or _now()
        records = {asset_id: self.asset_registry.get(asset_id) for asset_id in brief.source_asset_ids}
        missing = {asset_id for asset_id, record in records.items() if record is None}
        if missing:
            raise CampaignWorkspaceError(f"campaign source assets are not registered: {sorted(missing)}")
        for asset_id, record in records.items():
            if record.asset.rights_record_id != brief.rights_record_id:
                raise CampaignWorkspaceError(
                    f"campaign rights record does not match registered source asset {asset_id!r}"
                )
        errors = validate_campaign_brief(
            brief,
            known_source_asset_ids=set(records),
            known_rights_record_ids={brief.rights_record_id},
        )
        if errors:
            raise CampaignWorkspaceError("; ".join(errors))
        payload = json.dumps(_json_value(brief), sort_keys=True, separators=(",", ":"))
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                existing = db.execute(
                    "SELECT brief_json FROM campaigns WHERE campaign_id=?", (brief.campaign_id,)
                ).fetchone()
                if existing:
                    if existing["brief_json"] == payload:
                        db.commit()
                        return False
                    raise CampaignWorkspaceError("campaign ID already exists with a different brief")
                db.execute(
                    """INSERT INTO campaigns
                    (campaign_id,name,brief_json,state,revision,created_at,updated_at)
                    VALUES (?,?,?,?,?,?,?)""",
                    (brief.campaign_id, brief.name, payload, CampaignState.DRAFT.value,
                     1, created_at, created_at),
                )
                for position, asset_id in enumerate(brief.source_asset_ids):
                    db.execute(
                        "INSERT INTO campaign_sources(campaign_id,asset_id,position) VALUES (?,?,?)",
                        (brief.campaign_id, asset_id, position),
                    )
                db.execute(
                    """INSERT INTO campaign_events
                    (event_id,campaign_id,sequence,event_type,occurred_at,actor_id,payload_json)
                    VALUES (?,?,?,?,?,?,?)""",
                    (f"{brief.campaign_id}:created", brief.campaign_id, 1,
                     "campaign_created", created_at, None,
                     json.dumps({"revision": 1}, sort_keys=True)),
                )
                db.commit()
                return True
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise CampaignWorkspaceError("campaign source or identity constraint failed") from exc
            except Exception:
                db.rollback()
                raise

    def attach_job(self, campaign_id: str, job_id: str, *, purpose: str,
                   created_at: str | None = None) -> bool:
        if not isinstance(purpose, str) or not purpose.strip():
            raise CampaignWorkspaceError("job purpose is required")
        if self.get_campaign(campaign_id) is None:
            raise CampaignWorkspaceError("unknown campaign")
        if self.job_store.get_snapshot(job_id) is None:
            raise CampaignWorkspaceError("job must exist in the durable job store")
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                timestamp = created_at or _now()
                cursor = db.execute(
                    "INSERT OR IGNORE INTO campaign_jobs(campaign_id,job_id,purpose,created_at) VALUES (?,?,?,?)",
                    (campaign_id, job_id, purpose, timestamp),
                )
                if cursor.rowcount == 1:
                    self._append_event(db, campaign_id, "campaign_job_attached",
                        occurred_at=timestamp, payload={"job_id": job_id, "purpose": purpose})
                db.commit()
                return cursor.rowcount == 1
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise CampaignWorkspaceError("campaign/job reference constraint failed") from exc

    def add_clip(self, clip: CampaignClipCandidate, *, created_at: str | None = None) -> bool:
        brief = self.get_campaign(clip.campaign_id)
        if brief is None:
            raise CampaignWorkspaceError("unknown campaign")
        source = self.asset_registry.get(clip.source_asset_id)
        if source is None:
            raise CampaignWorkspaceError("clip source asset is not registered")
        if source.asset.rights_record_id != brief.rights_record_id:
            raise CampaignWorkspaceError("clip source rights do not match campaign rights")
        profile = source.asset.media_probe
        duration = profile.get("duration_seconds")
        if not isinstance(duration, (int, float)):
            raise CampaignWorkspaceError("registered source probe lacks duration_seconds")
        errors = validate_campaign_clip(
            clip, brief=brief, source_durations={clip.source_asset_id: float(duration)}
        )
        if errors:
            raise CampaignWorkspaceError("; ".join(errors))
        payload = json.dumps(_json_value(clip), sort_keys=True, separators=(",", ":"))
        created_at = created_at or _now()
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                existing = db.execute(
                    "SELECT clip_json FROM campaign_clips WHERE campaign_id=? AND clip_id=?",
                    (clip.campaign_id, clip.clip_id),
                ).fetchone()
                if existing:
                    if existing["clip_json"] == payload:
                        db.commit()
                        return False
                    raise CampaignWorkspaceError("clip ID already exists with different content")
                db.execute(
                    """INSERT INTO campaign_clips
                    (campaign_id,clip_id,source_asset_id,state,clip_json,created_at,updated_at)
                    VALUES (?,?,?,?,?,?,?)""",
                    (clip.campaign_id, clip.clip_id, clip.source_asset_id,
                     clip.state.value, payload, created_at, created_at),
                )
                self._append_event(db, clip.campaign_id, "campaign_clip_added",
                    occurred_at=created_at, payload={"clip_id": clip.clip_id,
                    "source_asset_id": clip.source_asset_id})
                db.commit()
                return True
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise CampaignWorkspaceError("clip source must belong to the campaign") from exc
            except Exception:
                db.rollback()
                raise

    def review_clip(self, campaign_id: str, clip_id: str, *, outcome: ClipState,
                    reviewer_id: str, notes: str, reviewed_at: str | None = None) -> CampaignClipCandidate:
        if outcome not in {ClipState.APPROVED, ClipState.REJECTED, ClipState.NEEDS_REVISION}:
            raise CampaignWorkspaceError("review outcome must be approved, rejected or needs-revision")
        if not isinstance(reviewer_id, str) or not reviewer_id.strip():
            raise CampaignWorkspaceError("reviewer_id is required")
        if not isinstance(notes, str) or not notes.strip():
            raise CampaignWorkspaceError("review notes are required")
        reviewed_at = reviewed_at or _now()
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                row = db.execute(
                    "SELECT clip_json FROM campaign_clips WHERE campaign_id=? AND clip_id=?",
                    (campaign_id, clip_id),
                ).fetchone()
                if row is None:
                    raise CampaignWorkspaceError("unknown campaign clip")
                clip = _clip_from_json(row["clip_json"])
                from dataclasses import replace
                reviewed = replace(clip, state=outcome, reviewer_id=reviewer_id)
                brief = self.get_campaign(campaign_id)
                source = self.asset_registry.get(reviewed.source_asset_id)
                duration = float(source.asset.media_probe["duration_seconds"])
                errors = validate_campaign_clip(
                    reviewed, brief=brief, source_durations={reviewed.source_asset_id: duration}
                )
                if errors:
                    raise CampaignWorkspaceError("; ".join(errors))
                db.execute(
                    """UPDATE campaign_clips SET state=?,clip_json=?,updated_at=?,review_notes=?
                    WHERE campaign_id=? AND clip_id=?""",
                    (outcome.value, json.dumps(_json_value(reviewed), sort_keys=True, separators=(",", ":")),
                     reviewed_at, notes, campaign_id, clip_id),
                )
                self._append_event(db, campaign_id, "campaign_clip_reviewed",
                    occurred_at=reviewed_at, actor_id=reviewer_id,
                    payload={"clip_id": clip_id, "outcome": outcome.value, "notes": notes})
                db.commit()
                return reviewed
            except Exception:
                db.rollback()
                raise

    def transition_campaign(self, campaign_id: str, following: CampaignState, *,
                            actor_id: str, authorization_ref: str | None = None,
                            occurred_at: str | None = None) -> CampaignState:
        if not isinstance(actor_id, str) or not actor_id.strip():
            raise CampaignWorkspaceError("actor_id is required for campaign state changes")
        occurred_at = occurred_at or _now()
        allowed = {
            CampaignState.DRAFT: {CampaignState.READY, CampaignState.BLOCKED},
            CampaignState.READY: {CampaignState.PROCESSING, CampaignState.BLOCKED},
            CampaignState.PROCESSING: {CampaignState.REVIEW_REQUIRED, CampaignState.BLOCKED},
            CampaignState.REVIEW_REQUIRED: {CampaignState.APPROVED, CampaignState.BLOCKED},
            CampaignState.APPROVED: {CampaignState.DELIVERY_AUTHORIZED, CampaignState.BLOCKED},
            CampaignState.DELIVERY_AUTHORIZED: {CampaignState.COMPLETED, CampaignState.BLOCKED},
            CampaignState.COMPLETED: set(),
            CampaignState.BLOCKED: set(),
        }
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                row = db.execute("SELECT * FROM campaigns WHERE campaign_id=?",
                                 (campaign_id,)).fetchone()
                if row is None:
                    raise CampaignWorkspaceError("unknown campaign")
                current = CampaignState(row["state"])
                if following not in allowed[current]:
                    raise CampaignWorkspaceError(
                        f"invalid campaign transition: {current.value} -> {following.value}"
                    )
                if following == CampaignState.APPROVED:
                    clips = db.execute(
                        "SELECT COUNT(*) AS total, SUM(CASE WHEN state='approved' THEN 1 ELSE 0 END) AS approved "
                        "FROM campaign_clips WHERE campaign_id=?", (campaign_id,)
                    ).fetchone()
                    if clips["total"] == 0 or clips["approved"] != clips["total"]:
                        raise CampaignWorkspaceError("every campaign clip must be human-approved first")
                if following == CampaignState.DELIVERY_AUTHORIZED:
                    if current != CampaignState.APPROVED or not (
                        isinstance(authorization_ref, str) and authorization_ref.strip()
                    ):
                        raise CampaignWorkspaceError("explicit delivery authorization reference is required")
                revision = row["revision"] + 1
                sequence = db.execute(
                    "SELECT COALESCE(MAX(sequence),0)+1 AS next FROM campaign_events WHERE campaign_id=?",
                    (campaign_id,)
                ).fetchone()["next"]
                payload = {"from": current.value, "to": following.value,
                           "authorization_ref": authorization_ref if following == CampaignState.DELIVERY_AUTHORIZED else None,
                           "revision": revision}
                db.execute(
                    "UPDATE campaigns SET state=?,revision=?,updated_at=? WHERE campaign_id=?",
                    (following.value, revision, occurred_at, campaign_id),
                )
                db.execute(
                    """INSERT INTO campaign_events
                    (event_id,campaign_id,sequence,event_type,occurred_at,actor_id,payload_json)
                    VALUES (?,?,?,?,?,?,?)""",
                    (f"{campaign_id}:state:{sequence}", campaign_id, sequence,
                     "campaign_state_changed", occurred_at, actor_id,
                     json.dumps(payload, sort_keys=True, separators=(",", ":"))),
                )
                db.commit()
                return following
            except Exception:
                db.rollback()
                raise

    def get_campaign(self, campaign_id: str) -> CampaignBrief | None:
        with self._connect() as db:
            row = db.execute("SELECT brief_json FROM campaigns WHERE campaign_id=?",
                             (campaign_id,)).fetchone()
        return _brief_from_json(row["brief_json"]) if row else None

    def list_clips(self, campaign_id: str) -> tuple[CampaignClipCandidate, ...]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT clip_json FROM campaign_clips WHERE campaign_id=? ORDER BY created_at,clip_id",
                (campaign_id,),
            ).fetchall()
        return tuple(_clip_from_json(row["clip_json"]) for row in rows)

    def get_manifest(self, campaign_id: str) -> dict[str, Any]:
        brief = self.get_campaign(campaign_id)
        if brief is None:
            raise CampaignWorkspaceError("unknown campaign")
        with self._connect() as db:
            campaign = db.execute("SELECT * FROM campaigns WHERE campaign_id=?",
                                   (campaign_id,)).fetchone()
            sources = db.execute(
                """SELECT a.asset_id,a.sha256,a.byte_size,a.rights_record_id,a.parent_asset_id,
                          a.provenance_ref,s.position
                   FROM campaign_sources s JOIN media_assets a ON a.asset_id=s.asset_id
                   WHERE s.campaign_id=? ORDER BY s.position""", (campaign_id,)
            ).fetchall()
            jobs = db.execute(
                """SELECT j.job_id,j.lifecycle,j.last_event_sequence,j.created_at,j.updated_at,
                          j.progress_percent,cj.purpose
                   FROM campaign_jobs cj JOIN jobs j ON j.job_id=cj.job_id
                   WHERE cj.campaign_id=? ORDER BY cj.created_at,j.job_id""", (campaign_id,)
            ).fetchall()
            clips = db.execute(
                """SELECT clip_id,state,clip_json,created_at,updated_at,review_notes
                   FROM campaign_clips WHERE campaign_id=? ORDER BY created_at,clip_id""",
                (campaign_id,),
            ).fetchall()
            events = db.execute(
                "SELECT sequence,event_type,occurred_at,actor_id,payload_json FROM campaign_events WHERE campaign_id=? ORDER BY sequence",
                (campaign_id,),
            ).fetchall()
            table_names = {row["name"] for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )}
            batches = []
            if "campaign_batch_plans" in table_names and "campaign_batch_tasks" in table_names:
                task_columns = {row["name"] for row in db.execute("PRAGMA table_info(campaign_batch_tasks)")}
                optional_columns = ["local_job_id", "engine_job_id", "diagnostic", "submitted_at"]
                selected_optional = [name for name in optional_columns if name in task_columns]
                task_select = ", ".join(["task_id", "source_asset_id", "status", "task_json"] + selected_optional)
                plan_rows = db.execute(
                    "SELECT plan_id,state,created_at FROM campaign_batch_plans WHERE campaign_id=? ORDER BY created_at,plan_id",
                    (campaign_id,)
                ).fetchall()
                for plan_row in plan_rows:
                    task_rows = db.execute(
                        f"SELECT {task_select} FROM campaign_batch_tasks WHERE plan_id=? ORDER BY task_id",
                        (plan_row["plan_id"],)
                    ).fetchall()
                    plan_tasks = []
                    for task_row in task_rows:
                        task_data = json.loads(task_row["task_json"])
                        task_data.pop("source_path", None)
                        task_view = {"task": task_data, "task_id": task_row["task_id"],
                                     "source_asset_id": task_row["source_asset_id"],
                                     "status": task_row["status"]}
                        for name in selected_optional:
                            task_view[name] = task_row[name]
                        plan_tasks.append(task_view)
                    batches.append({"plan_id": plan_row["plan_id"], "state": plan_row["state"],
                                    "created_at": plan_row["created_at"], "tasks": plan_tasks})
        return {
            "schema_version": "1.0",
            "campaign": {
                "campaign_id": campaign_id, "name": campaign["name"],
                "state": campaign["state"], "revision": campaign["revision"],
                "created_at": campaign["created_at"], "updated_at": campaign["updated_at"],
                "brief": _json_value(brief),
            },
            "sources": [dict(row) for row in sources],
            "jobs": [dict(row) for row in jobs],
            "clips": [
                {"clip_id": row["clip_id"], "state": row["state"],
                 "clip": json.loads(row["clip_json"]), "created_at": row["created_at"],
                 "updated_at": row["updated_at"], "review_notes": row["review_notes"]} for row in clips
            ],
            "batches": batches,
            "events": [
                {"sequence": row["sequence"], "event_type": row["event_type"],
                 "occurred_at": row["occurred_at"], "actor_id": row["actor_id"],
                 "payload": json.loads(row["payload_json"])} for row in events
            ],
            "publication_enabled": False,
        }
