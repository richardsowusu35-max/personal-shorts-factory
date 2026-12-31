---
name: observability-and-recovery
description: Design job telemetry, durable state, retries, idempotency and recovery for long-running media processing. Activate for background tasks or failures that must survive restarts.
---

# Observability and Recovery

## Procedure
1. Define a finite job state machine with legal transitions and terminal states.
2. Assign stable job, attempt and artifact identifiers.
3. Persist state transitions before acknowledging work; make state updates transactional where possible.
4. Classify errors as transient, permanent, policy-blocked or unknown.
5. Retry only transient failures with bounded attempts, backoff and jitter.
6. Make output creation idempotent; detect duplicates by stable identity and content hash where appropriate.
7. Handle ambiguous external upload outcomes with reconciliation, not blind retries.
8. Emit structured logs, metrics and traces without secrets or private media content.
9. Measure queue wait, processing duration, retry count, failure rate, compute cost and human-review latency.
10. Test crash/restart at each state boundary and preserve a recovery journal.

## Required output
State diagram, retry matrix, idempotency strategy, telemetry schema, crash-injection test plan and operator runbook.

## Stop conditions
Do not enable unattended execution if state is ephemeral, retries can duplicate uploads, or operators cannot distinguish failed, running and unknown jobs.
