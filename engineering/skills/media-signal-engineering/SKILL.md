---
name: media-signal-engineering
description: Investigate audio/video processing, codecs, frame rates, timestamps, scene detection, crop geometry and subtitle synchronization. Activate when modifying media analysis or rendering.
---

# Media Signal Engineering

## First-principles model
Treat media as synchronized signals and timed samples, not just files. Separate container, streams, codecs, frames, samples, timestamps and presentation metadata.

## Procedure
1. Inspect source properties: duration, stream count, codec, resolution, frame rate/time base, sample rate, channels, rotation and variable-frame-rate indicators.
2. Define transformations with explicit units, coordinate systems, rounding rules and time bases.
3. Preserve source-to-output timestamp mapping through trimming, resampling, frame-rate conversion and concatenation.
4. For portrait reframing, test crop bounds, subject tracking, smoothing, safe margins and scene transitions.
5. For audio, evaluate clipping, silence, loudness, channel handling and synchronization.
6. For captions, evaluate word timing, line breaks, reading speed, contrast, safe areas and font fallback.
7. Use synthetic fixtures with known timestamps, geometry and audio signals to test edge cases.
8. Probe outputs and inspect representative frames/audio; playback is a required integration check.
9. Record codec and encoder settings because they affect quality, file size, latency and reproducibility.

## Required output
Signal-processing specification, units/time-base definitions, fixture design, measurements, visual/audio inspection notes and known limitations.

## Stop conditions
Stop if timestamps drift, source orientation is ambiguous, audio/video synchronization is lost, output metadata contradicts decoded media, or a transformation cannot be reproduced.
