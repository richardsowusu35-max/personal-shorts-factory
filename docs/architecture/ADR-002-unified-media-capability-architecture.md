# ADR-002: Unified Media Capability Architecture

**Status:** Accepted as architecture direction; implementation and engine adoption remain gated.
**Date:** 2026-12-31

## Context

PSF has separate research and skills for short-form editing, restoration, motion, colour, captions and quality evaluation. Separate skills do not yet constitute an executable cooperating system. We need one architecture that routes an authorized source through only the operations justified by its defects and creative brief.

The system must support live-action and authorized film material; HD, 4K and 8K source/delivery profiles; restoration; motion processing; 2D/3D animation; generative stylization; captions, sound, compositing, colour, editing and mastering.

## Decision

PSF is the **control plane and media provenance authority**. External engines are replaceable specialist workers. They do not become the system of record and cannot bypass rights, validation or human review.

### Logical layers

1. Rights-aware intake: source identity, permission scope, hashes, technical probe and immutable original.
2. Media asset registry: versioned source and derived assets, lineage, metadata, storage references and checksums.
3. Capability registry: engine operations, supported inputs/outputs, constraints, versions, licences, hardware and evidence status.
4. Workflow planner/router: maps intent and measured defects to a directed acyclic processing graph; skips unnecessary stages.
5. Specialist execution adapters: submit, monitor, cancel and retrieve work through engine-neutral contracts.
6. Normalization and provenance: converts engine-specific outputs into PSF records.
7. Independent validation: technical, temporal, visual, audio, rights and editorial checks.
8. Human review and release: per-asset approval; public publishing remains separately disabled unless explicitly authorized.

### Capability families

| Family | Representative candidates | Responsibility | Adoption status |
|---|---|---|---|
| Short-form editorial | OpenShorts, ClippyMe, AI-Youtube-Shorts-Generator | Transcription, moments, clipping, reframing, captions, edit assembly | Research/adapters; no end-to-end integration proven |
| Image/video restoration | Real-ESRGAN, BasicSR, Video2X, VRT, ProPainter | Defect-specific restoration and spatial enhancement | Candidate research |
| Motion | RIFE, FILM, Gyroflow | Interpolation, stabilization and motion correction | Candidate research |
| 2D animation | OpenToonz | Drawing, cutout/rigging, scene/timeline and rendering | Candidate |
| 3D animation/VFX | Blender | Modeling, rigging, simulation, animation, rendering, compositing and tracking | Candidate |
| Generative workflows | ComfyUI plus individually reviewed models/nodes | Graph-based image/video generation and stylization | Candidate; GPL-3.0 core and model/node licences require review |
| Media mastering | FFmpeg and probe tools | Decode, encode, mux, colour/audio transforms and validation | Existing tooling; exact runtime support must be tested |
| Quality evaluation | PSF evaluators and human review | Fidelity, temporal consistency, perceptual and editorial acceptance | PSF-owned control layer |

These are capability candidates, not approved dependencies. Code, plugins, models, checkpoints, datasets and generated outputs have separate provenance/licence considerations.

## Routing rules

1. Probe the original and retain it unchanged.
2. Establish creative intent and destination constraints.
3. Diagnose actual defects and identify uncertainty.
4. Select the smallest processing graph that can address measured needs.
5. Test a representative short segment first.
6. Record exact tool/model versions, parameters, hardware, runtime and lineage.
7. Compare against a matched unprocessed or minimally processed control.
8. Reject stages causing unacceptable semantic, temporal, colour, audio or compression damage.
9. Validate the final encode independently and require human review.

No stage is mandatory merely because it exists. Clean HD footage can bypass restoration. Upscaling to 8K is not proof of genuine 8K detail. Frame interpolation can introduce artifacts. Generative stylization is a distinct creative transformation, not neutral restoration.

## Engine-neutral asset and job boundaries

The current job contract is a starting point. Add versioned contracts for:

- MediaAsset: immutable ID, URI/path reference, content hash, media probe, rights reference, parent asset and provenance.
- MediaCapability: capability ID, operation, input/output constraints, engine/version, licence metadata, resource constraints and verification status.
- ProcessingPlan: ordered stages, dependencies, parameters, bypass reasons and acceptance criteria.
- ProcessingRun: plan ID, job ID, stage state, timing, resource use, logs reference and failure classification.
- DerivedAsset: parent asset, transformation lineage, output hash, probe and validation record.
- QualityAssessment: metric values, reference/control identity, sample locations, reviewer notes and pass/fail decision.

Media bytes must not be embedded in JSON contracts. Use controlled storage references and content hashes.

## 8K and animation policy

- Treat HD/4K/8K as resolution profiles, not quality grades.
- Preserve source frame rate, aspect ratio, pixel aspect ratio, bit depth, chroma subsampling, transfer characteristics, primaries, matrix and HDR metadata where relevant.
- A resolution increase must have a stated reason and measured comparison.
- Never claim recovered detail without ground-truth evidence.
- Animation workflows track scene/project assets, frame rate, render settings, model/checkpoint provenance, compositing and audio synchronization.
- Generative outputs record model/version, prompt/workflow references, seeds where available, input assets and rights/usage terms.

## Security and rights

- Process only media with permission covering intended transformations and destinations.
- Never infer rights from a public URL or a platform's ability to download.
- Keep credentials and private media out of Git and public logs.
- Isolate engines, restrict network exposure and validate returned paths/artifacts.
- Do not expose engine publishing through PSF adapters.
- Require human approval before public distribution.

## Consequences

Benefits: engines can be swapped; processing is defect-driven; provenance is preserved; quality can be compared; animation and live-action share a control plane without forcing identical pipelines.

Costs: adapters, storage lineage, model/licence review, hardware scheduling and independent evaluation add work. Some tools are desktop-first or GPU-intensive.

## Acceptance gates

No candidate is production-approved until it has an exact revision/licence inventory, dependency/model/data-flow review, isolated execution, adapter/failure tests, authorized fixture test, independent output validation and human review, resource/repeatability/recovery measurements, and rollback documentation.

## Research references

- https://github.com/mutonby/openshorts
- https://github.com/fralapo/clippyme
- https://github.com/richardsowusu35-max/AI-Youtube-Shorts-Generator
- https://github.com/xinntao/Real-ESRGAN
- https://github.com/XPixelGroup/BasicSR
- https://github.com/k4yt3x/video2x
- https://github.com/hzwer/ECCV2022-RIFE
- https://github.com/opentoonz/opentoonz
- https://github.com/blender/blender
- https://github.com/Comfy-Org/ComfyUI
- https://github.com/FFmpeg/FFmpeg

Links are research starting points; they do not establish current compatibility, full dependency licensing or adoption.


## Initial contract implementation

The initial metadata contracts are implemented in `src/psf_eval/media_contracts.py` and tested in `tests/test_media_contracts.py`. They validate asset hashes/probes/rights references, capability evidence status, declared output lineage, explicit stage dependencies, dependency cycles, run/output state and human review for passing quality assessments. The contracts do not yet execute media processing or persist a registry.
