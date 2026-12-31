---
name: animation-pipeline
description: Plan, produce and validate 2D, 3D and generative animation as a distinct, provenance-aware media workflow.
---

# Animation Pipeline

## Mission

Coordinate animation tools without confusing animation authoring, rendering, visual effects and video restoration. Preserve scene/project assets, timing, model provenance and reproducibility.

## Trigger

Use when the requested result includes 2D animation, 3D animation, motion graphics, character animation, procedural scenes, generative video or stylized transformation.

## Candidate tool families

- 2D authoring: OpenToonz and other individually reviewed 2D animation tools.
- 3D authoring/rendering: Blender and other individually reviewed 3D tools.
- Node-based generative workflows: ComfyUI with separately reviewed custom nodes, models and checkpoints.
- Finishing: FFmpeg and separately evaluated compositing, audio and colour tools.

A tool's presence in this list does not mean PSF has installed, integrated or approved it.

## Required inputs

- Creative brief, visual references and permitted source assets.
- Rights and usage terms for characters, models, datasets, textures, fonts, music and other assets.
- Target dimensions, frame rate, duration, aspect ratio, colour space and delivery codec.
- Scene/project files, asset dependencies, render engine and version.
- Model/checkpoint/node/workflow provenance for generative steps.
- Compute, storage and time budgets.

## Procedure

1. Confirm rights for source material, references, characters, models, music, fonts, textures and intended distribution.
2. Classify production: hand-drawn/cel or cutout 2D, 3D scene/character, motion graphics, compositing or generative video.
3. Select authoring engine based on production need and verified interface; do not force every style into one tool.
4. Create a small animatic or representative shot before a full sequence.
5. Lock timing: frame rate, frame range, exposure/holds, audio timing and shot boundaries.
6. Track scene assets, rigs, textures, fonts, scripts, plugins, model weights and hashes/licences.
7. Render a low-cost preview and inspect character/shape consistency, motion arcs, timing, lighting, composition and edge quality.
8. For generative workflows, record model, checkpoint, workflow graph, node versions, prompts, seeds and source references where available. Treat model licences separately from code licences.
9. Render bounded shots with deterministic settings where possible; record render engine, hardware, samples, colour management and output settings.
10. Composite and master only after shot-level validation. Preserve intermediate renders and source project files.
11. Check frame count, frame rate, audio sync, dropped/duplicated frames, colour metadata, decode and playback.
12. Require human review for visual storytelling, character consistency, unintended transformations and rights-sensitive material.

## Quality dimensions

- Temporal continuity and consistent character identity.
- Motion readability, timing, spacing and arcs.
- Drawing/model/rig integrity and scene asset completeness.
- Lighting, shading, composition and colour consistency.
- No flicker, popping, texture swimming or unintended deformation.
- Audio, dialogue and lip-sync alignment where applicable.
- Reproducibility and full asset/model lineage.

## Stop conditions

Stop if rights or model terms are unclear, assets are missing, scene dependencies are unpinned, output cannot be reproduced, temporal defects exceed thresholds or render exceeds resource limits.

## Required output

A production manifest with project/scene references, shot ranges, asset and model provenance, tool versions, render settings, output hashes, validation results, resource use and human-review decisions.


## Cooperative production boundary

Animation is a separate authored production branch in [ADR-003](../../docs/architecture/ADR-003-cooperative-media-production-system.md). Animation shots may be introduced into a live-action edit as independently versioned assets, but an animation-only production does not require a clipper or restoration engine. Track scene and asset dependencies, exact render settings, colour pipeline, frame/time mapping and model/checkpoint provenance.
