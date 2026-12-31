"""Evidence-based hook scoring and platform-separated growth analytics.

Scores are editorial review aids, not predictions of virality. Performance
comparisons are kept within the same account, platform and format.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from statistics import median
from typing import Iterable, Mapping


HOOK_DIMENSIONS = (
    "clarity", "audience_relevance", "specificity", "curiosity",
    "visual_strength", "payoff_alignment", "source_fidelity",
)


class GrowthPlatform(str, Enum):
    YOUTUBE_SHORTS = "youtube_shorts"
    INSTAGRAM_REELS = "instagram_reels"
    TIKTOK = "tiktok"
    FACEBOOK_REELS = "facebook_reels"


@dataclass(frozen=True)
class HookCandidate:
    candidate_id: str
    source_start_seconds: float
    source_end_seconds: float
    audience: str
    verbal_hook: str
    visual_hook: str
    on_screen_text: str
    promised_payoff: str
    fulfilled_by_clip: bool
    source_fidelity_confirmed: bool


@dataclass(frozen=True)
class HookReview:
    candidate_id: str
    reviewer_id: str
    scores: Mapping[str, float]
    notes: str = ""


@dataclass(frozen=True)
class HookScore:
    candidate_id: str
    score_out_of_100: float
    eligible_for_experiment: bool
    blocking_reasons: tuple[str, ...]


@dataclass(frozen=True)
class PostPerformance:
    post_id: str
    account_id: str
    platform: GrowthPlatform
    format_id: str
    published_at: str
    views: int
    likes: int = 0
    comments: int = 0
    shares: int = 0
    saves: int = 0
    reach: int | None = None
    engaged_views: int | None = None
    average_view_duration_seconds: float | None = None
    video_duration_seconds: float | None = None
    completion_rate: float | None = None
    follows_attributed: int | None = None


@dataclass(frozen=True)
class PerformanceAnalysis:
    post_id: str
    platform: GrowthPlatform
    view_lift_vs_account_median: float | None
    engagement_rate_by_reach: float | None
    share_rate_by_reach: float | None
    save_rate_by_reach: float | None
    average_percentage_viewed: float | None
    completion_rate: float | None
    sample_size: int
    confidence: str


def score_hook(candidate: HookCandidate, review: HookReview) -> HookScore:
    """Return a transparent editorial score; never a probability of virality."""
    if candidate.candidate_id != review.candidate_id:
        raise ValueError("review must refer to the same candidate")
    if not review.reviewer_id.strip():
        raise ValueError("reviewer_id is required")
    if set(review.scores) != set(HOOK_DIMENSIONS):
        raise ValueError("scores must contain exactly the seven hook dimensions")
    for key, value in review.scores.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{key} must be numeric")
        if not math.isfinite(value) or not 0 <= value <= 4:
            raise ValueError(f"{key} must be between 0 and 4")
    if candidate.source_start_seconds < 0 or candidate.source_end_seconds <= candidate.source_start_seconds:
        raise ValueError("candidate source time range is invalid")
    if not all((candidate.audience.strip(), candidate.verbal_hook.strip(),
                candidate.visual_hook.strip(), candidate.on_screen_text.strip(),
                candidate.promised_payoff.strip())):
        raise ValueError("audience and all three hook layers plus payoff are required")
    score = round(sum(review.scores.values()) / (4 * len(HOOK_DIMENSIONS)) * 100, 1)
    blockers = []
    if not candidate.source_fidelity_confirmed:
        blockers.append("source fidelity is not confirmed")
    if not candidate.fulfilled_by_clip or review.scores["payoff_alignment"] < 3:
        blockers.append("hook promise is not adequately fulfilled")
    if review.scores["source_fidelity"] < 3:
        blockers.append("source-fidelity review is below the minimum")
    return HookScore(candidate.candidate_id, score, not blockers, tuple(blockers))


def _rate(numerator: int, denominator: int | None) -> float | None:
    if denominator is None or denominator <= 0:
        return None
    return numerator / denominator


def analyze_post(post: PostPerformance, comparable_posts: Iterable[PostPerformance]) -> PerformanceAnalysis:
    """Compare against same account/platform/format only; median resists outliers."""
    if post.views < 0 or min(post.likes, post.comments, post.shares, post.saves) < 0:
        raise ValueError("performance counts cannot be negative")
    cohort = [
        item for item in comparable_posts
        if item.account_id == post.account_id
        and item.platform == post.platform
        and item.format_id == post.format_id
        and item.post_id != post.post_id
        and item.views >= 0
    ]
    baseline = median([item.views for item in cohort]) if cohort else None
    lift = post.views / baseline if baseline and baseline > 0 else None
    reach = post.reach
    engagement = _rate(post.likes + post.comments + post.shares + post.saves, reach)
    share_rate = _rate(post.shares, reach)
    save_rate = _rate(post.saves, reach)
    avg_viewed = None
    if (post.average_view_duration_seconds is not None
            and post.video_duration_seconds is not None
            and post.video_duration_seconds > 0):
        avg_viewed = post.average_view_duration_seconds / post.video_duration_seconds
    confidence = "low" if len(cohort) < 10 else "medium" if len(cohort) < 30 else "higher"
    return PerformanceAnalysis(
        post_id=post.post_id, platform=post.platform,
        view_lift_vs_account_median=lift,
        engagement_rate_by_reach=engagement,
        share_rate_by_reach=share_rate,
        save_rate_by_reach=save_rate,
        average_percentage_viewed=avg_viewed,
        completion_rate=post.completion_rate,
        sample_size=len(cohort), confidence=confidence,
    )


def classify_outlier(view_lift: float | None) -> str:
    if view_lift is None:
        return "insufficient-baseline"
    if view_lift >= 5:
        return "major-outlier"
    if view_lift >= 2:
        return "strong-outlier"
    if view_lift >= 1.5:
        return "mild-outlier"
    return "within-baseline"
