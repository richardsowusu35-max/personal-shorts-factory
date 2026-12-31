# External Skill Library Intake 001

**Status:** Selected procedures adapted; upstream engines and SDKs not adopted.
**Date:** 2026-12-31
**Branch:** mission-001/integration-foundation

## Selection method

Repository popularity is a discovery signal only. Selection also considered task relevance, readable source procedures, code and asset licensing, security, overlap with existing PSF skills, and ability to test the adapted workflow.

## Reviewed source set

| Source | Material inspected | Source identity | Useful method | PSF disposition |
|---|---|---|---|---|
| obra/superpowers | brainstorming, TDD, systematic debugging, verification-before-completion, writing-plans | Skill blob SHAs: 742286a, 46838cc, 49ac00f, 7d45333, 28c09bb | Clarify before complex work, red-green-refactor, root-cause diagnosis, fresh verification evidence, task-sized plans | Already represented in PSF research-first, plan-architecture, media-pipeline-tdd, reliability and verification skills; preserve core principles, do not duplicate wholesale |
| affaan-m/ECC | security-review and repository documentation | Inspected at commit 7e3676fc8a22ccf69e78c358bf08357f931130bb; security skill blob 0cae2f1 | Threat-aware input handling, secret hygiene, API/file-upload security | Existing rights-security and supply-chain-security skills cover core needs; use as review reference |
| mattpocock/skills | README and installation/skill philosophy | README blob ec29f5a | Small composable skills, explicit installation/update behavior, pinning source revisions | Adopt composability and pinning principles; no bulk install |
| anthropics/skills | README and Agent Skills authoring model | README blob 4171c2c | Self-contained skills with metadata, references and clear scope | Use as format/design reference; examples are not assumed production-proven |
| video-db/skills | video-clips, video-subtitles and repository README | Repository commit e1c40646a9160d6c0cacfdca424f9f7a3c863bcc; clip blob 2d3f0bb; subtitles blob 657a5c9 | Long-running job polling, transcript-before-highlight, reframe ordering, subtitle dependencies | Workflow principles adapted; VideoDB service/SDK not integrated or approved |
| timelapsetech/mediaskills | inspect, audio, video-transformation and README | inspect blob 3849d67; audio blob e92b515; video-transformation blob ea47265 | Probe-first operation, explicit script path discovery, binary checks, machine-readable JSON results, error classification | Adapted into media-command-library and media workflow guidance; scripts not copied or installed |
| gitethanwoo/video-editing | analyze-video-editing, find-broll, video-editing and README | analysis blob 184bc5c; B-roll blob 818e341; editing blob a24bf5f | Measured/observed/interpreted evidence layers, editorial grammar, source-aware B-roll manifests, deterministic rendering, contact-sheet and transition review | Adapted into reference-film-analysis and broll-provenance; rendering principles routed to existing media workflow |

Short blob hashes above are identifiers for the inspected source files, not full commit pins. Where an exact repository commit was available, it is recorded. Before importing executable code or scripts, fetch and pin the full repository commit and inspect all referenced files.

## PSF adaptations created

- engineering/skills/skill-source-adoption/SKILL.md
- engineering/skills/media-command-library/SKILL.md
- engineering/skills/reference-film-analysis/SKILL.md
- engineering/skills/broll-provenance/SKILL.md

These are PSF-authored adaptations, not copies of upstream skill files. No upstream script, model, SDK or runtime dependency was installed.

## Existing skills deliberately reused

- media-workflow-execution: stage orchestration, rights, resumability and independent output QA.
- source-visual-diagnostics: technical source diagnosis.
- live-caption-engineering: ASR, word timing and subtitle quality.
- hook-intelligence and highlight-engine-benchmark: moment and hook selection.
- rights-security and supply-chain-security: permissions, secrets and dependency review.
- skill-evaluation: compare new procedures against baseline and retire redundant skills.

## Risks and limits

1. Popularity does not establish correctness or commercial suitability.
2. Code licence does not automatically cover models, checkpoints, datasets, media assets or API use.
3. VideoDB is a hosted service; its skills contain provider-specific setup, account and credential assumptions that are not PSF architecture decisions.
4. MediaSkills scripts have declared binary/runtime requirements and should be independently tested before use.
5. Reference-film analysis may describe editorial choices, but does not grant permission to copy protected footage, music, graphics or distinctive expression.
6. B-roll provenance records usage basis; it does not itself create a licence or clear rights.

## Evaluation gates

Each adapted skill must be tested on a realistic PSF task and at least one adversarial/negative case. Record baseline and adapted outcomes, missing steps, unsafe actions, correctness, time and reviewer feedback. Skills that do not improve measured outcomes should be revised or retired.
