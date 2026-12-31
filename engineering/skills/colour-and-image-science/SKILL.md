---
name: colour-and-image-science
description: Manage colour metadata, exposure, white balance, tone mapping, colour grading and image-signal transformations.
---

# Colour and Image Science

## Mission
Produce consistent, natural and technically valid colour while preserving the source's intended appearance.

## Trigger
Use when correcting exposure, white balance, contrast, saturation, colour casts, HDR/SDR conversion, transfer functions, pixel formats or LUTs.

## Procedure
1. Inspect colour primaries, transfer characteristics, matrix coefficients, range, bit depth, chroma subsampling and HDR metadata.
2. Identify whether metadata is missing, wrong or inconsistent; never silently assume an unknown colour space.
3. Separate technical normalization from creative grading. Record each transformation independently.
4. Avoid clipping highlights/shadows, crushed blacks, oversaturation, skin-tone shifts, banding and chroma artifacts.
5. Prefer high-bit-depth intermediate processing where practical; document any precision loss and dithering.
6. Test representative skin tones, neutral greys, saturated colours, gradients, highlights and shadows.
7. Verify output tags and actual decoded appearance after encoding. Metadata tags alone do not prove correct conversion.
8. Compare before/after using a controlled display pipeline and retain a neutral reference version.
9. Treat LUTs and presets as transformations requiring validation, not universal fixes.

## Required output
A colour pipeline specification with input assumptions, transformations, output tags, test frames, clipping/banding checks and reviewer approval.

## Stop conditions
Stop if colour interpretation is ambiguous, HDR/SDR conversion is unverified, or the output exhibits unacceptable clipping, banding or skin-tone distortion.
