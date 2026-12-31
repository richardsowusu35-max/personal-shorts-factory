import hashlib
import io
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from psf_eval.artifact_retrieval import (
    ArtifactRetrievalError, OpenShortsArtifactRetriever,
)
from psf_eval.openshorts_adapter import OpenShortsClip


class FakeResponse:
    def __init__(self, data, url="http://localhost:8000/files/clip.mp4", status=200, headers=None):
        self.data=io.BytesIO(data); self.url=url; self.status=status
        self.headers=headers or {"Content-Length":str(len(data))}
    def __enter__(self): return self
    def __exit__(self,*args): return False
    def read(self,n=-1): return self.data.read(n)
    def geturl(self): return self.url

class FakeInspector:
    def __init__(self, duration=30.0): self.duration=duration; self.seen=None
    def inspect(self,path):
        self.seen=Path(path)
        return SimpleNamespace(sha256=hashlib.sha256(self.seen.read_bytes()).hexdigest(),
            byte_size=self.seen.stat().st_size,
            profile=SimpleNamespace(duration_seconds=self.duration))

def good_clip(**kwargs):
    values=dict(index=0,title="Strong opening",start_seconds=10.0,end_seconds=40.0,
        video_url="/files/clip.mp4",download_url=None)
    values.update(kwargs)
    return OpenShortsClip(**values)

def make_retriever(tmp_path, response, *, inspector=None, max_bytes=1024):
    calls=[]
    def opener(request,timeout):
        calls.append((request,timeout)); return response
    decode=lambda *a,**k: subprocess.CompletedProcess(a[0],0,"","")
    retriever=OpenShortsArtifactRetriever("http://localhost:8000",
        inspector=inspector or FakeInspector(),opener=opener,decode_runner=decode,
        max_artifact_bytes=max_bytes)
    return retriever,calls

def test_retrieves_same_origin_clip_and_validates_before_promotion(tmp_path):
    data=b"validated-video-bytes"
    inspector=FakeInspector(30)
    retriever,calls=make_retriever(tmp_path,FakeResponse(data),inspector=inspector)
    result=retriever.retrieve(engine_job_id="job-123",clip=good_clip(),output_directory=tmp_path)
    target=Path(result.path)
    assert target.read_bytes()==data
    assert result.sha256==hashlib.sha256(data).hexdigest()
    assert result.decode_verified and result.byte_size==len(data)
    assert result.title=="Strong opening" and target.name=="openshorts-job-123-clip-000.mp4"
    assert not list(tmp_path.glob("*.partial"))
    assert calls[0][0].full_url=="http://localhost:8000/files/clip.mp4"

def test_rejects_cross_origin_and_https_downgrade(tmp_path):
    response=FakeResponse(b"data")
    retriever,_=make_retriever(tmp_path,response)
    with pytest.raises(ArtifactRetrievalError,match="cross-origin"):
        retriever.retrieve(engine_job_id="job",clip=good_clip(download_url="https://evil.example/file.mp4"),output_directory=tmp_path)

def test_rejects_redirect_outside_trusted_origin(tmp_path):
    response=FakeResponse(b"data",url="https://evil.example/clip.mp4")
    retriever,_=make_retriever(tmp_path,response)
    with pytest.raises(ArtifactRetrievalError,match="redirect"):
        retriever.retrieve(engine_job_id="job",clip=good_clip(),output_directory=tmp_path)

def test_enforces_download_size_limit_and_cleans_partial(tmp_path):
    response=FakeResponse(b"x"*20)
    retriever,_=make_retriever(tmp_path,response,max_bytes=10)
    with pytest.raises(ArtifactRetrievalError,match="size limit"):
        retriever.retrieve(engine_job_id="job",clip=good_clip(),output_directory=tmp_path)
    assert not list(tmp_path.glob(".psf-artifact-*"))

def test_rejects_existing_destination(tmp_path):
    target=tmp_path/"openshorts-job-clip-000.mp4"; target.write_bytes(b"keep")
    retriever,_=make_retriever(tmp_path,FakeResponse(b"data"))
    with pytest.raises(ArtifactRetrievalError,match="already exists"):
        retriever.retrieve(engine_job_id="job",clip=good_clip(),output_directory=tmp_path)
    assert target.read_bytes()==b"keep"

def test_rejects_duration_mismatch_and_never_promotes(tmp_path):
    retriever,_=make_retriever(tmp_path,FakeResponse(b"data"),inspector=FakeInspector(9))
    with pytest.raises(ArtifactRetrievalError,match="duration"):
        retriever.retrieve(engine_job_id="job",clip=good_clip(),output_directory=tmp_path)
    assert not list(tmp_path.glob("openshorts-*.mp4"))

def test_rejects_decode_failure_and_never_promotes(tmp_path):
    response=FakeResponse(b"data")
    calls=[]
    def opener(req,timeout): return response
    def bad_decode(*args,**kwargs):
        calls.append(args[0]); return subprocess.CompletedProcess(args[0],1,"","decode error")
    retriever=OpenShortsArtifactRetriever("http://localhost:8000",
        inspector=FakeInspector(),opener=opener,decode_runner=bad_decode)
    with pytest.raises(ArtifactRetrievalError,match="decode"):
        retriever.retrieve(engine_job_id="job",clip=good_clip(),output_directory=tmp_path)
    assert calls and not list(tmp_path.glob("openshorts-*.mp4"))

def test_rejects_empty_or_missing_artifact_reference(tmp_path):
    retriever,_=make_retriever(tmp_path,FakeResponse(b"data"))
    with pytest.raises(ArtifactRetrievalError,match="no artifact reference"):
        retriever.retrieve(engine_job_id="job",clip=good_clip(download_url=None,video_url=None),output_directory=tmp_path)
