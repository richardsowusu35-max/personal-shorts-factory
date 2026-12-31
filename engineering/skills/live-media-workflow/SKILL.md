---
name: live-media-workflow
description: Operate PSF media work as observable, resumable jobs with real probe evidence, bounded worker execution, progress events, checkpoint recovery and human release gates.
---

# Live Media Workflow

## Purpose
Turn PSF from a collection of media contracts into an observable operating workflow. "Live" means operators can see each stage's actual state and progress while work is running; it does not mean that every workflow is a livestream or that an engine is always online.

## Trigger
Use for real media ingestion, inspection, transcoding, clipping, captioning, restoration, animation rendering, mastering, batch processing or live-stream segment processing.

## Evidence sources adapted
- SVT Encore: asynchronous FFmpeg job submission, reusable transcode profiles, priority queues, worker pools and progress callbacks. Its production deployment history is evidence of a real operational system, not proof it fits PSF unchanged.
- ClippyMe: preflight, durable job journals, checkpoints, restart recovery, bounded FFmpeg execution and output QA.
- timelapsetech/mediaskills: read-only inspect-before-transform discipline, structured probe output and explicit binary discovery.
- gitethanwoo/video-editing: source observation, cheap review passes, contact sheets, timeline discipline and independent validation.

No upstream implementation is copied by this skill. Every code dependency still needs a separate licence/security/revision review.

## Inputs
- Rights-cleared source or authored project, immutable hash and permitted destination.
- Creative intent and delivery profile.
- Independently probed source profile.
- Exact tool/engine/model revisions, capability evidence states and resource limits.
- Processing graph, workspace policy, retention policy and human reviewer.

## Live operating procedure
1. **Register intake.** Confirm rights and destination. Copy or reference source into controlled storage; hash it; never mutate the source.
2. **Probe before work.** Run FFprobe read-only. Record format, all streams, codec, dimensions, SAR/DAR, rotation, rational and average frame rate, time base, pixel format, bit depth, colour/HDR, audio layout and duration. Retain raw probe evidence.
3. **Preflight.** Verify executables and exact versions; estimate runtime, disk, memory/VRAM, output size and paid API exposure. Reject work that exceeds configured budgets.
4. **Create the plan.** Persist a DAG with immutable inputs, declared outputs, capability IDs, parameters, timeouts, retry policy, idempotency key, acceptance criteria and bypass rationale.
5. **Queue safely.** Admit jobs under a bounded concurrency limit. Use priorities only for documented operational needs. Queue-full must be visible and must not silently drop a job.
6. **Emit truthful progress.** Record timestamped events for queued, started, progress, checkpoint, retry, warning, succeeded, failed and cancelled. Distinguish process progress from verified output completion; do not invent percentages or ETAs.
7. **Execute a single stage.** Use bounded subprocesses or a declared worker adapter. Capture stderr safely, redact secrets, enforce watchdog/timeouts, support cancellation, and write to a unique partial candidate.
8. **Verify before promotion.** Require exit success, non-empty output, independent FFprobe, full decode when practical, expected stream/duration/geometry checks and relevant visual/audio QA. Promote atomically only after checks pass.
9. **Persist recovery state.** Write journal/checkpoint updates atomically. Reuse a checkpoint only when source hash, stage parameters, tool/model revision and output hash all match. Ignore torn or unverifiable checkpoints.
10. **Classify failures.** Retry only transient failures with bounded exponential backoff and idempotency. Do not retry invalid media, rights failures, incompatible profiles or deterministic parameter errors.
11. **Show partial results carefully.** A verified stage artifact can be reviewed while later stages continue. Never describe an in-progress or unreviewed asset as final.
12. **Human review and release.** Require actual playback and review for editorial, restoration, animation, generative and final master decisions. Public publishing stays disabled unless separately authorized.

## Required event envelope
Each event records: event ID, job ID, stage ID, event type, UTC timestamp, attempt number, engine/revision, source and output asset IDs, monotonic progress if available, stage duration, resource measurements if available, diagnostic reference and idempotency key. Events must not contain media bytes, credentials, cookies or raw secrets.

## State model
- Job: created -> queued -> running -> needs_review -> completed; terminal alternatives failed or cancelled.
- Stage: pending -> running -> succeeded; terminal alternatives failed, skipped or cancelled.
- A job is not completed while a required stage is running, failed or awaiting review.
- Recovery reconstructs state from durable journal plus independently verified artifacts, not from progress text alone.

## Required outputs
A live job view, event journal, stage manifest, artifact lineage, probe reports, validation reports, retry/recovery history, human review decision and final delivery manifest.

## Stop conditions
Stop on unclear rights, changed source hash, missing binary, invalid probe, incompatible hand-off, unbounded resource estimate, unsafe retry, output overwrite, corrupt checkpoint, failed independent decode/QA, or missing human/release authorization.
