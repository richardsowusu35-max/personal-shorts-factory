import hashlib
from datetime import datetime, timezone
from types import SimpleNamespace
import pytest

from psf_eval.asset_registry import SQLiteAssetRegistry
from psf_eval.campaign_batch import CampaignBatchPlanner
from psf_eval.campaign_batch_executor import CampaignBatchExecutionError, CampaignBatchExecutor
from psf_eval.campaign_workspace import SQLiteCampaignWorkspace
from psf_eval.campaigns import CampaignBrief, CampaignObjective, CampaignState
from psf_eval.job_store import SQLiteJobStore
from psf_eval.media_contracts import MediaAsset
from psf_eval.openshorts_adapter import OpenShortsJob
from psf_eval.runtime_contracts import JobEvent, JobEventType, JobLifecycle, JobSnapshot


class FakeOpenShorts:
    engine_name = "openshorts"
    engine_revision = "test-rev"

    def __init__(self, *, fail=False):
        self.calls = []
        self.fail = fail

    def submit_file(self, source, **kwargs):
        self.calls.append((str(source), kwargs))
        if self.fail:
            raise RuntimeError("simulated engine unavailable")
        return OpenShortsJob("engine-job-001", "queued", engine_revision=self.engine_revision)


def setup(tmp_path, *, fail=False, processing=True):
    db = tmp_path / "psf.sqlite"
    jobs = SQLiteJobStore(db)
    assets = SQLiteAssetRegistry(db, job_store=jobs)
    workspace = SQLiteCampaignWorkspace(db, asset_registry=assets, job_store=jobs)
    now = datetime.now(timezone.utc).isoformat()
    jobs.create_job(JobSnapshot("job-source", JobLifecycle.CREATED, 1, now, now),
        JobEvent("event-source", "job-source", 1, JobEventType.JOB_CREATED, now))
    source = tmp_path / "source.mp4"
    source.write_bytes(b"authorized-campaign-video")
    asset = MediaAsset("asset-source", str(source), hashlib.sha256(source.read_bytes()).hexdigest(),
        source.stat().st_size,
        {"container": "mp4", "video_codec": "h264", "width": 1080, "height": 1920,
         "duration_seconds": 240.0}, "rights-evidence-001")
    assets.register(asset, job_id="job-source", role="source", created_at=now)
    brief = CampaignBrief("campaign-001", "Launch", CampaignObjective.PRODUCT_LAUNCH,
        "prospective customers", "Demonstrate product", "Try it",
        ("youtube_shorts",), ("asset-source",), "rights-evidence-001")
    workspace.create_campaign(brief)
    workspace.transition_campaign("campaign-001", CampaignState.READY, actor_id="owner")
    planner = CampaignBatchPlanner(workspace)
    planner.plan("campaign-001", plan_id="batch-001", target_clips_per_source=4)
    if processing:
        workspace.transition_campaign("campaign-001", CampaignState.PROCESSING, actor_id="operator")
    adapter = FakeOpenShorts(fail=fail)
    executor = CampaignBatchExecutor(workspace, planner, adapter)
    return workspace, planner, adapter, executor


def test_submits_plan_and_records_durable_local_job_and_engine_reference(tmp_path):
    workspace, _, adapter, executor = setup(tmp_path)
    result = executor.submit("batch-001", rights_confirmed=True,
        rights_evidence_ref="rights-evidence-001", actor_id="operator-1")
    assert result[0].state == "submitted"
    assert adapter.calls[0][1]["target_clips"] == 4
    snapshot = workspace.job_store.get_snapshot(result[0].local_job_id)
    assert snapshot.lifecycle == JobLifecycle.QUEUED
    manifest = workspace.get_manifest("campaign-001")
    assert manifest["jobs"][0]["job_id"] == result[0].local_job_id
    assert executor.task_submissions("batch-001")[0].engine_job_id == "engine-job-001"
    assert manifest["batches"][0]["tasks"][0]["engine_job_id"] == "engine-job-001"
    assert "source_path" not in manifest["batches"][0]["tasks"][0]["task"]
    event_types = [event["event_type"] for event in manifest["events"]]
    assert "campaign_batch_planned" in event_types
    assert "campaign_batch_task_updated" in event_types


def test_submission_requires_explicit_rights_confirmation_and_evidence(tmp_path):
    _, _, _, executor = setup(tmp_path)
    with pytest.raises(CampaignBatchExecutionError, match="rights confirmation"):
        executor.submit("batch-001", rights_confirmed=False,
            rights_evidence_ref="rights-evidence-001", actor_id="operator")
    with pytest.raises(CampaignBatchExecutionError, match="evidence reference"):
        executor.submit("batch-001", rights_confirmed=True,
            rights_evidence_ref="", actor_id="operator")


def test_submission_requires_campaign_processing_state(tmp_path):
    _, _, adapter, executor = setup(tmp_path, processing=False)
    with pytest.raises(CampaignBatchExecutionError, match="processing state"):
        executor.submit("batch-001", rights_confirmed=True,
            rights_evidence_ref="rights-evidence-001", actor_id="operator")


def test_submission_is_idempotent_and_does_not_resubmit_existing_engine_job(tmp_path):
    _, _, adapter, executor = setup(tmp_path)
    first = executor.submit("batch-001", rights_confirmed=True,
        rights_evidence_ref="rights-evidence-001", actor_id="operator")
    second = executor.submit("batch-001", rights_confirmed=True,
        rights_evidence_ref="rights-evidence-001", actor_id="operator")
    assert first[0].engine_job_id == second[0].engine_job_id
    assert len(adapter.calls) == 1


def test_engine_failure_is_recorded_as_failed_local_job(tmp_path):
    workspace, _, _, executor = setup(tmp_path, fail=True)
    result = executor.submit("batch-001", rights_confirmed=True,
        rights_evidence_ref="rights-evidence-001", actor_id="operator")
    assert result[0].state == "failed"
    snapshot = workspace.job_store.get_snapshot(result[0].local_job_id)
    assert snapshot.lifecycle == JobLifecycle.FAILED


def test_submission_rejects_source_changed_after_planning(tmp_path):
    workspace, _, adapter, executor = setup(tmp_path)
    source = tmp_path / "source.mp4"
    source.write_bytes(b"modified")
    with pytest.raises(CampaignBatchExecutionError, match="changed after batch planning"):
        executor.submit("batch-001", rights_confirmed=True,
            rights_evidence_ref="rights-evidence-001", actor_id="operator")
    assert adapter.calls == []


def test_rights_evidence_must_match_registered_campaign_rights_record(tmp_path):
    _, _, _, executor = setup(tmp_path)
    with pytest.raises(CampaignBatchExecutionError, match="must match"):
        executor.submit("batch-001", rights_confirmed=True,
            rights_evidence_ref="different-ticket", actor_id="operator")
