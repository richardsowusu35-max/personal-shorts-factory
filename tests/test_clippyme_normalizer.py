import pytest

from psf_eval.clippyme_normalizer import (
    normalize_clippyme_candidates, normalize_clippyme_status,
)
from psf_eval.engine_contracts import JobState


def test_status_mapping_preserves_paused_and_stopped_states():
    base = dict(psf_job_id="psf-1", external_job_id="ext-1", engine_revision="abc123", submitted_at="2026-12-31T08:00:00Z")
    assert normalize_clippyme_status({"status": "processing"}, **base).state is JobState.RUNNING
    assert normalize_clippyme_status({"status": "paused"}, **base).state is JobState.PAUSED
    assert normalize_clippyme_status({"status": "stopped"}, **base).state is JobState.STOPPED
    assert normalize_clippyme_status({"status": "mystery"}, **base).state is JobState.UNKNOWN


def test_status_rejects_a_mismatched_external_job_id():
    with pytest.raises(ValueError, match="does not match"):
        normalize_clippyme_status(
            {"status": "completed", "job_id": "other-job"},
            psf_job_id="psf-1", external_job_id="ext-1",
            engine_revision="abc123", submitted_at="2026-12-31T08:00:00Z",
        )


def test_candidates_normalize_source_times_and_engine_score():
    payload = {"result": {"clips": [{
        "original_index": 2, "start": 12.5, "end": 28.0,
        "video_url": "/videos/ext-1/clip_02.mp4",
        "viral_score": 85, "viral_hook_text": "A useful opening",
        "video_title_for_youtube_short": "A title",
    }]}}
    items = normalize_clippyme_candidates(
        payload, psf_job_id="psf-1", external_job_id="ext-1",
        source_duration_seconds=90,
    )
    assert len(items) == 1
    assert items[0].source_start_seconds == 12.5
    assert items[0].source_end_seconds == 28.0
    assert items[0].score == 0.85
    assert items[0].score_scale == "clippyme-viral-score-normalized-v1"
    assert items[0].engine_clip_index == 2
    assert items[0].artifact_ref.startswith("clippyme:/videos/ext-1/")


@pytest.mark.parametrize("video_url", [
    "https://evil.example/videos/ext-1/clip.mp4",
    "/videos/other-job/clip.mp4",
    "/videos/ext-1/../secret.mp4",
    "/videos/ext-1/.hidden.mp4",
    "/videos/ext-1/clip.mp4?token=secret",
])
def test_candidate_locator_rejects_untrusted_paths(video_url):
    payload = {"result": {"clips": [{
        "original_index": 0, "start": 0, "end": 15,
        "video_url": video_url, "viral_score": 70,
    }]}}
    with pytest.raises(ValueError):
        normalize_clippyme_candidates(
            payload, psf_job_id="psf-1", external_job_id="ext-1",
            source_duration_seconds=60,
        )


def test_candidates_reject_duplicate_indices_and_out_of_range_times():
    dup = {"result": {"clips": [
        {"original_index": 0, "start": 0, "end": 10, "video_url": "/videos/ext-1/a.mp4"},
        {"original_index": 0, "start": 20, "end": 30, "video_url": "/videos/ext-1/b.mp4"},
    ]}}
    with pytest.raises(ValueError, match="duplicate original_index"):
        normalize_clippyme_candidates(
            dup, psf_job_id="psf-1", external_job_id="ext-1",
            source_duration_seconds=60,
        )

    outside = {"result": {"clips": [{
        "original_index": 1, "start": 0, "end": 80,
        "video_url": "/videos/ext-1/a.mp4",
    }]}}
    with pytest.raises(ValueError, match="failed PSF validation"):
        normalize_clippyme_candidates(
            outside, psf_job_id="psf-1", external_job_id="ext-1",
            source_duration_seconds=60,
        )


def test_missing_result_is_empty_not_a_success_claim():
    assert normalize_clippyme_candidates(
        {"status": "processing"}, psf_job_id="psf-1",
        external_job_id="ext-1", source_duration_seconds=60,
    ) == []
