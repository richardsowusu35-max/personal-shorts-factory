# Mission 001 engineering skill system

These project-specific, portable workflows are adapted from established engineering practices and specialized open-source research. They are not copied wholesale from general-purpose skill repositories.

## How the skills cooperate

```text
Research & evidence -> Architecture -> Contracts/TDD -> Specialist execution
       |                    |                |                  |
       +--------------------+----------------+------------------+
                                  |
                         Independent review
                                  |
                       Verification & release
                                  |
                       Learning/evidence record
```

A task activates only the skills it needs. The sequence is a control system, not a requirement to load every document for every small edit.

## Core engineering and governance

| Skill | Activate when | Required output |
|---|---|---|
| [Research-first](research-first/SKILL.md) | Selecting engines, libraries, APIs or diagnosing unknown behavior | Evidence ledger and decision |
| [Plan and architecture](plan-architecture/SKILL.md) | Changing boundaries, interfaces, workflows or deployment | Approved plan and ADR if needed |
| [Media pipeline TDD](media-pipeline-tdd/SKILL.md) | Implementing or changing processing behavior | Tests and minimal implementation |
| [Test design and contracts](test-design-and-contracts/SKILL.md) | New interfaces, requirements or behavior changes | Requirement-to-test traceability |
| [Engineering council](engineering-council/SKILL.md) | Cross-boundary, high-risk or difficult-to-reverse decisions | Decision brief with dissent and reversal criteria |
| [Open-source intelligence](open-source-intelligence/SKILL.md) | Selecting external repositories, packages, models or tools | Dependency decision record |
| [Supply-chain security](supply-chain-security/SKILL.md) | Dependencies, CI, containers, models and releases | Dependency/security/provenance record |
| [Rights and security](rights-security/SKILL.md) | Handling source media, credentials, accounts, logs or publishing | Threat/rights checks and safe handling |
| [Reliability and recovery](reliability-recovery/SKILL.md) | Background jobs, retries, interruptions or duplicate outputs | State-transition and recovery tests |
| [Observability and recovery](observability-and-recovery/SKILL.md) | Long-running and unattended jobs | State machine, retry policy and recovery tests |
| [Verification and release](verification-release/SKILL.md) | Completing a change or preparing a release | Verification record and rollback plan |

## Media intelligence and editorial

| Skill | Activate when | Required output |
|---|---|---|
| [Media signal engineering](media-signal-engineering/SKILL.md) | Codecs, timestamps, audio, framing, captions and rendering | Signal-processing specification |
| [Live caption engineering](live-caption-engineering/SKILL.md) | ASR, word timing, subtitles, animated captions and caption QA | Transcript, timing data, rendered captions and QA report |
| [Hook intelligence](hook-intelligence/SKILL.md) | Opening-hook discovery, ranking, editing and evaluation | Ranked candidates with source context and human review |
| [Media quality evaluation](media-quality-evaluation/SKILL.md) | Evaluating transcripts, clips, captions, framing or exports | Reproducible scorecard and failure examples |

## Visual quality engineering

| Skill | Activate when | Required output |
|---|---|---|
| [Visual quality orchestration](visual-quality-orchestration/SKILL.md) | Selecting and ordering enhancement stages | Processing decision record |
| [Source visual diagnostics](source-visual-diagnostics/SKILL.md) | Inspecting source defects before enhancement | Probe data and defect map |
| [Super-resolution and restoration](super-resolution-restoration/SKILL.md) | Upscaling, denoising, deblurring or restoration models | Model benchmark card |
| [Motion and stabilization](motion-and-stabilization/SKILL.md) | Frame interpolation, stabilization or temporal restoration | Motion QA and sync report |
| [Colour and image science](colour-and-image-science/SKILL.md) | Colour management, exposure, HDR/SDR and grading | Colour pipeline specification |
| [Perceptual video quality](perceptual-video-quality/SKILL.md) | Comparing outputs or claiming quality improvement | Reproducible benchmark and human-review report |

## Operating principle

A skill is a repeatable procedure with triggers, inputs, steps, outputs and stop conditions. A checklist without evidence is not a pass. Update skills only when a real run, defect, review or documented upstream change justifies improvement.

## External skill-library strategy

Use [ECC](https://github.com/affaan-m/ECC), [Superpowers](https://github.com/obra/superpowers), [GitHub Awesome Copilot](https://github.com/github/awesome-copilot) and [Anthropic Skills](https://github.com/anthropics/skills) as sources of engineering patterns: research-first development, planning, TDD, systematic debugging, verification, code review, modular skill design, progressive loading and reusable agent workflows. Adapt patterns to this repository; do not copy a whole framework blindly.

For every imported code, prompt, workflow or skill, record its upstream URL, commit/version and review date, exact copied/adapted material, licence and local changes. Prefer original local procedures based on verified project requirements. Skill text and code have separate provenance/licence considerations.

Research recommends; implementation changes code; independent review challenges the change; verification reports actual results. Simulated council roles are not external expert approval.
