---
name: perceptual-video-quality
description: Benchmark visual and audiovisual quality using objective metrics, controlled comparisons and human review.
---

# Perceptual Video Quality

## Mission
Determine whether a processing change genuinely improves the delivered video for viewers.

## Trigger
Use before adopting enhancement defaults, comparing models, changing export profiles or declaring a quality improvement.

## Procedure
1. Define the intended viewing context: phone screen, platform player, resolution, bitrate, frame rate and typical viewing distance.
2. Create matched baseline/treatment outputs from identical source segments. Keep codec, bitrate, scaling and display conditions controlled where possible.
3. Use reference metrics only when valid reference material exists. Consider PSNR/SSIM for signal comparisons and VMAF where supported, but document limitations.
4. Use no-reference metrics only as diagnostic indicators; they are not definitive quality truth.
5. Conduct blinded human comparison with randomized order and clear criteria: detail, naturalness, motion, colour, faces, text, artifacts and overall preference.
6. Include difficult scenes and negative examples. Do not select only the frames where the model looks best.
7. Record confidence, reviewer count, disagreements and inter-rater limitations.
8. Evaluate temporal quality across full clips, including scene cuts and transitions.
9. Measure render latency, peak memory, file size and cost alongside visual quality.
10. Set acceptance thresholds before reviewing results. Keep failed runs and reasons.

## Metrics discipline
- Full-reference metrics require a suitable ground-truth reference and correct alignment.
- VMAF/PSNR/SSIM can disagree with human preference and may reward some distortions.
- A higher score does not excuse altered text, faces, identity or semantic content.
- Evaluate at intended delivery resolution and bitrate, not only on enlarged still frames.

## Required output
A reproducible benchmark report with dataset/fixture hashes, tool/model versions, commands, metrics, blinded review protocol, results, failure cases and recommendation.

## Stop conditions
Do not claim an improvement without matched baselines, reproducible settings and visual review. Stop if the test set is biased, misaligned or too small to support the claim.
