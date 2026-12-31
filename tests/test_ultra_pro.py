import pytest

from psf_eval.ultra_pro import (
    DefectSeverity, DimensionEvidence, GateStatus, QualityDefect,
    QualityDimension, UltraProAssessment, UltraProProfile, evaluate_ultra_pro,
)


def profile(**overrides):
    values = dict(profile_id="vertical-ultra-pro-v1", target_width=1080,
        target_height=1920, target_aspect_ratio="9:16", minimum_fps=24,
        maximum_fps=60)
    values.update(overrides)
    return UltraProProfile(**values)


def assessment(**overrides):
    dimensions = tuple(DimensionEvidence(d, 96, True, (f"report:{d.value}",))
        for d in QualityDimension)
    values = dict(asset_id="clip-001", profile_id="vertical-ultra-pro-v1",
        dimensions=dimensions, defects=(), full_decode_verified=True,
        source_fidelity_confirmed=True, word_sync_verified=True,
        human_reviewed=True, reviewer_id="editor-01")
    values.update(overrides)
    return UltraProAssessment(**values)


def test_complete_verified_assessment_passes():
    result = evaluate_ultra_pro(assessment(), profile())
    assert result.status is GateStatus.PASS
    assert result.minimum_score == 96
    assert result.reasons == ()


def test_missing_dimension_cannot_pass():
    a = assessment(dimensions=assessment().dimensions[:-1])
    result = evaluate_ultra_pro(a, profile())
    assert result.status is GateStatus.REVIEW_REQUIRED
    assert result.missing_dimensions


def test_high_average_cannot_override_low_dimension():
    dimensions = list(assessment().dimensions)
    dimensions[0] = DimensionEvidence(dimensions[0].dimension, 70, True, ("report:x",))
    result = evaluate_ultra_pro(assessment(dimensions=tuple(dimensions)), profile())
    assert result.status is GateStatus.REVIEW_REQUIRED
    assert "below" in " ".join(result.reasons)


def test_major_defect_blocks_acceptance():
    defect = QualityDefect("caption-obscures-face", DefectSeverity.MAJOR,
        "Caption overlaps the speaker's face", 12.4)
    result = evaluate_ultra_pro(assessment(defects=(defect,)), profile())
    assert result.status is GateStatus.REVIEW_REQUIRED
    assert "major defects" in " ".join(result.reasons)


def test_blocker_is_hard_failure():
    defect = QualityDefect("corrupt-decode", DefectSeverity.BLOCKER,
        "Output cannot be decoded")
    result = evaluate_ultra_pro(assessment(defects=(defect,)), profile())
    assert result.status is GateStatus.FAIL


@pytest.mark.parametrize("changes", [
    {"full_decode_verified": False},
    {"source_fidelity_confirmed": False},
    {"word_sync_verified": False},
    {"human_reviewed": False},
    {"reviewer_id": ""},
])
def test_missing_release_evidence_never_passes(changes):
    result = evaluate_ultra_pro(assessment(**changes), profile())
    assert result.status is not GateStatus.PASS


def test_duplicate_dimension_and_unverified_evidence_rejected():
    a = assessment(dimensions=assessment().dimensions + (assessment().dimensions[0],))
    result = evaluate_ultra_pro(a, profile())
    assert result.status is GateStatus.REVIEW_REQUIRED
    assert "duplicate" in " ".join(result.reasons)


def test_minor_defect_is_recorded_but_does_not_automatically_fail():
    defect = QualityDefect("minor-grain", DefectSeverity.MINOR, "Subtle visible grain", 2.0)
    result = evaluate_ultra_pro(assessment(defects=(defect,)), profile())
    assert result.status is GateStatus.PASS

def test_profile_rejects_invalid_threshold_and_frame_rate():
    with pytest.raises(ValueError, match="minimum_dimension_score"):
        profile(minimum_dimension_score=-1)
    with pytest.raises(ValueError, match="frame-rate"):
        profile(minimum_fps=60, maximum_fps=24)


def test_assessment_must_match_selected_profile():
    result = evaluate_ultra_pro(assessment(profile_id="another-profile"), profile())
    assert result.status is GateStatus.REVIEW_REQUIRED
    assert "profile does not match" in " ".join(result.reasons)
