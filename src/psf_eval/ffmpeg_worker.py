"""Bounded FFmpeg transcode worker with independent validation and atomic promotion."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import queue
import subprocess
import threading
import time
import uuid
from typing import Callable

from .ffprobe_inspector import FFprobeError, FFprobeInspector, MediaInspection


class FFmpegWorkerError(RuntimeError):
    """A transcode or its independent validation failed."""


class FFmpegCancelled(FFmpegWorkerError):
    """The operator cancelled the transcode."""


@dataclass(frozen=True)
class TranscodeProfile:
    video_codec: str = "libx264"
    audio_codec: str = "aac"
    preset: str = "veryfast"
    crf: int = 23
    audio_bitrate: str = "160k"
    pixel_format: str = "yuv420p"

    def validate(self) -> list[str]:
        errors = []
        if self.video_codec != "libx264":
            errors.append("only libx264 is currently approved")
        if self.audio_codec != "aac":
            errors.append("only AAC audio is currently approved")
        if self.preset not in {"ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow"}:
            errors.append("unsupported x264 preset")
        if not isinstance(self.crf, int) or isinstance(self.crf, bool) or not 0 <= self.crf <= 51:
            errors.append("crf must be an integer between 0 and 51")
        if self.audio_bitrate not in {"96k", "128k", "160k", "192k", "256k", "320k"}:
            errors.append("unsupported audio bitrate")
        if self.pixel_format != "yuv420p":
            errors.append("only yuv420p output is currently approved")
        return errors


@dataclass(frozen=True)
class TranscodeProgress:
    out_time_seconds: float
    progress_percent: float
    speed: str | None = None


@dataclass(frozen=True)
class TranscodeResult:
    output_path: str
    output_sha256: str
    source_sha256_before: str
    source_sha256_after: str
    source_profile: MediaInspection
    output_profile: MediaInspection
    elapsed_seconds: float
    progress_updates: int
    decode_verified: bool


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _terminate_process(process: subprocess.Popen[str], grace_seconds: float = 2.0) -> None:
    if process.poll() is not None:
        return
    try:
        if os.name == "posix":
            import signal
            os.killpg(process.pid, signal.SIGTERM)
        else:
            process.terminate()
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=grace_seconds)
    except subprocess.TimeoutExpired:
        try:
            if os.name == "posix":
                import signal
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except ProcessLookupError:
            pass
        process.wait()


class FFmpegTranscodeWorker:
    """Transcode one source into a new file; never edits the source in place."""

    def __init__(
        self,
        ffmpeg: str = "ffmpeg",
        ffprobe_inspector: FFprobeInspector | None = None,
        timeout_seconds: float = 1800.0,
        profile: TranscodeProfile | None = None,
        decode_timeout_seconds: float = 300.0,
    ) -> None:
        if timeout_seconds <= 0 or decode_timeout_seconds <= 0:
            raise ValueError("timeouts must be positive")
        self.ffmpeg = ffmpeg
        self.inspector = ffprobe_inspector or FFprobeInspector()
        self.timeout_seconds = timeout_seconds
        self.decode_timeout_seconds = decode_timeout_seconds
        self.profile = profile or TranscodeProfile()
        errors = self.profile.validate()
        if errors:
            raise ValueError("; ".join(errors))

    def transcode(
        self,
        source: str | os.PathLike[str],
        destination: str | os.PathLike[str],
        *,
        cancel_event: threading.Event | None = None,
        progress_callback: Callable[[TranscodeProgress], None] | None = None,
        overwrite: bool = False,
    ) -> TranscodeResult:
        started = time.monotonic()
        source_path = Path(source).expanduser().resolve(strict=True)
        destination_path = Path(destination).expanduser().resolve(strict=False)
        if not source_path.is_file():
            raise FFmpegWorkerError("source must be a regular file")
        if source_path == destination_path:
            raise FFmpegWorkerError("source and destination must be different files")
        if not destination_path.parent.is_dir():
            raise FFmpegWorkerError("destination parent directory must already exist")
        if destination_path.exists() and not overwrite:
            raise FFmpegWorkerError("destination already exists; overwrite is disabled")

        source_inspection = self.inspector.inspect(source_path)
        source_hash = source_inspection.sha256
        if source_inspection.profile.duration_seconds is None:
            raise FFmpegWorkerError("source duration is required for measured progress")

        partial = destination_path.with_name(
            f".{destination_path.stem}.{uuid.uuid4().hex}.partial{destination_path.suffix}"
        )
        args = [
            self.ffmpeg, "-hide_banner", "-nostdin", "-y", "-i", str(source_path),
            "-map", "0:v:0", "-map", "0:a?", "-map_metadata", "0",
            "-c:v", self.profile.video_codec, "-preset", self.profile.preset,
            "-crf", str(self.profile.crf), "-pix_fmt", self.profile.pixel_format,
            "-c:a", self.profile.audio_codec, "-b:a", self.profile.audio_bitrate,
            "-movflags", "+faststart", "-progress", "pipe:1", "-nostats", str(partial),
        ]
        try:
            process = subprocess.Popen(
                args, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, bufsize=1, shell=False,
                start_new_session=(os.name == "posix"),
            )
        except FileNotFoundError as exc:
            raise FFmpegWorkerError(f"FFmpeg executable not found: {self.ffmpeg!r}") from exc
        except OSError as exc:
            raise FFmpegWorkerError(f"FFmpeg could not be started: {exc}") from exc

        output_lines: queue.Queue[str | None] = queue.Queue()
        stderr_lines: list[str] = []

        def read_stdout() -> None:
            assert process.stdout is not None
            try:
                for line in process.stdout:
                    output_lines.put(line.rstrip("\r\n"))
            finally:
                output_lines.put(None)

        def read_stderr() -> None:
            assert process.stderr is not None
            for line in process.stderr:
                stderr_lines.append(line.rstrip("\r\n"))
                if len(stderr_lines) > 200:
                    del stderr_lines[:100]

        stdout_thread = threading.Thread(target=read_stdout, daemon=True)
        stderr_thread = threading.Thread(target=read_stderr, daemon=True)
        stdout_thread.start()
        stderr_thread.start()

        progress_updates = 0
        last_progress = -1.0
        out_time = 0.0
        speed = None
        stdout_closed = False
        try:
            while not stdout_closed:
                if cancel_event is not None and cancel_event.is_set():
                    _terminate_process(process)
                    raise FFmpegCancelled("transcode cancelled by operator")
                if time.monotonic() - started > self.timeout_seconds:
                    _terminate_process(process)
                    raise FFmpegWorkerError("FFmpeg transcode timed out")
                try:
                    line = output_lines.get(timeout=0.1)
                except queue.Empty:
                    if process.poll() is not None and not stdout_thread.is_alive():
                        stdout_closed = True
                    continue
                if line is None:
                    stdout_closed = True
                    continue
                if "=" not in line:
                    continue
                key, value = line.split("=", 1)
                if key in {"out_time_us", "out_time_ms"}:
                    try:
                        out_time = max(out_time, int(value) / 1_000_000)
                    except ValueError:
                        pass
                elif key == "speed":
                    speed = value
                elif key == "progress" and value in {"continue", "end"}:
                    duration = source_inspection.profile.duration_seconds or 0
                    percent = min(99.0, max(0.0, out_time / duration * 100))
                    if percent > last_progress:
                        last_progress = percent
                        progress_updates += 1
                        if progress_callback:
                            progress_callback(TranscodeProgress(out_time, percent, speed))
            return_code = process.wait(timeout=max(0.1, self.timeout_seconds - (time.monotonic() - started)))
        except Exception:
            _terminate_process(process)
            raise
        finally:
            stdout_thread.join(timeout=2)
            stderr_thread.join(timeout=2)
            if process.stdout:
                process.stdout.close()
            if process.stderr:
                process.stderr.close()

        if return_code != 0:
            detail = "\n".join(stderr_lines[-30:]).strip()
            raise FFmpegWorkerError(f"FFmpeg exited with code {return_code}: {detail}")
        if not partial.is_file() or partial.stat().st_size <= 0:
            raise FFmpegWorkerError("FFmpeg completed without a non-empty candidate output")

        try:
            output_inspection = self.inspector.inspect(partial)
            if output_inspection.profile.width != source_inspection.profile.width or output_inspection.profile.height != source_inspection.profile.height:
                raise FFmpegWorkerError("output geometry differs from source; unexpected resize")
            expected_video_codec = {"libx264": "h264"}[self.profile.video_codec]
            if output_inspection.profile.video_codec != expected_video_codec:
                raise FFmpegWorkerError("output video codec does not match approved profile")
            if source_inspection.profile.audio_codec and output_inspection.profile.audio_codec != self.profile.audio_codec:
                raise FFmpegWorkerError("output audio codec does not match approved profile")
            if not source_inspection.profile.audio_codec and output_inspection.profile.audio_codec:
                raise FFmpegWorkerError("output unexpectedly contains audio")
            source_duration = source_inspection.profile.duration_seconds or 0
            output_duration = output_inspection.profile.duration_seconds or 0
            if abs(source_duration - output_duration) > max(1.0, source_duration * 0.02):
                raise FFmpegWorkerError("output duration differs from source beyond tolerance")
            decode = subprocess.run(
                [self.ffmpeg, "-hide_banner", "-v", "error", "-nostdin", "-i",
                 str(partial), "-f", "null", "-"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                timeout=self.decode_timeout_seconds, check=False, shell=False,
            )
            if decode.returncode != 0:
                raise FFmpegWorkerError(
                    "independent full decode failed: " + (decode.stderr or "").strip()[-2000:]
                )
            source_hash_after = _hash_file(source_path)
            if source_hash_after != source_hash:
                raise FFmpegWorkerError("source hash changed during transcode")
            output_hash = _hash_file(partial)
            if destination_path.exists() and not overwrite:
                raise FFmpegWorkerError("destination appeared during processing; refusing overwrite")
            if overwrite:
                os.replace(partial, destination_path)
            else:
                os.link(partial, destination_path)
                partial.unlink()
            if progress_callback and last_progress < 100:
                progress_callback(TranscodeProgress(output_duration, 100.0, speed))
            return TranscodeResult(
                output_path=str(destination_path),
                output_sha256=output_hash,
                source_sha256_before=source_hash,
                source_sha256_after=source_hash_after,
                source_profile=source_inspection,
                output_profile=output_inspection,
                elapsed_seconds=time.monotonic() - started,
                progress_updates=progress_updates,
                decode_verified=True,
            )
        except (FFprobeError, subprocess.TimeoutExpired) as exc:
            raise FFmpegWorkerError(f"output validation failed: {exc}") from exc
        finally:
            if partial.exists():
                partial.unlink()
