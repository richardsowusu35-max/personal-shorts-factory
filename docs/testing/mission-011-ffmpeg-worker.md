# Mission 011 — Bounded FFmpeg Transcode Worker

**Status:** Worker implemented; encoder/codec interoperability defect fixed; FFmpeg-enabled integration suite passed.
**Date:** 2026-12-31
**Branch:** mission-001/integration-foundation

## Implemented

- src/psf_eval/ffmpeg_worker.py adds a bounded FFmpeg transcode worker.
- Uses fixed argument arrays, shell disabled, stdin closed, unique partial output and a timeout.
- Parses FFmpeg progress output and reports measured progress through a callback.
- Supports operator cancellation through a threading event.
- Probes the source and output independently.
- Verifies output geometry, expected audio/video codecs and duration tolerance.
- Fully decodes the candidate output before promotion.
- Checks source SHA-256 before and after processing.
- Promotes only validated output using an atomic same-filesystem link when overwrite is disabled; overwrite mode uses atomic replace.
- tests/test_ffmpeg_worker.py creates a synthetic source and tests actual transcode, validation, source preservation and destination safety.

## Verification

The first FFmpeg-enabled integration run failed one test because FFmpeg's encoder name (libx264) differs from the codec name reported by FFprobe (h264). This is a genuine interoperability defect found by the test, not a passing result.

The worker now normalizes the approved encoder identity to the probed codec identity. The subsequent FFmpeg-enabled CI run #9 passed **89 tests in 0.87s**, including the real transcode, independent probe, full decode, source-hash preservation, destination safety and cancellation cleanup tests.

The dedicated media workflow is the authoritative execution test: https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52939852179. The ordinary unit workflow run #129 passed 84 tests and skipped five FFmpeg-dependent integration cases because its runner does not install FFmpeg: https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52939852140.

## Remaining hardening

- Add explicit cancellation and timeout integration tests.
- Exercise no-audio and variable-frame-rate sources.
- Verify cleanup after process crash and host restart.
- Record CPU, peak memory, temporary disk and actual processing speed.
- Add a durable job journal before unattended/batch use.
- Add container sandbox/resource limits before processing untrusted uploads.

## Not implemented

No durable scheduler, event broker, database, live dashboard, OpenShorts adapter, live stream capture or public publishing is included in this mission.
