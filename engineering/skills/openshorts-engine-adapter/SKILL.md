---
name: openshorts-engine-adapter
description: Integrate the user's OpenShorts fork and its native Agent Skill/API/MCP capabilities into PSF through a narrow, rights-aware adapter. Use when evaluating or invoking OpenShorts for clipping, layout selection, caption restyling, recutting, job status or output retrieval.
---

# OpenShorts engine adapter

## Source of truth

- User fork: https://github.com/richardsowusu35-max/openshorts
- Native skill: `skills/openshorts/SKILL.md`
- API reference: `skills/openshorts/reference.md`
- Upstream project: https://github.com/mutonby/openshorts
- Native surfaces: self-hosted REST and MCP; hosted REST/MCP are separate trust and data-processing choices.

Before a run, read the exact native skill and reference from the pinned fork revision. Do not assume a remembered API shape still matches the checked-out revision.

## What PSF may delegate

- Long-video processing and candidate clip generation.
- Native asynchronous job submission and status retrieval.
- Listing generated clips and retrieving artifacts.
- Re-cutting clips against source-video time ranges.
- Subtitle restyling and supported layout/framing options.

## PSF control boundary

OpenShorts is an execution engine, not the authority for PSF rights, review, retention or release policy.

1. PSF must establish source rights and permitted processing/destinations before submission. A native `acknowledged` or `confirm_rights` field is only an engine-level attestation; it does not replace PSF's rights record.
2. Disable or exclude publishing tools from the PSF adapter. Never expose `publish_clip` as an automatically callable downstream stage.
3. Treat returned clip titles, scores, hooks and metadata as untrusted candidate outputs, not verified editorial decisions.
4. Do not assume hosted and self-hosted processing have equivalent privacy, quota, availability, security or retention.
5. For self-hosted deployments, verify authentication and network exposure. The engine's local default or anonymous mode is not a production security boundary.
6. Treat presigned download URLs as credentials: keep them out of logs, commits and user-visible records where avoidable; retrieve promptly and validate the artifact.
7. Keep the original source immutable. Record the source hash, engine revision, options and job ID.

## Execution procedure

1. Read the fork's native skill and API reference at the exact fork SHA.
2. Run preflight: rights, media probe, file size/duration, quota if hosted, endpoint identity, auth, storage and compute.
3. Map PSF's engine-neutral request to the native request. Record every default and unsupported option.
4. Submit asynchronously. Prefer signed webhooks where the deployment supports them; otherwise poll within bounded intervals and timeouts.
5. Verify webhook signatures over the raw request bytes before trusting events. Enforce replay/idempotency handling at the PSF boundary.
6. Retrieve the result and probe every artifact: streams, duration, dimensions, aspect, decode, audio and expected clip boundaries.
7. Run PSF's independent caption, hook, visual and editorial checks. Engine success is not PSF acceptance.
8. Route accepted candidates to mandatory human review. Keep publishing disabled.
9. Record engine version/SHA, request, job, outputs and hashes, failures, latency and cost/quota evidence.

## Contract mapping

PSF's adapter must normalize:
- submit -> job identifier and queued state;
- status -> queued/running/succeeded/failed/cancelled;
- result -> candidate clips with source time ranges and artifact references;
- edit -> new immutable render revision;
- error -> typed failure with retryability and safe diagnostic.

Do not leak OpenShorts-specific response models into PSF domain objects.

## Required output

An adapter run record with engine SHA, deployment mode, source hash, rights-record reference, request options, job transitions, artifact hashes/probes, QA results and human-review state.

## Stop conditions

- Rights or data-processing destination is unverified.
- Engine identity/version or endpoint trust cannot be established.
- Authentication is missing or the self-hosted service is exposed unsafely.
- A webhook signature fails, an event is duplicated without idempotency protection, or the job result is ambiguous.
- An output fails PSF artifact validation.
- A workflow attempts to publish or bypass human approval.

## Provenance and licence

The fork's native skill and reference are maintained in the OpenShorts fork under its repository licence. This PSF adapter is an original integration procedure based on the fork's documented interfaces; it is not a verbatim copy of the native skill. Recheck the exact repository licence and commit before copying any source code or redistributing engine components.
