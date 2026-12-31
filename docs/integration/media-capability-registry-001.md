# Media Capability Registry 001

**Status:** Candidate inventory; no new engine approved.
**Related decision:** ADR-002.

This registry separates a tool's advertised feature from a capability PSF has actually verified.

## Evidence states

- RESEARCHED — repository/documentation inspected; no PSF execution proven.
- INSTALLED — pinned version installed in an isolated environment.
- EXECUTED — reproducible test completed on an authorized fixture.
- CONTRACT-PASSED — adapter and failure-mode tests passed.
- QUALITY-PASSED — independent technical and human evaluation passed.
- APPROVED — explicitly adopted for a narrow production capability.
- REJECTED / DEFERRED — evidence or constraints do not justify adoption.

A status applies to a specific version, model, configuration and capability.

## Candidate inventory

| Candidate | Capability | PSF status | Main constraints |
|---|---|---|---|
| OpenShorts fork | AI clipping, reframing, captions, editing, async jobs | RESEARCHED | Adapter execution, auth, rights and quality gates |
| ClippyMe fork | Editing pipeline, checkpoints, recovery, output QA | RESEARCHED | Native install, adapter and recovery tests |
| AI-Youtube-Shorts-Generator fork | Highlight algorithm benchmark | RESEARCHED | Human ground truth, context and boundary accuracy |
| Real-ESRGAN | Image/video super-resolution and restoration | RESEARCHED | Model suitability, temporal consistency, hallucination, licence |
| BasicSR | Restoration framework/model research | RESEARCHED | Not a turnkey video pipeline; dependency review |
| Video2X | Video upscaling and interpolation orchestration | RESEARCHED | Hardware/runtime, version behavior, licence and model validation |
| RIFE | Frame interpolation | RESEARCHED | Flicker, warping, motion discontinuity and audio sync |
| FILM | Frame interpolation research implementation | RESEARCHED | Maintenance, reproducibility and deployment suitability |
| Gyroflow | Camera stabilization | RESEARCHED | Requires suitable motion/gyro data or validated estimation |
| VRT / ProPainter | Video restoration/inpainting research | RESEARCHED | Exact licence, checkpoints, compute and temporal quality |
| OpenToonz | 2D animation authoring/rendering | RESEARCHED | Desktop workflow and third-party component licences |
| Blender | 3D animation, simulation, rendering, compositing and tracking | RESEARCHED | Render orchestration, resources and GPL distribution implications |
| ComfyUI | Node-graph generative image/video workflows | RESEARCHED | GPL-3.0 core; custom nodes/models/checkpoints have separate terms |
| FFmpeg | Media probing, transformation, encoding and muxing | RESEARCHED | Build configuration and codec patent/licence considerations |

## Required capability record

Every entry must record capability ID/operation; repository and exact commit/tag/release; code licence; third-party notices; model/checkpoint/dataset licences and hashes separately; supported codecs, containers, dimensions, frame rates, bit depths and colour metadata; API/CLI/UI interface and adapter version; OS/CPU/GPU/VRAM/RAM/disk/runtime requirements; network/telemetry/data-retention behavior; authorized fixture hash and rights reference; output probe/decode/quality/human review; runtime/resource/repeatability/failure/recovery evidence; evidence state, reviewer and date.

## Capability families

1. Editorial intelligence: transcribe, find moments, select clips, reframe and edit.
2. Restoration: denoise, deblur, deblock, upscale or repair diagnosed defects.
3. Motion: stabilize or interpolate only when justified.
4. Animation: 2D/3D authoring, rigging, simulation, rendering and compositing.
5. Generative transformation: controlled stylization/generation with explicit model provenance.
6. Mastering: colour, audio, captions, encoding, muxing and delivery.
7. Evaluation: technical validation, perceptual comparison and editorial review.

Every processing-graph edge must declare compatible media formats and metadata. Convert formats only when required and record each conversion.

## Initial benchmark matrix

| Benchmark | Input | Measurement | Failure examples |
|---|---|---|---|
| Source diagnostics | Original | Probe, representative frames, defect annotations | Missing/incorrect metadata |
| HD preservation | Clean HD source | Fidelity at target display size | Unnecessary processing loss |
| 4K/8K scaling | Lower-resolution source | Detail/artifact review, temporal consistency, runtime, size | Hallucinated texture, ringing, shimmer |
| Restoration | Source with labeled defects | Matched before/after crops and human preference | Faces/text altered, over-smoothing |
| Motion interpolation | Motion-rich sample | Temporal smoothness and artifact review | Ghosting, flicker, warped edges |
| Stabilization | Shaky sample and gyro data if available | Residual motion and crop loss | Distortion, excessive crop |
| 2D animation | Authored scene | Reproducible render, timing, asset lineage | Missing assets, frame discontinuity |
| 3D animation | Authored scene | Render correctness, reproducibility, resource use | Missing textures, unstable simulation |
| Generative stylization | Permissioned sample and fixed workflow | Style consistency, temporal identity, provenance | Character drift, flicker, rights uncertainty |
| Final mastering | Accepted intermediate | Decode, sync, colour/audio and profile checks | Invalid file, clipping, metadata loss |

Use the same rights-cleared fixture and matched controls. Different source clips do not constitute a valid engine benchmark.

## Stop conditions

Do not route to a capability when its version/licence is unknown, rights do not cover the transformation, formats are unsupported, compute budget is exceeded, or a prior stage has not passed validation. Process exit status alone never promotes an output.


## Executable contract location

Initial Python contracts and validation functions: `src/psf_eval/media_contracts.py`. Regression coverage: `tests/test_media_contracts.py`. The registry in this document remains a candidate inventory; the Python records are not yet backed by a persistent database or live engine discovery.


## Cooperative integration policy (ADR-003)

The user forks are complementary workers, not one mandatory serial pipeline:
- OpenShorts: primary editorial candidate.
- ClippyMe: secondary editorial worker and reliability reference; adopt only distinct, tested capabilities.
- AI-Youtube-Shorts-Generator: offline highlight algorithm benchmark, not a production dependency by default.

Select one primary clipper per task. A second clipper is a challenger or a separately declared stage, never an automatic second pass. This avoids duplicated transcription, altered crops, subtitle burn-in and compounded lossy encoding.

Restoration and delivery candidates:
- Real-ESRGAN: defect-specific spatial restoration/upscaling; model-specific validation.
- Video2X: separate upscaling and interpolation paths; current upstream documents AGPL-3.0 and third-party components, so review obligations before redistribution/deployment.
- BasicSR, VRT, ProPainter: research/model candidates, not drop-in production engines.
- RIFE/FILM: optional interpolation, with temporal artifact and source/output time-map tests.
- Gyroflow: conditional stabilization when suitable gyro/calibration evidence exists.
- OpenToonz: 2D authoring/rendering.
- Blender: 3D authoring, simulation, compositing and VFX.
- ComfyUI: generative graph orchestration; every custom node, model and checkpoint needs independent review.
- FFmpeg/FFprobe: media interchange, mastering and independent technical validation.

See [ADR-003 Cooperative Media Production System](../architecture/ADR-003-cooperative-media-production-system.md) for the processing graphs, shared exchange contract, compatibility gates, 8K policy, animation branch, failure recovery and implementation order.

No additional worker in this section is installed or production-approved by this documentation update.


## Executable interoperability foundation

The first shared interchange contract is implemented in `src/psf_eval/engine_interop.py`:
- `MediaProfile`: normalized probe facts for container, codecs, geometry, rational frame rate, pixel format, bit depth, colour/HDR metadata, audio and VFR.
- `MediaInputRequirements`: worker-declared accepted media envelope.
- `validate_media_handoff`: rejects incompatible or missing required properties before a worker receives an asset.
- `MediaStageRequest`, `MediaStageJob`, and `MediaStageAdapter`: common submit/preflight/status/cancel boundary for non-editorial specialist stages.

Regression tests are in `tests/test_engine_interop.py`. The fake adapter tests the protocol shape only; it does not execute media or establish compatibility with OpenShorts, ClippyMe, Blender, Video2X or any other real engine. A production adapter must obtain MediaProfile from independent FFprobe-like inspection, not trust self-reported engine metadata.
