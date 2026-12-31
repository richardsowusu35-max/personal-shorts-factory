---
name: ultimate-system-delivery
description: Coordinate PSF architecture and implementation as an integrated, evidence-gated media production system.
---

# Ultimate System Delivery

## Trigger
Use when planning, sequencing, integrating or reviewing substantial PSF architecture and production missions.

## Inputs
- Current branch and repository state.
- PSF Ultimate System Architecture 001 and active ADRs.
- Existing code, tests, workflow results and open blockers.
- User objective, source rights, resource constraints and intended release scope.

## Procedure
1. Verify repository, active feature branch and latest commit. Never modify main for mission work.
2. Read the architecture, roadmap, relevant ADRs, skill index and implementation files before changing code.
3. Map requested work to an existing mission. Reuse existing contracts/stores; avoid duplicate subsystems.
4. Identify dependencies, owners, input/output contracts, failure paths, security/rights constraints and measurable acceptance tests.
5. Split independent research and test work into parallel workstreams; serialize schema migrations, remote submissions and release actions.
6. Implement the smallest vertical slice that proves real user value. Prefer working code and tests over architecture-only expansion.
7. Add tests for success, failure, idempotency, restart, cancellation, invalid rights, provenance and regression.
8. Run unit and realistic integration CI; inspect logs and report skipped tests and still-running workflows accurately.
9. Update ADR, roadmap, skill index and operator documentation.
10. Report exact commits, files, test counts, evidence state, limitations and next dependency.

## Required outputs
- Mission plan with dependency graph and acceptance criteria.
- Code/tests/docs on the correct branch.
- CI and integration evidence.
- Risks, limitations and next action.

## Stop conditions
- Branch identity or repository state is uncertain.
- Required source/rights evidence is missing.
- Existing interfaces have not been audited.
- Worker licence/security/compatibility is unresolved.
- Integration would bypass quality, rights or human-release gates.
- Tests fail or critical evidence is unavailable.

## Delivery discipline
Do not claim a worker is live because its adapter is mocked. Do not call a plan execution. Do not call an automated score professional certification. Never enable public publishing by default.
