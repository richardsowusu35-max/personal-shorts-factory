"""Versioned media asset and processing-graph contracts for PSF.

Contracts hold metadata and controlled storage references, never media bytes or secrets.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping

from .engine_contracts import _is_sha256


class EvidenceState(str, Enum):
    RESEARCHED = "researched"
    INSTALLED = "installed"
    EXECUTED = "executed"
    CONTRACT_PASSED = "contract-passed"
    QUALITY_PASSED = "quality-passed"
    APPROVED = "approved"
    REJECTED = "rejected"
    DEFERRED = "deferred"


class StageState(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


class ReviewOutcome(str, Enum):
    PASS = "pass"
    FAIL = "fail"
    NEEDS_REVIEW = "needs-review"


@dataclass(frozen=True)
class MediaAsset:
    asset_id: str
    storage_ref: str
    sha256: str
    byte_size: int
    media_probe: Mapping[str, object]
    rights_record_id: str
    parent_asset_id: str | None = None
    provenance_ref: str | None = None


@dataclass(frozen=True)
class MediaCapability:
    capability_id: str
    operation: str
    engine_name: str
    engine_revision: str
    evidence_state: EvidenceState
    input_media_types: tuple[str, ...]
    output_media_types: tuple[str, ...]
    licence_ref: str
    resource_requirements: Mapping[str, object] = field(default_factory=dict)


@dataclass(frozen=True)
class ProcessingStage:
    stage_id: str
    capability_id: str
    input_asset_ids: tuple[str, ...]
    depends_on: tuple[str, ...] = ()
    output_asset_ids: tuple[str, ...] = ()
    parameters: Mapping[str, object] = field(default_factory=dict)
    bypass_reason: str | None = None
    timeout_seconds: int = 3600


@dataclass(frozen=True)
class ProcessingPlan:
    plan_id: str
    schema_version: str
    source_asset_id: str
    stages: tuple[ProcessingStage, ...]
    acceptance_criteria: tuple[str, ...]
    rights_record_id: str


@dataclass(frozen=True)
class ProcessingRun:
    run_id: str
    plan_id: str
    stage_id: str
    state: StageState
    started_at: str | None = None
    finished_at: str | None = None
    output_asset_ids: tuple[str, ...] = ()
    diagnostic_ref: str | None = None


@dataclass(frozen=True)
class DerivedAsset:
    asset: MediaAsset
    transformation_id: str
    capability_id: str
    parameter_digest: str
    parent_asset_ids: tuple[str, ...]
    validation_record_id: str


@dataclass(frozen=True)
class QualityAssessment:
    assessment_id: str
    asset_id: str
    reference_asset_id: str | None
    outcome: ReviewOutcome
    metrics: Mapping[str, float]
    reviewer_id: str | None
    notes: str = ""


def _nonblank(value: str) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_media_asset(asset: MediaAsset) -> list[str]:
    errors: list[str] = []
    for name in ("asset_id", "storage_ref", "rights_record_id"):
        if not _nonblank(getattr(asset, name)):
            errors.append(f"{name} is required")
    if not _is_sha256(asset.sha256):
        errors.append("sha256 must be a 64-character hexadecimal digest")
    if asset.byte_size <= 0:
        errors.append("byte_size must be positive")
    if not isinstance(asset.media_probe, Mapping) or not asset.media_probe:
        errors.append("media_probe must contain independently probed metadata")
    if asset.parent_asset_id == asset.asset_id:
        errors.append("asset cannot be its own parent")
    return errors


def validate_media_capability(capability: MediaCapability) -> list[str]:
    errors: list[str] = []
    for name in ("capability_id", "operation", "engine_name", "engine_revision", "licence_ref"):
        if not _nonblank(getattr(capability, name)):
            errors.append(f"{name} is required")
    if not capability.input_media_types or not capability.output_media_types:
        errors.append("input and output media types must be declared")
    if capability.evidence_state in {EvidenceState.REJECTED, EvidenceState.DEFERRED}:
        return errors
    return errors


def validate_processing_plan(
    plan: ProcessingPlan,
    *,
    assets: Mapping[str, MediaAsset],
    capabilities: Mapping[str, MediaCapability],
) -> list[str]:
    errors: list[str] = []
    if not _nonblank(plan.plan_id):
        errors.append("plan_id is required")
    if plan.schema_version != "1.0":
        errors.append("schema_version must be '1.0'")
    if not _nonblank(plan.rights_record_id):
        errors.append("rights_record_id is required")
    if plan.source_asset_id not in assets:
        errors.append("source_asset_id is not present in the asset registry")
    elif assets[plan.source_asset_id].rights_record_id != plan.rights_record_id:
        errors.append("plan rights_record_id does not match source asset rights record")
    if not plan.acceptance_criteria:
        errors.append("at least one acceptance criterion is required")

    stage_ids = [stage.stage_id for stage in plan.stages]
    if len(stage_ids) != len(set(stage_ids)):
        errors.append("stage_id values must be unique")
    stage_map = {stage.stage_id: stage for stage in plan.stages}
    producers: dict[str, str] = {}
    for stage in plan.stages:
        for output_id in stage.output_asset_ids:
            if output_id in assets or output_id in producers:
                errors.append(f"stage {stage.stage_id}: duplicate output asset id {output_id!r}")
            producers[output_id] = stage.stage_id

    for stage in plan.stages:
        if not _nonblank(stage.stage_id):
            errors.append("stage_id is required")
        if stage.timeout_seconds <= 0:
            errors.append(f"stage {stage.stage_id}: timeout_seconds must be positive")
        if stage.capability_id not in capabilities:
            errors.append(f"stage {stage.stage_id}: unknown capability_id")
        else:
            cap = capabilities[stage.capability_id]
            if cap.evidence_state not in {EvidenceState.CONTRACT_PASSED, EvidenceState.QUALITY_PASSED, EvidenceState.APPROVED}:
                errors.append(f"stage {stage.stage_id}: capability has not passed contract verification")
        for dependency in stage.depends_on:
            if dependency not in stage_map:
                errors.append(f"stage {stage.stage_id}: unknown dependency {dependency!r}")
            if dependency == stage.stage_id:
                errors.append(f"stage {stage.stage_id}: stage cannot depend on itself")
        for asset_id in stage.input_asset_ids:
            producer = producers.get(asset_id)
            if asset_id not in assets and producer is None:
                errors.append(f"stage {stage.stage_id}: input asset {asset_id!r} is neither registered nor produced by this plan")
            elif producer is not None and producer not in stage.depends_on:
                errors.append(f"stage {stage.stage_id}: producer {producer!r} must be an explicit dependency for input {asset_id!r}")

    # Detect dependency cycles with depth-first traversal.
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(stage_id: str) -> None:
        if stage_id in visiting:
            errors.append("processing stage dependencies contain a cycle")
            return
        if stage_id in visited or stage_id not in stage_map:
            return
        visiting.add(stage_id)
        for dependency in stage_map[stage_id].depends_on:
            visit(dependency)
        visiting.remove(stage_id)
        visited.add(stage_id)

    for stage_id in stage_ids:
        visit(stage_id)
    return errors


def validate_processing_run(run: ProcessingRun, *, plan: ProcessingPlan) -> list[str]:
    errors: list[str] = []
    if run.plan_id != plan.plan_id:
        errors.append("run plan_id does not match processing plan")
    if run.stage_id not in {stage.stage_id for stage in plan.stages}:
        errors.append("run stage_id is not part of processing plan")
    if run.state == StageState.SUCCEEDED and not run.output_asset_ids:
        errors.append("successful run must reference at least one output asset")
    if run.state in {StageState.PENDING, StageState.RUNNING} and run.finished_at:
        errors.append("unfinished run cannot have finished_at")
    return errors


def validate_derived_asset(item: DerivedAsset, *, assets: Mapping[str, MediaAsset]) -> list[str]:
    errors = validate_media_asset(item.asset)
    if not _nonblank(item.transformation_id):
        errors.append("transformation_id is required")
    if not _nonblank(item.capability_id):
        errors.append("capability_id is required")
    if not _is_sha256(item.parameter_digest):
        errors.append("parameter_digest must be a 64-character hexadecimal digest")
    if not item.parent_asset_ids:
        errors.append("derived asset must name at least one parent asset")
    for parent_id in item.parent_asset_ids:
        if parent_id not in assets:
            errors.append(f"unknown parent asset {parent_id!r}")
    if item.asset.parent_asset_id and item.asset.parent_asset_id not in item.parent_asset_ids:
        errors.append("asset.parent_asset_id must be included in parent_asset_ids")
    if not _nonblank(item.validation_record_id):
        errors.append("validation_record_id is required")
    return errors


def validate_quality_assessment(item: QualityAssessment) -> list[str]:
    errors: list[str] = []
    for name in ("assessment_id", "asset_id"):
        if not _nonblank(getattr(item, name)):
            errors.append(f"{name} is required")
    if item.outcome == ReviewOutcome.PASS and not item.reviewer_id:
        errors.append("passing quality assessment requires a human reviewer")
    for name, value in item.metrics.items():
        if not _nonblank(name):
            errors.append("metric names must be non-empty")
        if not isinstance(value, (int, float)):
            errors.append(f"metric {name!r} must be numeric")
    return errors
