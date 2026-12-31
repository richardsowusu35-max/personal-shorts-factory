---
name: open-source-intelligence
description: Discover, audit and select external repositories, packages, models and developer tools. Activate before adding or replacing a dependency or adapting an open-source project.
---

# Open-Source Intelligence

## Purpose
Find existing engineering assets and determine whether they are safe, maintained, compatible and measurably useful.

## Procedure
1. Translate the gap into a capability statement and acceptance test.
2. Search official upstream repositories, documentation, releases, issues and advisories.
3. Inspect source code and tests; README claims are leads, not proof.
4. Record repository identity, exact commit/tag, retrieval date, licence, maintainer activity, release cadence, open defects, dependency tree, runtime/hardware requirements and supported interfaces.
5. Inspect licence obligations separately for source code, model weights, training/inference datasets and bundled media.
6. Assess security posture, network behavior, subprocesses, file access, telemetry, credential handling and supply-chain provenance.
7. Compare at least one viable alternative where practical using the same fixtures and metrics.
8. Choose: integrate, wrap, learn from, monitor, or reject. Pin exact versions and define an upgrade policy.

## Required output
A dependency decision record with source links, commit/version, licence assessment, capabilities, evidence, risks, compatibility, benchmark result, integration boundary, maintenance owner and rollback plan.

## Stop conditions
No integration if licence is unclear, source cannot be inspected, dependency is unmaintained for a critical function without mitigation, security risk is unacceptable, or compatibility is assumed rather than tested.
