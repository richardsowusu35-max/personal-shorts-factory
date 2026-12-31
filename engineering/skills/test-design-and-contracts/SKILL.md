---
name: test-design-and-contracts
description: Design unit, property, contract, integration and end-to-end tests for pipeline behavior and engine adapters. Activate before implementing a new interface or changing behavior.
---

# Test Design and Contracts

## Procedure
1. Convert each requirement into observable behavior and explicit non-goals.
2. Define positive, negative, boundary, malformed-input, timeout and interrupted-run cases.
3. Use unit tests for deterministic logic; property tests for invariants; contract tests for adapters; integration tests for real tools; end-to-end tests for complete media workflows.
4. Keep test media synthetic or explicitly rights-cleared. Never commit private media.
5. Freeze expected outputs and annotations; version fixtures and benchmark configurations.
6. Assert semantic outcomes, not implementation details or process exit codes alone.
7. Include regression tests for every discovered defect.
8. Run the narrowest relevant suite, then the full suite and static checks.
9. Report skipped tests and environment limitations.

## Media-specific contracts
- A job has stable identity and explicit state transitions.
- Engine outputs map to a versioned clip manifest.
- Every clip traces to source and rights-record identifiers.
- Timestamps are finite, ordered and within source duration.
- Rendered artifacts are probeable and playable.
- Publishing is denied unless all policy gates pass.

## Required output
Traceability matrix: requirement -> test case -> expected result -> actual result -> evidence.

## Stop conditions
Do not claim pass when tests are skipped, fixtures are unrepresentative, or external service behavior is mocked but presented as real integration evidence.
