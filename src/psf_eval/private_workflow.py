"""Private single-source production workflow joining rights, jobs and FFmpeg."""
from __future__ import annotations
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json, os, threading, uuid
from pathlib import Path
from typing import Callable
from .ffmpeg_worker import FFmpegCancelled, FFmpegTranscodeWorker, TranscodeProgress, TranscodeResult
from .job_store import SQLiteJobStore
from .runtime_contracts import JobEvent, JobEventType, JobLifecycle, JobSnapshot, transition_job

class PrivateWorkflowError(RuntimeError):
    """The private production workflow could not safely complete."""

@dataclass(frozen=True)
class PrivateWorkflowResult:
    job_id: str
    lifecycle: JobLifecycle
    output_path: str
    manifest_path: str
    output_sha256: str
    source_sha256: str
    progress_events: int

def _now() -> str:
    return datetime.now(timezone.utc).isoformat()

def _event(snapshot: JobSnapshot, event_type: JobEventType, occurred_at: str, *,
           stage_id: str | None = None, attempt: int | None = None,
           progress: float | None = None, message: str | None = None,
           metadata: dict[str, object] | None = None) -> JobEvent:
    return JobEvent(
        event_id=str(uuid.uuid4()), job_id=snapshot.job_id,
        sequence=snapshot.last_event_sequence, event_type=event_type,
        occurred_at=occurred_at, stage_id=stage_id, attempt=attempt,
        progress_percent=progress, message=message,
        idempotency_key=f"{snapshot.job_id}:{snapshot.last_event_sequence}:{event_type.value}",
        metadata=metadata or {},
    )

class PrivateTranscodeWorkflow:
    """Local pilot: rights gate -> durable job -> FFmpeg -> manifest -> human review.

    Rights evidence is referenced, not independently adjudicated. Public delivery
    is never authorized by this workflow.
    """
    def __init__(self, job_store: SQLiteJobStore,
                 worker: FFmpegTranscodeWorker | None = None) -> None:
        self.job_store = job_store
        self.worker = worker or FFmpegTranscodeWorker()

    def run(self, source: str | os.PathLike[str], destination: str | os.PathLike[str], *,
            job_id: str, rights_confirmed: bool, rights_evidence_ref: str,
            cancel_event: threading.Event | None = None,
            progress_callback: Callable[[TranscodeProgress], None] | None = None
            ) -> PrivateWorkflowResult:
        if not rights_confirmed or not isinstance(rights_evidence_ref, str) or not rights_evidence_ref.strip():
            raise PrivateWorkflowError("rights authorization and a nonblank evidence reference are required")
        source_path = Path(source).expanduser().resolve(strict=True)
        destination_path = Path(destination).expanduser().resolve(strict=False)
        if not source_path.is_file():
            raise PrivateWorkflowError("source must be a regular file")
        if source_path == destination_path:
            raise PrivateWorkflowError("source and destination must differ")
        if not destination_path.parent.is_dir():
            raise PrivateWorkflowError("destination directory must already exist")
        if destination_path.exists():
            raise PrivateWorkflowError("destination already exists; private workflow never overwrites")

        created_at = _now()
        snapshot = JobSnapshot(job_id=job_id, lifecycle=JobLifecycle.CREATED,
            last_event_sequence=1, created_at=created_at, updated_at=created_at)
        self.job_store.create_job(snapshot, JobEvent(
            event_id=str(uuid.uuid4()), job_id=job_id, sequence=1,
            event_type=JobEventType.JOB_CREATED, occurred_at=created_at,
            idempotency_key=f"{job_id}:created",
            metadata={"workflow": "private-transcode-v1"}))

        def advance(state: JobLifecycle, event_type: JobEventType, message: str) -> None:
            nonlocal snapshot
            occurred_at = _now()
            following = transition_job(snapshot, state, occurred_at=occurred_at)
            self.job_store.append_event(_event(following, event_type, occurred_at, message=message), following)
            snapshot = following

        progress_events = 0
        def record_progress(item: TranscodeProgress) -> None:
            nonlocal snapshot, progress_events
            occurred_at = _now()
            following = JobSnapshot(
                job_id=snapshot.job_id, lifecycle=snapshot.lifecycle,
                last_event_sequence=snapshot.last_event_sequence + 1,
                created_at=snapshot.created_at, updated_at=occurred_at,
                active_stage_id="ffmpeg-transcode", active_attempt=1,
                progress_percent=item.progress_percent)
            event = _event(following, JobEventType.STAGE_PROGRESS, occurred_at,
                stage_id="ffmpeg-transcode", attempt=1, progress=item.progress_percent,
                message="Measured FFmpeg output timestamp progress",
                metadata={"out_time_seconds": item.out_time_seconds, "speed": item.speed or ""})
            self.job_store.append_event(event, following)
            snapshot = following
            progress_events += 1
            if progress_callback:
                progress_callback(item)

        try:
            advance(JobLifecycle.VALIDATING, JobEventType.JOB_VALIDATING, "Rights and source preflight passed")
            advance(JobLifecycle.QUEUED, JobEventType.JOB_QUEUED, "Local single-worker queue admitted job")
            advance(JobLifecycle.RUNNING, JobEventType.JOB_STARTED, "FFmpeg transcode started")
            transcode: TranscodeResult = self.worker.transcode(
                source_path, destination_path, cancel_event=cancel_event,
                progress_callback=record_progress, overwrite=False)
            manifest_path = destination_path.with_name(destination_path.name + ".manifest.json")
            manifest = {
                "schema_version": "1.0", "job_id": job_id,
                "state": "review_required", "created_at": created_at,
                "rights": {"confirmed_by_operator": True, "evidence_ref": rights_evidence_ref,
                           "public_distribution_authorized": False},
                "source": {"path": str(source_path), "sha256": transcode.source_sha256_before,
                           "byte_size": source_path.stat().st_size,
                           "profile": asdict(transcode.source_profile.profile)},
                "output": {"path": str(destination_path), "sha256": transcode.output_sha256,
                           "byte_size": destination_path.stat().st_size,
                           "profile": asdict(transcode.output_profile.profile),
                           "decode_verified": transcode.decode_verified},
                "transformation": {"engine": "FFmpeg",
                    "engine_revision": "runtime-version-recording-pending",
                    "elapsed_seconds": transcode.elapsed_seconds,
                    "progress_updates": transcode.progress_updates},
                "review": {"required": True, "approved": False}}
            temporary = manifest_path.with_name(f".{manifest_path.name}.{uuid.uuid4().hex}.partial")
            try:
                temporary.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                with temporary.open("rb") as handle:
                    os.fsync(handle.fileno())
                os.replace(temporary, manifest_path)
            finally:
                if temporary.exists():
                    temporary.unlink()
            advance(JobLifecycle.REVIEW_REQUIRED, JobEventType.JOB_REVIEW_REQUIRED,
                    "Output independently probed and fully decoded; human review required")
            return PrivateWorkflowResult(job_id, snapshot.lifecycle, str(destination_path),
                str(manifest_path), transcode.output_sha256,
                transcode.source_sha256_before, progress_events)
        except Exception as exc:
            if snapshot.lifecycle in {JobLifecycle.VALIDATING, JobLifecycle.QUEUED, JobLifecycle.RUNNING}:
                occurred_at = _now()
                cancelled = isinstance(exc, FFmpegCancelled)
                state = JobLifecycle.CANCELLED if cancelled else JobLifecycle.FAILED
                event_type = JobEventType.JOB_CANCELLED if cancelled else JobEventType.JOB_FAILED
                following = transition_job(snapshot, state, occurred_at=occurred_at,
                    terminal_reason=f"{type(exc).__name__}: {exc}"[:1000])
                self.job_store.append_event(_event(following, event_type, occurred_at,
                    message=f"{type(exc).__name__}: {exc}"[:1000]), following)
                snapshot = following
            raise
