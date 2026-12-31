"""Campaign-level orchestration contracts for authorized short-form clipping.

These contracts describe campaign intent and candidate clips. They do not run
media engines, authorize publication, or predict audience performance.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Mapping


class CampaignObjective(str, Enum):
    AWARENESS = "awareness"
    EDUCATION = "education"
    ENGAGEMENT = "engagement"
    EVENT_ATTENDANCE = "event-attendance"
    LEAD_GENERATION = "lead-generation"
    PRODUCT_LAUNCH = "product-launch"
    COMMUNITY_GROWTH = "community-growth"


class CampaignState(str, Enum):
    DRAFT = "draft"
    READY = "ready"
    PROCESSING = "processing"
    REVIEW_REQUIRED = "review-required"
    APPROVED = "approved"
    DELIVERY_AUTHORIZED = "delivery-authorized"
    COMPLETED = "completed"
    BLOCKED = "blocked"


class ClipState(str, Enum):
    CANDIDATE = "candidate"
    SELECTED = "selected"
    RENDERED = "rendered"
    NEEDS_REVISION = "needs-revision"
    APPROVED = "approved"
    REJECTED = "rejected"


@dataclass(frozen=True)
class CampaignBrief:
    campaign_id: str
    name: str
    objective: CampaignObjective
    audience: str
    core_message: str
    call_to_action: str
    platforms: tuple[str, ...]
    source_asset_ids: tuple[str, ...]
    rights_record_id: str
    start_at: str | None = None
    end_at: str | None = None
    brand_constraints: tuple[str, ...] = ()
    prohibited_claims: tuple[str, ...] = ()
    language: str = "en"


@dataclass(frozen=True)
class PlatformClipSpec:
    platform: str
    format_id: str
    aspect_ratio: str
    min_duration_seconds: float
    max_duration_seconds: float
    target_duration_seconds: float
    captions_required: bool = True
    safe_area_profile: str | None = None
    title_required: bool = False


@dataclass(frozen=True)
class CampaignClipCandidate:
    clip_id: str
    campaign_id: str
    source_asset_id: str
    start_seconds: float
    end_seconds: float
    platform_specs: tuple[PlatformClipSpec, ...]
    verbal_hook: str
    visual_hook: str
    on_screen_text: str
    promised_payoff: str
    source_fidelity_confirmed: bool
    context_reviewed: bool
    factual_review_required: bool = True
    reviewer_id: str | None = None
    state: ClipState = ClipState.CANDIDATE


def validate_campaign_brief(
    brief: CampaignBrief,
    *,
    known_source_asset_ids: set[str],
    known_rights_record_ids: set[str],
) -> list[str]:
    errors: list[str] = []
    for field_name in ("campaign_id", "name", "audience", "core_message",
                       "call_to_action", "rights_record_id", "language"):
        value = getattr(brief, field_name)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field_name} is required")
    if not brief.platforms or len(brief.platforms) != len(set(brief.platforms)):
        errors.append("platforms must be non-empty and unique")
    if not brief.source_asset_ids or len(brief.source_asset_ids) != len(set(brief.source_asset_ids)):
        errors.append("source_asset_ids must be non-empty and unique")
    for asset_id in brief.source_asset_ids:
        if asset_id not in known_source_asset_ids:
            errors.append(f"unknown source asset {asset_id!r}")
    if brief.rights_record_id not in known_rights_record_ids:
        errors.append("campaign rights record is not registered")
    if brief.start_at and brief.end_at and brief.end_at <= brief.start_at:
        errors.append("end_at must be later than start_at")
    if any(not item.strip() for item in brief.brand_constraints + brief.prohibited_claims):
        errors.append("brand constraints and prohibited claims cannot contain blank entries")
    return errors


def validate_platform_clip_spec(spec: PlatformClipSpec) -> list[str]:
    errors: list[str] = []
    for name in ("platform", "format_id", "aspect_ratio"):
        value = getattr(spec, name)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{name} is required")
    values = (spec.min_duration_seconds, spec.max_duration_seconds,
              spec.target_duration_seconds)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
        errors.append("duration values must be finite numbers")
    elif spec.min_duration_seconds <= 0 or spec.max_duration_seconds < spec.min_duration_seconds:
        errors.append("duration range is invalid")
    elif not spec.min_duration_seconds <= spec.target_duration_seconds <= spec.max_duration_seconds:
        errors.append("target duration must be within the declared range")
    return errors


def validate_campaign_clip(
    clip: CampaignClipCandidate,
    *,
    brief: CampaignBrief,
    source_durations: Mapping[str, float],
) -> list[str]:
    errors: list[str] = []
    if clip.campaign_id != brief.campaign_id:
        errors.append("clip campaign_id does not match campaign brief")
    if clip.source_asset_id not in brief.source_asset_ids:
        errors.append("clip source asset is not part of this campaign")
    if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
               for v in (clip.start_seconds, clip.end_seconds)):
        errors.append("clip boundaries must be finite numbers")
    elif clip.start_seconds < 0 or clip.end_seconds <= clip.start_seconds:
        errors.append("clip time range is invalid")
    duration = source_durations.get(clip.source_asset_id)
    if duration is None or not math.isfinite(duration) or duration <= 0:
        errors.append("source duration is missing or invalid")
    elif clip.end_seconds > duration:
        errors.append("clip end exceeds source duration")
    if not all(isinstance(v, str) and v.strip() for v in (
        clip.verbal_hook, clip.visual_hook, clip.on_screen_text, clip.promised_payoff
    )):
        errors.append("verbal, visual and text hooks plus promised payoff are required")
    if not clip.source_fidelity_confirmed:
        errors.append("source fidelity must be confirmed")
    if not clip.context_reviewed:
        errors.append("surrounding source context must be reviewed")
    if not clip.platform_specs:
        errors.append("at least one platform clip spec is required")
    seen_platforms: set[str] = set()
    for spec in clip.platform_specs:
        errors.extend(validate_platform_clip_spec(spec))
        if spec.platform in seen_platforms:
            errors.append(f"duplicate platform spec {spec.platform!r}")
        seen_platforms.add(spec.platform)
        actual_duration = clip.end_seconds - clip.start_seconds
        if (spec.min_duration_seconds <= spec.max_duration_seconds
                and not spec.min_duration_seconds <= actual_duration <= spec.max_duration_seconds):
            errors.append(f"clip duration is outside {spec.platform} profile")
    if not seen_platforms.issubset(set(brief.platforms)):
        errors.append("clip includes a platform not selected in campaign brief")
    if clip.state == ClipState.APPROVED and not (clip.reviewer_id and clip.reviewer_id.strip()):
        errors.append("approved clip requires a human reviewer")
    return errors
