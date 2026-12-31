# ADR-001: Select an existing video engine; keep this repository as the control plane

- **Status:** Accepted as a provisional direction; implementation validation pending
- **Date:** 2026-12-31

## Context

The project needs to turn authorized long-form video into reviewed short-form clips and eventually publish approved clips. Rebuilding transcription, highlight detection, reframing, captioning, editing, and publishing would duplicate substantial existing work and create a large maintenance burden.

The repository audit identified three relevant codebases:

- OpenShorts: strongest candidate for the primary full application and future engine integration.
- ClippyMe: useful source of reliability patterns and an alternative headless-processing path to investigate.
- AI-Youtube-Shorts-Generator: useful algorithm benchmark for transcription, chunking, and candidate ranking.

The audit did not establish that any candidate has completed a successful run in this project's environment.

## Decision

1. Treat OpenShorts as the primary engine candidate, not yet a validated dependency.
2. Study ClippyMe selectively for durable job state, restart recovery, process isolation, quality checks, and safe publishing.
3. Use AI-Youtube-Shorts-Generator for algorithm comparisons only.
4. Keep this repository focused on orchestration, policy, configuration examples, test evidence, and thin adapters.
5. Do not copy or merge an entire engine into this repository.

## Boundaries

The engine owns media processing. The factory owns mission configuration, rights evidence, experiment records, quality gates, operator approvals, and integration contracts.

A future adapter must call documented engine interfaces and must not fork core processing logic without a measured reason.

## Consequences

**Benefits:** less duplicated code, faster learning, clearer ownership, and a smaller integration surface.

**Costs and risks:** upstream changes may break integration; deployment may require persistent cloud compute; engine licensing and transitive dependencies need review; Colab compatibility is unknown.

## Reversal conditions

Reconsider the primary engine only if repeatable tests show that it cannot meet required quality, deployment, cost, security, licensing, or integration constraints and a tested alternative performs materially better.
