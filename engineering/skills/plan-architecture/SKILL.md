---
name: plan-architecture
description: Turn a validated need into a small, testable architecture change.
---

# Plan and architecture

## Trigger
A change affects components, data contracts, job lifecycle, storage, deployment, APIs, or publishing.

## Procedure
1. State user outcome and measurable acceptance criteria.
2. Map actors, inputs, outputs, state transitions, dependencies, trust boundaries, and failure modes.
3. Preserve the separation: factory control plane coordinates; engine processes media; reviewer approves; publishing adapter delivers.
4. Define the narrowest interface and ownership of each field/artifact.
5. Consider cost, latency, compute, privacy, accessibility, operability, and reversibility.
6. Compare build, reuse, and defer options. Prefer reuse when interfaces and licenses are verified.
7. Write an ADR only when a decision is consequential or hard to reverse.
8. Break implementation into independently verifiable slices.

## Required plan
- Context and problem
- Proposed change and non-goals
- Interface/data contract
- Risks and failure behavior
- Tests and acceptance criteria
- Rollback/reversal condition

## Stop conditions
Do not implement architecture based only on imagined future scale. Do not introduce a service, database, queue, or agent unless a present requirement justifies it.
