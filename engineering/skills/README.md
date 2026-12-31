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
| [Engineering council](engineering-council/SKILL.md) | Cross-boundary or high-risk decisions | Decision brief with dissent and reversal criteria |
| [Open-source intelligence](open-source-intelligence/SKILL.md) | Selecting external repositories, packages, models or tools | Dependency decision record |
| [Test design and contracts](test-design-and-contracts/SKILL.md) | New interfaces, requirements or behavior changes | Requirement-to-test traceability matrix |
| [Media signal engineering](media-signal-engineering/SKILL.md) | Codecs, timestamps, audio, framing, captions and rendering | Signal-processing specification and measurements |
| [Supply-chain security](supply-chain-security/SKILL.md) | Dependencies, CI, containers, models and releases | Dependency/security/provenance record |
| [Observability and recovery](observability-and-recovery/SKILL.md) | Long-running jobs and unattended processing | State machine, retry policy and recovery tests |\n| [Live caption engineering](live-caption-engineering/SKILL.md) | ASR, word timing, subtitles, animated captions and caption QA | Transcript, timing data, rendered captions and QA report |\n| [Hook intelligence](hook-intelligence/SKILL.md) | Opening-hook discovery, ranking, editing and evaluation | Ranked hook candidates with context and human review |

## Operating principle

A skill is a repeatable procedure with triggers, inputs, steps, outputs, and stop conditions. A checklist without evidence is not a pass. Update a skill only when a real run, defect, review, or documented upstream change justifies the improvement.

## Relationship to external skill libraries

Use general libraries such as [ECC](https://github.com/affaan-m/ECC) as a source of patterns for research-first development, TDD, security review, verification loops, agent orchestration, and continuous learning. Adapt only what fits this project; do not install or copy an entire framework blindly. Track upstream source, version/date reviewed, local adaptation, and license where code is copied.
