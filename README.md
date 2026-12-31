# Personal Shorts Factory

A staged, evidence-led control and orchestration layer for turning **authorized** long-form video into reviewed short-form exports and, later, approved platform publications.

This repository is not a video-processing engine. It coordinates experiments and integrations with existing engines rather than copying or rewriting them.

## Mission 001: prove one reliable clip pipeline

**Initial acceptance target**
- One source video that the operator owns or is explicitly authorized to edit.
- A five-clip candidate set.
- Each accepted clip is a playable MP4 with intentional 9:16 framing, readable captions, intelligible audio, and preserved context.
- Human review before any public publication.
- A recorded result for each experiment, including failures.

## Current engineering decisions

- **Primary engine candidate:** [OpenShorts](https://github.com/mutonby/openshorts), subject to deployment and compatibility tests.
- **Reliability-pattern reference:** [ClippyMe](https://github.com/fralapo/clippyme). Evaluate recovery, job state, quality checks, and publishing safeguards selectively; do not merge the whole application.
- **Algorithm benchmark:** [AI-Youtube-Shorts-Generator](https://github.com/richardsowusu35-max/AI-Youtube-Shorts-Generator). Use for comparative research, not as the production engine.
- **This repository:** orchestration, configuration examples, rights records, acceptance tests, experiment results, and adapters.

These are engineering hypotheses, not proof that an end-to-end workflow currently runs.

## Safety and operating rules

1. Process only source media the operator owns or has documented permission to edit and publish.
2. Keep API keys, OAuth tokens, cookies, private source media, generated private media, and personal account data out of Git.
3. Use environment variables or a secret manager for credentials. Commit only redacted examples.
4. Require human approval of every clip before public posting.
5. Start with local/private/unlisted test outputs. Do not enable unattended public publishing until platform authorization, account eligibility, rights, and quality gates have been verified.
6. Treat Colab as a temporary experiment environment, not an always-on scheduler.
7. Check licenses for the full dependency tree before commercial use.

## Planned experiments

| ID | Experiment | Evidence to record |
|---|---|---|
| E01 | Transcription | Word accuracy, timestamps, language, failure cases |
| E02 | Moment selection | Human-rated relevance, context completeness, ranking quality |
| E03 | Reframing | Face/speaker tracking, composition, crop failures |
| E04 | Editorial quality | Caption readability, cut quality, audio, context, MP4 playback |
| E05 | Publishing | Authorization, upload result, metadata, retries, duplicate prevention |

## Unified media capability architecture

PSF is designed as the coordination and provenance layer for cooperating specialist engines: editorial clipping, visual restoration, motion processing, 2D/3D animation, generative workflows and final mastering. Processing is defect- and intent-driven; not every source passes through every engine. HD/4K/8K are delivery profiles, not quality guarantees.

- [Unified Media Capability Architecture (ADR-002)](docs/architecture/ADR-002-unified-media-capability-architecture.md)
- [Media Capability Registry 001](docs/integration/media-capability-registry-001.md)

All additional tools remain candidates until isolated execution, licence/security review, adapter tests, output QA and human review pass.

## Repository map

- `docs/architecture/`: architecture decisions and integration boundaries.
- `docs/operations/`: rights, privacy, and publishing controls.
- `docs/testing/`: experiments and acceptance criteria.
- `config/`: safe example configuration only.
- `notebooks/`: temporary cloud-notebook instructions and experiments.

## Status

**Not production-ready.** No successful end-to-end run has been established. The next milestone is to validate the processing path on one authorized sample before implementing publishing automation.


### Executable media contracts

The first versioned asset/graph contract implementation is in `src/psf_eval/media_contracts.py`, with tests in `tests/test_media_contracts.py`. It defines media assets, capability records, processing plans/stages, run records, derived-asset lineage and quality assessments. These are metadata contracts, not a connected media storage service or execution scheduler.


## External engineering and media skill libraries

PSF selectively adapts practices from established agent skill repositories rather than installing entire collections. The current intake covers Superpowers, ECC, Matt Pocock's engineering skills, Anthropic's skills examples, VideoDB skills, MediaSkills and a video-editing skill collection.

- [External Skill Library Intake 001](docs/research/external-skill-library-intake-001.md)
- [Skill source adoption procedure](engineering/skills/skill-source-adoption/SKILL.md)
- [Reference film analysis](engineering/skills/reference-film-analysis/SKILL.md)
- [B-roll provenance](engineering/skills/broll-provenance/SKILL.md)
- [Media command library](engineering/skills/media-command-library/SKILL.md)

No hosted media service, external SDK, script bundle, model or new production engine was installed as part of this research. Every candidate remains subject to licence, security, compatibility and quality evaluation.


## Cooperative media production

The forks and specialist engines are designed to cooperate through typed assets, adapters and a gated processing DAG—not by merging applications or chaining every engine. The production architecture covers editorial clipping, HD/4K/8K delivery, defect-specific restoration, motion, 2D/3D animation, generative treatments, compositing, sound and mastering.

- [ADR-003: Cooperative Multi-Engine Media Production System](docs/architecture/ADR-003-cooperative-media-production-system.md)
- [Engine cooperation skill](engineering/skills/engine-cooperation/SKILL.md)

This is an architecture and skills milestone. The adapters, restoration workers and animation workers still require isolated execution and acceptance tests before production use.


### Shared engine interoperability contracts

The first executable interoperability contracts are in `src/psf_eval/engine_interop.py`, with tests in `tests/test_engine_interop.py`. They define normalized media profiles, worker input requirements, compatibility checks and a common specialist-stage adapter protocol. The included fake adapter is a contract fixture only; no real media engine has been connected by this milestone.


### Mission 009 verification

- [Shared media interoperability contracts and test report](docs/testing/mission-009-interoperability-contracts.md) — 66 unit tests passed in CI. This validates metadata and adapter contracts, not real engine integration.


### Live media workflow and real inspection

- [Live media workflow skill](engineering/skills/live-media-workflow/SKILL.md)
- [Live workflow source adoption record](docs/research/live-media-workflow-source-adoption-001.md)
- [FFprobe inspector](src/psf_eval/ffprobe_inspector.py)
- [FFprobe inspector tests](tests/test_ffprobe_inspector.py)
- [FFmpeg-enabled CI workflow](.github/workflows/psf-live-media.yml)

The inspector invokes FFprobe read-only, stores the source SHA-256 and byte size, normalizes probe metadata and retains the raw response. CI generates a synthetic media fixture and inspects it with real FFmpeg/FFprobe. This does not yet implement a worker queue, live progress dashboard, transcoder adapter, stream capture or publishing.


### Mission 010 — live workflow foundation

- [Live media workflow source adoption](docs/research/live-media-workflow-source-adoption-001.md)
- [Mission 010 verification and limitations](docs/testing/mission-010-live-inspection.md)
- FFprobe inspector and generated-media test are committed; the first CI run preceded the new integration test, so execution of that fixture remains unverified.


## Complete production architecture

- [ADR-004: Complete PSF Production Architecture](docs/architecture/ADR-004-complete-production-architecture.md)
- [Build Roadmap 001](docs/architecture/BUILD-ROADMAP-001.md)
- [Runtime lifecycle and event contracts](src/psf_eval/runtime_contracts.py)
- [Runtime contract tests](tests/test_runtime_contracts.py)

PSF's target is a modular production control plane with isolated CPU/GPU/live workers, durable job/event state, immutable asset lineage, independent QA and human release. The roadmap deliberately starts with a private single-worker vertical slice before distributed infrastructure.


### Mission 011 — bounded FFmpeg worker (verification in progress)

- [FFmpeg transcode worker](src/psf_eval/ffmpeg_worker.py)
- [FFmpeg worker integration tests](tests/test_ffmpeg_worker.py)

The worker writes to a unique partial file, reports FFmpeg progress, enforces a timeout/cancellation event, independently probes and fully decodes the output, checks source hash stability and atomically promotes a validated artifact. The Mission 011 report records the successful FFmpeg-enabled CI run #9 (89 tests); additional timeout/crash-recovery hardening remains.


### Mission 012 — durable local job/event runtime

- [Runtime lifecycle and event contracts](src/psf_eval/runtime_contracts.py)
- [SQLite job/event store](src/psf_eval/job_store.py)
- [Runtime contract tests](tests/test_runtime_contracts.py)
- [Job-store tests](tests/test_job_store.py)
- [Mission 012 verification report](docs/testing/mission-012-job-runtime.md)

The file-backed SQLite pilot store persists ordered job events and snapshots transactionally, enforces legal lifecycle transitions and idempotency, and recovers state after reopening. CI: 92 unit tests passed with five FFmpeg-dependent skips; the dedicated FFmpeg-enabled suite passed all 97 tests. PostgreSQL, broker, scheduler, API and dashboard remain future stages.


### Mission 013 — private production vertical slice

- [Private workflow orchestrator](src/psf_eval/private_workflow.py)
- [Private workflow integration tests](tests/test_private_workflow.py)
- [Private production workflow skill](engineering/skills/private-production-workflow/SKILL.md)

Connects the file-backed SQLite job/event store to the bounded FFmpeg worker: default-deny operator rights confirmation, source preflight, lifecycle persistence, measured progress events, independently validated private MP4, atomic provenance manifest and mandatory `review_required` state. Public distribution remains explicitly unauthorized. Verified by FFmpeg-enabled CI #16: 100 tests passed, including the real private workflow, rights denial and cancellation persistence. This remains a local single-worker pilot, not a deployed production service.


### Mission 014 — OpenShorts adapter foundation

- [OpenShorts REST adapter](src/psf_eval/openshorts_adapter.py)
- [Adapter contract tests](tests/test_openshorts_adapter.py)
- [Mission 014 report](docs/testing/mission-014-openshorts-adapter.md)

The adapter submits rights-confirmed local files to a trusted self-hosted OpenShorts endpoint, polls asynchronous job state and normalizes candidate clip metadata. It deliberately exposes no publishing method and does not yet retrieve or accept output artifacts. Mocked adapter contract tests passed in CI #18 (107 tests); live engine execution and output-quality validation remain outstanding.


### Mission 015 — secure artifact ingestion

- [Artifact retriever](src/psf_eval/artifact_retrieval.py)
- [Artifact retrieval tests](tests/test_artifact_retrieval.py)

Mission 015 adds bounded same-origin retrieval, redirect rejection, deterministic PSF filenames, no-overwrite promotion, FFprobe inspection, duration checks, full FFmpeg decode and SHA-256 provenance. CI and live OpenShorts-server execution are separate acceptance gates.


### Mission 016 — persistent asset registry

- [SQLite asset registry](src/psf_eval/asset_registry.py)
- [Asset registry tests](tests/test_asset_registry.py)

The registry shares the durable job database, verifies on-disk size and SHA-256 before registration, links assets to existing jobs, enforces parent-before-child provenance and matching rights references, and supports restart-safe retrieval. A bridge registers fully decoded OpenShorts outputs as derived assets with source lineage. It stores metadata only; it does not move media files or replace object storage. SQLite remains a single-node pilot implementation. CI #173 passed 118 tests (7 FFmpeg-dependent skips); FFmpeg-enabled CI #26 passed all 125 tests.


### Audience growth and hook engineering
- [Audience growth source adoption report](docs/research/audience-growth-source-adoption-001.md)
- [Audience growth intelligence skill](engineering/skills/audience-growth-intelligence/SKILL.md)
- [Hook experiment engineering skill](engineering/skills/hook-experiment-engineering/SKILL.md)
- [Platform-native distribution skill](engineering/skills/platform-native-distribution/SKILL.md)
- [Hook scoring and performance analysis contracts](src/psf_eval/growth_intelligence.py)

This is a research and measurement foundation, not a viral guarantee. Publishing remains disabled pending rights, authorization and human approval. CI: 146 unit tests passed (7 FFmpeg-dependent skipped); FFmpeg-enabled CI passed all 153 tests.


## Audience growth intelligence and distribution

- [ADR-005: Growth Intelligence and Distribution Architecture](docs/architecture/ADR-005-growth-intelligence-and-distribution.md)
- [Persistent growth experiment store](src/psf_eval/growth_store.py)
- [Growth store tests](tests/test_growth_store.py)
- [Growth source-adoption research](docs/research/audience-growth-source-adoption-001.md)

PSF now has a durable local record for growth hypotheses, control/treatment hook variants, per-platform post records and source-linked analytics snapshots. This is a measurement foundation, not an automated publisher or a guarantee of reach. Platform integrations, actual audience experiments and analytics ingestion remain separate acceptance gates.


### First-party analytics CSV ingestion

- [CSV normalizer](src/psf_eval/growth_csv.py)
- [CSV parser tests](tests/test_growth_csv.py)
- [Analytics ingestion skill](engineering/skills/first-party-analytics-ingestion/SKILL.md)

The importer uses explicit field mappings and preserves export hashes and row references. It parses owner-supplied exports only; it does not connect to social accounts or fetch data.


## Cross-platform research intelligence

PSF now includes an Agent Reach source-adoption assessment and a portable research skill. Agent Reach is an optional read-only research connector candidate for public web sources, video transcripts, community discussions, creator examples and GitHub engineering evidence. It is not installed or connected to PSF; browser/session and channel limitations are documented.

- [ADR-006: Agent Reach Research Connector](docs/architecture/ADR-006-agent-reach-research-connector.md)
- [Agent Reach Source Adoption 001](docs/research/agent-reach-source-adoption-001.md)
- [Agent Reach Research Intelligence skill](engineering/skills/agent-reach-research-intelligence/SKILL.md)


## Campaign clipping operations — Mission 027

- [ADR-007: Campaign clipping and delivery](docs/architecture/ADR-007-campaign-clipping-and-delivery.md)
- [Campaign contracts](src/psf_eval/campaigns.py)
- [Campaign contract tests](tests/test_campaigns.py)
- [Campaign clipping operations skill](engineering/skills/campaign-clipping-operations/SKILL.md)

Campaigns now have explicit contracts for objective, audience, message, CTA, rights-cleared source assets, selected platforms, platform-specific clip profiles, source timecodes, hook layers, context/fidelity checks and human approval. This is an orchestration foundation. It does not yet batch-run OpenShorts, create platform renders, operate a review UI or publish. See ADR-007 for the staged delivery plan.


## Mission 028 — persistent campaign workspace

- [Campaign workspace repository](src/psf_eval/campaign_workspace.py)
- [Campaign workspace tests](tests/test_campaign_workspace.py)

Mission 028 joins campaign briefs to the existing SQLite asset registry and durable job journal. It validates that source assets exist and carry the campaign's registered rights reference, persists platform-specific clip candidates and source timecodes, attaches existing jobs, records reviewer decisions and notes, and emits a campaign manifest with source hashes, job snapshots, clips and audit events. Campaign state transitions require all clips to be human-approved before campaign approval and an explicit authorization reference before the internal delivery-authorized state. The manifest explicitly keeps public publishing disabled. This is a local/single-node pilot repository, not a distributed production service or a full review UI.


### Mission 029 — persistent campaign batch planner

- [Campaign batch planner](src/psf_eval/campaign_batch.py)
- [Batch planner tests](tests/test_campaign_batch.py)

Mission 029 builds a deterministic, persisted request plan for each authorized campaign source. It checks campaign readiness, source rights references, source-file existence, byte size and SHA-256 stability, probed duration, and bounded OpenShorts clip-count/duration parameters. It produces one bounded task per registered source and supports restart-safe retrieval and idempotent plan IDs. It does **not** submit jobs to OpenShorts or claim that the engine is live. Unit CI: 180 passed, 7 FFmpeg-dependent skipped. FFmpeg-enabled CI: 187 passed with FFmpeg 8.0.1 and FFprobe installed.


### Mission 030 — controlled campaign batch submission

- [Campaign batch executor](src/psf_eval/campaign_batch_executor.py)
- [Batch executor tests](tests/test_campaign_batch_executor.py)

Mission 030 submits persisted batch tasks through the existing OpenShorts adapter, after the campaign reaches processing and the operator confirms rights using the campaign's exact registered rights-record reference. Each accepted engine job receives a durable local PSF job record and is linked to the campaign. Task submission state and engine references are included in the campaign manifest and audit events; source filesystem paths are excluded from the public manifest view. Duplicate submission is suppressed. Failed submissions are recorded, and ambiguous remote acceptance is quarantined as submitted-unverified rather than blindly retried. No publisher is exposed. Unit CI: 187 passed, 7 FFmpeg-dependent skipped. FFmpeg-enabled CI: 194 passed with FFmpeg 8.0.1 and FFprobe. Tests use a fake OpenShorts adapter; a live self-hosted OpenShorts server has not yet been exercised.


## Mission 036 — Ultra Pro production and finishing standard

- [ADR-008: Ultra Pro production and finishing](docs/architecture/ADR-008-ultra-pro-production-standard.md)
- [Ultra Pro quality-gate contracts](src/psf_eval/ultra_pro.py)
- [Ultra Pro acceptance tests](tests/test_ultra_pro.py)
- [Ultra Pro production skill](engineering/skills/ultra-pro-production/SKILL.md)

Ultra Pro is a multidimensional, evidence-backed acceptance standard covering technical integrity, picture, audio, captions, editorial quality, brand compliance and accessibility. The new gate requires evidence for every dimension, independent full decode, source-fidelity confirmation, word-synchronized captions and human review. Blocker defects fail; major defects or missing evidence require review. A high score cannot compensate for a failed dimension. These are contracts and tests, not a claim that PSF already has a complete finishing renderer or perceptual QA engine.


## Mission 037 — Defect-driven finishing graph planner

Added `psf_eval.finishing_graph` to translate confirmed, evidence-backed source defects into a minimal ordered finishing graph. It requires exact source hash and rights-record continuity, a target profile, matching registered capabilities at contract-passed/quality-passed/approved evidence state, and records selected/bypassed/rejected operations, dependencies, input/output asset IDs, parameter digests and a deterministic graph digest. The planner does not execute media workers or claim quality improvement. See [ADR-009](docs/architecture/ADR-009-finishing-graph-planner.md), [planner](src/psf_eval/finishing_graph.py), [tests](tests/test_finishing_graph.py) and [skill](engineering/skills/finishing-graph-planning/SKILL.md).


## PSF Ultimate System Architecture

The system-wide target architecture, bounded contexts, canonical data model, state machines, worker contracts, Ultra Pro quality gates, deployment strategy, security, observability, operator workspaces and phased delivery plan are documented in [PSF Ultimate System Architecture 001](docs/architecture/PSF-ULTIMATE-SYSTEM-ARCHITECTURE-001.md). The architecture describes the target system; it does not claim all components are implemented or production-deployed. The [ultimate-system-delivery skill](engineering/skills/ultimate-system-delivery/SKILL.md) governs mission sequencing and verification.
