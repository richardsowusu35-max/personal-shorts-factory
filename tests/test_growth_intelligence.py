import pytest
from psf_eval.growth_intelligence import (
    GrowthPlatform, HookCandidate, HookReview, PostPerformance,
    analyze_post, classify_outlier, score_hook,
)


def candidate(**overrides):
    data=dict(candidate_id="h1",source_start_seconds=2.0,source_end_seconds=22.0,
        audience="new creators",verbal_hook="Your first three seconds are costing you viewers",
        visual_hook="Show the retention graph dropping",on_screen_text="WHY VIEWERS LEAVE",
        promised_payoff="Three fixes for the opening",fulfilled_by_clip=True,
        source_fidelity_confirmed=True)
    data.update(overrides)
    return HookCandidate(**data)


def review(**overrides):
    scores={k:3.0 for k in ("clarity","audience_relevance","specificity","curiosity",
        "visual_strength","payoff_alignment","source_fidelity")}
    scores.update(overrides)
    return HookReview("h1","reviewer-1",scores,"review notes")


def post(post_id,views,platform=GrowthPlatform.YOUTUBE_SHORTS,**kwargs):
    return PostPerformance(post_id,"account-1",platform,"talking-head","2026-12-31",
        views=views,**kwargs)


def test_scores_hook_as_editorial_rubric_not_probability():
    result=score_hook(candidate(),review())
    assert result.score_out_of_100==75
    assert result.eligible_for_experiment


def test_blocks_unfulfilled_or_misleading_hook():
    result=score_hook(candidate(fulfilled_by_clip=False),review())
    assert not result.eligible_for_experiment
    assert "hook promise is not adequately fulfilled" in result.blocking_reasons


def test_requires_all_hook_layers_and_exact_score_dimensions():
    with pytest.raises(ValueError,match="three hook layers"):
        score_hook(candidate(visual_hook=""),review())
    with pytest.raises(ValueError,match="exactly"):
        score_hook(candidate(),HookReview("h1","r",{"clarity":3}))


def test_rejects_invalid_reviewer_score():
    with pytest.raises(ValueError,match="between 0 and 4"):
        score_hook(candidate(),review(clarity=5))


def test_uses_account_platform_format_median_not_cross_platform_views():
    current=post("current",3000,reach=1000,likes=100,shares=50,saves=20,
        average_view_duration_seconds=18,video_duration_seconds=20)
    cohort=[post(f"yt-{i}",views,reach=1000) for i,views in enumerate([1000,1200,1400,1600])]
    cohort += [post("tiktok",100000,platform=GrowthPlatform.TIKTOK,reach=1000)]
    result=analyze_post(current,cohort)
    assert result.view_lift_vs_account_median==2.3076923076923075
    assert result.share_rate_by_reach==0.05
    assert result.save_rate_by_reach==0.02
    assert result.average_percentage_viewed==0.9
    assert result.sample_size==4 and result.confidence=="low"


def test_outlier_bands_are_explicit():
    assert classify_outlier(None)=="insufficient-baseline"
    assert classify_outlier(1.2)=="within-baseline"
    assert classify_outlier(1.5)=="mild-outlier"
    assert classify_outlier(2.5)=="strong-outlier"
    assert classify_outlier(5)=="major-outlier"


def test_no_cross_account_or_format_baselines():
    current=post("current",2000)
    others=[
        PostPerformance("other-account","account-2",GrowthPlatform.YOUTUBE_SHORTS,"talking-head","today",100),
        PostPerformance("other-format","account-1",GrowthPlatform.YOUTUBE_SHORTS,"podcast","today",100),
    ]
    result=analyze_post(current,others)
    assert result.view_lift_vs_account_median is None
    assert result.confidence=="low"
