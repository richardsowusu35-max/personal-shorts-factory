# ADR-003: Cooperative Multi-Engine Media Production System

**Status:** Accepted as integration blueprint; adapters and production execution remain unproven.
**Date:** 2026-12-31
**Extends:** ADR-002.

## Decision

The user's forks and external media projects cooperate through PSF's engine-neutral processing graph. They are not merged into one codebase, run sequentially by default, or allowed to overwrite one another's artifacts.

PSF is the production control plane. It owns rights, source identity, asset lineage, capability policy, job state, processing graph, quality decisions and release approvals. It selects specialist workers by capability, evidence, compatibility, resource budget and task intent. It validates every returned artifact independently and can replace a worker without changing domain contracts.

Each engine is a specialist worker, not the system of record.

## Roles of the existing user forks

| Project | Proposed responsibility | What PSF should reuse | What it must not become |
|---|---|---|---|
| richardsowusu35-max/openshorts | Primary editorial candidate: transcript-driven highlight candidates, clip generation, face-aware framing and caption/edit operations | Native API/skill through a narrow adapter; clip candidates and source-relative time ranges | Rights authority, final QA authority or publishing controller |
| richardsowusu35-max/clippyme | Secondary editorial worker and reliability reference: job journal/recovery, checkpoint reuse, edit composition, subtitle/grade overlays and output QA patterns | Narrow adapter if its unique capabilities prove useful; selectively port reliability patterns only after tests | A second mandatory full pipeline that duplicates transcription, moment selection and rendering |
| richardsowusu35-max/AI-Youtube-Shorts-Generator | Offline algorithm benchmark for highlight ranking, chunking, overlap and candidate deduplication | Candidate scoring experiments compared with human-labelled moments | Production engine until repeatable evaluation shows a distinct advantage |

For a given editorial task, choose one primary clip-generation worker. Run another only as a controlled challenger or for a separately declared capability. Never feed one full clipper's output into another full clipper without a specific transformation contract; duplicated ASR, crop changes, subtitle burn-in and lossy re-encoding can compound errors.

No existing fork is approved as a production dependency merely by appearing in this table.

## Specialist capability ecosystem

| Production need | Candidate worker/project | Intended hand-off | Current status |
|---|---|---|---|
| Probe, decode, encode, mux, audio/video filters | FFmpeg / FFprobe | Measured media metadata and candidate encodes | Candidate/tooling; runtime-specific tests required |
| General image/video restoration and spatial upscaling | Real-ESRGAN | Frames or image sequences with model and parameter provenance | Research candidate |
| Video upscale/interpolation orchestration | Video2X | Versioned video transform output; separate upscale vs interpolation stages | Research candidate; AGPL-3.0 obligations and dependency notices need review |
| Restoration research/model framework | BasicSR, VRT, ProPainter and related work | Specialized restoration/inpainting stages | Research candidates; each model/checkpoint must be reviewed |
| Frame interpolation | RIFE / FILM | New frame sequence with explicit source/output time mapping | Research candidates |
| Camera stabilization | Gyroflow | Stabilized candidate plus crop/transform metadata | Conditional; gyro/calibration evidence may be needed |
| 2D animation | OpenToonz | Rendered shot sequence plus editable scene/project dependencies | Research candidate |
| 3D animation, simulation, compositing and VFX | Blender | Shot renders, scene references, render settings and asset lineage | Research candidate |
| Node-based generative image/video workflow | ComfyUI and individually approved nodes/models | Explicitly authorized generated/stylized shot assets | Research candidate; code, nodes, models and checkpoints separately reviewed |
| B-roll / factual visual sourcing | B-roll provenance workflow | Rights and claim-to-visual manifest | PSF skill; requires human approval |
| Final technical mastering | FFmpeg plus PSF validators | Delivery-profile encode and validation report | Candidate |
| Independent editorial/perceptual quality | PSF evaluation and human reviewers | Review decision with evidence and defect annotations | PSF control responsibility |

External repository evidence is a starting point, not PSF verification. Video2X documents an AGPL-3.0 release and third-party components; those obligations must be checked before redistribution or deployment. Real-ESRGAN documents image/video restoration and model variants. Neither fact establishes that a selected model improves a particular film.

## Canonical production graph

A typical live-action-to-short workflow:

    AUTHORIZED SOURCE
      -> immutable intake + SHA-256 + FFprobe
      -> source diagnostics + defect map
      -> editorial analysis / transcription
      -> ONE primary clip candidate engine
      -> PSF candidate normalization + human selection
      -> optional reframing / edit refinement
      -> optional defect-specific restoration
      -> optional stabilization OR interpolation (not automatic)
      -> captions / graphics / B-roll / compositing
      -> colour + audio finishing
      -> delivery encode
      -> independent technical + perceptual QA
      -> human approval
      -> private export (publishing remains disabled)

An animation-led production uses a different entry route:

    APPROVED CREATIVE BRIEF + RIGHTS-CLEARED ASSETS
      -> storyboard / shot plan / animatic
      -> 2D OR 3D OR motion-graphics OR approved generative authoring
      -> shot renders + scene/model/asset provenance
      -> compositing + sound + captions
      -> mastering + independent QA + human approval

These are compatible branches in one production system, not one mandatory linear pipeline. A live-action film may include a separately authored animated sequence; an animation-only production need not pass through a clipper or restoration engine.

## Shared exchange contract

All adapters translate engine-specific data into PSF's existing media contracts. Every stage envelope includes:
- asset ID, immutable input asset IDs, parent/lineage references and SHA-256;
- capability ID, engine name, exact commit/release, adapter version and licence record;
- operation, explicit parameters, model/checkpoint/node hashes and prompt/workflow reference where applicable;
- input/output media type and declared geometry, frame rate, time base, pixel format, bit depth, colour primaries/transfer/matrix and audio properties;
- source-time range and output-time mapping for temporal edits;
- job ID, stage state, timestamps, timeout, retry classification, diagnostics and resource measurements;
- output artifact reference, output hash, independent probe/decode report and QA assessment;
- rights-record reference and human-review state.

Engine-specific objects must not leak into PSF domain contracts. Never pass raw media bytes through JSON. Use controlled storage references. A worker cannot change rights state or promote its own output.

## Media interchange and compatibility gates

Before connecting any pair of engines, prove all of the following on a small authorized fixture:

1. Container/codec: accepted demuxer, decoder, encoder and pixel format.
2. Geometry: width/height, sample aspect ratio, display aspect ratio, rotation and crop.
3. Temporal: frame rate, variable-frame-rate handling, time base, source/output time mapping, frame count and audio sync.
4. Colour: bit depth, chroma subsampling, primaries, transfer, matrix, range, HDR metadata and tone-map policy.
5. Audio: channel layout, sample rate, loudness, peak/clipping and sync.
6. Filesystem: paths, permissions, atomic output promotion, no source overwrite, cleanup and storage limits.
7. Execution: API/CLI schema, async status, cancellation, timeout, retry/idempotency, recovery and error taxonomy.
8. Security/rights: credentials, network access, telemetry, retention, licence, model terms and authorized destination.
9. Quality: probe, full decode, representative frames, temporal artifact checks and human review.

If a stage changes colour space, frame rate, dimensions, audio layout or timing, the conversion is its own graph stage and must be tested. Two tools both accepting MP4 does not prove they are compatible.

## HD, 4K and 8K delivery policy

Resolution is a target profile, not a quality rating:
- HD 1080p: 1920 × 1080.
- UHD 4K: 3840 × 2160.
- UHD 8K: 7680 × 4320.

A vertical short can have different geometry; do not force landscape resolution labels onto 9:16 exports. A 1080p source enlarged to 8K remains an AI-processed upscale, not native 8K capture.

Before upscaling: identify the limiting defect; preserve the original and create a matched no-enhancement baseline; compare crop-level detail, faces, text, edges, fine texture, temporal stability and colour; measure file size, render time, VRAM/RAM and decode performance; reject hallucinated texture, ringing, shimmer, face changes, edge warping and flicker. Upscale only when the destination or brief justifies it.

Do not apply multiple super-resolution models in sequence by default. Test alternatives on the same source segment and select the best validated output. Keep restoration, scaling, interpolation and denoising as separate graph operations so each can be bypassed and attributed.

## Animation and style policy

Treat visual styles as authored production intent, not generic filters. Separate hand-drawn/cel animation, cutout/rigged 2D animation, 3D character/environment animation, motion graphics/typography, compositing/VFX, and generative stylization/generated shots.

Track scene files, rigs, textures, fonts, plugins, models, checkpoints, datasets, prompts, seeds, render engine, frame range, colour management and asset hashes. Use a storyboard/animatic and representative shot before rendering a sequence. Validate temporal identity, motion arcs, holds, lip sync, shadows, lighting, texture stability and audio. A generated style conversion must be explicit and reviewed; it is not restoration.

## Orchestration and recovery rules

- Processing plans are DAGs with explicit dependencies and declared outputs.
- Stage outputs are immutable candidates. Promotion creates a new accepted reference; it never overwrites the original.
- Each stage has bounded timeout, retry policy, resource envelope and classified failure.
- Retries are allowed only for transient errors and must be idempotent.
- Persist PSF job state independently of engine-private journals/checkpoints.
- A checkpoint is reusable only if source hash, parameters, engine/model revisions and artifact hashes match.
- A downstream stage runs only after dependencies and input validations pass.
- Partial failure preserves valid upstream artifacts and allows safe resume.
- Publishing is not a worker capability available to PSF automation; external distribution remains disabled pending separate authorization.

## Implementation order

1. FFprobe-backed asset intake and immutable source manifest.
2. Engine-neutral adapter protocol and a fake worker for deterministic tests.
3. OpenShorts isolated adapter contract tests; publishing excluded.
4. ClippyMe isolated adapter contract/recovery tests; adopt only distinct capabilities.
5. Benchmark highlight candidates against human-labelled intervals.
6. Add one restoration worker and one animation authoring worker as separate optional branches.
7. Add motion/interpolation and generative workflows only after their own quality and rights tests.
8. Add scheduler/resource control only after real adapter execution and artifact lineage work.
9. Build paired end-to-end tests with an authorized fixture and human review.

## Acceptance gates

A worker is approved only for a named capability, exact revision, model/checkpoint and deployment configuration. It must pass licence/security review, interface and failure tests, authorized fixture execution, independent output QA, recovery/resource measurements and human review. Approval for 1080p restoration does not imply approval for 4K/8K, animation, HDR or another model.

## Explicit non-goals

- Do not combine every engine in every workflow.
- Do not run three clippers in series.
- Do not treat 8K output dimensions as evidence of genuine recovered detail.
- Do not use a public video URL as rights authorization.
- Do not allow engine publishing endpoints through PSF.
- Do not label candidate tools as installed, integrated or production-ready without evidence.
