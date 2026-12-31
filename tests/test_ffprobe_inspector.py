import json
import shutil
import subprocess

import pytest

from psf_eval.ffprobe_inspector import FFprobeError, FFprobeInspector


class Result:
    def __init__(self, stdout, returncode=0, stderr=""):
        self.stdout = stdout
        self.returncode = returncode
        self.stderr = stderr


def probe_payload(**video_overrides):
    video = {
        "codec_type": "video", "codec_name": "h264", "width": 640, "height": 360,
        "pix_fmt": "yuv420p", "avg_frame_rate": "25/1", "r_frame_rate": "25/1",
        "time_base": "1/12800", "sample_aspect_ratio": "1:1",
        "display_aspect_ratio": "16:9", "color_primaries": "bt709",
        "color_transfer": "bt709", "color_space": "bt709",
        "color_range": "tv", "bits_per_raw_sample": "8",
    }
    video.update(video_overrides)
    return {
        "format": {"format_name": "mov,mp4,m4a", "duration": "4.0"},
        "streams": [
            video,
            {"codec_type": "audio", "codec_name": "aac", "channels": 2,
             "sample_rate": "48000", "channel_layout": "stereo"},
        ],
    }


def test_ffprobe_inspector_normalizes_metadata_and_hashes_source(tmp_path):
    source = tmp_path / "source.mp4"
    source.write_bytes(b"fixture-media")
    payload = probe_payload()
    calls = []

    def runner(args, **kwargs):
        calls.append((args, kwargs))
        return Result(json.dumps(payload))

    result = FFprobeInspector(runner=runner).inspect(source)
    assert result.byte_size == len(b"fixture-media")
    assert len(result.sha256) == 64
    assert result.profile.container == "mov"
    assert result.profile.video_codec == "h264"
    assert (result.profile.width, result.profile.height) == (640, 360)
    assert result.profile.frame_rate == 25
    assert result.profile.audio_codec == "aac"
    assert result.profile.audio_channels == 2
    assert result.profile.audio_sample_rate == 48000
    assert result.profile.time_base == "1/12800"
    assert result.profile.display_aspect_ratio == "16:9"
    assert calls[0][1]["capture_output"] is True
    assert calls[0][1]["timeout"] == 30.0


def test_inspector_rejects_missing_file_without_invoking_probe(tmp_path):
    def runner(*args, **kwargs):
        raise AssertionError("runner must not be invoked")
    with pytest.raises(FFprobeError, match="cannot be resolved"):
        FFprobeInspector(runner=runner).inspect(tmp_path / "missing.mp4")


def test_inspector_rejects_empty_and_audio_only_inputs(tmp_path):
    empty = tmp_path / "empty.mp4"
    empty.touch()
    with pytest.raises(FFprobeError, match="empty"):
        FFprobeInspector(runner=lambda *a, **k: None).inspect(empty)

    audio = tmp_path / "audio.mp4"
    audio.write_bytes(b"audio")
    payload = {"format": {}, "streams": [{"codec_type": "audio"}]}
    with pytest.raises(FFprobeError, match="no ordinary video stream"):
        FFprobeInspector(runner=lambda *a, **k: Result(json.dumps(payload))).inspect(audio)


def test_inspector_reports_missing_binary_nonzero_exit_invalid_json_and_timeout(tmp_path):
    source = tmp_path / "source.mp4"
    source.write_bytes(b"data")
    with pytest.raises(FFprobeError, match="not found"):
        FFprobeInspector(executable="missing-ffprobe-binary").inspect(source)

    with pytest.raises(FFprobeError, match="failed"):
        FFprobeInspector(runner=lambda *a, **k: Result("", 1, "bad media")).inspect(source)

    with pytest.raises(FFprobeError, match="invalid JSON"):
        FFprobeInspector(runner=lambda *a, **k: Result("not-json")).inspect(source)

    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], kwargs["timeout"])
    with pytest.raises(FFprobeError, match="timed out"):
        FFprobeInspector(runner=timeout).inspect(source)


def test_inspector_marks_rate_disagreement_and_extracts_rotation(tmp_path):
    source = tmp_path / "vfr.mp4"
    source.write_bytes(b"fixture")
    payload = probe_payload(avg_frame_rate="24000/1001", r_frame_rate="25/1",
                            tags={"rotate": "90"})
    result = FFprobeInspector(runner=lambda *a, **k: Result(json.dumps(payload))).inspect(source)
    assert result.profile.variable_frame_rate is True
    assert result.profile.rotation_degrees == 90


@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
                    reason="FFmpeg and FFprobe are required for the real-media integration test")
def test_real_ffmpeg_generated_fixture_is_inspected(tmp_path):
    source = tmp_path / "generated.mp4"
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc=size=320x240:rate=25:duration=2",
            "-f", "lavfi", "-i", "sine=frequency=1000:sample_rate=48000:duration=2",
            "-shortest", "-c:v", "mpeg4", "-q:v", "5", "-c:a", "aac",
            str(source),
        ],
        check=True, capture_output=True, text=True, timeout=30,
    )
    result = FFprobeInspector().inspect(source)
    assert result.profile.width == 320
    assert result.profile.height == 240
    assert result.profile.audio_codec == "aac"
    assert 1.8 <= result.profile.duration_seconds <= 2.2
