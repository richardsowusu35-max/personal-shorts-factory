"""Secure, bounded retrieval and independent validation of OpenShorts artifacts."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import urllib.parse
import urllib.request
from typing import Callable

from .ffprobe_inspector import FFprobeInspector, MediaInspection
from .openshorts_adapter import OpenShortsClip, OpenShortsError


class ArtifactRetrievalError(RuntimeError):
    """An engine artifact could not be safely retrieved and validated."""


@dataclass(frozen=True)
class RetrievedArtifact:
    engine_job_id: str
    clip_index: int
    title: str
    source_start_seconds: float | None
    source_end_seconds: float | None
    path: str
    sha256: str
    byte_size: int
    inspection: MediaInspection
    decode_verified: bool


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _origin(url: str) -> tuple[str, str, int | None]:
    parsed = urllib.parse.urlsplit(url)
    port = parsed.port
    return parsed.scheme.lower(), (parsed.hostname or "").lower(), port


class OpenShortsArtifactRetriever:
    """Fetch only same-origin engine artifacts, then probe and fully decode them.

    Artifacts are written under deterministic PSF-generated filenames, never
    engine-supplied filenames. Existing outputs are never overwritten.
    """
    def __init__(
        self,
        base_url: str,
        *,
        inspector: FFprobeInspector | None = None,
        ffmpeg: str = "ffmpeg",
        timeout_seconds: float = 120.0,
        decode_timeout_seconds: float = 300.0,
        max_artifact_bytes: int = 536870912,
        opener: Callable[..., object] | None = None,
        decode_runner: Callable[..., object] = subprocess.run,
    ) -> None:
        parsed = urllib.parse.urlsplit(base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("base_url must be an absolute HTTP(S) URL")
        if parsed.username or parsed.password or parsed.fragment:
            raise ValueError("base_url must not contain credentials or fragment")
        if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
            raise ValueError("non-local artifact endpoints must use HTTPS")
        if min(timeout_seconds, decode_timeout_seconds, max_artifact_bytes) <= 0:
            raise ValueError("timeouts and artifact size limit must be positive")
        self.base_url = base_url.rstrip("/") + "/"
        self.origin = _origin(self.base_url)
        self.inspector = inspector or FFprobeInspector(timeout_seconds=timeout_seconds)
        self.ffmpeg = ffmpeg
        self.timeout_seconds = timeout_seconds
        self.decode_timeout_seconds = decode_timeout_seconds
        self.max_artifact_bytes = max_artifact_bytes
        self.opener = opener or urllib.request.urlopen
        self.decode_runner = decode_runner

    def _trusted_url(self, artifact_ref: str | None) -> str:
        if not isinstance(artifact_ref, str) or not artifact_ref.strip():
            raise ArtifactRetrievalError("engine clip has no artifact reference")
        url = urllib.parse.urljoin(self.base_url, artifact_ref)
        parsed = urllib.parse.urlsplit(url)
        if parsed.username or parsed.password or parsed.fragment:
            raise ArtifactRetrievalError("artifact URL contains forbidden components")
        if _origin(url) != self.origin:
            raise ArtifactRetrievalError("cross-origin artifact URL rejected")
        if parsed.scheme != self.origin[0]:
            raise ArtifactRetrievalError("artifact URL scheme mismatch")
        return url

    def retrieve(
        self,
        *,
        engine_job_id: str,
        clip: OpenShortsClip,
        output_directory: str | os.PathLike[str],
    ) -> RetrievedArtifact:
        if not engine_job_id or any(ch in engine_job_id for ch in "/\\"):
            raise ArtifactRetrievalError("invalid engine job identifier")
        url = self._trusted_url(clip.download_url or clip.video_url)
        directory = Path(output_directory).expanduser().resolve(strict=True)
        if not directory.is_dir():
            raise ArtifactRetrievalError("artifact output must be an existing directory")
        destination = directory / f"openshorts-{engine_job_id[:48]}-clip-{clip.index:03d}.mp4"
        if destination.exists():
            raise ArtifactRetrievalError("artifact destination already exists; refusing overwrite")
        partial_path: Path | None = None
        try:
            request = urllib.request.Request(url, headers={"Accept": "video/mp4,application/octet-stream"})
            with self.opener(request, timeout=self.timeout_seconds) as response:
                final_url = response.geturl() if hasattr(response, "geturl") else url
                if _origin(final_url) != self.origin:
                    raise ArtifactRetrievalError("artifact redirect left the trusted origin")
                status = getattr(response, "status", 200)
                if status != 200:
                    raise ArtifactRetrievalError(f"artifact server returned HTTP {status}")
                headers = getattr(response, "headers", {})
                length = headers.get("Content-Length") if hasattr(headers, "get") else None
                if length is not None:
                    try:
                        if int(length) > self.max_artifact_bytes:
                            raise ArtifactRetrievalError("artifact exceeds configured size limit")
                    except ValueError:
                        raise ArtifactRetrievalError("artifact Content-Length is invalid")
                fd, temp_name = tempfile.mkstemp(prefix=".psf-artifact-", suffix=".partial", dir=directory)
                partial_path = Path(temp_name)
                total = 0
                with os.fdopen(fd, "wb") as handle:
                    while True:
                        chunk = response.read(1024 * 1024)
                        if not chunk:
                            break
                        total += len(chunk)
                        if total > self.max_artifact_bytes:
                            raise ArtifactRetrievalError("artifact exceeds configured size limit")
                        handle.write(chunk)
                    handle.flush()
                    os.fsync(handle.fileno())
            if total <= 0:
                raise ArtifactRetrievalError("artifact response was empty")
            inspection = self.inspector.inspect(partial_path)
            expected_duration = None
            if clip.start_seconds is not None and clip.end_seconds is not None:
                expected_duration = clip.end_seconds - clip.start_seconds
                actual_duration = inspection.profile.duration_seconds
                if actual_duration is None or abs(actual_duration - expected_duration) > max(1.5, expected_duration * 0.08):
                    raise ArtifactRetrievalError("artifact duration does not match the engine clip time range")
            decoded = self.decode_runner(
                [self.ffmpeg, "-hide_banner", "-v", "error", "-nostdin", "-i",
                 str(partial_path), "-f", "null", "-"],
                stdin=subprocess.DEVNULL, capture_output=True, text=True,
                timeout=self.decode_timeout_seconds, check=False, shell=False,
            )
            if getattr(decoded, "returncode", 1) != 0:
                raise ArtifactRetrievalError("independent full decode failed")
            digest = _sha256(partial_path)
            size = partial_path.stat().st_size
            if destination.exists():
                raise ArtifactRetrievalError("artifact destination appeared during retrieval")
            os.link(partial_path, destination)
            partial_path.unlink()
            partial_path = None
            return RetrievedArtifact(
                engine_job_id=engine_job_id, clip_index=clip.index, title=clip.title,
                source_start_seconds=clip.start_seconds, source_end_seconds=clip.end_seconds,
                path=str(destination), sha256=digest, byte_size=size,
                inspection=inspection, decode_verified=True,
            )
        except ArtifactRetrievalError:
            raise
        except Exception as exc:
            raise ArtifactRetrievalError(f"artifact retrieval or validation failed: {type(exc).__name__}") from None
        finally:
            if partial_path is not None and partial_path.exists():
                partial_path.unlink()
