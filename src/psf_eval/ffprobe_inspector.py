"""Read-only FFprobe inspection for real media assets.

Probe facts are normalized for PSF; the complete raw response is retained for
fields that the current domain profile does not yet model.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from typing import Callable, Mapping

from .engine_interop import MediaProfile, validate_media_profile


class FFprobeError(RuntimeError):
    """A media file could not be independently inspected."""


@dataclass(frozen=True)
class MediaInspection:
    path: str
    sha256: str
    byte_size: int
    profile: MediaProfile
    raw_probe: Mapping[str, object]


def _fraction(value: object) -> Fraction | None:
    if not isinstance(value, str) or not value or value in {"0/0", "N/A"}:
        return None
    try:
        result = Fraction(value)
    except (ValueError, ZeroDivisionError):
        return None
    return result if result > 0 else None


def _bit_depth(pixel_format: str, raw_bits: object) -> int:
    try:
        parsed = int(raw_bits)
        if parsed > 0:
            return parsed
    except (TypeError, ValueError):
        pass
    match = re.search(r"(9|10|12|14|16)(?:le|be)?$", pixel_format)
    if match:
        return int(match.group(1))
    if pixel_format in {"yuv420p", "yuv422p", "yuv444p", "rgb24", "bgr24", "gbrp"}:
        return 8
    if pixel_format.startswith(("p010", "x2rgb10")):
        return 10
    return 8


def _rotation(stream: Mapping[str, object]) -> int | None:
    tags = stream.get("tags")
    if isinstance(tags, dict) and "rotate" in tags:
        try:
            return int(float(tags["rotate"])) % 360
        except (TypeError, ValueError):
            return None
    side_data = stream.get("side_data_list")
    if isinstance(side_data, list):
        for item in side_data:
            if isinstance(item, dict) and "rotation" in item:
                try:
                    return int(round(float(item["rotation"]))) % 360
                except (TypeError, ValueError):
                    return None
    return None


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class FFprobeInspector:
    """Inspect a local file without modifying it; no shell is invoked."""

    def __init__(
        self,
        executable: str = "ffprobe",
        timeout_seconds: float = 30.0,
        runner: Callable[..., object] = subprocess.run,
    ) -> None:
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self.executable = executable
        self.timeout_seconds = timeout_seconds
        self.runner = runner

    def inspect(self, source: str | os.PathLike[str]) -> MediaInspection:
        try:
            path = Path(source).expanduser().resolve(strict=True)
        except (OSError, RuntimeError) as exc:
            raise FFprobeError(f"source path cannot be resolved: {exc}") from exc
        if not path.is_file():
            raise FFprobeError("source must be a regular file")
        try:
            size = path.stat().st_size
            if size <= 0:
                raise FFprobeError("source file is empty")
            result = self.runner(
                [
                    self.executable, "-v", "error", "-show_format",
                    "-show_streams", "-of", "json", str(path),
                ],
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
                check=False,
            )
        except FileNotFoundError as exc:
            raise FFprobeError(
                f"ffprobe executable not found: {self.executable!r}"
            ) from exc
        except subprocess.TimeoutExpired as exc:
            raise FFprobeError("ffprobe inspection timed out") from exc
        except OSError as exc:
            raise FFprobeError(f"ffprobe could not be started: {exc}") from exc

        if getattr(result, "returncode", 1) != 0:
            detail = (getattr(result, "stderr", "") or "").strip()
            raise FFprobeError(f"ffprobe failed: {detail or 'non-zero exit status'}")
        try:
            payload = json.loads(getattr(result, "stdout", ""))
        except (TypeError, json.JSONDecodeError) as exc:
            raise FFprobeError("ffprobe returned invalid JSON") from exc
        if not isinstance(payload, dict):
            raise FFprobeError("ffprobe response must be a JSON object")

        streams = payload.get("streams")
        if not isinstance(streams, list):
            raise FFprobeError("ffprobe response has no streams array")
        video = next(
            (
                stream for stream in streams
                if isinstance(stream, dict)
                and stream.get("codec_type") == "video"
                and not (isinstance(stream.get("disposition"), dict)
                         and stream["disposition"].get("attached_pic") == 1)
            ),
            None,
        )
        if video is None:
            raise FFprobeError("source has no ordinary video stream")
        audio = next(
            (stream for stream in streams
             if isinstance(stream, dict) and stream.get("codec_type") == "audio"),
            None,
        )
        fmt = payload.get("format") if isinstance(payload.get("format"), dict) else {}
        avg_rate = _fraction(video.get("avg_frame_rate"))
        nominal_rate = _fraction(video.get("r_frame_rate"))
        rate = avg_rate or nominal_rate
        if rate is None:
            raise FFprobeError("video frame rate is unavailable or invalid")
        fmt_name = str(fmt.get("format_name") or path.suffix.lstrip(".") or "unknown")
        container = fmt_name.split(",")[0]
        pixel_format = str(video.get("pix_fmt") or "unknown")
        width, height = video.get("width"), video.get("height")
        try:
            width, height = int(width), int(height)
        except (TypeError, ValueError) as exc:
            raise FFprobeError("video dimensions are unavailable") from exc

        def optional_int(value: object) -> int | None:
            try:
                parsed = int(value)
                return parsed if parsed >= 0 else None
            except (TypeError, ValueError):
                return None

        duration_value = fmt.get("duration", video.get("duration"))
        try:
            duration = float(duration_value)
            if duration <= 0:
                duration = None
        except (TypeError, ValueError):
            duration = None

        profile = MediaProfile(
            container=container,
            video_codec=str(video.get("codec_name") or "unknown"),
            width=width,
            height=height,
            frame_rate_num=rate.numerator,
            frame_rate_den=rate.denominator,
            pixel_format=pixel_format,
            bit_depth=_bit_depth(pixel_format, video.get("bits_per_raw_sample")),
            color_primaries=video.get("color_primaries"),
            transfer_characteristics=video.get("color_transfer"),
            matrix_coefficients=video.get("color_space"),
            color_range=video.get("color_range"),
            audio_codec=str(audio.get("codec_name")) if audio else None,
            audio_channels=optional_int(audio.get("channels")) if audio else None,
            audio_sample_rate=optional_int(audio.get("sample_rate")) if audio else None,
            duration_seconds=duration,
            variable_frame_rate=bool(
                avg_rate and nominal_rate and avg_rate != nominal_rate
            ),
            time_base=video.get("time_base"),
            sample_aspect_ratio=video.get("sample_aspect_ratio"),
            display_aspect_ratio=video.get("display_aspect_ratio"),
            rotation_degrees=_rotation(video),
            chroma_location=video.get("chroma_location"),
            channel_layout=audio.get("channel_layout") if audio else None,
        )
        errors = validate_media_profile(profile)
        if errors:
            raise FFprobeError("invalid normalized media profile: " + "; ".join(errors))
        return MediaInspection(
            path=str(path),
            sha256=_sha256(path),
            byte_size=size,
            profile=profile,
            raw_probe=payload,
        )
