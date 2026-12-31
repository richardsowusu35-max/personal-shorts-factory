from psf_eval.engine_contracts import (
    ArtifactRecord, CandidateClip, JobHandle, JobRequest, JobState,
    OutputProfile, SourceAsset, can_transition, submission_blockers,
    validate_artifact_record, validate_candidate_clip, validate_job_handle,
    validate_job_request,
)

GOOD_SHA = "a" * 64


def request(*, permission_verified=True, options=None):
    return JobRequest(
        schema_version="1.0",
        job_id="job-001",
        source=SourceAsset(
            source_id="source-001",
            source_path="/private/runtime/source.mp4",
            sha256=GOOD_SHA,
            byte_size=2048,
            media_type="video/mp4",
            rights_record_id="rights-001",
            permission_verified=permission_verified,
            duration_seconds=120.0,
        ),
        output_profile=OutputProfile(),
        engine_options=options or {},
    )


def test_valid_request_passes_contract_and_rights_gate():
    item = request()
    assert validate_job_request(item) == []
    assert submission_blockers(item) == []


def test_unverified_rights_block_submission():
    assert "source rights permission has not been verified" in submission_blockers(
        request(permission_verified=False)
    )


def test_request_rejects_bad_digest_relative_path_and_secret_options():
    item = request(options={"nested": {"X-Gemini-Key": "do-not-store"}})
    item = JobRequest(
        schema_version=item.schema_version,
        job_id=item.job_id,
        source=SourceAsset(
            source_id=item.source.source_id,
            source_path="source.mp4",
            sha256="bad",
            byte_size=item.source.byte_size,
            media_type=item.source.media_type,
            rights_record_id=item.source.rights_record_id,
            permission_verified=True,
        ),
        output_profile=item.output_profile,
        engine_options=item.engine_options,
    )
    errors = validate_job_request(item)
    assert any("absolute runtime path" in error for error in errors)
    assert any("64-character" in error for error in errors)
    assert any("credential-like keys" in error for error in errors)


def test_job_handle_requires_identity_and_iso_timestamps():
    handle = JobHandle(
        job_id="job-001", engine_name="clippyme", engine_revision="abc123",
        external_job_id="ext-1", state=JobState.QUEUED,
        submitted_at="not-a-date",
    )
    assert "submitted_at must be an ISO-8601 timestamp" in validate_job_handle(handle)


def test_terminal_job_state_cannot_regress_to_running():
    assert can_transition(JobState.RUNNING, JobState.COMPLETED)
    assert not can_transition(JobState.COMPLETED, JobState.RUNNING)
    assert not can_transition(JobState.FAILED, JobState.QUEUED)


def test_candidate_clip_uses_source_timeline_and_valid_score_scale():
    clip = CandidateClip(
        clip_id="clip-1", job_id="job-001", external_job_id="ext-1",
        source_start_seconds=20, source_end_seconds=35,
        artifact_ref="engine://clips/clip-1",
        score=0.8, score_scale="engine-normalized-v1",
    )
    assert validate_candidate_clip(clip, source_duration_seconds=120) == []
    invalid = CandidateClip(
        clip_id=clip.clip_id, job_id=clip.job_id, external_job_id=clip.external_job_id,
        source_start_seconds=20, source_end_seconds=130, artifact_ref=clip.artifact_ref,
    )
    assert "candidate clip ends after the source duration" in validate_candidate_clip(
        invalid, source_duration_seconds=120,
    )


def test_score_requires_a_named_scale():
    clip = CandidateClip(
        clip_id="clip-1", job_id="job-001", external_job_id="ext-1",
        source_start_seconds=0, source_end_seconds=10,
        artifact_ref="engine://clips/clip-1", score=0.7,
    )
    assert "score_scale is required when score is supplied" in validate_candidate_clip(clip)


def test_artifact_requires_absolute_path_digest_and_probe():
    artifact = ArtifactRecord(
        artifact_id="artifact-1", clip_id="clip-1", file_path="relative.mp4",
        sha256="bad", engine_name="clippyme", engine_revision="abc",
        media_probe={},
    )
    errors = validate_artifact_record(artifact)
    assert any("absolute runtime path" in error for error in errors)
    assert any("64-character" in error for error in errors)
    assert any("media_probe" in error for error in errors)
