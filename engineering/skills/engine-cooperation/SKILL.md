---
name: engine-cooperation
description: Design and verify cooperation among PSF's editorial forks, restoration engines, animation systems, motion tools and mastering workers through typed assets and gated processing graphs.
---

# Engine Cooperation

## Mission
Make specialist media engines cooperate without turning PSF into a monolith or chaining redundant pipelines. PSF owns orchestration, rights, provenance, independent validation and release decisions.

## Trigger
Use when adding an engine, connecting two processing stages, planning a mixed live-action/animation production, or selecting HD/4K/8K/restoration/motion/creative workflows.

## Inputs
- Rights-cleared source or authored project; immutable hash and rights record.
- Media probe, creative brief, target delivery profile and defect map.
- Capability registry entries with exact engine/model revisions, licence/security status and evidence state.
- Adapter contract, processing graph, hardware/resource limits and acceptance criteria.

## Procedure
1. Read ADR-002 and ADR-003, current capability registry and relevant engine adapter skills.
2. Define the production intent: editorial clipping, faithful restoration, motion correction, authored animation, generative transformation or mastering. Do not conflate them.
3. Assign each fork one role. OpenShorts is the primary editorial candidate; ClippyMe is a secondary worker/reliability reference; AI-Youtube-Shorts-Generator is an algorithm benchmark unless a distinct capability is proven.
4. Select one primary clip-generation worker per task. Use another only as a controlled challenger or for a separately declared operation. Avoid duplicate ASR, double cropping, repeated caption burn-in and unnecessary lossy re-encoding.
5. Build a DAG of capability stages with explicit inputs, outputs, dependencies, bypass reasons, parameters, timeouts, retries and acceptance criteria.
6. Validate each edge between workers: container/codec, geometry, timing/time base, VFR, colour/HDR, audio, filesystem, API schema, security and rights.
7. Use a fake worker for deterministic adapter/graph tests before connecting a real engine.
8. Preserve immutable originals and all accepted intermediates. Every output has parent IDs, hashes, engine/model revision, parameters and validation.
9. Route restoration by measured defect. Compare one model at a time against the same untouched baseline; do not stack super-resolution models by default.
10. Route animation as its own authored branch: storyboard/animatic, shot assets, scene/model provenance, preview render, temporal review and mastering. A live-action project can consume animation shots as separate assets.
11. Treat HD/4K/8K as output geometry profiles. An upscale is not proof of recovered detail. Verify frame geometry, pixel format, bit depth, chroma, colour and temporal stability.
12. Route interpolation and stabilization only when justified; track frame/time mapping and crop loss.
13. Require independent probe/decode/visual/audio QA after every stage that changes media.
14. Keep all worker publishing operations disabled. Require human approval for editorial, generative, rights-sensitive and final release decisions.
15. Record why each worker was selected or bypassed, plus resource use, failure/recovery and quality outcomes.

## Required output
A versioned ProcessingPlan DAG, compatibility report for every engine edge, capability evidence states, immutable artifact lineage, QA results, resource measurements, human review and explicit bypass/rejection reasons.

## Stop conditions
Stop if rights, revision, licence/model terms or endpoint trust are unclear; if media contracts do not match; if a stage overwrites a protected artifact; if retries are unsafe; if compute/storage budgets are exceeded; or if an output fails independent QA.


## Shared media interchange contract

Use `psf_eval.engine_interop` for normalized media profiles, worker input requirements, hand-off compatibility checks and the specialist-stage adapter protocol. Obtain media facts from independent probing. Reject unknown required colour/HDR or audio metadata instead of guessing. A fake adapter may validate protocol behavior, but never present it as a real engine integration or media-quality test.
