---
name: reliability-recovery
description: Design and test safe recovery for interrupted media jobs and uncertain publishing outcomes.
---

# Reliability and recovery

## Trigger
Jobs run asynchronously, may be interrupted, retried, resumed, or call external publishing APIs.

## Procedure
1. Model job lifecycle explicitly: queued, validating, processing, quality-check, awaiting-review, approved, publishing, published, failed, cancelled.
2. Define legal state transitions and persist state before/after non-idempotent operations.
3. Give every job and output a stable identifier; record engine/config versions and timestamps.
4. Separate retryable from permanent errors. Use bounded retries with backoff for transient failures.
5. Make local processing idempotent or detect and quarantine partial outputs.
6. Before retrying a publication with an unknown result, query destination status or require operator resolution.
7. Test interruption at each important boundary: before render, mid-render, after render, before upload, during upload, after upload before receipt persistence.
8. Verify locks expire safely and stale jobs can be recovered without duplicate side effects.
9. Expose progress, error reason, retry count, and operator action needed.

## Output
State diagram, transition tests, recovery test results, and duplicate-side-effect assessment.

## Stop conditions
Never blindly retry an uncertain public upload. Never mark a job successful without verifying its output and persisted receipt.
