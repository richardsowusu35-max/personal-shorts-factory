import hashlib
from datetime import datetime, timezone
import pytest

from psf_eval.asset_registry import SQLiteAssetRegistry
from psf_eval.campaign_batch import CampaignBatchError, CampaignBatchPlanner
from psf_eval.campaign_workspace import SQLiteCampaignWorkspace
from psf_eval.campaigns import CampaignBrief, CampaignObjective, CampaignState
from psf_eval.job_store import SQLiteJobStore
from psf_eval.media_contracts import MediaAsset
from psf_eval.runtime_contracts import JobEvent, JobEventType, JobLifecycle, JobSnapshot


def setup(tmp_path):
    db = tmp_path / "psf.sqlite"
    jobs = SQLiteJobStore(db)
    assets = SQLiteAssetRegistry(db, job_store=jobs)
    workspace = SQLiteCampaignWorkspace(db, asset_registry=assets, job_store=jobs)
    now = datetime.now(timezone.utc).isoformat()
    jobs.create_job(JobSnapshot("job-1", JobLifecycle.CREATED, 1, now, now),
        JobEvent("event-job-1", "job-1", 1, JobEventType.JOB_CREATED, now))
    source = tmp_path / "source.mp4"
    source.write_bytes(b"authorized-source")
    asset = MediaAsset("asset-1", str(source), hashlib.sha256(source.read_bytes()).hexdigest(),
        source.stat().st_size,
        {"container": "mp4", "video_codec": "h264", "width": 1080, "height": 1920,
         "duration_seconds": 240.0}, "rights-1")
    assets.register(asset, job_id="job-1", role="source", created_at=now)
    brief = CampaignBrief("campaign-1", "Launch", CampaignObjective.PRODUCT_LAUNCH,
        "prospective customers", "Show product", "Try it", ("youtube_shorts",),
        ("asset-1",), "rights-1")
    workspace.create_campaign(brief)
    workspace.transition_campaign("campaign-1", CampaignState.READY, actor_id="owner")
    return source, workspace, CampaignBatchPlanner(workspace)


def test_plans_all_campaign_sources_and_persists_across_restart(tmp_path):
    source, workspace, planner = setup(tmp_path)
    plan = planner.plan("campaign-1", plan_id="batch-001", target_clips_per_source=5)
    assert plan.state == "planned"
    assert len(plan.tasks) == 1
    task = plan.tasks[0]
    assert task.source_path == str(source.resolve())
    assert task.source_sha256 == hashlib.sha256(source.read_bytes()).hexdigest()
    reopened = CampaignBatchPlanner(workspace)
    assert reopened.get_plan("batch-001") == plan
    assert len(reopened.list_plans("campaign-1")) == 1


def test_batch_plan_is_idempotent_for_same_plan_id_and_payload(tmp_path):
    _, _, planner = setup(tmp_path)
    first = planner.plan("campaign-1", plan_id="batch-001", created_at="2026-12-31T10:00:00+00:00")
    second = planner.plan("campaign-1", plan_id="batch-001", created_at="2026-12-31T10:00:00+00:00")
    assert first == second


def test_batch_plan_rejects_unready_campaign(tmp_path):
    _, workspace, planner = setup(tmp_path)
    workspace.transition_campaign("campaign-1", CampaignState.PROCESSING, actor_id="operator")
    with pytest.raises(CampaignBatchError, match="ready or processing"):
        planner.plan("campaign-1", plan_id="batch-002")


@pytest.mark.parametrize("kwargs", [
    {"target_clips_per_source": 0},
    {"target_clips_per_source": 16},
    {"clip_min_seconds": 4},
    {"clip_max_seconds": 9},
    {"clip_min_seconds": 60, "clip_max_seconds": 64},
])
def test_batch_plan_rejects_invalid_engine_parameters(tmp_path, kwargs):
    _, _, planner = setup(tmp_path)
    with pytest.raises(CampaignBatchError):
        planner.plan("campaign-1", plan_id="batch-invalid", **kwargs)


def test_batch_plan_detects_source_modified_after_registration(tmp_path):
    source, _, planner = setup(tmp_path)
    source.write_bytes(b"tampered-source")
    with pytest.raises(CampaignBatchError, match="changed after registration"):
        planner.plan("campaign-1", plan_id="batch-tampered")


def test_batch_plan_rejects_duration_too_short_for_clip_profile(tmp_path):
    _, workspace, _ = setup(tmp_path)
    source = tmp_path / "short.mp4"
    source.write_bytes(b"short-source")
    asset = MediaAsset("asset-short", str(source), hashlib.sha256(source.read_bytes()).hexdigest(),
        source.stat().st_size,
        {"container": "mp4", "video_codec": "h264", "width": 1080, "height": 1920,
         "duration_seconds": 8.0}, "rights-1")
    workspace.asset_registry.register(asset, job_id="job-1", role="source",
                                      created_at=datetime.now(timezone.utc).isoformat())
    brief = CampaignBrief("campaign-short", "Short", CampaignObjective.EDUCATION,
        "learners", "Teach a concept", "Learn more", ("youtube_shorts",),
        ("asset-short",), "rights-1")
    workspace.create_campaign(brief)
    workspace.transition_campaign("campaign-short", CampaignState.READY, actor_id="owner")
    planner = CampaignBatchPlanner(workspace)
    with pytest.raises(CampaignBatchError, match="shorter than the requested minimum"):
        planner.plan("campaign-short", plan_id="batch-short", clip_min_seconds=15)


def test_batch_plan_conflicting_plan_id_is_rejected(tmp_path):
    _, _, planner = setup(tmp_path)
    planner.plan("campaign-1", plan_id="batch-001", target_clips_per_source=3,
                 created_at="2026-12-31T10:00:00+00:00")
    with pytest.raises(CampaignBatchError, match="different plan content"):
        planner.plan("campaign-1", plan_id="batch-001", target_clips_per_source=4,
                     created_at="2026-12-31T10:00:00+00:00")
