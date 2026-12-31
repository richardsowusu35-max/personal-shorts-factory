# Mission 013 — Private Production Vertical Slice

**Status:** Implemented and verified by FFmpeg-enabled CI.
**Branch:** mission-001/integration-foundation

## Connected path

Operator rights confirmation and evidence reference -> file-backed SQLite job creation -> validating -> queued -> running -> FFmpeg transcode -> measured progress events -> independent FFprobe and full decode (inside the worker) -> source-hash stability check -> private output promotion -> atomic provenance manifest -> review_required.

## Added

- src/psf_eval/private_workflow.py — orchestrates the bounded worker and durable job store.
- tests/test_private_workflow.py — real FFmpeg end-to-end integration, default-deny rights and cancellation persistence.
- engineering/skills/private-production-workflow/SKILL.md — repeatable execution procedure and stop conditions.

## Safety properties

- Rights confirmation and nonblank evidence reference are required before job creation.
- Source and destination must differ; existing destination is refused.
- Source is preserved and independently hash-checked by the worker.
- Progress events use FFmpeg-reported output timestamps, not estimated timers.
- Output is independently probed and fully decoded before worker promotion.
- Manifest records source/output hashes, profiles, rights evidence reference, and review state.
- Successful jobs stop at review_required; review.approved is false and public_distribution_authorized is false.
- Failure and cancellation are persisted as terminal job states.
- No publishing integration exists.

## Verification required

Dedicated FFmpeg-enabled workflow #16 passed **100 tests in 1.96s** (run: https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52943310508). The ordinary unit workflow #143 passed **93 tests and skipped 7 FFmpeg-dependent tests** (run: https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52943310559). The dedicated run's total increased from 97 to 100 after adding the three Mission 013 tests; all three passed on the runner with FFmpeg/FFprobe installed.

## Limits

This is a local single-worker pilot. Rights evidence is referenced, not independently adjudicated. It does not provide PostgreSQL, object storage, scheduler/worker pool, API, authentication, dashboard, intelligent highlights, ASR, captions, reframing, restoration, animation or public publishing.
