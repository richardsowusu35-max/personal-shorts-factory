---
name: repository-audit
description: Run a read-only, evidence-backed audit of the whole PSF repository, its tests, CI, dependencies, architecture, security, operations and integration status. Use before major milestones, after substantial changes, or when project health is uncertain.
---

# Repository audit

## Purpose

Determine what the repository actually contains, which controls work, and the smallest high-value improvements. This is a read-only audit unless the user separately authorizes implementation.

## Inputs

- Target branch and exact commit SHA.
- Current mission stage and intended deployment risk.
- Repository tree, source, tests, workflows, dependency manifests, docs and recent history.
- Available CI results and reproducible commands.

## Procedure

1. **Fix the audit point.** Record repository, branch, commit SHA, audit date and mission stage. Do not mix evidence from different revisions without labeling it.
2. **Establish scope.** Map application modules, interfaces, media pipeline stages, integrations, data stores, secrets boundaries, deployment surfaces and operator responsibilities.
3. **Inspect controls, not labels.** For every claimed control, identify the code or workflow that enforces it and a test or run proving it rejects the relevant failure. A README statement is not enforcement.
4. **Audit the whole lifecycle.** Check requirements, architecture, code quality, tests, CI, dependencies, licensing, model provenance, rights, privacy, credentials, observability, retries, backup/recovery, release and rollback.
5. **Trace critical paths.** Follow at least one representative source-media job from intake through output, review and publication gate. Mark missing or unimplemented stages explicitly.
6. **Classify every finding.** Use: verified defect, verified control, risk/inference, unknown, or not applicable. Include path/line, command/result, commit or other reproducible evidence.
7. **Prioritize.** Rank by severity, likelihood, blast radius, reversibility and mission-stage relevance. Return no more than five priority actions; retain lower-priority observations separately.
8. **Challenge absence claims.** Before saying a control or test is missing, search its full plausible scope and state the search boundary.
9. **Protect the repository.** Do not edit files, run destructive commands, expose secrets, download private media or alter branches during the audit.

## Required output

- Audit identity: repository, branch, SHA, date and scope.
- Architecture and critical-path map.
- Strengths supported by evidence.
- Findings with stable IDs, severity, evidence, confidence and reproduction status.
- Controls tested and controls merely documented.
- Up to five prioritized actions with acceptance tests.
- Explicit limitations and areas not inspected.

## Stop conditions

- Stop and report if the target SHA cannot be fixed.
- Do not infer runtime behavior from source inspection alone.
- Do not label a feature production-ready without an execution trace and relevant acceptance evidence.
- Do not silently treat missing evidence as proof of failure.
- Do not make changes under the guise of an audit.

## Provenance

Adapted conceptually from the evidence-led, whole-repository audit approach in [MatiDegli/engineering-skills](https://github.com/MatiDegli/engineering-skills). No upstream files or code are copied. Re-evaluate the upstream skill and its licence before any future direct reuse.
