"""Engine-neutral candidate clip manifest validation."""
from pathlib import Path
REQUIRED = ("clip_id", "source_id", "rights_record_id", "file_path", "start_seconds", "end_seconds")

def validate_clip_record(record: dict) -> list[str]:
    errors = [f"missing required field: {key}" for key in REQUIRED if key not in record or record[key] in (None, "")]
    if errors: return errors
    try: start, end = float(record["start_seconds"]), float(record["end_seconds"])
    except (TypeError, ValueError): return ["start_seconds and end_seconds must be numeric"]
    if start < 0 or end <= start: errors.append("expected 0 <= start_seconds < end_seconds")
    if not Path(str(record["file_path"])).is_absolute(): errors.append("file_path must be an absolute runtime path")
    if record.get("approval_status", "pending") not in {"pending", "approved", "rejected"}: errors.append("invalid approval_status")
    return errors

def validate_clip_manifest(manifest: dict) -> list[str]:
    if not isinstance(manifest, dict): return ["manifest must be an object"]
    errors = []
    if manifest.get("schema_version") != "1.0": errors.append("schema_version must be '1.0'")
    clips = manifest.get("clips")
    if not isinstance(clips, list): return errors + ["clips must be an array"]
    seen = set()
    for index, clip in enumerate(clips):
        if not isinstance(clip, dict): errors.append(f"clips[{index}] must be an object"); continue
        errors.extend(f"clips[{index}]: {e}" for e in validate_clip_record(clip))
        clip_id = clip.get("clip_id")
        if isinstance(clip_id, str) and clip_id:
            if clip_id in seen: errors.append(f"clips[{index}]: duplicate clip_id {clip_id!r}")
            seen.add(clip_id)
    return errors
