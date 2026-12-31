---
name: source-visual-diagnostics
description: Inspect source video signals and identify visual defects before enhancement or reframing.
---

# Source Visual Diagnostics

## Mission
Measure the source before selecting restoration, upscaling, stabilization, colour or interpolation tools.

## Trigger
Use at intake and whenever a source, camera, codec, resolution, frame rate or visual defect profile changes.

## Procedure
1. Probe container and streams with FFprobe; record codec, profile, dimensions, frame rate, time base, pixel format, bit depth, bitrate, colour primaries, transfer, matrix, range and rotation metadata.
2. Sample frames at scene boundaries and representative intervals. Include fast motion, faces, small text, gradients, shadows and highlights.
3. Inspect spatial defects: blur, ringing, blocking, mosquito noise, grain, sensor noise, aliasing, moiré, chroma bleed, banding and rescaling artifacts.
4. Inspect temporal defects: judder, duplicate/dropped frames, motion blur, rolling shutter, camera shake, flicker and exposure/white-balance pumping.
5. Inspect composition: subject visibility, headroom, safe areas, horizon, crop margins and whether vertical reframing loses context.
6. Separate capture limitations from encoding limitations. A low bitrate is not automatically the only cause of poor detail.
7. Produce a defect map with timecodes, representative frame references, severity, confidence and likely causes.
8. Recommend only the tests needed to distinguish plausible causes.

## Measurement discipline
Record objective measurements where meaningful, but do not let one metric replace visual inspection. Distinguish observed defects from inferred causes. Compare frames at matched scale and colour-managed display conditions.

## Required output
Machine-readable source probe plus a concise diagnostic report, defect/timecode table, confidence labels and proposed minimal experiments.

## Stop conditions
Stop enhancement planning if the file is corrupt, timestamps are inconsistent, colour metadata is ambiguous in a way that changes rendering, or the source cannot be decoded reliably.
