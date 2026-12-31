---
name: skill-evaluation
description: Evaluate whether a PSF engineering skill reliably changes agent behavior using realistic tasks, seeded failures, expected outputs and critical-failure checks. Use when adding, revising or retiring any skill.
---

# Skill evaluation

## Purpose

A skill is not successful because its prose sounds comprehensive. It must improve task outcomes, reduce omissions or prevent unsafe actions under repeatable evaluation.

## Inputs

- Candidate skill and exact revision.
- Intended trigger, user task and expected agent behavior.
- Baseline behavior without the skill, where practical.
- Representative PSF tasks, fixtures and known failure cases.
- Scoring rubric and critical-failure definitions.

## Procedure

1. **State the hypothesis.** Define the behavior the skill should improve and the failure it should prevent.
2. **Define task coverage.** Include normal tasks, boundary cases, incomplete inputs, misleading evidence, tool failures and adversarial or unsafe requests relevant to the skill.
3. **Create paired cases.** Where practical, run a baseline without the candidate skill and a treatment with it under the same model, task, tools and context budget.
4. **Set scoring before execution.** Score correctness, evidence quality, completeness, safety, efficiency and adherence to output contracts. Define critical failures separately; a high average cannot cancel a critical failure.
5. **Run blind review when feasible.** Hide whether an output came from baseline or candidate. Use a second reviewer or model for independent assessment, but do not present simulated review as external certification.
6. **Measure behavior.** Check the resulting files, commands, tests, Git state, artifacts and decisions—not only the agent's explanation.
7. **Analyze errors.** Separate missed detections, false positives, unsupported claims, unsafe actions, unnecessary work and instruction conflicts.
8. **Revise narrowly.** Change only the instructions responsible for observed failures. Preserve regression cases.
9. **Publish the result.** Record task set, model/runtime, run count, scores, critical failures, limitations and exact skill SHA.
10. **Re-evaluate on material change.** A skill change, model change or new workflow may invalidate prior results.

## Required output

- Evaluation hypothesis and skill SHA.
- Versioned task cases and scoring rubric.
- Baseline/treatment results where available.
- Critical-failure table.
- Representative successes and failures.
- Regression tests and decision: accept, revise, restrict trigger, or retire.
- Reproducibility limitations.

## Stop conditions

- Do not claim improvement without comparative evidence.
- Do not publish a score without sample size and evaluation conditions.
- Do not use only easy or synthetic cases; include realistic repository/media work when feasible.
- Do not let an LLM judge be the sole authority for high-impact correctness or safety.
- Do not store secrets, copyrighted source media or private user data in evaluation fixtures.

## Provenance

Inspired by measured skill-evaluation patterns described in [MatiDegli/engineering-skills](https://github.com/MatiDegli/engineering-skills) and the repository-only evaluation design described in [calesthio/generative-media-skills](https://github.com/calesthio/generative-media-skills). No upstream evaluation files, prompts or code are copied.

## Executable evaluation records

Use `psf_eval.skill_evaluation` for versioned cases and paired run records. Keep the same case, task digest, model, runtime and toolset across baseline/treatment. Pin the exact candidate skill SHA on treatment runs. Score all six dimensions from 0–4 with human evidence notes. Any treatment critical failure overrides the numeric average. The computed delta is descriptive, not statistical proof.

See [Skill Evaluation Laboratory 001](../../docs/evaluation/skill-evaluation-lab-001.md) for the first four skill-specific cases, seeded failure modes, pilot requirements and limits.
