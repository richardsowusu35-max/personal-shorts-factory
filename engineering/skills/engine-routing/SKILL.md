---
name: engine-routing
description: Plan and route media assets through compatible specialist engines using measured defects, creative intent, provenance and quality gates.
---

# Engine Routing

## Mission

Select and coordinate the smallest compatible set of media capabilities that can meet creative and technical requirements. The router is a planner, not an engine and cannot bypass rights or review.

## Trigger

Use when a workflow may combine clipping, restoration, upscaling, motion processing, animation, generative transformation, compositing or mastering.

## Required inputs

- Rights-cleared source or authored project and immutable hash.
- Source media probe and asset lineage.
- Creative brief, target platform, aspect ratio, delivery resolution and frame rate.
- Defect map and representative samples.
- Capability registry with exact versions and evidence states.
- Hardware, storage, runtime and budget constraints.
- Acceptance criteria and human-review requirements.

## Procedure

1. Establish permission for each planned edit, model transformation and destination. Stop if unclear.
2. Probe container, streams, codec, dimensions, frame rate, pixel format, bit depth, colour primaries/transfer/matrix, HDR metadata, audio, duration and integrity.
3. Distinguish faithful editorial clipping from restoration, stylization, animation or generative creation. Do not silently change intent.
4. Map measured/observed defects and label uncertain diagnoses.
5. Filter candidates by evidence state, format compatibility, version, licence, model provenance, security, hardware and resource budget.
6. Construct a directed acyclic graph. Each stage declares input asset IDs, output contract, parameters, dependencies, bypass reason, timeout, retry policy and acceptance tests.
7. Keep the original immutable and create an unprocessed/minimally processed comparison.
8. Pilot a representative segment including faces, text, fine texture, movement, transitions, shadows and audio.
9. Execute in isolation with bounded jobs, safe paths, restricted network access and resource limits.
10. Validate each stage: probe/decode, metadata, temporal consistency, hashes, lineage and semantic fidelity.
11. Require human review for editorial quality, identity-sensitive restoration, generative transformations, animation consistency and visible artifacts.
12. Record selected route, rejected alternatives, versions, models, parameters, costs, failures and evidence.

## Routing principles

- Clean HD footage may bypass restoration.
- 4K/8K are resolution profiles, not quality scores.
- Upscaling does not recover proven original detail without a high-resolution reference.
- Stabilization, interpolation and denoising are conditional transformations.
- Animation is not a default post-processing step; it may be a separate authored production path.
- Generative stylization must be explicit in the approved brief.
- A stage that damages quality must be bypassed or rolled back.
- Every engine returns candidate assets; PSF alone validates and promotes them.
- No adapter may publish content or grant itself rights authorization.

## Required output

A versioned ProcessingPlan and execution manifest containing source/rights references; stage graph and capability IDs; input/output assets; engine/model/checkpoint versions and hashes; parameters, hardware and resource estimates; acceptance criteria and measured results; bypass/rejection reasons; human-review status.

## Stop conditions

Stop on unclear rights, missing provenance, unsupported formats, unknown model terms, path/credential security issues, resource-budget breach, unvalidated stage output, unacceptable semantic changes, failed decode or missing human approval.


## Multi-engine cooperation

Read [ADR-003](../../docs/architecture/ADR-003-cooperative-media-production-system.md) and load engine-cooperation when more than one engine is involved. Route one primary clipper per editorial task; use restoration, interpolation, animation and generative workers only as explicit optional stages. Verify each graph edge's codec, geometry, timing, colour/HDR, audio, API, rights and security compatibility before execution. Do not assume MP4-to-MP4 means interoperable.
