# Live media workflow source adoption

**Date:** 2026-12-31
**Purpose:** Strengthen PSF's operational workflows using external media engineering patterns without importing unreviewed applications or treating popularity as proof.

## Sources inspected

| Source | Revision inspected | Useful mechanism | PSF decision |
|---|---|---|---|
| [SVT Encore](https://github.com/svt/encore) | README blob `1cc4166235f95ba7a02809d52e37c3625dc3ea09` | Production FFmpeg service, Redis-backed async jobs, reusable YAML profiles, priority queues, scalable workers, HTTP progress callbacks | Adopt architecture patterns for later queue/worker mission. Do not add Spring Boot/Redis/EUPL code as a dependency yet. EUPL-1.2-or-later requires legal review before reuse/redistribution. |
| [ClippyMe jobs runtime](https://github.com/fralapo/clippyme/blob/main/docs/architecture/jobs.md) | `82083da674a15e5aa7a635c596b7489a02911941` | Preflight, durable job state, atomic checkpoints, restart recovery, bounded FFmpeg, output QA, resource telemetry | Adopt design patterns; PSF remains its own rights/provenance authority. |
| [ClippyMe live monitor](https://github.com/fralapo/clippyme/blob/main/docs/architecture/live-monitor.md) | `50e4a311afcb2c4ccc75e06da294d57865b8cbf1` | Segment-based live capture, catch-up semantics, durable monitor state, partial clip availability, idempotent publish queue | Study only. PSF public publishing remains disabled; live ingest/capture needs separate platform rights and API authorization. |
| [MediaSkills inspect](https://github.com/timelapsetech/mediaskills/blob/main/skills/inspect/SKILL.md) | `3849d6770361207ccfe684ce31a47a5301e31e35` | Read-only FFprobe first, format vs stream duration, VFR caveats, missing-binary diagnostics, structured probe | Adapted into FFprobe inspector and tests; upstream MIT skill itself is not copied. |
| [MediaSkills video transformation](https://github.com/timelapsetech/mediaskills/blob/main/skills/video-transformation/SKILL.md) | `ea47265c2ca997faf671ef37f6120e4849df1e8f` | Probe-before-transform, stream-copy vs re-encode, exact paths, output validation | Adapted as procedure; no upstream script dependency. |
| [Video Editing Skills](https://github.com/gitethanwoo/video-editing/blob/main/skills/video-editing/SKILL.md) | `a24bf5f583a2423037b17f17a0c3432b4b7aca58` | Source evidence, timeline planning, cheap draft/contact sheets, separate render lanes, independent QA | Adapted into the PSF live workflow and existing editorial skills. |

## Implemented in PSF during this mission

- `src/psf_eval/ffprobe_inspector.py`: read-only real FFprobe subprocess wrapper, JSON parsing, source SHA-256 and byte size, normalized profile, raw probe retention, bounded timeout and explicit failure types.
- `MediaProfile` additions: time base, sample/display aspect ratio, rotation, chroma location and audio channel layout.
- `tests/test_ffprobe_inspector.py`: mocked failure/normalization tests plus a real generated-media integration test.
- `.github/workflows/psf-live-media.yml`: installs FFmpeg/FFprobe in CI and runs the real media test suite.
- `engineering/skills/live-media-workflow/SKILL.md`: operational lifecycle for live observable jobs, recovery, progress, QA and release.
  
## Not yet implemented

- Durable job database or event broker.
- Worker pool, priority queue or scheduler.
- Browser dashboard, WebSocket/SSE progress feed.
- Real FFmpeg transcode adapter or process cancellation.
- ClippyMe/OpenShorts API adapter execution.
- Live stream capture, platform OAuth or automatic publishing.

## Adoption rule

Use external repositories to learn patterns, not to create unreviewed dependencies. Pin exact commits, inspect full licence and transitive components, isolate interfaces, test with authorized fixtures and record actual execution/quality evidence before promotion.
