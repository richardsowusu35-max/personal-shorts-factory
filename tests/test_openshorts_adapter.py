import json
from pathlib import Path
import pytest
from psf_eval.openshorts_adapter import OpenShortsAdapter, OpenShortsError, OpenShortsJob

class FakeResponse:
    def __init__(self, payload):
        self.payload=json.dumps(payload).encode()
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def read(self): return self.payload

class FakeOpener:
    def __init__(self, responses):
        self.responses=list(responses); self.requests=[]
    def __call__(self, request, timeout):
        self.requests.append((request,timeout))
        return FakeResponse(self.responses.pop(0))

def test_submit_uploads_local_file_with_rights_ack_and_vertical_output(tmp_path):
    source=tmp_path/"authorized.mp4"; source.write_bytes(b"video-fixture")
    opener=FakeOpener([{"job_id":"job-123","status":"queued"}])
    adapter=OpenShortsAdapter("http://localhost:8000",engine_revision="fixture-sha",opener=opener)
    job=adapter.submit_file(source,rights_confirmed=True,rights_evidence_ref="rights://record-1")
    request=opener.requests[0][0]
    body=request.data
    assert request.full_url.endswith("/api/process")
    assert b'name="acknowledged"' in body and b"true" in body
    assert b'name="output_format"' in body and b"vertical" in body
    assert b'name="file"; filename="authorized.mp4"' in body
    assert job.job_id=="job-123" and job.state=="queued"
    assert job.engine_revision=="fixture-sha"
    assert not hasattr(adapter,"publish_clip")

def test_preflight_denies_unconfirmed_rights_before_network(tmp_path):
    source=tmp_path/"video.mp4"; source.write_bytes(b"x")
    opener=FakeOpener([])
    adapter=OpenShortsAdapter("http://localhost:8000",opener=opener)
    with pytest.raises(OpenShortsError,match="rights confirmation"):
        adapter.submit_file(source,rights_confirmed=False,rights_evidence_ref="")
    assert opener.requests==[]

def test_preflight_rejects_nonlocal_http_and_upload_limit(tmp_path):
    with pytest.raises(ValueError,match="HTTPS"):
        OpenShortsAdapter("http://example.com")
    source=tmp_path/"large.mp4"; source.write_bytes(b"12345")
    adapter=OpenShortsAdapter("http://localhost:8000",max_upload_bytes=4)
    assert "upload limit" in adapter.preflight(source,rights_confirmed=True,rights_evidence_ref="rights://1")[0]

def test_polling_normalizes_job_and_clips():
    opener=FakeOpener([{"status":"completed","logs":[],"result":{"clips":[
        {"title":"Strong opening","start":12.5,"end":42.0,"video_url":"/clip/1.mp4","download_url":"https://localhost/signed"}
    ]}}])
    adapter=OpenShortsAdapter("http://localhost:8000",opener=opener)
    completed=adapter.get_job(OpenShortsJob("job-123","running"))
    assert completed.state=="succeeded"
    clip=adapter.normalize_clips(completed)[0]
    assert clip.title=="Strong opening" and clip.start_seconds==12.5 and clip.end_seconds==42.0

def test_failed_job_is_normalized_without_leaking_worker_logs():
    opener=FakeOpener([{"status":"failed","logs":["secret token in log"]}])
    adapter=OpenShortsAdapter("http://localhost:8000",opener=opener)
    failed=adapter.get_job(OpenShortsJob("job-123","running"))
    assert failed.state=="failed"
    assert "secret token" not in failed.diagnostic

def test_quality_gate_is_not_automatically_overridden(tmp_path):
    source=tmp_path/"video.mp4"; source.write_bytes(b"fixture")
    opener=FakeOpener([{"needs_confirmation":True,"quality_check":{"max_height":480}}])
    adapter=OpenShortsAdapter("http://localhost:8000",opener=opener)
    with pytest.raises(OpenShortsError,match="quality gate"):
        adapter.submit_file(source,rights_confirmed=True,rights_evidence_ref="rights://1")

def test_clip_normalizer_rejects_invalid_timing():
    job=OpenShortsJob("job-1","succeeded",result={"clips":[{"title":"Bad","start":20,"end":10}]})
    with pytest.raises(OpenShortsError,match="time range"):
        OpenShortsAdapter.normalize_clips(job)
