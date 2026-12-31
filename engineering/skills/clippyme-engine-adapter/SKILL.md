---
name: clippyme-engine-adapter
description: Evaluate and integrate the user's ClippyMe fork as a candidate media execution engine, especially for preflight, durable jobs, checkpoint reuse, output QA, bounded retries and edit composition. Use before adopting any ClippyMe service or code.
---

# ClippyMe engine adapter

## Source of truth

- User fork: https://github.com/richardsowusu35-max/clippyme
- Pipeline architecture: `docs/architecture/pipeline.md`
- Job lifecycle and recovery: `docs/architecture/jobs.md`
- Reframing details: `docs/architecture/reframe.md`
- Upstream project: https://github.com/fralapo/clippyme

This fork has no separately located native Agent Skill at the expected path during this audit. Treat its architecture and operational documentation as the source material; do not invent a native skill.

## Capabilities worth cooperating with

- Preflight estimation of duration, storage, runtime, clip count and model cost.
- Job journal, explicit lifecycle states and subprocess isolation.
- Atomic runtime state and checkpoint reuse.
- Bounded retries with deterministic failures excluded from retry.
- Output QA before a temporary render replaces a final artifact.
- Word/sentence/silence-aware clip-boundary snapping.
- Ordered edit composition and serialized per-clip editing.
- Restart recovery and orphan-process ownership checks.

These are documented design capabilities, not proof that the fork has passed PSF acceptance tests.

## PSF integration rules

1. Prefer the documented API/CLI boundary or a narrow adapter. Do not import ClippyMe internals across PSF domain boundaries.
2. Treat its filesystem journal and checkpoint format as engine-private. PSF stores its own job state and artifact manifest.
3. Do not trust checkpoint existence alone. Validate source identity, parameters, tool/model revisions and artifact hashes before reuse.
4. Keep preflight estimates separate from measured runtime, storage and cost.
5. Preserve deterministic rejection versus transient failure distinctions.
6. Use bounded retries only for classified transient failures; make each stage idempotent or protect it with an idempotency key.
7. Validate temporary outputs before atomic promotion. Never overwrite an accepted clip with an unverified render.
8. Preserve source-relative time coordinates through trimming and re-cutting. Explicitly test clip-relative versus source-relative offsets.
9. Treat compose order as an explicit contract. Test that subtitles remain synchronized after silence removal and that overlays are rendered in the declared order.
10. Public publishing remains outside the adapter and disabled by default.

## Evaluation procedure

1. Pin the fork SHA and inspect its dependency/licence/security state.
2. Build an isolated environment; do not share PSF production credentials or user media by default.
3. Run the fork's own tests and static checks.
4. Execute one authorized fixture through preflight, job submission, interruption, restart, checkpoint reuse and output QA.
5. Inject failures: missing source, insufficient disk, invalid media, process timeout, malformed checkpoint, corrupt render, duplicate submission and restart mid-stage.
6. Verify the job state machine has no stuck or falsely completed states.
7. Compare output artifacts with PSF's baseline acceptance tests.
8. Record resource usage, stage durations, retries, recovery correctness and defects.
9. Only then decide whether to adopt selected patterns, wrap the engine, or reject it.

## Required output

A ClippyMe evaluation report with exact SHA, environment, licence/security review, test commands, injected failures, recovery results, media artifact validation, measured resource use and an adoption decision.

## Stop conditions

- The fork cannot be pinned or its licence/dependency provenance is unclear.
- A retry can duplicate paid work or corrupt accepted artifacts.
- Checkpoints cannot be tied to source and parameter identity.
- A restart can mark an incomplete or corrupt output complete.
- The engine cannot be isolated from PSF secrets or private media.
- Its output fails PSF's media contracts.

## Provenance

This is an original PSF adapter/evaluation procedure derived from architecture documented in the user's ClippyMe fork. It does not copy ClippyMe implementation code. Verify the fork's current licence and exact revision before reuse or distribution.
