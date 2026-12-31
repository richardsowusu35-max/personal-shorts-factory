---
name: research-first
description: Investigate engine, dependency, API, or runtime choices before changing Personal Shorts Factory.
---

# Research-first

## Trigger
A new engine/dependency/API is proposed; behavior is unknown; a compatibility claim needs proof; or an incident lacks a confirmed cause.

## Inputs
Question, affected component, current repo state, candidate sources, constraints, and known acceptance criteria.

## Procedure
1. Inspect local code, docs, issues, release notes, and upstream implementation before proposing a change.
2. Prefer primary evidence: official docs, source code, tests, releases, licenses, and reproducible experiments.
3. Record each finding as **verified**, **measured**, **assumption**, or **unknown**.
4. Check maintenance activity, supported runtime versions, installation footprint, license, security posture, interfaces, and exit cost.
5. For media engines, verify local-file input, headless operation, FFmpeg/Python requirements, GPU needs, persistence, output format, and failure behavior.
6. Run the smallest safe experiment that can falsify the leading hypothesis.
7. Compare alternatives against the same workload and metrics.

## Output
- Evidence ledger with source links and dates.
- Compatibility matrix.
- Decision and rejected alternatives.
- Smallest next experiment and explicit kill criteria.

## Stop conditions
Do not add a dependency or claim support when evidence is missing, license is unclear, rights are unclear, or the experiment cannot be reproduced.
