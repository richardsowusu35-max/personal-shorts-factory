"""Narrow, publishing-disabled client for a self-hosted OpenShorts worker.

Only the documented local-file upload and status endpoints are exposed. This
module deliberately has no publish method and never logs authorization headers.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import mimetypes
import os
from pathlib import Path
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid


class OpenShortsError(RuntimeError):
    """Safe, non-secret OpenShorts integration failure."""


@dataclass(frozen=True)
class OpenShortsJob:
    job_id: str
    state: str
    engine_name: str = "openshorts"
    engine_revision: str = "un-pinned"
    result: dict[str, object] | None = None
    diagnostic: str | None = None


@dataclass(frozen=True)
class OpenShortsClip:
    index: int
    title: str
    start_seconds: float | None
    end_seconds: float | None
    video_url: str | None
    download_url: str | None


class OpenShortsAdapter:
    """Submit an authorized local video to a trusted, self-hosted OpenShorts API.

    The API server itself must be protected by network controls/authentication.
    This adapter is a client boundary, not an authentication proxy or sandbox.
    """
    engine_name = "openshorts"

    def __init__(
        self,
        base_url: str,
        *,
        api_key: str | None = None,
        engine_revision: str = "un-pinned",
        timeout_seconds: float = 30.0,
        max_upload_bytes: int = 536870912,
        opener=None,
    ) -> None:
        parsed = urllib.parse.urlsplit(base_url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("base_url must be an absolute HTTP(S) URL")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("base_url must not contain credentials, query or fragment")
        if parsed.scheme == "http" and parsed.hostname not in {"localhost", "127.0.0.1", "::1"}:
            raise ValueError("non-local OpenShorts endpoints must use HTTPS")
        if timeout_seconds <= 0 or max_upload_bytes <= 0:
            raise ValueError("timeouts and upload limit must be positive")
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.engine_revision = engine_revision
        self.timeout_seconds = timeout_seconds
        self.max_upload_bytes = max_upload_bytes
        self._opener = opener or urllib.request.urlopen

    def _headers(self) -> dict[str, str]:
        headers = {"Accept": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def _request(self, path: str, *, method: str = "GET", data: bytes | None = None,
                 headers: dict[str, str] | None = None) -> dict[str, object]:
        url = self.base_url + path
        request_headers = self._headers()
        request_headers.update(headers or {})
        request = urllib.request.Request(url, data=data, headers=request_headers, method=method)
        try:
            with self._opener(request, timeout=self.timeout_seconds) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            # Do not echo server bodies: they may contain URLs or sensitive values.
            raise OpenShortsError(f"OpenShorts returned HTTP {exc.code}") from None
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise OpenShortsError(f"OpenShorts request failed: {type(exc).__name__}") from None
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise OpenShortsError("OpenShorts returned invalid JSON") from None
        if not isinstance(payload, dict):
            raise OpenShortsError("OpenShorts returned an unexpected response shape")
        return payload

    def preflight(self, source: str | os.PathLike[str], *,
                  rights_confirmed: bool, rights_evidence_ref: str) -> tuple[str, ...]:
        errors: list[str] = []
        if not rights_confirmed:
            errors.append("operator rights confirmation is required")
        if not isinstance(rights_evidence_ref, str) or not rights_evidence_ref.strip():
            errors.append("rights evidence reference is required")
        try:
            path = Path(source).expanduser().resolve(strict=True)
            if not path.is_file():
                errors.append("source must be a regular file")
            elif path.stat().st_size <= 0:
                errors.append("source file is empty")
            elif path.stat().st_size > self.max_upload_bytes:
                errors.append("source exceeds configured upload limit")
        except (OSError, RuntimeError):
            errors.append("source file cannot be resolved")
        return tuple(errors)

    def submit_file(
        self,
        source: str | os.PathLike[str],
        *,
        rights_confirmed: bool,
        rights_evidence_ref: str,
        target_clips: int | None = None,
        clip_min_seconds: int = 15,
        clip_max_seconds: int = 60,
    ) -> OpenShortsJob:
        errors = self.preflight(source, rights_confirmed=rights_confirmed,
                                rights_evidence_ref=rights_evidence_ref)
        if errors:
            raise OpenShortsError("; ".join(errors))
        path = Path(source).expanduser().resolve(strict=True)
        if target_clips is not None and not 1 <= target_clips <= 15:
            raise ValueError("target_clips must be between 1 and 15")
        if not 5 <= clip_min_seconds <= 175 or not 10 <= clip_max_seconds <= 180:
            raise ValueError("clip duration options are outside OpenShorts limits")
        if clip_max_seconds < clip_min_seconds + 5:
            raise ValueError("clip_max_seconds must be at least 5 seconds above minimum")

        boundary = "psf-" + uuid.uuid4().hex
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        fields = {
            "acknowledged": "true",
            "output_format": "vertical",
            "clip_min_seconds": str(clip_min_seconds),
            "clip_max_seconds": str(clip_max_seconds),
            "layouts": "auto",
        }
        if target_clips is not None:
            fields["target_clips"] = str(target_clips)
        chunks: list[bytes] = []
        for name, value in fields.items():
            chunks.extend([
                f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode(),
                value.encode(), b"\r\n",
            ])
        file_data = path.read_bytes()
        chunks.extend([
            f"--{boundary}\r\n".encode(),
            f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'.encode(),
            f"Content-Type: {mime}\r\n\r\n".encode(),
            file_data, b"\r\n",
            f"--{boundary}--\r\n".encode(),
        ])
        payload = self._request(
            "/api/process", method="POST", data=b"".join(chunks),
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        )
        job_id = payload.get("job_id")
        status = payload.get("status", "queued")
        if not isinstance(job_id, str) or not job_id:
            if payload.get("needs_confirmation"):
                raise OpenShortsError("OpenShorts quality gate requires explicit low-quality approval")
            raise OpenShortsError("OpenShorts submission response did not contain a job_id")
        return OpenShortsJob(job_id, self._normalize_state(str(status)),
                             engine_revision=self.engine_revision)

    @staticmethod
    def _normalize_state(state: str) -> str:
        mapping = {
            "queued": "queued", "processing": "running",
            "completed": "succeeded", "failed": "failed",
            "cancelled": "cancelled",
        }
        return mapping.get(state.lower(), "unknown")

    def get_job(self, job: OpenShortsJob) -> OpenShortsJob:
        payload = self._request("/api/status/" + urllib.parse.quote(job.job_id, safe=""))
        state = self._normalize_state(str(payload.get("status", "unknown")))
        result = payload.get("result")
        if result is not None and not isinstance(result, dict):
            raise OpenShortsError("OpenShorts job result has an unexpected shape")
        logs = payload.get("logs")
        diagnostic = None
        if state == "failed":
            diagnostic = "OpenShorts job failed"
            if isinstance(logs, list) and logs:
                diagnostic += f" ({len(logs)} log entries; inspect worker logs privately)"
        return OpenShortsJob(job.job_id, state, engine_revision=self.engine_revision,
                             result=result, diagnostic=diagnostic)

    @staticmethod
    def normalize_clips(job: OpenShortsJob) -> tuple[OpenShortsClip, ...]:
        if job.state != "succeeded" or not isinstance(job.result, dict):
            raise OpenShortsError("clips are available only after a successful completed job")
        raw_clips = job.result.get("clips")
        if not isinstance(raw_clips, list):
            raise OpenShortsError("completed job has no clips list")
        clips: list[OpenShortsClip] = []
        for index, raw in enumerate(raw_clips):
            if not isinstance(raw, dict):
                raise OpenShortsError("clip entry has an unexpected shape")
            title = raw.get("title")
            if not isinstance(title, str) or not title.strip():
                raise OpenShortsError("clip title is missing")
            start, end = raw.get("start"), raw.get("end")
            if start is not None and (not isinstance(start, (int, float)) or isinstance(start, bool)):
                raise OpenShortsError("clip start time is invalid")
            if end is not None and (not isinstance(end, (int, float)) or isinstance(end, bool)):
                raise OpenShortsError("clip end time is invalid")
            if start is not None and end is not None and (start < 0 or end <= start):
                raise OpenShortsError("clip time range is invalid")
            clips.append(OpenShortsClip(
                index=index, title=title.strip(),
                start_seconds=float(start) if start is not None else None,
                end_seconds=float(end) if end is not None else None,
                video_url=raw.get("video_url") if isinstance(raw.get("video_url"), str) else None,
                download_url=raw.get("download_url") if isinstance(raw.get("download_url"), str) else None,
            ))
        return tuple(clips)

    def wait(self, job: OpenShortsJob, *, poll_interval_seconds: float = 30.0,
             timeout_seconds: float = 3600.0, sleep=time.sleep) -> OpenShortsJob:
        if poll_interval_seconds < 1 or timeout_seconds <= 0:
            raise ValueError("poll interval and timeout must be positive")
        deadline = time.monotonic() + timeout_seconds
        current = job
        while current.state in {"queued", "running", "unknown"}:
            if time.monotonic() >= deadline:
                raise OpenShortsError("OpenShorts job polling timed out")
            sleep(min(poll_interval_seconds, max(0.0, deadline - time.monotonic())))
            current = self.get_job(current)
        return current
