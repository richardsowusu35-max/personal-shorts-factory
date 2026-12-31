import shutil
import subprocess
import threading

import pytest

from psf_eval.ffmpeg_worker import FFmpegCancelled, FFmpegWorkerError, FFmpegTranscodeWorker


pytestmark = pytest.mark.skipif(
    not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="FFmpeg and FFprobe are required for real transcode integration tests",
)


def make_source(path):
    subprocess.run(
        [
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc=size=320x240:rate=25:duration=2",
            "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=2",
            "-shortest", "-c:v", "mpeg4", "-q:v", "5", "-c:a", "aac", str(path),
        ],
        check=True, capture_output=True, text=True, timeout=30,
    )


def test_real_ffmpeg_transcode_validates_and_preserves_source(tmp_path):
    source = tmp_path / "source.mp4"
    output = tmp_path / "finished.mp4"
    make_source(source)
    before = source.read_bytes()
    updates = []
    result = FFmpegTranscodeWorker(timeout_seconds=60).transcode(
        source, output, progress_callback=updates.append,
    )
    assert output.is_file()
    assert output.stat().st_size > 0
    assert source.read_bytes() == before
    assert result.source_sha256_before == result.source_sha256_after
    assert result.decode_verified is True
    assert result.output_profile.profile.video_codec == "h264"
    assert result.output_profile.profile.audio_codec == "aac"
    assert result.output_sha256
    assert updates
    assert updates[-1].progress_percent == 100.0


def test_worker_refuses_overwrite_and_same_source_destination(tmp_path):
    source = tmp_path / "source.mp4"
    make_source(source)
    worker = FFmpegTranscodeWorker(timeout_seconds=60)
    with pytest.raises(FFmpegWorkerError, match="different files"):
        worker.transcode(source, source)
    output = tmp_path / "existing.mp4"
    output.write_bytes(b"keep")
    with pytest.raises(FFmpegWorkerError, match="overwrite is disabled"):
        worker.transcode(source, output)
    assert output.read_bytes() == b"keep"


def test_worker_rejects_missing_destination_directory(tmp_path):
    source = tmp_path / "source.mp4"
    make_source(source)
    with pytest.raises(FFmpegWorkerError, match="parent directory"):
        FFmpegTranscodeWorker().transcode(source, tmp_path / "missing" / "out.mp4")


def test_worker_honours_pre_requested_cancellation_and_cleans_partial(tmp_path):
    source = tmp_path / "source.mp4"
    output = tmp_path / "cancelled.mp4"
    make_source(source)
    cancel = threading.Event()
    cancel.set()
    with pytest.raises(FFmpegCancelled, match="cancelled"):
        FFmpegTranscodeWorker(timeout_seconds=60).transcode(
            source, output, cancel_event=cancel,
        )
    assert not output.exists()
    assert not list(tmp_path.glob(".*.partial.mp4"))
