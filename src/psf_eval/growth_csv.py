"""Safe, explicit CSV normalization for first-party platform analytics exports.

The importer does not log in to platforms or fetch account data. It parses a
user-supplied export using an explicit column map and preserves file/row
provenance. Parsed snapshots are persisted through SQLiteGrowthStore.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
import hashlib
import io
import math
from pathlib import Path

from .growth_store import MetricsSnapshot


class GrowthCSVError(ValueError):
    """An analytics export cannot be normalized safely."""


@dataclass(frozen=True)
class ParsedMetricsCSV:
    file_sha256: str
    rows_read: int
    snapshots: tuple[MetricsSnapshot, ...]


def _number(raw: str, field: str, line: int) -> int | float:
    try:
        if raw.strip() == "":
            raise ValueError
        value: int | float
        if raw.strip().lstrip("+-").isdigit():
            value = int(raw.strip())
        else:
            value = float(raw.strip())
    except ValueError as exc:
        raise GrowthCSVError(f"row {line}: {field} must be numeric") from exc
    if not math.isfinite(value) or value < 0:
        raise GrowthCSVError(f"row {line}: {field} must be finite and non-negative")
    return value


def parse_metrics_csv(
    path: str | Path,
    *,
    post_id_column: str,
    captured_at_column: str,
    age_hours_column: str,
    metric_columns: dict[str, str],
    source: str,
    source_ref_prefix: str,
    max_bytes: int = 10_000_000,
) -> ParsedMetricsCSV:
    """Parse a metrics export without guessing column names or missing values.

    Empty metric cells remain absent; they are never converted to zero.
    Returned snapshots are not written to the database by this function.
    """
    if not all(isinstance(x, str) and x.strip() for x in
               (post_id_column, captured_at_column, age_hours_column, source, source_ref_prefix)):
        raise GrowthCSVError("column names, source and source_ref_prefix are required")
    if not metric_columns or any(not k.strip() or not v.strip() for k, v in metric_columns.items()):
        raise GrowthCSVError("metric_columns must map non-empty metric names to CSV headers")
    if max_bytes <= 0:
        raise GrowthCSVError("max_bytes must be positive")
    file = Path(path).expanduser()
    try:
        if not file.is_file():
            raise GrowthCSVError("CSV path must be a regular file")
        size = file.stat().st_size
        if size <= 0:
            raise GrowthCSVError("CSV file is empty")
        if size > max_bytes:
            raise GrowthCSVError("CSV file exceeds configured size limit")
        raw = file.read_bytes()
    except OSError as exc:
        raise GrowthCSVError(f"cannot read analytics CSV: {exc}") from exc
    digest = hashlib.sha256(raw).hexdigest()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise GrowthCSVError("analytics CSV must be UTF-8 encoded") from exc
    reader = csv.DictReader(io.StringIO(text, newline=""))
    headers = reader.fieldnames or []
    if len(headers) != len(set(headers)):
        raise GrowthCSVError("CSV contains duplicate column headers")
    required = {post_id_column, captured_at_column, age_hours_column, *metric_columns.values()}
    missing = required - set(headers)
    if missing:
        raise GrowthCSVError("CSV is missing required columns: " + ", ".join(sorted(missing)))
    snapshots: list[MetricsSnapshot] = []
    rows_read = 0
    for line, row in enumerate(reader, start=2):
        if None in row:
            raise GrowthCSVError(f"row {line}: unexpected extra columns")
        rows_read += 1
        post_id = (row.get(post_id_column) or "").strip()
        captured_at = (row.get(captured_at_column) or "").strip()
        if not post_id or not captured_at:
            raise GrowthCSVError(f"row {line}: post ID and capture timestamp are required")
        age_raw = (row.get(age_hours_column) or "").strip()
        age = _number(age_raw, age_hours_column, line)
        metrics: dict[str, int | float] = {}
        for metric_name, column in metric_columns.items():
            raw_value = (row.get(column) or "").strip()
            if raw_value:
                metrics[metric_name] = _number(raw_value, column, line)
        if not metrics:
            raise GrowthCSVError(f"row {line}: at least one metric value is required")
        snapshot_id = f"csv-{digest[:20]}-{line}"
        source_ref = f"{source_ref_prefix}:{digest}:row:{line}"
        snapshots.append(MetricsSnapshot(
            snapshot_id=snapshot_id, post_id=post_id, captured_at=captured_at,
            age_hours=float(age), source=source, source_ref=source_ref, metrics=metrics,
        ))
    if not snapshots:
        raise GrowthCSVError("CSV contains a header but no analytics rows")
    return ParsedMetricsCSV(file_sha256=digest, rows_read=rows_read, snapshots=tuple(snapshots))
