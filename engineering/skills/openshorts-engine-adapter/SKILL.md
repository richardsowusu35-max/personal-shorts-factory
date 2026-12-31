---
name: openshorts-engine-adapter
description: Operate the PSF OpenShorts REST adapter against a trusted self-hosted endpoint for authorized local-file clipping, asynchronous status, and normalized candidate clips. Publishing is deliberately unsupported.
---
# OpenShorts Engine Adapter

## Source of truth
- User fork: https://github.com/richardsowusu35-max/openshorts
- Native skill: `skills/openshorts/SKILL.md`
- Native API reference: `skills/openshorts/reference.md`
- PSF adapter: `src/psf_eval/openshorts_adapter.py`

Pin the exact OpenShorts commit and confirm the deployed server matches its documented API.

## Trigger
Use when PSF routes an authorized long-form video to the OpenShorts editorial worker.

## Required inputs
Local source file and immutable hash; explicit operator rights confirmation and evidence reference; trusted self-hosted endpoint (localhost in development, HTTPS remotely); pinned revision, upload cap and timeout.

## Procedure
1. Verify source, configured size limit, endpoint scheme and rights confirmation.
2. Submit multipart local-file upload to `POST /api/process`, with `acknowledged=true`, vertical output and configured clip-duration bounds.
3. Persist returned engine job ID in PSF's durable job journal.
4. Poll `GET /api/status/{job_id}` at bounded intervals; normalize queued/processing/completed/failed states.
5. Normalize candidate titles, source time ranges and artifact references. Treat engine output as untrusted.
6. Secure artifact retrieval, independent FFprobe/decode and quality validation must happen before acceptance; current adapter does not download or promote artifacts.
7. Route candidates to PSF QA and human review.
8. Never publish through this adapter.

## Outputs
Normalized engine job and candidate-clip records; safe diagnostics; engine revision and request provenance.

## Stop conditions
Rights/evidence missing; endpoint untrusted; remote HTTP rather than HTTPS; source too large; invalid response; low-quality confirmation required; job fails/times out; clip timing invalid.

## Security
Credentials stay in runtime secret storage, never source control. Do not log headers, signed URLs or worker logs. Initial execution must use a self-hosted endpoint. Public publishing is intentionally absent.
