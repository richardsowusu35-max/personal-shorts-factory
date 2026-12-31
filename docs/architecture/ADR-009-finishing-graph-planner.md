# ADR-009 — Defect-Driven Ultra Pro Finishing Graph

**Status:** Accepted for incremental implementation  
**Date:** 2026-12-31  
**Branch:** mission-001/integration-foundation

## Context

Mission 036 established evidence-backed production acceptance gates. PSF next needs a deterministic planner that translates confirmed source defects into the smallest justified finishing workflow. The planner must not execute tools, assume unverified capabilities or apply effects merely because they exist.

## Decision

Add a pure planning module, `psf_eval.finishing_graph`, that accepts a registered source identity/hash/rights reference, target profile, defect observations with confidence and evidence references, explicit operator rejections, and a registry of media capabilities. It emits an immutable ordered graph or blockers.

## Initial operation map

| Confirmed defect | Candidate operation |
|---|---|
| Low light | Exposure correction |
| Colour cast | Colour correction |
| Visible noise | Denoise |
| Camera shake | Stabilization |
| Soft detail | Detail restoration (conservative; benchmark required) |
| Audio noise | Audio denoise |
| Inconsistent dialogue level | Dialogue leveling |
| Caption timing | Caption realignment |
| Caption readability | Caption design |
| Poor composition/crop | Smart reframe |

Only confirmed observations at or above the confidence threshold, with evidence references, can select operations. Low-confidence or unconfirmed observations are bypassed. Operator rejection is retained and wins over automated selection.

## Capability and ordering gates

Every selected operation must resolve to a registered capability whose declared operation matches and whose evidence state is contract-passed, quality-passed or approved. Research-only, installed-only, executed-only, rejected or deferred capabilities cannot be scheduled.

The initial graph is conservative and sequential. Stabilization precedes denoise/detail/reframe according to the fixed order; denoise precedes detail restoration; audio and caption operations follow the picture branch in this first implementation. Future versions may introduce parallel branches only after explicit multi-input/output and synchronization contracts exist.

## Provenance

Each node records capability identity, input/output asset IDs, dependency, deterministic parameter digest and source lineage. The graph digest covers source identity/hash, rights reference, target profile, ordered nodes, bypasses, rejections and diagnostic evidence references. The source is never an output target.

## Failure behavior

- Rights mismatch, malformed source hash, missing target profile or invalid confidence: reject the plan.
- Confirmed defect without evidence reference: reject the plan.
- Missing, mismatched or unverified capability: reject the plan; never silently substitute another worker.
- Explicitly rejected operation: bypass and record the rejection.
- Clean or unconfirmed defects: no unnecessary enhancement; preserve source.
- The planner never asserts that a selected operation improves quality.

## Non-goals

No FFmpeg filter execution, AI model invocation, job scheduling, output registration, quality scoring or human review UI is implemented in this mission. These remain separate worker and verification responsibilities.

## Rollout

- M037: deterministic graph planner and contract tests.
- M038: capability-specific finishing workers and representative matched-source benchmarks.
- M039: per-stage output validation, visual/audio defect annotations and human review.
- M040: end-to-end Ultra Pro pilot and measured acceptance.

## Reversal

The operation map and ordering are versioned policy. If benchmark evidence shows a stage causes more damage than benefit, disable or revise that mapping without changing source assets or the quality-gate contract.
