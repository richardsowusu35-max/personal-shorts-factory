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
| [Repository audit](repository-audit/SKILL.md) | Before milestones or when repository health is uncertain | Read-only evidence-backed audit with prioritized findings |
| [Research-first](research-first/SKILL.md) | Selecting engines, libraries, APIs or diagnosing unknown behavior | Evidence ledger and decision |
| [Plan and architecture](plan-architecture/SKILL.md) | Changing boundaries, interfaces, workflows or deployment | Approved plan and ADR if needed |
| [Media pipeline TDD](media-pipeline-tdd/SKILL.md) | Implementing or changing processing behavior | Tests and minimal implementation |
| [Test design and contracts](test-design-and-contracts/SKILL.md) | New interfaces, requirements or behavior changes | Requirement-to-test traceability |
| [Skill evaluation](skill-evaluation/SKILL.md) | Adding, revising or retiring a skill | Comparative evaluation and regression cases |
| [Engineering council](engineering-council/SKILL.md) | Cross-boundary, high-risk or difficult-to-reverse decisions | Decision brief with dissent and reversal criteria |
| [Open-source intelligence](open-source-intelligence/SKILL.md) | Selecting external repositories, packages, models or tools | Dependency decision record |
| [Supply-chain security](supply-chain-security/SKILL.md) | Dependencies, CI, containers, models and releases | Dependency/security/provenance record |
| [Rights and security](rights-security/SKILL.md) | Handling source media, credentials, accounts, logs or publishing | Threat/rights checks and safe handling |
| [Reliability and recovery](reliability-recovery/SKILL.md) | Background jobs, retries, interruptions or duplicate outputs | State-transition and recovery tests |
| [Observability and recovery](observability-and-recovery/SKILL.md) | Long-running and unattended jobs | State machine, retry policy and recovery tests |
| [Verification and release](verification-release/SKILL.md) | Completing a change or preparing a release | Verification record and rollback plan |

## Fork-engine cooperation

| Skill | Source fork | Activate when |
|---|---|---|
| [OpenShorts engine adapter](openshorts-engine-adapter/SKILL.md) | [richardsowusu35-max/openshorts](https://github.com/richardsowusu35-max/openshorts) | Working with its native Agent Skill, API/MCP, asynchronous jobs, recutting or captions |
| [ClippyMe engine adapter](clippyme-engine-adapter/SKILL.md) | [richardsowusu35-max/clippyme](https://github.com/richardsowusu35-max/clippyme) | Evaluating its preflight, checkpoints, recovery, retries, QA and edit composition |
| [Highlight engine benchmark](highlight-engine-benchmark/SKILL.md) | [AI-Youtube-Shorts-Generator fork](https://github.com/richardsowusu35-max/AI-Youtube-Shorts-Generator) plus other engines | Comparing moment detection, chunking, deduplication and editorial usefulness |

See [Fork Skill Cooperation 001](../../docs/integration/fork-skill-cooperation-001.md) for source inventory, contract boundaries and adoption gates.

## Media intelligence and editorial

| Skill | Activate when | Required output |
|---|---|---|
| [Media workflow execution](media-workflow-execution/SKILL.md) | Running multi-stage ingest, transcription, clipping, captioning, rendering or export | Verified stage manifest and run report |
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

A skill is a repeatable procedure with triggers, inputs, steps, outputs and stop conditions. A checklist without evidence is not a pass. Skills themselves must be evaluated on realistic tasks; prose quality is not proof of agent performance.

## External skill-library strategy

Use [ECC](https://github.com/affaan-m/ECC), [Superpowers](https://github.com/obra/superpowers), [GitHub Awesome Copilot](https://github.com/github/awesome-copilot), [Anthropic Skills](https://github.com/anthropics/skills), [MatiDegli/engineering-skills](https://github.com/MatiDegli/engineering-skills), [video-db/skills](https://github.com/video-db/skills), [timelapsetech/mediaskills](https://github.com/timelapsetech/mediaskills), and [calesthio/generative-media-skills](https://github.com/calesthio/generative-media-skills) as research sources for engineering discipline, agent coordination, media operations, production craft and skill evaluation.

Adapt principles to PSF; do not install or copy whole frameworks blindly. A repository being popular or skill-rich is not evidence that its code is suitable for PSF. VideoDB remains an unapproved external service and is not a dependency.

For every imported code, prompt, workflow or skill, record its upstream URL, exact commit/version and review date, exact copied/adapted material, licence and local changes. Prefer original local procedures based on verified project requirements. Skill text, executable code, model weights and API use have separate provenance/licence considerations.

Research recommends; implementation changes code; independent review challenges the change; verification reports actual results. Simulated council roles are not external expert approval.


## Unified media production

| Skill | Activate when | Required output |
|---|---|---|
| [Engine routing](engine-routing/SKILL.md) | Planning a workflow across editorial, restoration, motion, animation, generative and mastering engines | Versioned processing plan and evidence manifest |
| [Animation pipeline](animation-pipeline/SKILL.md) | Producing 2D, 3D, motion graphics or generative animation | Animation production manifest, provenance and shot QA |

See [ADR-002: Unified Media Capability Architecture](../../docs/architecture/ADR-002-unified-media-capability-architecture.md) and [Media Capability Registry 001](../../docs/integration/media-capability-registry-001.md). Candidate tools are not approved dependencies until their exact versions, licences, adapters, output quality and resource behavior pass the adoption gates.
\n\n## Asset and processing graph contracts\n\nUse the versioned media contracts in `src/psf_eval/media_contracts.py` when registering sources/derived assets, describing engine capabilities, planning stage dependencies, recording execution, or evaluating quality. The plan validator rejects unverified capabilities, rights-record mismatches, missing assets, unknown dependencies and dependency cycles. A downstream stage must explicitly depend on the stage that produces each consumed output asset.\n
## External skill-library adaptations

| Skill | Activate when | Source inspiration |
|---|---|---|
| [Skill source adoption](skill-source-adoption/SKILL.md) | Evaluating and adapting an external skill or command library | Superpowers, ECC, Matt Pocock and Agent Skills format |
| [Media command library](media-command-library/SKILL.md) | Running FFprobe/FFmpeg or media CLI wrappers safely | timelapsetech/mediaskills |
| [Reference film analysis](reference-film-analysis/SKILL.md) | Learning editorial grammar from an authorized reference film | gitethanwoo/video-editing |
| [B-roll provenance](broll-provenance/SKILL.md) | Sourcing and placing evidence-led cutaways | gitethanwoo/video-editing |

See [External Skill Library Intake 001](../../docs/research/external-skill-library-intake-001.md) for inspected sources, revision/blob identifiers, adaptations and limits.

## Skill evaluation laboratory

Use [Skill Evaluation Laboratory 001](../../docs/evaluation/skill-evaluation-lab-001.md) and `psf_eval.skill_evaluation` to validate paired baseline/treatment records. The module is a record contract and descriptive score calculator, not an agent runner or proof of skill efficacy. Treatment critical failures veto average scores. Do not mark skills effective until realistic paired runs and regression cases are reviewed.

| [Engine cooperation](engine-cooperation/SKILL.md) | Connecting editorial forks, restoration, motion, animation and mastering workers through typed assets and tested processing graphs |


## Live execution and operations

| Skill | Activate when | Required output |
|---|---|---|
| [Live media workflow](live-media-workflow/SKILL.md) | Running observable, resumable media jobs, batch processing or live-segment workflows | Event journal, stage manifest, verified artifacts, recovery history and human release decision |

The live workflow is informed by SVT Encore's queue/worker/progress design, ClippyMe's durable jobs/checkpoint recovery, and MediaSkills' probe-before-transform discipline. See [Live Media Workflow Source Adoption 001](../../docs/research/live-media-workflow-source-adoption-001.md).

## Real media inspection

`psf_eval.ffprobe_inspector.FFprobeInspector` performs read-only FFprobe inspection, normalizes media metadata, records source SHA-256/size and retains the raw probe response. Run `tests/test_ffprobe_inspector.py` and the dedicated `PSF Live Media Inspection` workflow to verify actual FFmpeg-generated fixtures. This is an inspector, not yet a transcoder, scheduler or live-stream monitor.


## Runtime and orchestration contracts

Use `psf_eval.runtime_contracts` for the engine-neutral job lifecycle, ordered event envelope, measured progress validation, secret-safe metadata and legal state transitions. These are pure domain contracts; durable storage, event broker, scheduler and dashboard are later implementation missions.

See [ADR-004: Complete Production Architecture](../../docs/architecture/ADR-004-complete-production-architecture.md) and [Build Roadmap 001](../../docs/architecture/BUILD-ROADMAP-001.md).


## Real execution workers

The initial bounded FFmpeg transcode worker is in `psf_eval.ffmpeg_worker`. It writes a unique partial candidate, streams measured progress, supports cancellation and timeouts, independently probes and fully decodes output, verifies source hash stability and atomically promotes validated output. Use only after the dedicated FFmpeg-enabled integration workflow passes.


## Durable job state

Use `psf_eval.job_store.SQLiteJobStore` for local/single-node pilot persistence and `psf_eval.runtime_contracts` for state/event validation. The SQLite implementation is not a distributed scheduler or production PostgreSQL backend. See [Mission 012](../../docs/testing/mission-012-job-runtime.md).


## Audience growth and distribution

| Skill | Activate when | Required output |
|---|---|---|
| [Audience growth intelligence](audience-growth-intelligence/SKILL.md) | Researching audience demand, competitor outliers, trends and comments | Evidence-linked outlier analysis and content briefs |
| [Hook experiment engineering](hook-experiment-engineering/SKILL.md) | Generating and testing opening variants | Three-layer hook candidates, human scorecards and controlled experiment |
| [Platform-native distribution](platform-native-distribution/SKILL.md) | Packaging approved clips for Shorts, Reels, TikTok and other destinations | Per-platform post package and analytics plan |

See [Audience Growth Source Adoption 001](../../docs/research/audience-growth-source-adoption-001.md). Growth intelligence is a separate feedback loop: research demand → select a content angle → design hooks → produce and review → human-approved distribution → measure outcomes → update the next hypothesis. It does not guarantee virality or authorize automatic publishing.


## Growth experiment persistence

Use psf_eval.growth_store.SQLiteGrowthStore to persist experiment hypotheses, approved hook variants, per-platform post records and append-only analytics snapshots. Every metric snapshot must retain capture time, post age, source type and source reference. Human approval is required before a post can be recorded. SQLite is local/single-node only; do not store OAuth secrets or cookies. See ADR-005.


## First-party analytics ingestion

Use first-party-analytics-ingestion and psf_eval.growth_csv.parse_metrics_csv for owner-authorized CSV exports. Require explicit mappings, preserve the export hash and row provenance, and keep blank cells missing. Persist normalized snapshots through psf_eval.growth_store.SQLiteGrowthStore. This parser is not a platform API connector.


## Cross-platform research intelligence

| Skill | Activate when | Required output |
|---|---|---|
| [Agent Reach research intelligence](agent-reach-research-intelligence/SKILL.md) | Researching public audience conversations, creator examples, video transcripts, community discussions, GitHub sources and cross-platform trends | Source-linked research brief with completeness, freshness, access and confidence limitations |

See [Agent Reach Source Adoption 001](../../docs/research/agent-reach-source-adoption-001.md) and [ADR-006](../../docs/architecture/ADR-006-agent-reach-research-connector.md). Agent Reach is a candidate read-only research connector, not a production media engine or publisher. Runtime installation and account access remain deferred.


## Campaign operations

| Skill | Activate when | Required output |
|---|---|---|
| [Campaign clipping operations](campaign-clipping-operations/SKILL.md) | Turning authorized campaign footage into reviewed, platform-specific short-form deliverables | Versioned campaign brief, rights/source manifest, timecoded candidates, hook variants, render matrix, QA/approval records and delivery manifest |

The campaign layer coordinates research, asset registry, editorial clipping, hook experiments, platform profiles, quality review and growth analytics. It does not replace specialist engines. See [ADR-007](../../docs/architecture/ADR-007-campaign-clipping-and-delivery.md).


### Persistent campaign workspace

Use `psf_eval.campaign_workspace.SQLiteCampaignWorkspace` to persist campaign briefs and join them to registered source assets and durable jobs. Create the campaign only after assets have been registered and their rights references match. Attach jobs only after the job journal confirms they exist. Add clips only with source duration, source timecodes, selected platforms, hook layers and context/fidelity gates. Record human review outcome and notes. Export `get_manifest(campaign_id)` for a source-linked campaign snapshot. Campaign state changes are gated; delivery authorization requires an explicit operator reference and does not itself publish. SQLite is single-node pilot storage.


### Campaign batch planning

Use `psf_eval.campaign_batch.CampaignBatchPlanner` after a campaign reaches `ready`. It verifies source files against registered hashes and builds a restart-safe task per source. The task bounds target clip count and duration for OpenShorts. Planning does not submit or execute the engine; use the next execution adapter mission only after the plan and rights are reviewed.


### Controlled batch execution

Use `psf_eval.campaign_batch_executor.CampaignBatchExecutor` only after the campaign is in `processing` and the persisted plan has been reviewed. Pass explicit operator rights confirmation and the exact registered campaign rights-record ID as the evidence reference. The executor creates a durable local job and attaches it to the campaign after OpenShorts accepts the request. Inspect the campaign manifest for task status and engine references. A `submitted-unverified` task must be reconciled manually; never resubmit blindly. This adapter has mocked contract tests only until a live self-hosted engine test passes.


## Ultra Pro production and finishing

| Skill | Activate when | Required output |
|---|---|---|
| [Ultra Pro production](ultra-pro-production/SKILL.md) | Every professional campaign clip and finishing/release decision | Finishing graph, provenance, seven-dimension evidence scorecard, defect report and human decision |

The psf_eval.ultra_pro module defines versioned production profile and quality-gate contracts. It does not render, measure subjective quality automatically or certify broadcast compliance. See [ADR-008](../../docs/architecture/ADR-008-ultra-pro-production-standard.md).


## Finishing graph planning

| Skill | Activate when | Required output |
|---|---|---|
| [Finishing graph planning](finishing-graph-planning/SKILL.md) | Translating source diagnostics into a finishing sequence | Ordered graph or blockers, selected/bypassed/rejected operations, capability evidence and provenance |

Use with source-visual-diagnostics, visual-quality-orchestration and ultra-pro-production. The planner is policy/contract logic only; workers and independent output QA remain separate.


## System-level delivery

| Skill | Activate when | Required output |
|---|---|---|
| [Ultimate system delivery](ultimate-system-delivery/SKILL.md) | Coordinating architecture, milestones, integration and system acceptance | Dependency-aware mission plan, verified implementation, CI evidence and explicit remaining blockers |

Canonical target: [PSF Ultimate System Architecture 001](../../docs/architecture/PSF-ULTIMATE-SYSTEM-ARCHITECTURE-001.md). This is a target architecture, not a claim that the full platform is already operational.
