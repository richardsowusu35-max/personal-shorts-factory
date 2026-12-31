---
name: visual-quality-orchestration
description: Coordinate source diagnosis, enhancement selection, rendering, and independent quality evaluation for video outputs.
---

# Visual Quality Orchestration

## Mission
Improve perceived and measurable video quality without damaging source fidelity, inventing unsupported detail, or wasting compute. Select the smallest processing chain that addresses measured defects.

## Trigger
Use whenever choosing, combining, ordering, or bypassing visual enhancement stages, including 1080p, 4K, and 8K export decisions.

## Required inputs
- Immutable source identifier and rights record.
- Probe report: codec, dimensions, frame rate, pixel format, bit depth, bitrate, colour metadata, audio streams and duration.
- Defect observations with representative frame/time samples.
- Target platform, aspect ratio, delivery resolution and compute budget.
- Candidate model versions, licences, hardware needs and benchmark evidence.

## Procedure
1. Preserve the source; create a derived-work manifest and content hash.
2. Diagnose before treating. Classify defects: low spatial detail, compression, noise, blur, judder, shake, exposure, white balance, colour cast, banding, aliasing or crop loss.
3. Map each defect to a candidate operation. Do not apply enhancement stages merely because they are available.
4. Build a minimal processing graph. Record order, parameters, model/checkpoint hashes, software versions, hardware and random seeds where supported.
5. Run a small representative sample first. Include faces, text, fine textures, motion, dark areas and scene transitions.
6. Compare against an untouched control at the same display size and playback conditions.
7. Evaluate fidelity, temporal consistency, visual artifacts, export integrity, latency, memory and cost.
8. Retain the best acceptable version, source, rejected alternatives and reasons.
9. Require human review for faces, text, logos, product details, identity-sensitive footage and any output with generative restoration.
10. Record evidence and update benchmarks before changing defaults.

## Hard rules
- Resolution is not quality. Upscaling does not recover known ground truth that is absent from the source.
- AI restoration may hallucinate texture, facial detail, text and edges. Never represent generated detail as verified original information.
- Never upscale to 8K by default. Choose delivery dimensions from source quality, platform requirements and demonstrated benefit.
- Do not interpolate frames for every clip. It can create warping, ghosting and unnatural motion.
- Preserve source audio and timing unless a separately tested operation explicitly changes them.
- Never overwrite source media.
- A successful process exit is not proof of a good video.

## Required output
A visual processing decision record containing defect evidence, selected stages, rejected stages, exact versions/parameters, before/after samples, quality results, runtime/cost and human-review status.

## Stop conditions
Stop if rights are unclear, source metadata is invalid, processing changes semantic details, visual artifacts exceed acceptance thresholds, output cannot be decoded, or the compute budget is exceeded.
