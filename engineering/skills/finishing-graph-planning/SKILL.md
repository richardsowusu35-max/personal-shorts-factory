---
name: finishing-graph-planning
description: Translate verified media defects into the smallest safe, provenance-aware Ultra Pro finishing graph.
---

# Finishing Graph Planning

## Trigger
Use after source diagnostics and before choosing or scheduling picture, audio, caption or reframing operations.

## Inputs
- Registered immutable source asset ID, SHA-256 and rights-record ID.
- Target production profile.
- Confirmed defect observations, confidence, timecodes/sample references and diagnostic notes.
- Capability registry with exact operation, engine revision, licence and evidence state.
- Operator exclusions and compute budget.

## Procedure
1. Verify source identity/hash and exact rights-record match. Stop on mismatch.
2. Separate probe measurements, human observations and model hypotheses. Only confirmed defects with evidence references can select an operation.
3. Apply the confidence threshold. Record low-confidence or unconfirmed findings as bypassed; do not convert uncertainty into a processing instruction.
4. Map each confirmed defect to a narrow operation. Prefer correction over enhancement and the smallest treatment that can solve the defect.
5. Resolve each operation to an exact registered capability. Require a matching operation and contract-passed, quality-passed or approved evidence state.
6. Respect operator rejections. Never silently substitute a different engine.
7. Order dependencies conservatively and assign unique derived-asset identities. Preserve the source as immutable root.
8. Digest parameters and graph contents deterministically. Retain diagnostic evidence references and all bypass/rejection decisions.
9. Return blockers instead of a partial executable graph when a required capability is absent or unsafe.
10. Pass the plan to the separate execution system. Verify every intermediate output before downstream use.

## Required outputs
- Ordered finishing graph or explicit blockers.
- Selected, bypassed and operator-rejected operations.
- Capability identities and evidence states.
- Input/output asset lineage and parameter digests.
- Diagnostic evidence references and graph digest.

## Stop conditions
- Rights/source hash mismatch.
- Defect is unconfirmed or lacks supporting evidence.
- Capability is absent, mismatched, rejected or not sufficiently verified.
- Operation is explicitly rejected by operator.
- No valid safe ordering can be established.
- Compute/resource budget or output profile cannot be satisfied.

## Quality rules
A plan is not execution. Execution is not quality improvement. Every selected operation must be compared against an untouched matched control, and Ultra Pro release still requires independent QA and human approval.
