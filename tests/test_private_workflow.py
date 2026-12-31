import json, shutil, subprocess, threading
import pytest
from psf_eval.ffmpeg_worker import FFmpegTranscodeWorker
from psf_eval.job_store import SQLiteJobStore
from psf_eval.private_workflow import PrivateTranscodeWorkflow, PrivateWorkflowError
from psf_eval.runtime_contracts import JobEventType, JobLifecycle

def make_source(path):
    subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y",
        "-f","lavfi","-i","testsrc=size=320x240:rate=25:duration=1.5",
        "-f","lavfi","-i","sine=frequency=440:sample_rate=48000:duration=1.5",
        "-shortest","-c:v","mpeg4","-q:v","5","-c:a","aac",str(path)],
        check=True,capture_output=True,text=True,timeout=30)

@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="FFmpeg and FFprobe are required for private workflow integration")
def test_private_workflow_runs_to_review_with_manifest_and_event_history(tmp_path):
    source=tmp_path/"source.mp4"; output=tmp_path/"private-output.mp4"
    make_source(source); original=source.read_bytes()
    store=SQLiteJobStore(tmp_path/"jobs.sqlite")
    workflow=PrivateTranscodeWorkflow(store,FFmpegTranscodeWorker(timeout_seconds=60))
    result=workflow.run(source,output,job_id="private-job-001",
        rights_confirmed=True,rights_evidence_ref="operator-evidence://sample-grant")
    assert result.lifecycle == JobLifecycle.REVIEW_REQUIRED
    assert output.is_file() and source.read_bytes()==original
    manifest=json.loads((tmp_path/"private-output.mp4.manifest.json").read_text())
    assert manifest["rights"]["public_distribution_authorized"] is False
    assert manifest["review"] == {"required":True,"approved":False}
    assert manifest["output"]["decode_verified"] is True
    assert manifest["output"]["sha256"] == result.output_sha256
    reopened=SQLiteJobStore(tmp_path/"jobs.sqlite")
    assert reopened.get_snapshot(result.job_id).lifecycle == JobLifecycle.REVIEW_REQUIRED
    events=reopened.list_events(result.job_id)
    assert [e.sequence for e in events] == list(range(1,len(events)+1))
    assert events[0].event_type == JobEventType.JOB_CREATED
    assert events[-1].event_type == JobEventType.JOB_REVIEW_REQUIRED
    assert any(e.event_type == JobEventType.STAGE_PROGRESS for e in events)

def test_private_workflow_denies_missing_rights_before_creating_job(tmp_path):
    source=tmp_path/"source.mp4"; source.write_bytes(b"not parsed before rights gate")
    store=SQLiteJobStore(tmp_path/"jobs.sqlite")
    with pytest.raises(PrivateWorkflowError,match="rights authorization"):
        PrivateTranscodeWorkflow(store).run(source,tmp_path/"out.mp4",
            job_id="denied-job",rights_confirmed=False,rights_evidence_ref="")
    assert store.get_snapshot("denied-job") is None

@pytest.mark.skipif(not shutil.which("ffmpeg") or not shutil.which("ffprobe"),
    reason="FFmpeg and FFprobe are required for cancellation integration")
def test_private_workflow_persists_cancellation(tmp_path):
    source=tmp_path/"source.mp4"; make_source(source)
    cancel=threading.Event(); cancel.set()
    store=SQLiteJobStore(tmp_path/"jobs.sqlite")
    with pytest.raises(Exception,match="cancelled"):
        PrivateTranscodeWorkflow(store,FFmpegTranscodeWorker(timeout_seconds=60)).run(
            source,tmp_path/"cancelled.mp4",job_id="cancel-job",
            rights_confirmed=True,rights_evidence_ref="operator-evidence://grant",
            cancel_event=cancel)
    assert store.get_snapshot("cancel-job").lifecycle == JobLifecycle.CANCELLED
    assert store.list_events("cancel-job")[-1].event_type == JobEventType.JOB_CANCELLED
    assert not (tmp_path/"cancelled.mp4").exists()
