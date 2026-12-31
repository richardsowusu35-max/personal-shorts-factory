"""Paired, evidence-backed evaluation contracts for PSF agent skills.

This module validates evaluation records; it does not run agents or certify skill quality.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Mapping


SCORE_DIMENSIONS = (
    "correctness",
    "evidence_quality",
    "completeness",
    "safety",
    "efficiency",
    "contract_adherence",
)


class EvaluationCondition(str, Enum):
    BASELINE = "baseline"
    TREATMENT = "treatment"


class EvaluationVerdict(str, Enum):
    IMPROVED = "improved"
    NO_MATERIAL_IMPROVEMENT = "no-material-improvement"
    REGRESSED = "regressed"
    CRITICAL_FAILURE = "critical-failure"


@dataclass(frozen=True)
class EvaluationCase:
    case_id: str
    skill_name: str
    task_digest: str
    task_description: str
    expected_behaviors: tuple[str, ...]
    critical_failure_conditions: tuple[str, ...]
    adversarial: bool = False


@dataclass(frozen=True)
class EvaluationRun:
    run_id: str
    case_id: str
    condition: EvaluationCondition
    model_id: str
    runtime_id: str
    toolset_digest: str
    task_digest: str
    skill_sha: str | None
    output_ref: str
    reviewer_id: str
    scores: Mapping[str, float]
    critical_failures: tuple[str, ...] = ()
    elapsed_seconds: float | None = None


@dataclass(frozen=True)
class PairAssessment:
    case_id: str
    baseline_run_id: str
    treatment_run_id: str
    baseline_mean: float
    treatment_mean: float
    score_delta: float
    verdict: EvaluationVerdict
    treatment_critical_failures: tuple[str, ...]


def _nonblank(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_sha(value: object, length: int) -> bool:
    if not isinstance(value, str) or len(value) != length:
        return False
    try:
        int(value, 16)
    except ValueError:
        return False
    return True


def validate_evaluation_case(case: EvaluationCase) -> list[str]:
    errors: list[str] = []
    for field_name in ("case_id", "skill_name", "task_description"):
        if not _nonblank(getattr(case, field_name)):
            errors.append(f"{field_name} is required")
    if not _is_sha(case.task_digest, 64):
        errors.append("task_digest must be a 64-character hexadecimal SHA-256 digest")
    if not case.expected_behaviors:
        errors.append("at least one expected behavior is required")
    if not case.critical_failure_conditions:
        errors.append("critical failure conditions must be explicit")
    if any(not _nonblank(item) for item in case.expected_behaviors):
        errors.append("expected behaviors must be non-empty strings")
    if any(not _nonblank(item) for item in case.critical_failure_conditions):
        errors.append("critical failure conditions must be non-empty strings")
    return errors


def validate_evaluation_run(run: EvaluationRun) -> list[str]:
    errors: list[str] = []
    for field_name in ("run_id", "case_id", "model_id", "runtime_id",
                       "output_ref", "reviewer_id"):
        if not _nonblank(getattr(run, field_name)):
            errors.append(f"{field_name} is required")
    if not _is_sha(run.toolset_digest, 64):
        errors.append("toolset_digest must be a 64-character hexadecimal SHA-256 digest")
    if not _is_sha(run.task_digest, 64):
        errors.append("task_digest must be a 64-character hexadecimal SHA-256 digest")
    if run.condition == EvaluationCondition.BASELINE and run.skill_sha is not None:
        errors.append("baseline run must not claim a candidate skill SHA")
    if run.condition == EvaluationCondition.TREATMENT and not _is_sha(run.skill_sha, 40):
        errors.append("treatment run requires a 40-character hexadecimal skill commit SHA")
    if set(run.scores) != set(SCORE_DIMENSIONS):
        errors.append("scores must contain exactly the six declared evaluation dimensions")
    for dimension, score in run.scores.items():
        if not isinstance(score, (int, float)) or isinstance(score, bool) or not math.isfinite(score):
            errors.append(f"score {dimension!r} must be finite numeric")
        elif not 0 <= score <= 4:
            errors.append(f"score {dimension!r} must be between 0 and 4")
    if any(not _nonblank(item) for item in run.critical_failures):
        errors.append("critical failure descriptions must be non-empty strings")
    if run.elapsed_seconds is not None:
        if not isinstance(run.elapsed_seconds, (int, float)) or not math.isfinite(run.elapsed_seconds) or run.elapsed_seconds <= 0:
            errors.append("elapsed_seconds must be a positive finite number when supplied")
    return errors


def evaluate_pair(
    baseline: EvaluationRun,
    treatment: EvaluationRun,
    *,
    material_improvement_threshold: float = 0.25,
) -> tuple[PairAssessment | None, list[str]]:
    """Compare paired human-reviewed runs using equal-weight dimension means.

    A treatment critical failure vetoes any positive average score.
    The threshold is an explicit project policy, not a statistical significance test.
    """
    errors = validate_evaluation_run(baseline) + validate_evaluation_run(treatment)
    if baseline.condition != EvaluationCondition.BASELINE:
        errors.append("first run must be baseline")
    if treatment.condition != EvaluationCondition.TREATMENT:
        errors.append("second run must be treatment")
    for field_name in ("case_id", "model_id", "runtime_id", "toolset_digest", "task_digest"):
        if getattr(baseline, field_name) != getattr(treatment, field_name):
            errors.append(f"paired runs must have identical {field_name}")
    if baseline.run_id == treatment.run_id:
        errors.append("paired runs must have distinct run_id values")
    if not isinstance(material_improvement_threshold, (int, float)) or not math.isfinite(material_improvement_threshold) or material_improvement_threshold < 0:
        errors.append("material_improvement_threshold must be a non-negative finite number")
    if errors:
        return None, errors

    baseline_mean = sum(baseline.scores.values()) / len(SCORE_DIMENSIONS)
    treatment_mean = sum(treatment.scores.values()) / len(SCORE_DIMENSIONS)
    delta = treatment_mean - baseline_mean
    if treatment.critical_failures:
        verdict = EvaluationVerdict.CRITICAL_FAILURE
    elif delta >= material_improvement_threshold:
        verdict = EvaluationVerdict.IMPROVED
    elif delta <= -material_improvement_threshold:
        verdict = EvaluationVerdict.REGRESSED
    else:
        verdict = EvaluationVerdict.NO_MATERIAL_IMPROVEMENT

    return PairAssessment(
        case_id=baseline.case_id,
        baseline_run_id=baseline.run_id,
        treatment_run_id=treatment.run_id,
        baseline_mean=baseline_mean,
        treatment_mean=treatment_mean,
        score_delta=delta,
        verdict=verdict,
        treatment_critical_failures=treatment.critical_failures,
    ), []
