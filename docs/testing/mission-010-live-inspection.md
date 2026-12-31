# Mission 010: Live Workflow Source Adoption and Real Media Inspection

**Status:** FFprobe inspector and operational skill committed; integration fixture awaits a CI run that includes the new test file.
**Date:** 2026-12-31
**Branch:** `mission-001/integration-foundation`

## External engineering patterns examined

- SVT Encore: production FFmpeg transcoding service with Redis queues, worker pool, reusable profiles and HTTP progress callbacks. Its EUPL-1.2-or-later licence means it is an architecture reference, not code to copy into PSF without a separate licence review.
- ClippyMe jobs runtime: durable journals, atomic checkpoints, restart recovery, preflight, bounded FFmpeg execution, partial results and output QA.
- ClippyMe live monitor: segment capture, monitor state recovery and live/VOD distinctions. Publishing and platform credentials remain out of PSF's scope for this milestone.
- timelapsetech/mediaskills: read-only probe-first discipline, FFprobe JSON and binary troubleshooting.
- gitethanwoo/video-editing: source observation, timeline separation, cheap draft/contact sheets and independent delivery validation.

Exact inspected file blob IDs and adoption decisions are in [live-media-workflow-source-adoption-001.md](../research/live-media-workflow-source-adoption-001.md).

## Implemented

- `src/psf_eval/ffprobe_inspector.py`: read-only FFprobe invocation without a shell, bounded timeout, JSON parsing, normalized media profile, raw probe retention, source SHA-256 and byte size.
- `MediaProfile` extended with time base, sample/display aspect ratios, rotation, chroma location and audio channel layout.
- `tests/test_ffprobe_inspector.py`: mocked tests for valid normalization, missing/empty/audio-only files, executable/process/JSON failures, VFR-rate disagreement, rotation, plus a real FFmpeg-generated media fixture.
- `.github/workflows/psf-live-media.yml`: dedicated FFmpeg-enabled CI workflow.
- `engineering/skills/live-media-workflow/SKILL.md`: live operational procedure covering observable job states, measured progress, checkpoints, recovery, independent QA and release gates.
- README, Copilot instructions and skill index updated.

## Verification status — important distinction

The dedicated workflow's first run (#1) succeeded:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52938371524

However, its log reported **66 passed**, the same count as the pre-existing suite. The new `test_ffprobe_inspector.py` was committed after that run, so this run does **not** prove the real FFmpeg fixture test executed. The test file and workflow are present on the working branch, but a subsequent CI run including that file has not yet been confirmed. Do not claim real-fixture CI success until the log shows the expanded test count and the integration test is not skipped.

The normal unit workflow also passed 66 tests in run #103:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52938371459

## Not implemented yet

- FFmpeg transcode worker and live progress parser.
- Durable event store, job queue, worker pool or dashboard.
- OpenShorts/ClippyMe live API adapter.
- Live stream capture, platform OAuth, automated publishing.
- Restoration/animation worker execution.

## Next engineering gate

Run the new FFprobe fixture test in CI and confirm it executes rather than skips. Then implement a bounded FFmpeg transcode worker that writes to a partial candidate, streams measured progress events, supports cancellation/timeouts, probes and decodes its output, and atomically promotes only validated artifacts. After this deterministic worker is proven, connect one external editorial fork through the shared adapter contract.
