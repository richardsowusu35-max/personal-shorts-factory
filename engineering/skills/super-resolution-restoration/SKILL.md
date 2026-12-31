---
name: super-resolution-restoration
description: Evaluate and apply image/video upscaling, denoising, deblurring and restoration models with fidelity safeguards.
---

# Super-Resolution and Restoration

## Mission
Improve spatial clarity while preserving identity, text, geometry, texture and temporal consistency.

## Trigger
Use when evaluating Real-ESRGAN, Video2X, BasicSR, VRT, SwinIR or another restoration/upscaling method.

## Procedure
1. Confirm the diagnosed defect is spatial and that restoration is likely to help.
2. Inspect repository and model licences independently. Record source commit, model/checkpoint origin, checksum, licence, usage restrictions and redistribution terms.
3. Record model architecture, scale factor, supported input formats, colour assumptions, tiling behavior, VRAM, precision, dependencies and known failure cases.
4. Create matched baseline and treatment clips from the same source frames. Keep crop, resize, colour conversion and encoding controlled.
5. Test face identity, eyes/teeth, hair, skin texture, text/logos, repeating patterns, fine edges, gradients and dark scenes.
6. For video models, inspect temporal flicker and consistency across adjacent frames, not just attractive still images.
7. Measure runtime, peak memory, output size and quality at the actual delivery display size.
8. Compare against simple alternatives: high-quality Lanczos/bicubic scaling, denoising only, or no enhancement.
9. Preserve model provenance and parameters in the output manifest.

## Acceptance
An enhancement passes only when it improves the intended defect without unacceptable hallucination, identity drift, text alteration, ringing, oversharpening, flicker or colour shifts. Human review is mandatory for identity- or text-sensitive material.

## 8K policy
8K is an output size, not a quality score. Require a documented use case, source suitability, measured benefit and storage/compute budget before producing 7680-pixel-wide output. Do not label interpolated or hallucinated detail as recovered source detail.

## Required output
A benchmark card with baseline, treatment, model/checkpoint hashes, parameters, licence, visual examples, metrics, temporal review, compute profile and go/no-go decision.

## Stop conditions
Stop if the model licence is unresolved, weights lack provenance, hardware requirements are infeasible, or the model alters semantic details.
