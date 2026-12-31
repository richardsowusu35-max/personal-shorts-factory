# Mission 009: Shared Media Interoperability Foundation

**Status:** Contract implementation passed CI; real engine interoperability not yet tested.
**Date:** 2026-12-31
**Branch:** `mission-001/integration-foundation`

## Delivered

- `src/psf_eval/engine_interop.py`
  - `MediaProfile`: normalized container, codec, geometry, rational frame rate, pixel format, bit depth, colour metadata, audio and VFR facts.
  - `MediaInputRequirements`: explicit worker input envelope.
  - `validate_media_profile`: validates required media metadata and numeric types.
  - `validate_media_handoff`: checks codec/container/pixel format/bit depth, geometry bounds, frame rates, VFR policy, audio and required colour metadata.
  - `MediaStageRequest`, `MediaStageJob`, `MediaStageAdapter`: shared specialist-stage preflight/submit/status/cancel interface.

- `tests/test_engine_interop.py`
  - compatible hand-off;
  - codec, geometry and frame-rate rejection;
  - missing required colour and audio metadata;
  - VFR rejection;
  - malformed dimensions/duration/audio metadata;
  - structural conformance of a fake adapter to the protocol.

- Updated the capability registry, README and engine-cooperation skill with the new contracts and their limitations.

## Verification

GitHub Actions test workflow run #95:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52938042565

Result: **66 passed in 0.16s** on Python 3.11.

The tested code/test commit is `fe49608285e9e2272ca3213a882e8e79b62d8618`. Later commits in this mission updated documentation only.

## What this proves

- PSF can represent normalized media properties in a common contract.
- A declared worker input envelope can be checked before hand-off.
- A specialist stage adapter can expose a common protocol.
- Invalid or unknown required metadata can be rejected by deterministic tests.

## What this does not prove

- No real FFprobe invocation is implemented by this module.
- No OpenShorts, ClippyMe, FFmpeg, Blender, Video2X, RIFE, OpenToonz or ComfyUI adapter has been connected or executed by this mission.
- The fake adapter is a test double, not a media processor.
- No codec conversion, colour transform, HDR pipeline, 4K/8K upscale, animation render, or end-to-end media output was tested.
- No engine pair has passed a real compatibility test.

## Next engineering gate

Implement an FFprobe-backed media inspector that converts actual probe output into `MediaProfile`, using small synthetic fixtures and malformed-file tests. Then implement one isolated FFmpeg worker adapter for a deterministic transcode, with output probing and full decode. Only after those gates should PSF connect the first external editorial engine.
