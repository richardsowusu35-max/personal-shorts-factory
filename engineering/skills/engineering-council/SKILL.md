---
name: engineering-council
description: Coordinate specialist engineering perspectives for consequential architecture, integration, reliability, or release decisions. Activate when a decision crosses multiple system boundaries or has material risk.
---

# Engineering Council

## Purpose
Produce a decision that survives technical disagreement. This is a structured review method, not a claim that real external experts or autonomous agents participated.

## Roles
- Systems architect: boundaries, interfaces, failure containment, evolution.
- Media engineer: codecs, signal processing, timing, visual/audio quality.
- ML/evaluation engineer: model limits, benchmark design, annotation validity.
- Reliability engineer: state, retries, idempotency, observability, recovery.
- Security and rights reviewer: threat model, media provenance, privacy, licences.
- Product/operator representative: usability, review burden, cost and actual workflow.
- Independent dissenter: actively searches for a simpler design, hidden assumptions and reasons not to proceed.

## Procedure
1. Frame the decision, user outcome, constraints and reversibility.
2. Gather repository and external evidence before proposing solutions.
3. Each role states findings, evidence, unknowns and failure modes independently.
4. Record disagreements; do not average incompatible claims into false consensus.
5. The dissenter proposes the strongest counter-design and kill conditions.
6. Compare options against measurable acceptance criteria, operating cost and maintenance burden.
7. Decide: adopt, experiment, defer or reject. State owner, next test and reversal trigger.

## Required output
Decision brief containing context, evidence ledger, alternatives, disagreements, risks, selected option, test plan, rollback path and unresolved questions.

## Stop conditions
Stop if a critical claim lacks evidence, rights/security is unresolved, no test can distinguish alternatives, or the decision is irreversible without approval.
