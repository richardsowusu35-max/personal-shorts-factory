import pytest

from psf_eval.media_contracts import (
    DerivedAsset, EvidenceState, MediaAsset, MediaCapability, ProcessingPlan,
    ProcessingRun, ProcessingStage, QualityAssessment, ReviewOutcome, StageState,
    validate_derived_asset, validate_media_asset, validate_media_capability,
    validate_processing_plan, validate_processing_run, validate_quality_assessment,
)

SHA = "b" * 64


def asset(asset_id="source", parent=None):
    return MediaAsset(asset_id, "store://media/" + asset_id, SHA, 4096,
                      {"codec": "h264", "width": 1920, "height": 1080},
                      "rights-001", parent_asset_id=parent)


def capability(state=EvidenceState.APPROVED):
    return MediaCapability("cap-edit", "clip", "engine-x", "rev-1", state,
                           ("video/mp4",), ("video/mp4",), "MIT")


def plan(stages=None):
    return ProcessingPlan("plan-1", "1.0", "source",
                          tuple(stages if stages is not None else [
                              ProcessingStage("clip", "cap-edit", ("source",), output_asset_ids=("clip-output",))
                          ]),
                          ("output decodes", "human review"), "rights-001")


def test_media_asset_requires_digest_size_probe_and_rights():
    item = asset()
    assert validate_media_asset(item) == []
    bad = MediaAsset("x", "store://x", "bad", 0, {}, "", parent_asset_id="x")
    errors = validate_media_asset(bad)
    assert any("sha256" in e for e in errors)
    assert any("byte_size" in e for e in errors)
    assert any("media_probe" in e for e in errors)
    assert any("rights_record_id" in e for e in errors)
    assert any("own parent" in e for e in errors)


def test_capability_requires_declared_interfaces_and_provenance():
    assert validate_media_capability(capability()) == []
    bad = MediaCapability("", "", "", "", EvidenceState.RESEARCHED, (), (), "")
    assert len(validate_media_capability(bad)) >= 6


def test_plan_accepts_verified_capability_and_registered_source():
    current = plan([ProcessingStage("clip", "cap-edit", ("source",), output_asset_ids=("clip-output",)),\n                    ProcessingStage("master", "cap-edit", ("clip-output",), depends_on=("clip",), output_asset_ids=("master-output",))])\n    assert validate_processing_plan(current, assets={"source": asset()},\n                                    capabilities={"cap-edit": capability()}) == []


def test_plan_rejects_unverified_capability_and_rights_mismatch():
    errors = validate_processing_plan(
        plan(), assets={"source": asset()}, capabilities={"cap-edit": capability(EvidenceState.RESEARCHED)}
    )
    assert any("not match" in e for e in errors) is False
    assert any("not passed contract verification" in e for e in errors)
    wrong_rights = MediaAsset("source", "store://media/source", SHA, 4096,
                              {"codec": "h264"}, "other-rights")
    errors = validate_processing_plan(plan(), assets={"source": wrong_rights},
                                       capabilities={"cap-edit": capability()})
    assert any("does not match" in e for e in errors)


def test_plan_detects_unknown_stage_dependencies_and_cycles():
    stages = [
        ProcessingStage("a", "cap-edit", ("source",), depends_on=("b",)),
        ProcessingStage("b", "cap-edit", ("source",), depends_on=("a",)),
        ProcessingStage("c", "missing", ("source",), depends_on=("not-found",)),
    ]
    errors = validate_processing_plan(plan(stages), assets={"source": asset()},
                                      capabilities={"cap-edit": capability()})
    assert any("cycle" in e for e in errors)
    assert any("unknown dependency" in e for e in errors)
    assert any("unknown capability" in e for e in errors)\n\n\ndef test_plan_requires_dependency_for_consumed_stage_output():\n    stages = [ProcessingStage("clip", "cap-edit", ("source",), output_asset_ids=("clip-output",)),\n              ProcessingStage("master", "cap-edit", ("clip-output",))]\n    errors = validate_processing_plan(plan(stages), assets={"source": asset()},\n                                      capabilities={"cap-edit": capability()})\n    assert any("must be an explicit dependency" in e for e in errors)


def test_run_success_requires_output_and_must_belong_to_plan():
    current = plan()
    run = ProcessingRun("run-1", "plan-1", "clip", StageState.SUCCEEDED)
    assert "successful run must reference at least one output asset" in validate_processing_run(run, plan=current)
    wrong = ProcessingRun("run-2", "other-plan", "unknown", StageState.RUNNING,
                          finished_at="2026-01-01T00:00:00Z")
    errors = validate_processing_run(wrong, plan=current)
    assert any("plan_id" in e for e in errors)
    assert any("stage_id" in e for e in errors)
    assert any("finished_at" in e for e in errors)


def test_derived_asset_requires_parent_lineage_and_validation_record():
    child = asset("child", parent="source")
    item = DerivedAsset(child, "transform-1", "cap-edit", SHA, ("source",), "qa-1")
    assert validate_derived_asset(item, assets={"source": asset()}) == []
    broken = DerivedAsset(child, "", "", "bad", ("missing",), "")
    errors = validate_derived_asset(broken, assets={"source": asset()})
    assert any("unknown parent" in e for e in errors)
    assert any("parameter_digest" in e for e in errors)
    assert any("validation_record_id" in e for e in errors)


def test_pass_assessment_requires_human_reviewer_and_numeric_metrics():
    assessment = QualityAssessment("qa-1", "child", "source", ReviewOutcome.PASS,
                                   {"vmaf": 94.2}, None)
    assert "passing quality assessment requires a human reviewer" in validate_quality_assessment(assessment)
    approved = QualityAssessment("qa-2", "child", "source", ReviewOutcome.PASS,
                                 {"vmaf": 94.2}, "reviewer-1")
    assert validate_quality_assessment(approved) == []
