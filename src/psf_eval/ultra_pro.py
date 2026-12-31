"""Ultra Pro production profiles and evidence-backed quality gates.

This module defines acceptance contracts; it does not render media or certify
perceptual quality without measurements and human review.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math


class QualityDimension(str, Enum):
    TECHNICAL = "technical"
    VISUAL = "visual"
    AUDIO = "audio"
    CAPTIONS = "captions"
    EDITORIAL = "editorial"
    BRAND = "brand"
    ACCESSIBILITY = "accessibility"


class DefectSeverity(str, Enum):
    BLOCKER = "blocker"
    MAJOR = "major"
    MINOR = "minor"


class GateStatus(str, Enum):
    PASS = "pass"
    REVIEW_REQUIRED = "review_required"
    FAIL = "fail"


@dataclass(frozen=True)
class UltraProProfile:
    profile_id: str
    target_width: int
    target_height: int
    target_aspect_ratio: str
    minimum_fps: float
    maximum_fps: float
    minimum_dimension_score: float = 90.0
    require_word_synced_captions: bool = True
    require_full_decode: bool = True
    require_human_review: bool = True

    def __post_init__(self) -> None:
        if not self.profile_id.strip():
            raise ValueError("profile_id is required")
        if self.target_width <= 0 or self.target_height <= 0:
            raise ValueError("target dimensions must be positive")
        if not self.target_aspect_ratio.strip():
            raise ValueError("target_aspect_ratio is required")
        if not (math.isfinite(self.minimum_fps) and math.isfinite(self.maximum_fps)
                and 0 < self.minimum_fps <= self.maximum_fps):
            raise ValueError("frame-rate bounds must be finite, positive and ordered")
        if not math.isfinite(self.minimum_dimension_score) or not 0 <= self.minimum_dimension_score <= 100:
            raise ValueError("minimum_dimension_score must be between 0 and 100")


@dataclass(frozen=True)
class DimensionEvidence:
    dimension: QualityDimension
    score: float
    verified: bool
    evidence_refs: tuple[str, ...]
    failed_checks: tuple[str, ...] = ()


@dataclass(frozen=True)
class QualityDefect:
    code: str
    severity: DefectSeverity
    description: str
    time_seconds: float | None = None


@dataclass(frozen=True)
class UltraProAssessment:
    asset_id: str
    profile_id: str
    dimensions: tuple[DimensionEvidence, ...]
    defects: tuple[QualityDefect, ...]
    full_decode_verified: bool
    source_fidelity_confirmed: bool
    word_sync_verified: bool
    human_reviewed: bool
    reviewer_id: str | None = None


@dataclass(frozen=True)
class QualityGateResult:
    status: GateStatus
    reasons: tuple[str, ...]
    missing_dimensions: tuple[str, ...]
    minimum_score: float | None


REQUIRED_DIMENSIONS = frozenset(QualityDimension)


def evaluate_ultra_pro(
    assessment: UltraProAssessment,
    profile: UltraProProfile,
) -> QualityGateResult:
    """Evaluate hard gates before scores; missing evidence never counts as pass."""
    reasons: list[str] = []
    if not assessment.asset_id.strip():
        reasons.append("asset_id is required")
    if assessment.profile_id != profile.profile_id:
        reasons.append("assessment profile does not match the selected profile")
    by_dimension: dict[QualityDimension, DimensionEvidence] = {}
    for item in assessment.dimensions:
        if item.dimension in by_dimension:
            reasons.append(f"duplicate dimension assessment: {item.dimension.value}")
        by_dimension[item.dimension] = item

    missing = tuple(sorted(d.value for d in REQUIRED_DIMENSIONS if d not in by_dimension))
    if missing:
        reasons.append("required quality dimensions are missing")
    scores: list[float] = []
    for dimension, item in by_dimension.items():
        if not math.isfinite(item.score) or not 0 <= item.score <= 100:
            reasons.append(f"{dimension.value} score must be finite and between 0 and 100")
        else:
            scores.append(item.score)
        if not item.verified:
            reasons.append(f"{dimension.value} evidence is not verified")
        if not item.evidence_refs:
            reasons.append(f"{dimension.value} has no evidence references")
        if item.failed_checks:
            reasons.append(f"{dimension.value} has failed checks")

    if profile.require_full_decode and not assessment.full_decode_verified:
        reasons.append("independent full decode is required")
    if not assessment.source_fidelity_confirmed:
        reasons.append("source fidelity has not been confirmed")
    if profile.require_word_synced_captions and not assessment.word_sync_verified:
        reasons.append("word-synchronized captions have not been verified")
    if profile.require_human_review and not assessment.human_reviewed:
        reasons.append("human review is required")
    if assessment.human_reviewed and not (assessment.reviewer_id or "").strip():
        reasons.append("human review requires a reviewer identity")

    blocking = [d for d in assessment.defects if d.severity in {
        DefectSeverity.BLOCKER, DefectSeverity.MAJOR
    }]
    if blocking:
        reasons.append("unresolved blocker or major defects are present")

    minimum = min(scores) if scores else None
    if minimum is not None and minimum < profile.minimum_dimension_score:
        reasons.append(
            f"lowest dimension score {minimum:g} is below "
            f"the required {profile.minimum_dimension_score:g}"
        )

    if any(d.severity == DefectSeverity.BLOCKER for d in assessment.defects):
        status = GateStatus.FAIL
    elif reasons:
        status = GateStatus.REVIEW_REQUIRED
    else:
        status = GateStatus.PASS
    return QualityGateResult(status, tuple(reasons), missing, minimum)
