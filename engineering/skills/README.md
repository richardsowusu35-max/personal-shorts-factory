# Mission 001 engineering skill system

These are project-specific, portable workflows adapted from established engineering-skill practices. They are not copied wholesale from a general-purpose skill repository.

## How the skills cooperate

```text
01 Research & Evidence
        |
02 Plan & Architecture
        |
03 Media Pipeline TDD
        |
04 Media Quality Evaluation
        |
05 Security, Rights & Privacy
        |
06 Verification & Release
        |
07 Reliability & Recovery (when jobs fail)
        |
Learning record -> update tests, thresholds, and skills
```

A task activates only the skills it needs. The sequence is a control system, not a requirement to load every document for every small edit.

## Skill catalogue

| Skill | Activate when | Required output |
|---|---|---|
| [Research-first](research-first/SKILL.md) | Selecting engines, libraries, APIs, or diagnosing unknown behavior | Evidence ledger and decision |
| [Plan and architecture](plan-architecture/SKILL.md) | Changing boundaries, interfaces, workflows, or deployment | Approved plan and ADR if needed |
| [Media pipeline TDD](media-pipeline-tdd/SKILL.md) | Implementing or changing processing behavior | Tests and minimal implementation |
| [Media quality evaluation](media-quality-evaluation/SKILL.md) | Evaluating transcripts, clips, captions, framing, or exports | Reproducible scorecard and failure examples |
| [Rights and security](rights-security/SKILL.md) | Handling source media, credentials, accounts, logs, or publishing | Threat/rights checks and safe handling |
| [Verification and release](verification-release/SKILL.md) | Completing a change or preparing a release | Verification record and rollback plan |
| [Reliability and recovery](reliability-recovery/SKILL.md) | Background jobs, retries, interruptions, duplicate outputs/uploads | State-transition and recovery tests |

## Operating principle

A skill is a repeatable procedure with triggers, inputs, steps, outputs, and stop conditions. A checklist without evidence is not a pass. Update a skill only when a real run, defect, review, or documented upstream change justifies the improvement.

## Relationship to external skill libraries

Use general libraries such as [ECC](https://github.com/affaan-m/ECC) as a source of patterns for research-first development, TDD, security review, verification loops, agent orchestration, and continuous learning. Adapt only what fits this project; do not install or copy an entire framework blindly. Track upstream source, version/date reviewed, local adaptation, and license where code is copied.
