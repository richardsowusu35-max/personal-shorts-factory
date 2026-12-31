import hashlib
from datetime import datetime, timezone
import pytest

from psf_eval.asset_registry import AssetRegistryError, SQLiteAssetRegistry
from psf_eval.job_store import SQLiteJobStore
from psf_eval.media_contracts import MediaAsset
from psf_eval.runtime_contracts import JobEvent, JobEventType, JobLifecycle, JobSnapshot


def create_job(store, job_id="job-1"):
    now=datetime.now(timezone.utc).isoformat()
    snapshot=JobSnapshot(job_id,JobLifecycle.CREATED,1,now,now)
    event=JobEvent("event-"+job_id,job_id,1,JobEventType.JOB_CREATED,now,
                   idempotency_key=job_id+":created")
    store.create_job(snapshot,event)

def make_asset(path, asset_id="asset-1", parent=None, rights="rights-1"):
    data=path.read_bytes()
    return MediaAsset(asset_id,str(path),hashlib.sha256(data).hexdigest(),len(data),
        {"container":"mov,mp4","video_codec":"h264","width":320,"height":240},
        rights,parent_asset_id=parent,provenance_ref="probe://ffprobe")

def setup(tmp_path):
    db=tmp_path/"psf.sqlite"
    jobs=SQLiteJobStore(db)
    create_job(jobs)
    return db,jobs,SQLiteAssetRegistry(db,job_store=jobs)

def test_registers_verified_asset_and_survives_registry_restart(tmp_path):
    db,jobs,registry=setup(tmp_path)
    media=tmp_path/"source.mp4"; media.write_bytes(b"source-media")
    asset=make_asset(media)
    assert registry.register(asset,job_id="job-1",role="source",created_at="2026-12-31T00:00:00+00:00")
    reopened=SQLiteAssetRegistry(db,job_store=SQLiteJobStore(db))
    record=reopened.get("asset-1")
    assert record.asset.sha256==asset.sha256
    assert record.asset.byte_size==len(b"source-media")
    assert record.job_id=="job-1" and record.role=="source"

def test_register_is_idempotent_for_same_asset_job_and_role(tmp_path):
    _,_,registry=setup(tmp_path)
    media=tmp_path/"source.mp4"; media.write_bytes(b"source")
    asset=make_asset(media)
    kwargs=dict(job_id="job-1",role="source",created_at="2026-12-31T00:00:00+00:00")
    assert registry.register(asset,**kwargs) is True
    assert registry.register(asset,**kwargs) is False

def test_rejects_file_changed_after_probe(tmp_path):
    _,_,registry=setup(tmp_path)
    media=tmp_path/"source.mp4"; media.write_bytes(b"before")
    asset=make_asset(media); media.write_bytes(b"after!")
    with pytest.raises(AssetRegistryError,match="SHA-256"):
        registry.register(asset,job_id="job-1",role="source",created_at="2026-12-31T00:00:00+00:00")

def test_rejects_missing_job_foreign_key(tmp_path):
    db=tmp_path/"psf.sqlite"; jobs=SQLiteJobStore(db); registry=SQLiteAssetRegistry(db,job_store=jobs)
    media=tmp_path/"source.mp4"; media.write_bytes(b"source")
    with pytest.raises(AssetRegistryError,match="conflicts"):
        registry.register(make_asset(media),job_id="unknown-job",role="source",created_at="now")

def test_requires_parent_registered_before_child(tmp_path):
    _,_,registry=setup(tmp_path)
    child=tmp_path/"child.mp4"; child.write_bytes(b"child")
    with pytest.raises(AssetRegistryError,match="parent asset"):
        registry.register(make_asset(child,"child-1",parent="missing-parent"),
            job_id="job-1",role="derived",created_at="now",
            transformation_id="transcode-v1",capability_id="ffmpeg-transcode",
            parameter_digest="a"*64,validation_record_id="qa-1")

def test_registers_derived_asset_with_rights_and_lineage(tmp_path):
    _,_,registry=setup(tmp_path)
    parent=tmp_path/"source.mp4"; parent.write_bytes(b"source")
    child=tmp_path/"clip.mp4"; child.write_bytes(b"clip")
    registry.register(make_asset(parent),job_id="job-1",role="source",created_at="now")
    derived=make_asset(child,"clip-1",parent="asset-1")
    assert registry.register(derived,job_id="job-1",role="derived",created_at="later",
        transformation_id="openshorts-clip",capability_id="openshorts-editorial",
        parameter_digest="b"*64,validation_record_id="decode-qa-1")
    record=registry.get("clip-1")
    assert record.transformation_id=="openshorts-clip"
    assert record.capability_id=="openshorts-editorial"
    assert record.asset.parent_asset_id=="asset-1"
    assert [x.asset.asset_id for x in registry.children_of("asset-1")]==["clip-1"]

def test_rejects_derived_asset_rights_mismatch(tmp_path):
    _,_,registry=setup(tmp_path)
    parent=tmp_path/"source.mp4"; parent.write_bytes(b"source")
    child=tmp_path/"clip.mp4"; child.write_bytes(b"clip")
    registry.register(make_asset(parent),job_id="job-1",role="source",created_at="now")
    derived=make_asset(child,"clip-1",parent="asset-1",rights="different-rights")
    with pytest.raises(AssetRegistryError,match="rights"):
        registry.register(derived,job_id="job-1",role="derived",created_at="later",
            transformation_id="clip",capability_id="engine",parameter_digest="c"*64,
            validation_record_id="qa")

def test_job_listing_returns_source_and_derived_assets(tmp_path):
    _,_,registry=setup(tmp_path)
    source=tmp_path/"source.mp4"; source.write_bytes(b"source")
    clip=tmp_path/"clip.mp4"; clip.write_bytes(b"clip")
    registry.register(make_asset(source),job_id="job-1",role="source",created_at="1")
    registry.register(make_asset(clip,"clip-1",parent="asset-1"),job_id="job-1",role="derived",created_at="2",
        transformation_id="clip",capability_id="engine",parameter_digest="d"*64,validation_record_id="qa")
    assert len(registry.list_for_job("job-1"))==2


def test_register_retrieved_artifact_requires_decode_and_records_parent_lineage(tmp_path):
    from types import SimpleNamespace
    _,_,registry=setup(tmp_path)
    source=tmp_path/"source.mp4"; source.write_bytes(b"source")
    registry.register(make_asset(source),job_id="job-1",role="source",created_at="now")
    clip=tmp_path/"clip.mp4"; clip.write_bytes(b"clip")
    profile=SimpleNamespace(container="mp4",video_codec="h264",width=320,height=240)
    inspection=SimpleNamespace(profile=profile)
    artifact=SimpleNamespace(decode_verified=True,inspection=inspection,path=str(clip),
        sha256=hashlib.sha256(b"clip").hexdigest(),byte_size=4,engine_job_id="engine-1",clip_index=2)
    assert registry.register_retrieved_artifact(artifact,asset_id="derived-1",
        source_asset_id="asset-1",job_id="job-1",rights_record_id="rights-1",
        created_at="later",parameter_digest="e"*64,validation_record_id="decode-qa")
    record=registry.get("derived-1")
    assert record.asset.parent_asset_id=="asset-1"
    assert record.asset.provenance_ref=="openshorts://jobs/engine-1/clips/2"

def test_register_retrieved_artifact_rejects_unverified_decode(tmp_path):
    from types import SimpleNamespace
    _,_,registry=setup(tmp_path)
    artifact=SimpleNamespace(decode_verified=False,inspection=object())
    with pytest.raises(AssetRegistryError,match="full decode"):
        registry.register_retrieved_artifact(artifact,asset_id="x",source_asset_id="missing",
            job_id="job-1",rights_record_id="rights-1",created_at="now",
            parameter_digest="f"*64,validation_record_id="qa")
