---
name: private-production-workflow
description: Run one rights-authorized source through durable PSF job state, bounded FFmpeg processing, independent validation, provenance manifest creation and mandatory human review.
---
# Private Production Workflow

## Trigger
Use for a local, private, single-source PSF production run.

## Required inputs
- Source file and intended private output path.
- Explicit operator confirmation of transformation rights and a nonblank evidence reference.
- File-backed SQLite job-store path and unique job identifier.
- Optional cancellation event.

## Procedure
1. Enforce default-deny rights before creating a job.
2. Resolve source/output paths; require a regular source, existing output directory, distinct paths and no existing destination.
3. Create the durable job and append lifecycle events in sequence.
4. Run FFprobe and bounded FFmpeg; persist measured progress only.
5. Require independent output probe, full decode, source-hash stability and worker validation.
6. Write an atomic JSON manifest with hashes, profiles, rights evidence, transformation and review status.
7. Move to review_required. Never mark approved/completed or publish.
8. Persist failure/cancellation and reason.
9. Reopen SQLite and verify snapshot and ordered event history.

## Outputs
Private MP4, adjacent JSON provenance manifest, durable job snapshot/event history, and structured result or explicit failure.

## Stop conditions
Rights unconfirmed; missing evidence; unsafe/colliding paths; unavailable tools; failed decode/probe; changed source hash; incompatible output; attempted publishing or source overwrite.

## Limits
Local single-worker pilot only. No authentication, multi-tenancy, distributed scheduler, PostgreSQL, object storage, dashboard, semantic editing, captions, highlight selection or publishing. Rights evidence is referenced, not independently adjudicated.
