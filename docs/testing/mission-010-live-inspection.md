# Mission 010: Live Workflow Source Adoption and Real Media Inspection

**Status:** FFprobe inspector and operational skill committed; generated-media integration test now confirmed in CI.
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

The dedicated workflow's first run (#1) succeeded but predated the new fixture test:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52938371524

The dedicated workflow run #5 executed the real-media test:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52939316603

Normal unit workflow run #116:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52939316624

The first run reported 66 passed and preceded inclusion of the new fixture test. A subsequent run #5 did include it and reported **85 passed in 0.26s**, with no skipped tests in the FFmpeg-enabled job. The real FFmpeg-generated media fixture was therefore executed successfully. The normal unit workflow run #116 reported **84 passed, 1 skipped**; the skip is expected because the normal runner does not install FFmpeg. The dedicated media workflow is the authoritative integration result.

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
