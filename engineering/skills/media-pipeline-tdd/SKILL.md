---
name: media-pipeline-tdd
description: Implement media orchestration and processing integrations with test-first discipline.
---

# Media pipeline TDD

## Trigger
Changing job creation, source handling, engine adapters, clip metadata, rendering orchestration, or publishing handoff.

## Procedure
1. Define typed inputs/outputs and invariants before implementation.
2. Build tiny deterministic fixtures: short synthetic media, known transcript segments, expected clip boundaries, and test metadata. Never commit private source media.
3. Write failing tests for the intended behavior and relevant edge cases.
4. Implement the smallest change that passes.
5. Test malformed inputs, missing files, timeouts, partial outputs, cancellation, and repeated invocation.
6. Use dependency injection or a narrow adapter to isolate external engines and APIs.
7. Keep slow/GPU/integration tests separate from fast unit tests; mark requirements explicitly.
8. Refactor only after tests pass.

## Media invariants
- Every output is traceable to a source ID and processing configuration.
- Clip boundaries are valid and within source duration.
- No output is marked complete until it exists and passes media probing/playback checks.
- A failed or partial render cannot be mistaken for a successful deliverable.
- Re-running a job must not silently create duplicate publication actions.

## Output
Tests, minimal implementation, test logs, and known unsupported cases.

## Stop conditions
No real private media in fixtures or Git. No network download or public upload in unit tests. No claim of quality from mocked engine responses.
