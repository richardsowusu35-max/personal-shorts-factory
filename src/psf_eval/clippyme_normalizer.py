"""Pure normalization of ClippyMe status/results into PSF contracts.

No HTTP calls, credentials, file reads or publishing actions occur here.
"""
from __future__ import annotations

import math
from typing import Mapping
from urllib.parse import unquote, urlsplit

from psf_eval.engine_contracts import (
    CandidateClip, JobHandle, JobState, validate_candidate_clip,
)


_STATUS_MAP = {
    "queued": JobState.QUEUED,
    "processing": JobState.RUNNING,
    "paused": JobState.PAUSED,
    "stopped": JobState.STOPPED,
    "completed": JobState.COMPLETED,
    "failed": JobState.FAILED,
    "cancelled": JobState.CANCELLED,
}


def normalize_clippyme_status(
    payload: Mapping[str, object],
    *,
    psf_job_id: str,
    external_job_id: str,
    engine_revision: str,
    submitted_at: str,
) -> JobHandle:
    """Map status while retaining the external ID returned by submission."""
    if not isinstance(external_job_id, str) or not external_job_id.strip():
        raise ValueError("ClippyMe external job identifier is missing")
    payload_job_id = payload.get("job_id")
    if payload_job_id is not None and payload_job_id != external_job_id:
        raise ValueError("ClippyMe status payload job_id does not match the submitted job")
    raw_status = payload.get("status")
    if not isinstance(raw_status, str):
        state = JobState.UNKNOWN
    else:
        state = _STATUS_MAP.get(raw_status.strip().lower(), JobState.UNKNOWN)
    return JobHandle(
        job_id=psf_job_id,
        engine_name="clippyme",
        engine_revision=engine_revision,
        external_job_id=external_job_id,
        state=state,
        submitted_at=submitted_at,
        retryable=False if state in {JobState.COMPLETED, JobState.CANCELLED, JobState.STOPPED} else None,
    )


def _safe_video_locator(value: object, *, external_job_id: str, clip_index: int) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError("ClippyMe clip is missing video_url")
    parsed = urlsplit(value)
    decoded_path = unquote(parsed.path)
    parts = decoded_path.split("/")
    if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("ClippyMe video_url must be a relative media path")
    if len(parts) != 4 or parts[0] != "" or parts[1] != "videos":
        raise ValueError("ClippyMe video_url is outside the expected /videos/job/file path")
    if parts[2] != external_job_id or parts[3] in {"", ".", ".."} or ".." in parts:
        raise ValueError("ClippyMe video_url does not belong to the expected job")
    if not parts[3].lower().endswith(".mp4") or parts[3].startswith("."):
        raise ValueError("ClippyMe candidate artifact must be a visible MP4 file")
    return f"clippyme:/videos/{external_job_id}/{parts[3]}#clip-index={clip_index}"


def normalize_clippyme_candidates(
    payload: Mapping[str, object],
    *,
    psf_job_id: str,
    external_job_id: str,
    source_duration_seconds: float | None,
) -> list[CandidateClip]:
    """Convert result.clips into source-timeline candidates with safe locators.

    ClippyMe's integer viral_score is divided by 100 only to fit PSF's
    normalized 0..1 numeric field. The named scale preserves its origin;
    this is not a probability or a forecast of platform performance.
    """
    result = payload.get("result")
    if not isinstance(result, Mapping):
        return []
    raw_clips = result.get("clips", [])
    if not isinstance(raw_clips, list):
        raise ValueError("ClippyMe result.clips must be an array")

    candidates: list[CandidateClip] = []
    seen_indices: set[int] = set()
    for position, raw in enumerate(raw_clips):
        if not isinstance(raw, Mapping):
            raise ValueError(f"ClippyMe result.clips[{position}] must be an object")
        index = raw.get("original_index")
        if not isinstance(index, int) or isinstance(index, bool) or index < 0:
            raise ValueError(f"ClippyMe result.clips[{position}] has invalid original_index")
        if index in seen_indices:
            raise ValueError(f"ClippyMe result contains duplicate original_index {index}")
        seen_indices.add(index)

        try:
            start = float(raw["start"])
            end = float(raw["end"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"ClippyMe clip {index} has invalid source time range") from exc
        if not math.isfinite(start) or not math.isfinite(end):
            raise ValueError(f"ClippyMe clip {index} has non-finite source timestamps")

        raw_score = raw.get("viral_score")
        score = None
        score_scale = None
        if raw_score is not None:
            if not isinstance(raw_score, int) or isinstance(raw_score, bool) or not 1 <= raw_score <= 100:
                raise ValueError(f"ClippyMe clip {index} has invalid viral_score")
            score = raw_score / 100.0
            score_scale = "clippyme-viral-score-normalized-v1"

        locator = _safe_video_locator(
            raw.get("video_url"), external_job_id=external_job_id, clip_index=index
        )
        title = raw.get("video_title_for_youtube_short")
        hook = raw.get("viral_hook_text") or raw.get("viral_reason")
        candidate = CandidateClip(
            clip_id=f"{psf_job_id}-clippyme-{index}",
            job_id=psf_job_id,
            external_job_id=external_job_id,
            source_start_seconds=start,
            source_end_seconds=end,
            artifact_ref=locator,
            title=title if isinstance(title, str) else None,
            hook=hook if isinstance(hook, str) else None,
            score=score,
            score_scale=score_scale,
            engine_clip_index=index,
        )
        errors = validate_candidate_clip(
            candidate, source_duration_seconds=source_duration_seconds
        )
        if errors:
            raise ValueError(f"ClippyMe clip {index} failed PSF validation: {'; '.join(errors)}")
        candidates.append(candidate)
    return candidates
