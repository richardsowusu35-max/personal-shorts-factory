import pytest

from psf_eval.engine_interop import (
    MediaInputRequirements, MediaProfile, MediaStageAdapter, MediaStageJob,
    MediaStageRequest, validate_media_handoff, validate_media_profile,
)


def profile(**overrides):
    values = dict(
        container="mp4", video_codec="h264", width=1920, height=1080,
        frame_rate_num=30, frame_rate_den=1, pixel_format="yuv420p",
        bit_depth=8, color_primaries="bt709", transfer_characteristics="bt709",
        matrix_coefficients="bt709", color_range="limited", audio_codec="aac",
        audio_channels=2, audio_sample_rate=48000, duration_seconds=20.0,
    )
    values.update(overrides)
    return MediaProfile(**values)


def test_valid_media_profile_and_compatible_handoff():
    media = profile()
    requirements = MediaInputRequirements(
        containers=("mp4",), video_codecs=("h264",), pixel_formats=("yuv420p",),
        bit_depths=(8,), min_width=720, max_width=3840, min_height=720,
        max_height=2160, frame_rates=((30, 1),), require_audio=True,
        audio_codecs=("aac",), audio_channel_counts=(2,),
        audio_sample_rates=(48000,), require_colour_metadata=True,
    )
    assert validate_media_profile(media) == []
    assert validate_media_handoff(media, requirements).accepted


def test_handoff_rejects_incompatible_codec_geometry_and_frame_rate():
    requirements = MediaInputRequirements(
        video_codecs=("prores",), min_width=3840, frame_rates=((24, 1),),
    )
    result = validate_media_handoff(profile(), requirements)
    assert not result.accepted
    assert any("video_codec" in error for error in result.errors)
    assert any("width" in error for error in result.errors)
    assert any("frame rate" in error for error in result.errors)


def test_handoff_rejects_unknown_required_colour_and_missing_audio():
    media = profile(
        color_primaries=None, transfer_characteristics=None,
        matrix_coefficients=None, color_range=None, audio_codec=None,
        audio_channels=None, audio_sample_rate=None,
    )
    requirements = MediaInputRequirements(
        require_audio=True, require_colour_metadata=True,
    )
    result = validate_media_handoff(media, requirements)
    assert not result.accepted
    assert any("audio is required" in error for error in result.errors)
    assert sum("required by this worker" in error for error in result.errors) == 4


def test_variable_frame_rate_can_be_explicitly_rejected():
    requirements = MediaInputRequirements(allow_variable_frame_rate=False)
    result = validate_media_handoff(profile(variable_frame_rate=True), requirements)
    assert "variable-frame-rate input is not accepted" in result.errors


def test_media_profile_rejects_invalid_dimensions_and_nonfinite_duration():
    errors = validate_media_profile(profile(width=0, height=-1, duration_seconds=float("nan")))
    assert any("width" in error for error in errors)
    assert any("height" in error for error in errors)
    assert any("duration_seconds" in error for error in errors)


def test_media_stage_adapter_protocol_has_a_fake_implementation():
    class FakeAdapter:
        engine_name = "fake-restorer"
        engine_revision = "fixture-001"

        def preflight(self, request):
            return ()

        def submit(self, request):
            return MediaStageJob(
                request.request_id, "job-001", self.engine_name,
                self.engine_revision, "queued",
            )

        def get_job(self, job):
            return MediaStageJob(
                job.request_id, job.job_id, job.engine_name,
                job.engine_revision, "succeeded", ("derived-001",),
            )

        def cancel(self, job):
            return MediaStageJob(
                job.request_id, job.job_id, job.engine_name,
                job.engine_revision, "cancelled",
            )

    adapter = FakeAdapter()
    assert isinstance(adapter, MediaStageAdapter)
    request = MediaStageRequest(
        "request-001", "restore", "restore-image-v1", ("source-001",),
        {"scale": 2}, "idem-001",
    )
    assert adapter.preflight(request) == ()
    submitted = adapter.submit(request)
    assert submitted.state == "queued"
    completed = adapter.get_job(submitted)
    assert completed.state == "succeeded"
    assert completed.output_asset_ids == ("derived-001",)
    assert adapter.cancel(submitted).state == "cancelled"

def test_media_profile_rejects_noninteger_dimensions_and_audio_metadata():
    errors = validate_media_profile(profile(width="1920", audio_channels=True))
    assert any("width must be a positive integer" in error for error in errors)
    assert any("audio_channels must be a positive integer" in error for error in errors)
