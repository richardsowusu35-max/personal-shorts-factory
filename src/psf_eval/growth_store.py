"""Persistent experiment, platform-post and first-party analytics store.

The store records observations and provenance; it does not publish content,
scrape platforms, infer causality or predict virality. SQLite is a local pilot
backend and can be replaced behind this repository boundary.
"""
from __future__ import annotations

from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import sqlite3
from typing import Mapping

from .growth_intelligence import GrowthPlatform


class GrowthStoreError(RuntimeError):
    """A growth experiment or analytics record violates its contract."""


@dataclass(frozen=True)
class GrowthExperiment:
    experiment_id: str
    name: str
    hypothesis: str
    audience: str
    platform: GrowthPlatform
    format_id: str
    objective: str
    created_at: str


@dataclass(frozen=True)
class HookVariantRecord:
    variant_id: str
    experiment_id: str
    candidate_id: str
    role: str
    hook_layers: Mapping[str, str]
    promised_payoff: str
    score_out_of_100: float | None
    approved_by: str | None
    created_at: str


@dataclass(frozen=True)
class GrowthPostRecord:
    post_id: str
    experiment_id: str
    variant_id: str
    platform: GrowthPlatform
    account_key: str
    platform_post_ref: str | None
    published_at: str
    format_id: str
    media_sha256: str
    status: str
    created_at: str


@dataclass(frozen=True)
class MetricsSnapshot:
    snapshot_id: str
    post_id: str
    captured_at: str
    age_hours: float
    source: str
    source_ref: str
    metrics: Mapping[str, int | float]


def _timestamp(value: str, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise GrowthStoreError(f"{field} is required")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise GrowthStoreError(f"{field} must be ISO-8601") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise GrowthStoreError(f"{field} must include a timezone")


def _nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _canonical_json(value: Mapping[str, object]) -> str:
    try:
        return json.dumps(dict(value), sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise GrowthStoreError("record metadata must be finite JSON-compatible values") from exc


class SQLiteGrowthStore:
    """Append-only growth experiment and platform analytics repository."""
    def __init__(self, database_path: str | Path, timeout_seconds: float = 10.0) -> None:
        self.database_path = str(database_path)
        self.timeout_seconds = timeout_seconds
        if self.database_path == ":memory:" or timeout_seconds <= 0:
            raise ValueError("file-backed database and positive timeout are required")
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
            db.execute("PRAGMA journal_mode = WAL")
            db.executescript("""
            CREATE TABLE IF NOT EXISTS growth_experiments (
                experiment_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                hypothesis TEXT NOT NULL,
                audience TEXT NOT NULL,
                platform TEXT NOT NULL,
                format_id TEXT NOT NULL,
                objective TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('draft','ready','running','completed','invalidated')),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hook_variants (
                variant_id TEXT PRIMARY KEY,
                experiment_id TEXT NOT NULL REFERENCES growth_experiments(experiment_id),
                candidate_id TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('control','treatment')),
                hook_layers_json TEXT NOT NULL,
                promised_payoff TEXT NOT NULL,
                score_out_of_100 REAL,
                approved_by TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(experiment_id, candidate_id)
            );
            CREATE TABLE IF NOT EXISTS growth_posts (
                post_id TEXT PRIMARY KEY,
                experiment_id TEXT NOT NULL REFERENCES growth_experiments(experiment_id),
                variant_id TEXT NOT NULL REFERENCES hook_variants(variant_id),
                platform TEXT NOT NULL,
                account_key TEXT NOT NULL,
                platform_post_ref TEXT,
                published_at TEXT NOT NULL,
                format_id TEXT NOT NULL,
                media_sha256 TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('draft','scheduled','published','failed','removed')),
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS metrics_snapshots (
                snapshot_id TEXT PRIMARY KEY,
                post_id TEXT NOT NULL REFERENCES growth_posts(post_id),
                captured_at TEXT NOT NULL,
                age_hours REAL NOT NULL CHECK(age_hours >= 0),
                source TEXT NOT NULL,
                source_ref TEXT NOT NULL,
                metrics_json TEXT NOT NULL,
                UNIQUE(post_id, captured_at, source, source_ref)
            );
            CREATE INDEX IF NOT EXISTS ix_growth_posts_experiment
                ON growth_posts(experiment_id, platform, published_at);
            CREATE INDEX IF NOT EXISTS ix_metrics_post_time
                ON metrics_snapshots(post_id, captured_at);
            """)

    def create_experiment(self, experiment: GrowthExperiment) -> None:
        for field, value in (("experiment_id", experiment.experiment_id), ("name", experiment.name),
                             ("hypothesis", experiment.hypothesis), ("audience", experiment.audience),
                             ("format_id", experiment.format_id), ("objective", experiment.objective)):
            if not _nonblank(value):
                raise GrowthStoreError(f"{field} is required")
        _timestamp(experiment.created_at, "created_at")
        with closing(self._connect()) as db:
            try:
                db.execute(
                    """INSERT INTO growth_experiments
                    VALUES (?,?,?,?,?,?,?,'draft',?)""",
                    (experiment.experiment_id, experiment.name, experiment.hypothesis,
                     experiment.audience, experiment.platform.value, experiment.format_id,
                     experiment.objective, experiment.created_at),
                )
            except sqlite3.IntegrityError as exc:
                raise GrowthStoreError("experiment ID already exists or record conflicts") from exc

    def set_experiment_status(self, experiment_id: str, status: str) -> None:
        allowed = {"draft": {"ready", "invalidated"}, "ready": {"running", "invalidated"},
                   "running": {"completed", "invalidated"}, "completed": set(), "invalidated": set()}
        with closing(self._connect()) as db:
            row = db.execute("SELECT status FROM growth_experiments WHERE experiment_id=?",
                             (experiment_id,)).fetchone()
            if row is None:
                raise GrowthStoreError("unknown experiment")
            if status not in allowed.get(row["status"], set()):
                raise GrowthStoreError(f"invalid experiment status transition: {row['status']} -> {status}")
            db.execute("UPDATE growth_experiments SET status=? WHERE experiment_id=?",
                       (status, experiment_id))

    def add_variant(self, variant: HookVariantRecord) -> None:
        if not all(_nonblank(x) for x in (variant.variant_id, variant.experiment_id,
                variant.candidate_id, variant.promised_payoff)):
            raise GrowthStoreError("variant identity and promised payoff are required")
        if variant.role not in {"control", "treatment"}:
            raise GrowthStoreError("variant role must be control or treatment")
        if set(variant.hook_layers) != {"visual", "verbal", "on_screen_text"}:
            raise GrowthStoreError("hook must contain all three layers: visual, verbal and on_screen_text")
        if not all(_nonblank(v) for v in variant.hook_layers.values()):
            raise GrowthStoreError("all hook layers must be non-empty")
        if variant.score_out_of_100 is not None and (
            isinstance(variant.score_out_of_100, bool)
            or not math.isfinite(variant.score_out_of_100)
            or not 0 <= variant.score_out_of_100 <= 100
        ):
            raise GrowthStoreError("score_out_of_100 must be between 0 and 100")
        if variant.approved_by is not None and not _nonblank(variant.approved_by):
            raise GrowthStoreError("approved_by cannot be blank")
        _timestamp(variant.created_at, "created_at")
        with closing(self._connect()) as db:
            try:
                experiment = db.execute(
                    "SELECT status FROM growth_experiments WHERE experiment_id=?",
                    (variant.experiment_id,),
                ).fetchone()
                if experiment is None:
                    raise GrowthStoreError("unknown experiment for hook variant")
                if experiment["status"] not in {"draft", "ready"}:
                    raise GrowthStoreError("hook variants are immutable after experiment starts")
                db.execute(
                    """INSERT INTO hook_variants VALUES (?,?,?,?,?,?,?,?,?)""",
                    (variant.variant_id, variant.experiment_id, variant.candidate_id,
                     variant.role, _canonical_json(variant.hook_layers), variant.promised_payoff,
                     variant.score_out_of_100, variant.approved_by, variant.created_at),
                )
            except sqlite3.IntegrityError as exc:
                raise GrowthStoreError("experiment missing or variant identity conflicts") from exc

    def record_post(self, post: GrowthPostRecord) -> None:
        for field, value in (("post_id", post.post_id), ("experiment_id", post.experiment_id),
                             ("variant_id", post.variant_id), ("account_key", post.account_key),
                             ("format_id", post.format_id), ("status", post.status)):
            if not _nonblank(value):
                raise GrowthStoreError(f"{field} is required")
        if post.status not in {"draft", "scheduled", "published", "failed", "removed"}:
            raise GrowthStoreError("unsupported post status")
        if len(post.media_sha256) != 64 or any(c not in "0123456789abcdef" for c in post.media_sha256.lower()):
            raise GrowthStoreError("media_sha256 must be a SHA-256 digest")
        _timestamp(post.published_at, "published_at")
        _timestamp(post.created_at, "created_at")
        with closing(self._connect()) as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                variant = db.execute(
                    """SELECT v.experiment_id, v.approved_by, e.platform, e.format_id, e.status AS experiment_status
                       FROM hook_variants v JOIN growth_experiments e
                       ON e.experiment_id=v.experiment_id WHERE v.variant_id=?""",
                    (post.variant_id,),
                ).fetchone()
                if variant is None or variant["experiment_id"] != post.experiment_id:
                    raise GrowthStoreError("post variant must belong to the specified experiment")
                if variant["approved_by"] is None:
                    raise GrowthStoreError("human approval is required before a post can be recorded")
                if variant["experiment_status"] != "running":
                    raise GrowthStoreError("experiment must be running before a post can be recorded")
                if post.status == "published" and not _nonblank(post.platform_post_ref):
                    raise GrowthStoreError("published posts require a platform post reference")
                if variant["platform"] != post.platform.value or variant["format_id"] != post.format_id:
                    raise GrowthStoreError("post platform and format must match the experiment")
                db.execute(
                    """INSERT INTO growth_posts VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
                    (post.post_id, post.experiment_id, post.variant_id, post.platform.value,
                     post.account_key, post.platform_post_ref, post.published_at, post.format_id,
                     post.media_sha256.lower(), post.status, post.created_at),
                )
                db.commit()
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise GrowthStoreError("post ID conflict or invalid foreign key") from exc
            except Exception:
                db.rollback()
                raise

    def record_metrics(self, snapshot: MetricsSnapshot) -> bool:
        if not all(_nonblank(x) for x in (snapshot.snapshot_id, snapshot.post_id,
                snapshot.source, snapshot.source_ref)):
            raise GrowthStoreError("snapshot identity and source provenance are required")
        _timestamp(snapshot.captured_at, "captured_at")
        if isinstance(snapshot.age_hours, bool) or not math.isfinite(snapshot.age_hours) or snapshot.age_hours < 0:
            raise GrowthStoreError("age_hours must be a finite non-negative number")
        if not snapshot.metrics:
            raise GrowthStoreError("at least one platform metric is required")
        for key, value in snapshot.metrics.items():
            if not _nonblank(key) or isinstance(value, bool) or not isinstance(value, (int, float)):
                raise GrowthStoreError("metrics must be named numeric values")
            if not math.isfinite(value) or value < 0:
                raise GrowthStoreError("metrics must be finite and non-negative")
        metrics_json = _canonical_json(snapshot.metrics)
        with closing(self._connect()) as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                post = db.execute("SELECT status FROM growth_posts WHERE post_id=?",
                                  (snapshot.post_id,)).fetchone()
                if post is None:
                    raise GrowthStoreError("metrics require an existing post")
                if post["status"] != "published":
                    raise GrowthStoreError("metrics can only be recorded for published posts")
                existing = db.execute("SELECT * FROM metrics_snapshots WHERE snapshot_id=?",
                                      (snapshot.snapshot_id,)).fetchone()
                if existing is not None:
                    same = (existing["post_id"] == snapshot.post_id
                        and existing["captured_at"] == snapshot.captured_at
                        and existing["age_hours"] == snapshot.age_hours
                        and existing["source"] == snapshot.source
                        and existing["source_ref"] == snapshot.source_ref
                        and existing["metrics_json"] == metrics_json)
                    if same:
                        db.commit()
                        return False
                    raise GrowthStoreError("snapshot ID conflicts with an existing observation")
                db.execute(
                    """INSERT INTO metrics_snapshots VALUES (?,?,?,?,?,?,?)""",
                    (snapshot.snapshot_id, snapshot.post_id, snapshot.captured_at,
                     snapshot.age_hours, snapshot.source, snapshot.source_ref, metrics_json),
                )
                db.commit()
                return True
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise GrowthStoreError("post missing or duplicate snapshot observation") from exc
            except Exception:
                db.rollback()
                raise

    def list_experiment_posts(self, experiment_id: str) -> tuple[GrowthPostRecord, ...]:
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT * FROM growth_posts WHERE experiment_id=? ORDER BY published_at, post_id",
                (experiment_id,),
            ).fetchall()
        return tuple(GrowthPostRecord(
            post_id=r["post_id"], experiment_id=r["experiment_id"], variant_id=r["variant_id"],
            platform=GrowthPlatform(r["platform"]), account_key=r["account_key"],
            platform_post_ref=r["platform_post_ref"], published_at=r["published_at"],
            format_id=r["format_id"], media_sha256=r["media_sha256"], status=r["status"],
            created_at=r["created_at"],
        ) for r in rows)

    def list_metrics(self, post_id: str) -> tuple[MetricsSnapshot, ...]:
        with closing(self._connect()) as db:
            rows = db.execute(
                "SELECT * FROM metrics_snapshots WHERE post_id=? ORDER BY captured_at, snapshot_id",
                (post_id,),
            ).fetchall()
        return tuple(MetricsSnapshot(
            snapshot_id=r["snapshot_id"], post_id=r["post_id"], captured_at=r["captured_at"],
            age_hours=r["age_hours"], source=r["source"], source_ref=r["source_ref"],
            metrics=json.loads(r["metrics_json"]),
        ) for r in rows)
