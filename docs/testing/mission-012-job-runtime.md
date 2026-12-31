# Mission 012 — Durable Local Job/Event Runtime

**Status:** Implemented and verified as a file-backed SQLite pilot repository.
**Date:** 2026-12-31
**Branch:** mission-001/integration-foundation

## Implemented

- src/psf_eval/runtime_contracts.py defines job lifecycle, legal transitions, immutable event envelopes, sequence validation, measured progress validation and secret-safe metadata rules.
- src/psf_eval/job_store.py provides a file-backed SQLite repository with WAL, foreign keys, ordered append-only events, a transactionally updated job snapshot, sequence enforcement and idempotency-key protection.
- A reopened store recovers the persisted snapshot and ordered event journal.
- Duplicate idempotent operations are acknowledged without adding a second event; conflicting idempotency-key reuse is rejected.
- Snapshot and event writes are committed in one SQLite transaction.
- The store rejects out-of-order events, illegal lifecycle transitions, unknown jobs and in-memory databases that would not provide durable state.
- tests/test_runtime_contracts.py and tests/test_job_store.py cover lifecycle, progress, metadata safety, ordering, idempotency, persistence/reopen and illegal transitions.

## Verification

Normal unit workflow #135: **92 passed, 5 skipped**. The skipped tests require FFmpeg and are exercised by the dedicated workflow:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52940494648

Dedicated FFmpeg-enabled workflow #14: **97 passed in 1.10s**:
https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52940494645

This validates the Python contracts, SQLite persistence/idempotency and real FFmpeg integration suite in CI.

## Boundaries — not yet implemented

- PostgreSQL production repository and schema migrations.
- Transactional outbox publisher and external event broker.
- Scheduler, priority queues, CPU/GPU resource admission or worker pool.
- API server, SSE endpoint or operator dashboard.
- Multi-user authentication, tenant isolation or production deployment.

SQLite is a local/single-node pilot implementation behind a replaceable repository boundary. It is not a claim of production-scale distributed orchestration.
