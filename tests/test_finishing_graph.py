import pytest

from psf_eval.finishing_graph import (
    DefectClass, DefectObservation, FinishingOperation, FinishingRequest,
    build_finishing_graph,
)
from psf_eval.media_contracts import EvidenceState, MediaCapability


SOURCE_HASH = "a" * 64


def capability(operation, state=EvidenceState.APPROVED, capability_id=None):
    return MediaCapability(
        capability_id=capability_id or f"cap-{operation.value}",
        operation=operation.value,
        engine_name="test-worker",
        engine_revision="1.0",
        evidence_state=state,
        input_media_types=("video/mp4",),
        output_media_types=("video/mp4",),
        licence_ref="licence:reviewed",
    )


def request(defects=(), **overrides):
    values = dict(plan_id="plan-001", source_asset_id="source-001",
        source_sha256=SOURCE_HASH, rights_record_id="rights-001",
        target_profile_id="vertical-ultra-pro-v1", defects=tuple(defects))
    values.update(overrides)
    return FinishingRequest(**values)


def test_clean_source_gets_no_unnecessary_processing():
    result = build_finishing_graph(request(), source_rights_record_id="rights-001",
        capabilities={}, capability_operation_map={})
    assert result.graph is not None
    assert result.graph.nodes == ()
    assert len(result.graph.bypassed) == len(FinishingOperation)


def test_confirmed_noise_and_shake_build_minimal_ordered_graph():
    defects = (
        DefectObservation(DefectClass.VISIBLE_NOISE, .98, True, ("frame:00:12",)),
        DefectObservation(DefectClass.CAMERA_SHAKE, .95, True, ("frame:00:18",)),
    )
    operations = (FinishingOperation.STABILIZE, FinishingOperation.DENOISE)
    caps = {f"cap-{op.value}": capability(op) for op in operations}
    result = build_finishing_graph(request(defects), source_rights_record_id="rights-001",
        capabilities=caps, capability_operation_map={op: f"cap-{op.value}" for op in operations})
    assert result.graph is not None
    assert [n.operation for n in result.graph.nodes] == list(operations)
    assert result.graph.nodes[0].input_asset_id == "source-001"
    assert result.graph.nodes[1].depends_on == (result.graph.nodes[0].node_id,)


def test_unconfirmed_defect_is_bypassed_not_processed():
    defect = DefectObservation(DefectClass.VISIBLE_NOISE, .4, False, ("frame:1",))
    result = build_finishing_graph(request((defect,)), source_rights_record_id="rights-001",
        capabilities={}, capability_operation_map={})
    assert result.graph.nodes == ()
    assert FinishingOperation.DENOISE in result.graph.bypassed


def test_confirmed_defect_requires_evidence_reference():
    defect = DefectObservation(DefectClass.LOW_LIGHT, .99, True, ())
    result = build_finishing_graph(request((defect,)), source_rights_record_id="rights-001",
        capabilities={}, capability_operation_map={})
    assert result.graph is None
    assert "evidence references" in " ".join(result.blockers)


def test_unverified_capability_cannot_be_scheduled():
    defect = DefectObservation(DefectClass.AUDIO_NOISE, .99, True, ("audio:sample-2",))
    op = FinishingOperation.AUDIO_DENOISE
    cap = capability(op, EvidenceState.RESEARCHED)
    result = build_finishing_graph(request((defect,)), source_rights_record_id="rights-001",
        capabilities={cap.capability_id: cap}, capability_operation_map={op: cap.capability_id})
    assert result.graph is None
    assert "not verified" in " ".join(result.blockers)


def test_capability_operation_mismatch_is_rejected():
    defect = DefectObservation(DefectClass.LOW_LIGHT, .99, True, ("frame:3",))
    wrong = capability(FinishingOperation.COLOUR_CORRECTION, capability_id="wrong")
    result = build_finishing_graph(request((defect,)), source_rights_record_id="rights-001",
        capabilities={"wrong": wrong},
        capability_operation_map={FinishingOperation.EXPOSURE_CORRECTION: "wrong"})
    assert result.graph is None
    assert "does not match" in " ".join(result.blockers)


def test_rights_mismatch_and_bad_hash_stop_planning():
    result = build_finishing_graph(request(source_sha256="bad"), source_rights_record_id="rights-other",
        capabilities={}, capability_operation_map={})
    assert result.graph is None
    assert len(result.blockers) >= 2


def test_explicit_operator_rejection_is_preserved():
    defect = DefectObservation(DefectClass.SOFT_DETAIL, .99, True, ("frame:8",))
    result = build_finishing_graph(request((defect,),
        rejected_operations=(FinishingOperation.DETAIL_RESTORATION,)),
        source_rights_record_id="rights-001", capabilities={}, capability_operation_map={})
    assert result.graph is not None
    assert result.graph.nodes == ()
    assert FinishingOperation.DETAIL_RESTORATION in result.graph.rejected


def test_graph_digest_is_deterministic():
    defect = DefectObservation(DefectClass.LOW_LIGHT, .99, True, ("frame:4",))
    op = FinishingOperation.EXPOSURE_CORRECTION
    cap = capability(op)
    args = dict(source_rights_record_id="rights-001",
        capabilities={cap.capability_id: cap}, capability_operation_map={op: cap.capability_id})
    first = build_finishing_graph(request((defect,)), **args).graph
    second = build_finishing_graph(request((defect,)), **args).graph
    assert first.graph_digest == second.graph_digest
