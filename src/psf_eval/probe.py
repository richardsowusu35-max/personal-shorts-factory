"""Bounded FFprobe wrapper; never invokes a shell."""
import json, shutil, subprocess
from pathlib import Path
class ProbeError(RuntimeError): pass

def probe_video(path: str | Path, timeout_seconds: int = 20) -> dict:
    media = Path(path)
    if not media.is_file(): raise ProbeError("media file does not exist")
    executable = shutil.which("ffprobe")
    if not executable: raise ProbeError("ffprobe is not installed or not on PATH")
    command = [executable, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(media)]
    try: result = subprocess.run(command, capture_output=True, text=True, timeout=timeout_seconds, check=False)
    except subprocess.TimeoutExpired as exc: raise ProbeError("ffprobe timed out") from exc
    if result.returncode: raise ProbeError("ffprobe could not read media")
    try: return json.loads(result.stdout)
    except json.JSONDecodeError as exc: raise ProbeError("ffprobe returned invalid JSON") from exc

def validate_vertical_mp4(path: str | Path) -> list[str]:
    errors = []
    if Path(path).suffix.lower() != ".mp4": errors.append("output extension must be .mp4")
    try: metadata = probe_video(path)
    except ProbeError as exc: return errors + [str(exc)]
    streams = metadata.get("streams", [])
    videos = [s for s in streams if s.get("codec_type") == "video"]
    if not videos: errors.append("no video stream found")
    else:
        try:
            width, height = int(videos[0]["width"]), int(videos[0]["height"])
            if width <= 0 or height <= width: errors.append("video dimensions are not portrait")
        except (KeyError, TypeError, ValueError): errors.append("invalid video dimensions")
    if not any(s.get("codec_type") == "audio" for s in streams): errors.append("no audio stream found")
    return errors
