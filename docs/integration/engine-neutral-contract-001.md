# Engine-neutral contract 001

**Status:** implemented as metadata contracts and validators; no engine adapter is connected.

## Purpose

PSF must accept normalized job and artifact data from multiple engines without importing their internal types. The first integration candidate is ClippyMe because the existing interface audit found a local-file multipart upload path. OpenShorts remains a later comparison candidate pending its local-file upload contract.

## Implemented contract

Code location: src/psf_eval/engine_contracts.py

- SourceAsset: local runtime path, SHA-256, byte size, media type, rights-record reference and rights-verification state.
- OutputProfile: target aspect ratio, container, clip count, duration bounds and caption preference.
- JobRequest: schema version, PSF job ID, source, output profile, language and non-secret engine options.
- JobHandle: engine identity/revision, external job ID, normalized state, timestamps, idempotency key and retryability.
- CandidateClip: source-relative time range, artifact reference and optional editorial metadata.
- ArtifactRecord: PSF-controlled local output path, SHA-256, engine provenance, independent media probe and validation errors.
- EngineAdapter: minimal submit/status/candidate protocol.

## Safety and correctness rules

1. Submission blockers fail closed when rights are not verified.
2. Runtime paths must be absolute; no source bytes are stored in contract objects.
3. SHA-256 values must be 64 hexadecimal characters.
4. Credential-like keys are rejected from engine options. Actual secrets belong in runtime secret handling, never manifests.
5. Candidate timestamps are relative to the original source and must be within its known duration.
6. Engine scores require a named scale and are not interpreted as virality probabilities.
7. Terminal states cannot regress to running or queued.
8. Artifact paths, hashes and probe metadata are validated independently of engine claims.
9. No contract field grants human approval or publication authorization.

## Explicit limitations

- These are Python dataclasses and validation functions, not a wire-format schema or HTTP client.
- The adapter protocol is synchronous and deliberately small; transport-specific async/polling remains in engine adapters.
- A permission_verified boolean is only a gate input. It does not prove the underlying rights record is correct.
- Path existence, content hash computation, path containment, FFprobe execution and human review remain separate runtime operations.
- No ClippyMe or OpenShorts calls are made by these tests.

## Test plan

Run python -m pip install -e '.[test]' then pytest -q. Tests cover valid requests, rights blocking, malformed digest/path, credential leakage, job timestamps, terminal state transitions, source-relative clip bounds, score scale and artifact validation.
