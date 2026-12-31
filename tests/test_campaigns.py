import pytest

from psf_eval.campaigns import (
    CampaignBrief, CampaignClipCandidate, CampaignObjective, CampaignState,
    ClipState, PlatformClipSpec, validate_campaign_brief,
    validate_campaign_clip, validate_platform_clip_spec,
)


def brief(**overrides):
    values = dict(
        campaign_id="camp-001", name="Spring product campaign",
        objective=CampaignObjective.PRODUCT_LAUNCH, audience="existing customers",
        core_message="A faster way to complete the workflow",
        call_to_action="Explore the launch", platforms=("youtube_shorts", "tiktok"),
        source_asset_ids=("asset-source-1",), rights_record_id="rights-1",
        language="en",
    )
    values.update(overrides)
    return CampaignBrief(**values)


def spec(platform="youtube_shorts", **overrides):
    values = dict(platform=platform, format_id="vertical-30s", aspect_ratio="9:16",
        min_duration_seconds=15, max_duration_seconds=45,
        target_duration_seconds=30, captions_required=True)
    values.update(overrides)
    return PlatformClipSpec(**values)


def clip(**overrides):
    values = dict(
        clip_id="clip-001", campaign_id="camp-001",
        source_asset_id="asset-source-1", start_seconds=10, end_seconds=40,
        platform_specs=(spec(), spec("tiktok")),
        verbal_hook="See what changed", visual_hook="Show the new workflow",
        on_screen_text="WHAT CHANGED", promised_payoff="A clear product demonstration",
        source_fidelity_confirmed=True, context_reviewed=True,
    )
    values.update(overrides)
    return CampaignClipCandidate(**values)


def test_valid_campaign_brief():
    assert validate_campaign_brief(
        brief(), known_source_asset_ids={"asset-source-1"},
        known_rights_record_ids={"rights-1"},
    ) == []


def test_campaign_requires_known_sources_and_rights():
    errors = validate_campaign_brief(
        brief(source_asset_ids=("missing",), rights_record_id="missing-rights"),
        known_source_asset_ids=set(), known_rights_record_ids=set(),
    )
    assert any("unknown source asset" in e for e in errors)
    assert "campaign rights record is not registered" in errors


def test_campaign_platforms_and_sources_must_be_unique():
    errors = validate_campaign_brief(
        brief(platforms=("tiktok", "tiktok"), source_asset_ids=("asset-source-1", "asset-source-1")),
        known_source_asset_ids={"asset-source-1"}, known_rights_record_ids={"rights-1"},
    )
    assert any("platforms" in e for e in errors)
    assert any("source_asset_ids" in e for e in errors)


def test_platform_profile_duration_and_target_are_bounded():
    assert validate_platform_clip_spec(spec()) == []
    assert validate_platform_clip_spec(spec(target_duration_seconds=60))


def test_valid_campaign_clip_for_selected_platforms():
    assert validate_campaign_clip(
        clip(), brief=brief(), source_durations={"asset-source-1": 120},
    ) == []


def test_clip_rejects_unreviewed_context_and_false_hook():
    errors = validate_campaign_clip(
        clip(context_reviewed=False, source_fidelity_confirmed=False),
        brief=brief(), source_durations={"asset-source-1": 120},
    )
    assert "surrounding source context must be reviewed" in errors
    assert "source fidelity must be confirmed" in errors


def test_clip_rejects_unselected_platform_and_out_of_source_range():
    errors = validate_campaign_clip(
        clip(platform_specs=(spec("instagram_reels"),), end_seconds=140),
        brief=brief(), source_durations={"asset-source-1": 120},
    )
    assert "clip end exceeds source duration" in errors
    assert "clip includes a platform not selected in campaign brief" in errors


def test_approved_clip_requires_human_reviewer():
    errors = validate_campaign_clip(
        clip(state=ClipState.APPROVED), brief=brief(),
        source_durations={"asset-source-1": 120},
    )
    assert "approved clip requires a human reviewer" in errors


def test_campaign_mismatch_and_nonfinite_time_fail():
    errors = validate_campaign_clip(
        clip(campaign_id="other", start_seconds=float("nan")), brief=brief(),
        source_durations={"asset-source-1": 120},
    )
    assert "clip campaign_id does not match campaign brief" in errors
    assert "clip boundaries must be finite numbers" in errors
