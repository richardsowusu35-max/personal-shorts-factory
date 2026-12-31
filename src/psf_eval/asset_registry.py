"""Persistent SQLite asset registry linked to PSF's durable job journal.

Media bytes stay in controlled filesystem/object storage. This registry stores
verified metadata, hashes, rights references and parent/child provenance only.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import sqlite3
from contextlib import closing
from typing import Mapping

from .job_store import SQLiteJobStore
from .media_contracts import MediaAsset, validate_media_asset


class AssetRegistryError(RuntimeError):
    """A media asset could not be safely registered or retrieved."""


@dataclass(frozen=True)
class AssetRecord:
    asset: MediaAsset
    job_id: str
    role: str
    created_at: str
    transformation_id: str | None = None
    capability_id: str | None = None
    parameter_digest: str | None = None
    validation_record_id: str | None = None


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class SQLiteAssetRegistry:
    """Append-only asset metadata registry sharing the job journal database.

    Registration verifies the actual file's current size and SHA-256 before
    committing metadata. A database transaction links each asset to an existing
    job and, for derived media, to an already registered parent asset.
    """
    def __init__(self, database_path: str | Path, *, job_store: SQLiteJobStore | None = None,
                 timeout_seconds: float = 10.0) -> None:
        self.database_path = str(database_path)
        self.timeout_seconds = timeout_seconds
        if self.database_path == ":memory:" or timeout_seconds <= 0:
            raise ValueError("a file-backed database and positive timeout are required")
        if not Path(self.database_path).expanduser().parent.exists():
            raise ValueError("database parent directory must already exist")
        self.job_store = job_store or SQLiteJobStore(self.database_path, timeout_seconds)
        if self.job_store.database_path != self.database_path:
            raise ValueError("asset registry and job store must share one database")
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database_path, timeout=self.timeout_seconds,
                                     isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(f"PRAGMA busy_timeout = {int(self.timeout_seconds * 1000)}")
        return connection

    def _initialize(self) -> None:
        with closing(self._connect()) as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS media_assets (
                asset_id TEXT PRIMARY KEY,
                storage_ref TEXT NOT NULL UNIQUE,
                sha256 TEXT NOT NULL,
                byte_size INTEGER NOT NULL,
                media_probe_json TEXT NOT NULL,
                rights_record_id TEXT NOT NULL,
                parent_asset_id TEXT REFERENCES media_assets(asset_id),
                provenance_ref TEXT,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS job_asset_links (
                job_id TEXT NOT NULL REFERENCES jobs(job_id),
                asset_id TEXT NOT NULL REFERENCES media_assets(asset_id),
                role TEXT NOT NULL,
                created_at TEXT NOT NULL,
                PRIMARY KEY(job_id, asset_id, role)
            );
            CREATE TABLE IF NOT EXISTS asset_lineage (
                asset_id TEXT PRIMARY KEY REFERENCES media_assets(asset_id),
                transformation_id TEXT NOT NULL,
                capability_id TEXT NOT NULL,
                parameter_digest TEXT NOT NULL,
                validation_record_id TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS ix_job_asset_links_asset
                ON job_asset_links(asset_id);
            CREATE INDEX IF NOT EXISTS ix_media_assets_parent
                ON media_assets(parent_asset_id);
            """)

    @staticmethod
    def _record(row: sqlite3.Row, link: sqlite3.Row, lineage: sqlite3.Row | None) -> AssetRecord:
        asset = MediaAsset(
            asset_id=row["asset_id"], storage_ref=row["storage_ref"],
            sha256=row["sha256"], byte_size=row["byte_size"],
            media_probe=json.loads(row["media_probe_json"]),
            rights_record_id=row["rights_record_id"],
            parent_asset_id=row["parent_asset_id"], provenance_ref=row["provenance_ref"],
        )
        return AssetRecord(
            asset=asset, job_id=link["job_id"], role=link["role"],
            created_at=link["created_at"],
            transformation_id=lineage["transformation_id"] if lineage else None,
            capability_id=lineage["capability_id"] if lineage else None,
            parameter_digest=lineage["parameter_digest"] if lineage else None,
            validation_record_id=lineage["validation_record_id"] if lineage else None,
        )

    def register(self, asset: MediaAsset, *, job_id: str, role: str,
                 created_at: str, transformation_id: str | None = None,
                 capability_id: str | None = None, parameter_digest: str | None = None,
                 validation_record_id: str | None = None) -> bool:
        errors = validate_media_asset(asset)
        if errors:
            raise AssetRegistryError("; ".join(errors))
        if not isinstance(job_id, str) or not job_id.strip():
            raise AssetRegistryError("job_id is required")
        if not isinstance(role, str) or not role.strip():
            raise AssetRegistryError("asset role is required")
        if not isinstance(created_at, str) or not created_at.strip():
            raise AssetRegistryError("created_at is required")
        lineage_values = (transformation_id, capability_id, parameter_digest, validation_record_id)
        if asset.parent_asset_id is None and any(value is not None for value in lineage_values):
            raise AssetRegistryError("lineage metadata requires a parent asset")
        if asset.parent_asset_id is not None and not all(
            isinstance(value, str) and value.strip() for value in lineage_values
        ):
            raise AssetRegistryError("derived assets require complete transformation lineage")
        path = Path(asset.storage_ref).expanduser().resolve(strict=True)
        if not path.is_file():
            raise AssetRegistryError("storage_ref must resolve to a regular file")
        if path.stat().st_size != asset.byte_size:
            raise AssetRegistryError("registered byte_size does not match the actual file")
        if _hash_file(path) != asset.sha256:
            raise AssetRegistryError("registered SHA-256 does not match the actual file")
        canonical_ref = str(path)
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                existing = db.execute("SELECT * FROM media_assets WHERE asset_id=?",
                                      (asset.asset_id,)).fetchone()
                if existing is not None:
                    same = (
                        existing["storage_ref"] == canonical_ref
                        and existing["sha256"] == asset.sha256
                        and existing["byte_size"] == asset.byte_size
                        and existing["rights_record_id"] == asset.rights_record_id
                        and existing["parent_asset_id"] == asset.parent_asset_id
                    )
                    link = db.execute(
                        "SELECT * FROM job_asset_links WHERE job_id=? AND asset_id=? AND role=?",
                        (job_id, asset.asset_id, role),
                    ).fetchone()
                    if same and link is not None:
                        db.commit()
                        return False
                    raise AssetRegistryError("asset ID already exists with conflicting identity or link")
                if asset.parent_asset_id:
                    parent = db.execute("SELECT * FROM media_assets WHERE asset_id=?",
                                        (asset.parent_asset_id,)).fetchone()
                    if parent is None:
                        raise AssetRegistryError("parent asset must be registered first")
                    if parent["rights_record_id"] != asset.rights_record_id:
                        raise AssetRegistryError("derived asset rights must match its parent")
                db.execute(
                    """INSERT INTO media_assets
                    (asset_id,storage_ref,sha256,byte_size,media_probe_json,rights_record_id,
                     parent_asset_id,provenance_ref,created_at)
                    VALUES (?,?,?,?,?,?,?,?,?)""",
                    (asset.asset_id, canonical_ref, asset.sha256, asset.byte_size,
                     json.dumps(dict(asset.media_probe), sort_keys=True, separators=(",", ":")),
                     asset.rights_record_id, asset.parent_asset_id, asset.provenance_ref, created_at),
                )
                db.execute(
                    "INSERT INTO job_asset_links(job_id,asset_id,role,created_at) VALUES (?,?,?,?)",
                    (job_id, asset.asset_id, role, created_at),
                )
                if asset.parent_asset_id:
                    db.execute(
                        """INSERT INTO asset_lineage
                        (asset_id,transformation_id,capability_id,parameter_digest,validation_record_id)
                        VALUES (?,?,?,?,?)""",
                        (asset.asset_id, *lineage_values),
                    )
                db.commit()
                return True
            except sqlite3.IntegrityError as exc:
                db.rollback()
                raise AssetRegistryError("asset, job link or storage reference conflicts with registry") from exc
            except Exception:
                db.rollback()
                raise


    def register_retrieved_artifact(self, artifact: object, *, asset_id: str,
                                    source_asset_id: str, job_id: str,
                                    rights_record_id: str, created_at: str,
                                    capability_id: str = "openshorts-editorial",
                                    transformation_id: str = "openshorts-clip-v1",
                                    parameter_digest: str,
                                    validation_record_id: str) -> bool:
        """Register a successfully decoded OpenShorts artifact as a derived asset."""
        if getattr(artifact, "decode_verified", False) is not True:
            raise AssetRegistryError("artifact must pass independent full decode before registration")
        inspection = getattr(artifact, "inspection", None)
        profile = getattr(inspection, "profile", None)
        if profile is None:
            raise AssetRegistryError("artifact must include independent FFprobe inspection")
        parent = self.get(source_asset_id)
        if parent is None:
            raise AssetRegistryError("source asset must be registered before its derived clip")
        if parent.asset.rights_record_id != rights_record_id:
            raise AssetRegistryError("derived artifact rights must match the registered source")
        if isinstance(profile, Mapping):
            media_probe = dict(profile)
        elif hasattr(profile, "__dataclass_fields__"):
            media_probe = asdict(profile)
        else:
            media_probe = vars(profile)
        asset = MediaAsset(
            asset_id=asset_id, storage_ref=str(getattr(artifact, "path", "")),
            sha256=str(getattr(artifact, "sha256", "")),
            byte_size=int(getattr(artifact, "byte_size", 0)),
            media_probe=media_probe, rights_record_id=rights_record_id,
            parent_asset_id=source_asset_id,
            provenance_ref=f"openshorts://jobs/{getattr(artifact, 'engine_job_id', '')}/clips/{getattr(artifact, 'clip_index', '')}",
        )
        return self.register(
            asset, job_id=job_id, role="derived-clip", created_at=created_at,
            transformation_id=transformation_id, capability_id=capability_id,
            parameter_digest=parameter_digest, validation_record_id=validation_record_id,
        )

    def get(self, asset_id: str) -> AssetRecord | None:
        with self._connect() as db:
            row = db.execute("SELECT * FROM media_assets WHERE asset_id=?", (asset_id,)).fetchone()
            if row is None:
                return None
            link = db.execute(
                "SELECT * FROM job_asset_links WHERE asset_id=? ORDER BY created_at LIMIT 1",
                (asset_id,),
            ).fetchone()
            lineage = db.execute("SELECT * FROM asset_lineage WHERE asset_id=?", (asset_id,)).fetchone()
        return self._record(row, link, lineage) if link else None

    def list_for_job(self, job_id: str) -> tuple[AssetRecord, ...]:
        with self._connect() as db:
            rows = db.execute(
                """SELECT a.*, l.job_id, l.role, l.created_at AS link_created_at
                   FROM job_asset_links l JOIN media_assets a ON a.asset_id=l.asset_id
                   WHERE l.job_id=? ORDER BY l.created_at, a.asset_id""", (job_id,)
            ).fetchall()
            output = []
            for row in rows:
                lineage = db.execute("SELECT * FROM asset_lineage WHERE asset_id=?",
                                     (row["asset_id"],)).fetchone()
                link = {"job_id": row["job_id"], "role": row["role"],
                        "created_at": row["link_created_at"]}
                output.append(self._record(row, link, lineage))
        return tuple(output)

    def children_of(self, asset_id: str) -> tuple[AssetRecord, ...]:
        with self._connect() as db:
            ids = db.execute("SELECT asset_id FROM media_assets WHERE parent_asset_id=? ORDER BY asset_id",
                             (asset_id,)).fetchall()
        records = [self.get(row["asset_id"]) for row in ids]
        return tuple(item for item in records if item is not None)
