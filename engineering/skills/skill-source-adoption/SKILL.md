---
name: skill-source-adoption
description: Discover, audit, adapt and validate external GitHub agent skills before incorporating them into PSF.
---

# Skill Source Adoption

## Mission
Turn external engineering knowledge into maintainable PSF capabilities without blindly importing repositories, instructions, scripts or dependencies.

## Trigger
Use when researching a skill library, adding/updating a specialist skill, evaluating a command library, or reviewing an upstream skill dependency.

## Inputs
- PSF task or capability gap.
- Candidate repository, exact path and revision.
- Source licence and any bundled scripts, dependencies, models or data.
- Existing PSF skill index and relevant skills.
- Evaluation task and acceptance criteria.

## Procedure
1. Search existing PSF skills first. State the precise gap; do not add a duplicate because another repository has a popular skill with a similar name.
2. Prefer primary repository sources: README, SKILL.md, code, tests, release notes, licence, SECURITY.md and issue history. Record the exact source path, commit/revision and blob hash where available.
3. Separate popularity signals (stars, forks, contributors, release activity) from evidence of quality and real usage. Stars are a discovery signal, not proof of correctness.
4. Read the entire skill and any referenced files needed to understand its workflow. Inspect every executable script, shell command, dependency and external service it recommends before adoption.
5. Classify findings: reusable principle, PSF-specific adaptation, incompatible assumption, unsafe instruction, optional tool, unverified claim.
6. Check code licence, script licence, model/checkpoint/dataset terms, API terms and generated-output rights separately. Do not assume the repository's top-level licence covers every asset.
7. Threat-model commands and scripts: arbitrary shell execution, network access, untrusted paths, archive extraction, credentials, uploads, telemetry, destructive overwrites and supply-chain installation.
8. Compare against PSF architecture, rights policy, source immutability, publishing gate, media contracts and existing skills.
9. Adapt the minimum useful procedure into PSF vocabulary. Keep trigger, inputs, steps, outputs, failure modes and stop conditions explicit. Cite upstream attribution; do not copy large passages.
10. Build a realistic evaluation task and negative cases. Run the skill in a clean context if possible; compare baseline vs adapted workflow for correctness, time, omissions and unsafe actions.
11. Add routing to the skills index and Copilot instructions only after the skill has a clear owner and acceptance test.
12. Record adoption decision: adopt, adapt, defer or reject, with evidence, owner, revision, licence, overlap and re-evaluation trigger.

## Required output
An adoption record with source identity/revision, evidence and popularity signals, licence/security review, PSF gap, adaptation summary, evaluation results, limitations and decision.

## Stop conditions
Stop if source revision cannot be pinned, licence/asset terms are unclear, unsafe commands cannot be isolated, the skill duplicates existing PSF procedures, or no test can establish its value.
