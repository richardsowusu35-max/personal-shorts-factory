"""Defect-driven, provenance-aware Ultra Pro finishing graph planner.

Planning only: this module never invokes an engine or claims a quality improvement.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import hashlib
import json
import re
from typing import Mapping, Sequence

from .media_contracts import EvidenceState, MediaCapability


class DefectClass(str, Enum):
    LOW_LIGHT = "low_light"
    COLOUR_CAST = "colour_cast"
    VISIBLE_NOISE = "visible_noise"
    CAMERA_SHAKE = "camera_shake"
    SOFT_DETAIL = "soft_detail"
    AUDIO_NOISE = "audio_noise"
    INCONSISTENT_DIALOGUE = "inconsistent_dialogue"
    CAPTION_TIMING = "caption_timing"
    CAPTION_READABILITY = "caption_readability"
    CROP_COMPOSITION = "crop_composition"


class FinishingOperation(str, Enum):
    EXPOSURE_CORRECTION = "exposure_correction"
    COLOUR_CORRECTION = "colour_correction"
    DENOISE = "denoise"
    STABILIZE = "stabilize"
    DETAIL_RESTORATION = "detail_restoration"
    AUDIO_DENOISE = "audio_denoise"
    DIALOGUE_LEVEL = "dialogue_level"
    CAPTION_REALIGN = "caption_realign"
    CAPTION_DESIGN = "caption_design"
    SMART_REFRAME = "smart_reframe"


@dataclass(frozen=True)
class DefectObservation:
    defect: DefectClass
    confidence: float
    confirmed: bool
    evidence_refs: tuple[str, ...]
    notes: str = ""


@dataclass(frozen=True)
class FinishingRequest:
    plan_id: str
    source_asset_id: str
    source_sha256: str
    rights_record_id: str
    target_profile_id: str
    defects: tuple[DefectObservation, ...]
    creative_requirements: tuple[str, ...] = ()
    rejected_operations: tuple[FinishingOperation, ...] = ()


@dataclass(frozen=True)
class FinishingNode:
    node_id: str
    operation: FinishingOperation
    capability_id: str
    depends_on: tuple[str, ...]
    input_asset_id: str
    output_asset_id: str
    parameter_digest: str


@dataclass(frozen=True)
class FinishingGraph:
    plan_id: str
    source_asset_id: str
    source_sha256: str
    rights_record_id: str
    target_profile_id: str
    nodes: tuple[FinishingNode, ...]
    bypassed: tuple[FinishingOperation, ...]
    rejected: tuple[FinishingOperation, ...]
    evidence_refs: tuple[str, ...]
    graph_digest: str


@dataclass(frozen=True)
class FinishingPlanResult:
    graph: FinishingGraph | None
    blockers: tuple[str, ...]
    warnings: tuple[str, ...]


# Ordering is conservative: stabilize before crop/reframe; denoise before
# restrained detail restoration. Independent audio/caption operations follow
# the picture path in this initial sequential worker graph.
_ORDER = (
    FinishingOperation.EXPOSURE_CORRECTION,
    FinishingOperation.COLOUR_CORRECTION,
    FinishingOperation.STABILIZE,
    FinishingOperation.DENOISE,
    FinishingOperation.DETAIL_RESTORATION,
    FinishingOperation.SMART_REFRAME,
    FinishingOperation.AUDIO_DENOISE,
    FinishingOperation.DIALOGUE_LEVEL,
    FinishingOperation.CAPTION_REALIGN,
    FinishingOperation.CAPTION_DESIGN,
)
_DEFECT_OPERATIONS = {
    DefectClass.LOW_LIGHT: FinishingOperation.EXPOSURE_CORRECTION,
    DefectClass.COLOUR_CAST: FinishingOperation.COLOUR_CORRECTION,
    DefectClass.VISIBLE_NOISE: FinishingOperation.DENOISE,
    DefectClass.CAMERA_SHAKE: FinishingOperation.STABILIZE,
    DefectClass.SOFT_DETAIL: FinishingOperation.DETAIL_RESTORATION,
    DefectClass.AUDIO_NOISE: FinishingOperation.AUDIO_DENOISE,
    DefectClass.INCONSISTENT_DIALOGUE: FinishingOperation.DIALOGUE_LEVEL,
    DefectClass.CAPTION_TIMING: FinishingOperation.CAPTION_REALIGN,
    DefectClass.CAPTION_READABILITY: FinishingOperation.CAPTION_DESIGN,
    DefectClass.CROP_COMPOSITION: FinishingOperation.SMART_REFRAME,
}


def _digest(value: object) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def build_finishing_graph(
    request: FinishingRequest,
    *,
    source_rights_record_id: str,
    capabilities: Mapping[str, MediaCapability],
    capability_operation_map: Mapping[FinishingOperation, str],
    confidence_threshold: float = 0.8,
) -> FinishingPlanResult:
    """Create the smallest graph justified by confirmed defects and approved workers."""
    blockers: list[str] = []
    warnings: list[str] = []
    if not request.plan_id.strip() or not request.source_asset_id.strip():
        blockers.append("plan_id and source_asset_id are required")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", request.source_sha256):
        blockers.append("source_sha256 must be a 64-character hexadecimal digest")
    if not request.rights_record_id.strip() or request.rights_record_id != source_rights_record_id:
        blockers.append("request rights record must match the registered source rights record")
    if not request.target_profile_id.strip():
        blockers.append("target_profile_id is required")
    if not 0 <= confidence_threshold <= 1:
        blockers.append("confidence_threshold must be between 0 and 1")
    if blockers:
        return FinishingPlanResult(None, tuple(blockers), ())

    selected: set[FinishingOperation] = set()
    bypassed: set[FinishingOperation] = set()
    evidence: set[str] = set()
    for observation in request.defects:
        if not 0 <= observation.confidence <= 1:
            blockers.append(f"invalid confidence for {observation.defect.value}")
            continue
        operation = _DEFECT_OPERATIONS[observation.defect]
        if not observation.confirmed or observation.confidence < confidence_threshold:
            bypassed.add(operation)
            warnings.append(f"{operation.value} bypassed: defect is unconfirmed or below confidence threshold")
            continue
        if not observation.evidence_refs:
            blockers.append(f"confirmed defect {observation.defect.value} has no evidence references")
            continue
        selected.add(operation)
        evidence.update(observation.evidence_refs)

    if blockers:
        return FinishingPlanResult(None, tuple(blockers), tuple(warnings))

    selected.difference_update(request.rejected_operations)
    rejected = set(request.rejected_operations)
    for operation in rejected:
        warnings.append(f"{operation.value} explicitly rejected by operator")
    bypassed.update(set(FinishingOperation) - selected - rejected)

    nodes: list[FinishingNode] = []
    previous_node: str | None = None
    previous_asset = request.source_asset_id
    for operation in _ORDER:
        if operation not in selected:
            continue
        capability_id = capability_operation_map.get(operation)
        capability = capabilities.get(capability_id or "")
        if capability is None:
            blockers.append(f"no registered capability for {operation.value}")
            continue
        if capability.operation != operation.value:
            blockers.append(f"capability {capability.capability_id} operation does not match {operation.value}")
            continue
        if capability.evidence_state not in {
            EvidenceState.CONTRACT_PASSED, EvidenceState.QUALITY_PASSED, EvidenceState.APPROVED
        }:
            blockers.append(f"capability {capability.capability_id} is not verified for execution")
            continue
        node_id = f"{request.plan_id}:{operation.value}"
        output_asset = f"{request.plan_id}:asset:{operation.value}"
        parameter_digest = _digest({
            "operation": operation.value,
            "target_profile_id": request.target_profile_id,
            "source_sha256": request.source_sha256.lower(),
        })
        nodes.append(FinishingNode(
            node_id=node_id,
            operation=operation,
            capability_id=capability.capability_id,
            depends_on=(previous_node,) if previous_node else (),
            input_asset_id=previous_asset,
            output_asset_id=output_asset,
            parameter_digest=parameter_digest,
        ))
        previous_node = node_id
        previous_asset = output_asset

    if blockers:
        return FinishingPlanResult(None, tuple(blockers), tuple(warnings))
    graph_payload = {
        "plan_id": request.plan_id,
        "source_asset_id": request.source_asset_id,
        "source_sha256": request.source_sha256.lower(),
        "rights_record_id": request.rights_record_id,
        "target_profile_id": request.target_profile_id,
        "nodes": nodes,
        "bypassed": sorted(x.value for x in bypassed),
        "rejected": sorted(x.value for x in rejected),
        "evidence_refs": sorted(evidence),
    }
    graph = FinishingGraph(
        plan_id=request.plan_id,
        source_asset_id=request.source_asset_id,
        source_sha256=request.source_sha256.lower(),
        rights_record_id=request.rights_record_id,
        target_profile_id=request.target_profile_id,
        nodes=tuple(nodes),
        bypassed=tuple(sorted(bypassed, key=lambda x: x.value)),
        rejected=tuple(sorted(rejected, key=lambda x: x.value)),
        evidence_refs=tuple(sorted(evidence)),
        graph_digest=_digest(graph_payload),
    )
    return FinishingPlanResult(graph, (), tuple(warnings))
