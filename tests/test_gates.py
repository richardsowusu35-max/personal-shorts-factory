from psf_eval.gates import evaluate_publication

def test_publication_is_blocked_by_default():
    result = evaluate_publication(rights_verified=False, rights_cover_destination=False,
        clip_approved=False, platform_authorized=False, public_publishing_enabled=False)
    assert not result.allowed
    assert len(result.reasons) == 5

def test_publication_requires_every_gate():
    result = evaluate_publication(rights_verified=True, rights_cover_destination=True,
        clip_approved=True, platform_authorized=True, public_publishing_enabled=False)
    assert not result.allowed
    assert "public publishing is disabled by policy" in result.reasons

def test_publication_allowed_only_when_all_gates_pass():
    result = evaluate_publication(rights_verified=True, rights_cover_destination=True,
        clip_approved=True, platform_authorized=True, public_publishing_enabled=True)
    assert result.allowed
    assert result.reasons == ()
