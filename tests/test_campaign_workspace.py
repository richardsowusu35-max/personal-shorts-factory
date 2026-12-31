from datetime import datetime, timezone
import hashlib
import pytest

from psf_eval.asset_registry import SQLiteAssetRegistry
from psf_eval.campaigns import (
    CampaignBrief, CampaignClipCandidate, CampaignObjective, ClipState, PlatformClipSpec,
)
from psf_eval.campaign_workspace import CampaignWorkspaceError, SQLiteCampaignWorkspace
from psf_eval.job_store import SQLiteJobStore
from psf_eval.media_contracts import MediaAsset
from psf_eval.runtime_contracts import JobEvent, JobEventType, JobLifecycle, JobSnapshot


def setup(tmp_path):
    db = tmp_path / "psf.sqlite"
    jobs = SQLiteJobStore(db)
    assets = SQLiteAssetRegistry(db, job_store=jobs)
    workspace = SQLiteCampaignWorkspace(db, asset_registry=assets, job_store=jobs)
    now = datetime.now(timezone.utc).isoformat()
    snapshot = JobSnapshot("job-1", JobLifecycle.CREATED, 1, now, now)
    event = JobEvent("event-job-1", "job-1", 1, JobEventType.JOB_CREATED, now,
                     idempotency_key="job-1-created")
    jobs.create_job(snapshot, event)
    source_path = tmp_path / "source.mp4"
    source_path.write_bytes(b"source-media")
    media = MediaAsset(
        "asset-1", str(source_path), hashlib.sha256(b"source-media").hexdigest(),
        len(b"source-media"),
        {"container": "mp4", "video_codec": "h264", "width": 1080, "height": 1920,
         "duration_seconds": 120.0},
        "rights-1",
    )
    assets.register(media, job_id="job-1", role="source", created_at=now)
    return db, jobs, assets, workspace


def brief(**overrides):
    values = dict(
        campaign_id="campaign-1", name="Launch campaign",
        objective=CampaignObjective.PRODUCT_LAUNCH, audience="prospective customers",
        core_message="Show the new workflow", call_to_action="Try the product",
        platforms=("youtube_shorts", "tiktok"), source_asset_ids=("asset-1",),
        rights_record_id="rights-1", language="en",
    )
    values.update(overrides)
    return CampaignBrief(**values)


def clip(**overrides):
    values = dict(
        clip_id="clip-1", campaign_id="campaign-1", source_asset_id="asset-1",
        start_seconds=10, end_seconds=40,
        platform_specs=(
            PlatformClipSpec("youtube_shorts", "vertical-30", "9:16", 15, 45, 30),
            PlatformClipSpec("tiktok", "vertical-30", "9:16", 15, 45, 30),
        ),
        verbal_hook="See the new workflow", visual_hook="Show the product",
        on_screen_text="NEW WORKFLOW", promised_payoff="A clear demonstration",
        source_fidelity_confirmed=True, context_reviewed=True,
    )
    values.update(overrides)
    return CampaignClipCandidate(**values)


def test_create_campaign_persists_brief_sources_and_manifest(tmp_path):
    db, jobs, assets, workspace = setup(tmp_path)
    assert workspace.create_campaign(brief(), created_at="2026-12-31T10:00:00+00:00")
    reopened = SQLiteCampaignWorkspace(db, asset_registry=assets, job_store=jobs)
    manifest = reopened.get_manifest("campaign-1")
    assert manifest["campaign"]["state"] == "draft"
    assert manifest["sources"][0]["sha256"] == hashlib.sha256(b"source-media").hexdigest()
    assert manifest["publication_enabled"] is False
    assert manifest["events"][0]["event_type"] == "campaign_created"


def test_create_campaign_is_idempotent_for_same_brief(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    assert workspace.create_campaign(brief())
    assert workspace.create_campaign(brief()) is False


def test_campaign_id_conflict_rejected(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    with pytest.raises(CampaignWorkspaceError, match="different brief"):
        workspace.create_campaign(brief(name="Changed campaign"))


def test_campaign_requires_registered_source_and_matching_rights(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    with pytest.raises(CampaignWorkspaceError, match="rights record"):
        workspace.create_campaign(brief(rights_record_id="wrong-rights"))
    with pytest.raises(CampaignWorkspaceError, match="not registered"):
        workspace.create_campaign(brief(source_asset_ids=("missing",)))


def test_attach_job_requires_existing_job_and_is_idempotent(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    assert workspace.attach_job("campaign-1", "job-1", purpose="editorial")
    assert workspace.attach_job("campaign-1", "job-1", purpose="editorial") is False
    with pytest.raises(CampaignWorkspaceError, match="must exist"):
        workspace.attach_job("campaign-1", "missing-job", purpose="render")


def test_add_clip_checks_source_timecodes_platforms_and_rights(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    assert workspace.add_clip(clip())
    assert workspace.add_clip(clip()) is False
    with pytest.raises(CampaignWorkspaceError, match="exceeds source duration"):
        workspace.add_clip(clip(clip_id="bad-clip", end_seconds=130))


def test_clip_source_must_belong_to_campaign(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    with pytest.raises(CampaignWorkspaceError, match="not registered"):
        workspace.add_clip(clip(source_asset_id="other-asset"))


def test_human_review_requires_reviewer_and_notes(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    workspace.add_clip(clip())
    with pytest.raises(CampaignWorkspaceError, match="reviewer_id"):
        workspace.review_clip("campaign-1", "clip-1", outcome=ClipState.APPROVED,
                              reviewer_id="", notes="approved")
    with pytest.raises(CampaignWorkspaceError, match="review notes"):
        workspace.review_clip("campaign-1", "clip-1", outcome=ClipState.APPROVED,
                              reviewer_id="operator-1", notes="")


def test_human_approval_is_persisted_and_manifest_records_reviewer(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    workspace.add_clip(clip())
    reviewed = workspace.review_clip("campaign-1", "clip-1", outcome=ClipState.APPROVED,
                                      reviewer_id="operator-1", notes="Context and claims verified")
    assert reviewed.state == ClipState.APPROVED
    assert workspace.get_manifest("campaign-1")["clips"][0]["clip"]["reviewer_id"] == "operator-1"


def test_campaign_manifest_includes_job_snapshot(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    workspace.attach_job("campaign-1", "job-1", purpose="source-ingest")
    manifest = workspace.get_manifest("campaign-1")
    assert manifest["jobs"][0]["lifecycle"] == "created"
    assert manifest["jobs"][0]["purpose"] == "source-ingest"


def test_review_notes_are_preserved_in_manifest(tmp_path):
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    workspace.add_clip(clip())
    workspace.review_clip("campaign-1", "clip-1", outcome=ClipState.APPROVED,
                          reviewer_id="editor-1", notes="Brand and context verified")
    manifest = workspace.get_manifest("campaign-1")
    assert manifest["clips"][0]["review_notes"] == "Brand and context verified"


def test_campaign_state_machine_requires_human_approval_before_approval(tmp_path):
    from psf_eval.campaigns import CampaignState
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    workspace.add_clip(clip())
    workspace.transition_campaign("campaign-1", CampaignState.READY, actor_id="operator")
    workspace.transition_campaign("campaign-1", CampaignState.PROCESSING, actor_id="operator")
    workspace.transition_campaign("campaign-1", CampaignState.REVIEW_REQUIRED, actor_id="operator")
    with pytest.raises(CampaignWorkspaceError, match="every campaign clip"):
        workspace.transition_campaign("campaign-1", CampaignState.APPROVED, actor_id="operator")
    workspace.review_clip("campaign-1", "clip-1", outcome=ClipState.APPROVED,
                          reviewer_id="editor-1", notes="Reviewed")
    assert workspace.transition_campaign(
        "campaign-1", CampaignState.APPROVED, actor_id="campaign-owner"
    ) == CampaignState.APPROVED


def test_delivery_authorization_requires_explicit_reference(tmp_path):
    from psf_eval.campaigns import CampaignState
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    workspace.add_clip(clip())
    for state in (CampaignState.READY, CampaignState.PROCESSING, CampaignState.REVIEW_REQUIRED):
        workspace.transition_campaign("campaign-1", state, actor_id="operator")
    workspace.review_clip("campaign-1", "clip-1", outcome=ClipState.APPROVED,
                          reviewer_id="editor-1", notes="Approved")
    workspace.transition_campaign("campaign-1", CampaignState.APPROVED, actor_id="owner")
    with pytest.raises(CampaignWorkspaceError, match="authorization reference"):
        workspace.transition_campaign("campaign-1", CampaignState.DELIVERY_AUTHORIZED,
                                      actor_id="owner")
    workspace.transition_campaign("campaign-1", CampaignState.DELIVERY_AUTHORIZED,
                                  actor_id="owner", authorization_ref="release-ticket-001")
    manifest = workspace.get_manifest("campaign-1")
    assert manifest["campaign"]["state"] == "delivery-authorized"
    assert manifest["publication_enabled"] is False


def test_invalid_campaign_transition_is_rejected(tmp_path):
    from psf_eval.campaigns import CampaignState
    _, _, _, workspace = setup(tmp_path)
    workspace.create_campaign(brief())
    with pytest.raises(CampaignWorkspaceError, match="invalid campaign transition"):
        workspace.transition_campaign("campaign-1", CampaignState.COMPLETED, actor_id="operator")
