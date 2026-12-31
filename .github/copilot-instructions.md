# Personal Shorts Factory — engineering instructions

These instructions apply to all work in this repository.

## Mission and architecture

- Build a reliable, rights-aware workflow for turning authorized long-form video into reviewed short-form clips.
- This repository is the orchestration/control layer. Do not duplicate the internals of OpenShorts, ClippyMe or other video engines.
- OpenShorts is the primary engine candidate, not a validated dependency. Never claim compatibility until a reproducible test proves it.
- Colab is a temporary experiment environment, not production scheduling infrastructure.

## Non-negotiable rules

1. Research the current repository and upstream documentation before proposing changes.
2. Separate verified facts, measurements, assumptions and unknowns.
3. Do not process media without documented rights for intended edits and destinations.
4. Never commit secrets, OAuth tokens, cookies, private media, private account identifiers or unredacted logs.
5. Keep public publishing disabled by default. Require per-clip human approval and platform authorization.
6. Prefer small, reversible changes with explicit acceptance criteria.
7. Add tests before or alongside behavior changes. Preserve failing-before/passing-after evidence where practical.
8. Verify outputs, not just process exit codes. Media must be playable and inspected.
9. Do not add dependencies, services or abstractions without a concrete need.
10. Report exactly what was tested and what remains unverified.

## Required change workflow

For non-trivial changes:
1. Search-first investigation and impact map.
2. Short written plan with risks, interfaces and acceptance criteria.
3. Tests or evaluation cases defined before implementation.
4. Small implementation.
5. Independent review for correctness, security, rights and maintainability.
6. Verification: relevant tests, static checks, security checks and artifact inspection.
7. Update docs and record evidence, limitations and rollback path.

## Skill routing

Load only the skills relevant to the task; do not invoke every skill for every change.

- Before milestones or when project health is uncertain: repository-audit (read-only).
- Adding, revising or retiring skills: skill-evaluation.
- External repository/package/model selection: open-source-intelligence, supply-chain-security.
- OpenShorts execution/API/MCP: openshorts-engine-adapter; read the native skill and API reference at the pinned fork SHA.
- ClippyMe execution/reliability patterns: clippyme-engine-adapter; validate preflight, checkpoint, retry, recovery and output QA claims with tests.
- Comparing moment detection across engines: highlight-engine-benchmark; retain candidate pools and human-rated evidence.
- Cross-boundary or difficult-to-reverse decisions: engineering-council.
- New interfaces or behavior: test-design-and-contracts, media-pipeline-tdd.
- Multi-stage media job execution: media-workflow-execution plus relevant specialist skills.
- Audio, codecs, timestamps, subtitles and rendering: media-signal-engineering.
- ASR, word timing, subtitle generation and animated captions: live-caption-engineering.
- Opening moments and hook edits: hook-intelligence.
- Source inspection and defect diagnosis: source-visual-diagnostics.
- Choosing and ordering enhancement stages: visual-quality-orchestration.
- Upscaling, denoising and restoration: super-resolution-restoration.
- Frame interpolation and stabilization: motion-and-stabilization.
- Colour management and grading: colour-and-image-science.
- Quality comparisons and improvement claims: perceptual-video-quality and media-quality-evaluation.
- Long-running jobs and retries: observability-and-recovery, reliability-recovery.
- Completion and release: verification-release, rights-security.

Specialist outputs must feed one evidence ledger and decision record. Research recommends; implementation changes code; independent review challenges; verification reports actual results.

## Visual-quality rules

- Diagnose defects before applying enhancement.
- Keep the original immutable and compare against a matched control.
- Do not treat 8K resolution, high bitrate, a model score or an attractive still frame as proof of quality.
- Inspect temporal consistency, faces, text, fine details, colour, motion and playback at the intended delivery size.
- Record exact upstream commits, model/checkpoint hashes, licences, parameters, hardware, runtime and failures.
- Human review is mandatory where restoration may alter identity, text, logos or semantic details.
- Do not claim an improvement without reproducible baseline comparisons and visual review.

## Integration discipline

- Prefer narrow adapters around proven external engines over copying or merging entire applications.
- Pin and record exact upstream commit/version for every integration experiment.
- Compare alternatives using identical authorized fixtures and versioned metrics.
- Keep engine-specific types out of the factory's public contract.
- Require contract tests, failure-mode tests and an explicit rollback route before adopting an adapter.


## Unified media production

- Treat PSF as the control plane and media provenance authority; external tools are replaceable specialist workers.
- Before routing a job, consult docs/integration/media-capability-registry-001.md and docs/architecture/ADR-002-unified-media-capability-architecture.md.
- Use engine-routing for any multi-engine processing plan and animation-pipeline for 2D/3D/generative animation.
- Keep original assets immutable; each derived asset needs a parent hash, transformation lineage, engine/model versions and independent validation.
- Select the smallest processing graph justified by source defects and creative intent. Clean HD may bypass restoration; animation/generative transformation is a distinct workflow, not an automatic enhancement.
- Treat HD/4K/8K as resolution profiles, never quality grades. Preserve colour/HDR/frame metadata and benchmark at matched display conditions.
- Verify licences separately for code, plugins, models, checkpoints, datasets, fonts, music and generated outputs. No candidate becomes an approved dependency by appearing in a registry.
- Require stage-level contract tests, representative fixtures, decode/playback checks, perceptual review and human approval. Publishing remains separately disabled.
\n\n## Asset and processing graph contracts\n\n- Use `psf_eval.media_contracts` for versioned MediaAsset, MediaCapability, ProcessingPlan, ProcessingRun, DerivedAsset and QualityAssessment records.\n- Every derived asset must retain parent asset IDs, content hash, transformation identity, parameter digest and independent validation record.\n- Processing plans may use only registered assets or declared outputs of upstream stages; stage dependencies must be explicit and acyclic.\n- Only capabilities that passed contract verification or stronger evidence states may be scheduled. Rights record IDs must match the source asset.\n
- External skill libraries: run skill-source-adoption before adding anything; popularity alone is not evidence. Record exact source revisions, file hashes, licences, scripts, dependencies and model/data terms.
- Before invoking FFprobe/FFmpeg wrappers or media scripts, load media-command-library; inspect first, use verified paths and structured outputs, preserve originals and validate candidate outputs.
- When learning from a reference film, use reference-film-analysis and distinguish measured, observed and interpreted claims. Do not copy a creator's distinctive expression as a default.
- For external cutaways, use broll-provenance; preserve source URLs, creator, rights basis, time ranges, transcript anchors and approval state.

- Skill performance claims: use `psf_eval.skill_evaluation` and docs/evaluation/skill-evaluation-lab-001.md. Pin task/toolset/model/runtime; compare baseline vs treatment; require human evidence-backed scores; critical safety/rights failures veto any mean score. The evaluator validates records only and does not execute agents or certify quality.

- Multi-engine production: load engine-cooperation and read docs/architecture/ADR-003-cooperative-media-production-system.md. Treat OpenShorts as primary editorial candidate, ClippyMe as secondary/reliability reference, and AI-Youtube-Shorts-Generator as benchmark. Never chain full clippers by default. Validate every engine edge for codec, geometry, timing, VFR, colour/HDR, audio, API, security and rights. Preserve immutable artifacts and independent QA. 8K is a delivery profile, not evidence of native detail. Animation is a separate authored branch; generative transformations require explicit intent and provenance.


- Live media operations: load live-media-workflow for observable, resumable jobs. Use SVT Encore as a source for queue/worker/progress patterns and ClippyMe for checkpoint/recovery patterns, not as unreviewed dependencies. Emit only measured progress; persist state and idempotency; retry transient failures only; verify outputs independently before promotion.
- Real media inspection: use `psf_eval.ffprobe_inspector.FFprobeInspector` for read-only FFprobe inspection. Preserve raw probe, source hash and byte size. Never infer metadata from filenames. Use the dedicated FFmpeg-enabled CI workflow to exercise real synthetic fixtures.


- Complete system design: read docs/architecture/ADR-004-complete-production-architecture.md before changing control-plane boundaries or deployment assumptions. Follow docs/architecture/BUILD-ROADMAP-001.md; parallelize only workstreams with stable interfaces.
- Runtime lifecycle/events: use psf_eval.runtime_contracts. Persist state before emitting events; enforce sequence/idempotency at the storage boundary; report only measured progress; never put credentials or private content in event metadata.
- Build order: real FFmpeg worker -> durable job/event store -> private vertical slice -> one primary editorial engine -> transcript/highlight/reframe/captions -> human review UI -> secured private deployment. Do not begin public publishing or broad microservices prematurely.


- FFmpeg execution: use `psf_eval.ffmpeg_worker.FFmpegTranscodeWorker` only for bounded transcodes. Preserve source; use unique partial outputs; never shell-interpolate arguments; independently probe and fully decode; verify hashes; promote only validated artifacts. A CI pass is required before claiming execution reliability.


- Durable local job state: use `psf_eval.job_store.SQLiteJobStore` only for local/single-node pilot use. Preserve append-only ordered events, transactionally update snapshots, enforce legal state transitions and idempotency, and never treat SQLite as a distributed queue. PostgreSQL, transactional outbox, broker and scheduler require separate implementation and verification.


- Audience and trend research: load audience-growth-intelligence; use evidence-linked outliers and per-creator/platform/format median baselines.
- Opening variants and hook tests: load hook-experiment-engineering and hook-intelligence; require visual, verbal and on-screen text layers, source fidelity, payoff alignment and human review.
- Multi-platform packaging: load platform-native-distribution; separate platform post records and metrics, preserve a clean master, verify account/API authorization and require human approval.
- Growth measurement: use `psf_eval.growth_intelligence`; hook scores are editorial rubrics, not virality probabilities. Never combine platform baselines or rank creators by raw views alone.
- External audience-data providers: no paid API, account, scraper or credentials without an explicit approved decision. Prefer official APIs and first-party exports; do not bypass platform access controls.


## Audience growth and platform experiments

- Use audience-growth-intelligence for audience demand, dated trend evidence, account-specific outlier research and comment themes.
- Use hook-intelligence and hook-experiment-engineering for source-faithful three-layer hooks, payoff gates and control/treatment design.
- Use platform-native-distribution for per-platform media/metadata adaptation and release checks.
- Persist hypotheses, human-approved variants, post records and source-linked analytics snapshots with psf_eval.growth_store.
- Never compare raw views across different accounts/platforms/formats as if they were equivalent. Missing metrics are unknown, not zero. Keep snapshots append-only.
- Publishing remains disabled by default. Do not connect unofficial scraping, browser login automation, cookies or platform accounts without a separate approved integration mission.
- See ADR-005 for the growth intelligence and distribution architecture.


- For creator-authorized analytics CSV files, use first-party-analytics-ingestion and psf_eval.growth_csv. Require explicit column mappings and source provenance; never convert blank metrics to zero. Store normalized observations through psf_eval.growth_store. No unofficial login scraping or cookie-based access.


## Agent Reach and cross-platform research

- Use agent-reach-research-intelligence for bounded research across public web, YouTube transcripts, Reddit/community discussions, public creator examples, GitHub and other verified channels.
- Prefer official APIs, first-party exports and anonymous public sources. Agent Reach is a candidate connector, not an assumed installed tool.
- Pin upstream versions and verify each channel action. Declared channel support is not proof of complete data retrieval.
- Do not import, request, expose, log or store browser cookies, passwords, tokens or browser profiles. Do not automate login, bypass access controls, solve CAPTCHAs, evade rate limits or rotate accounts/backends to bypass blocks.
- Stop on login requirements, platform blocks, rate limits or unclear permission. Preserve source URL, query, retrieval time, publication time, backend, completeness and provenance.
- Upstream documentation currently conflicts about Chrome-cookie import; PSF's stricter no-cookie policy applies regardless. See ADR-006 and the source-adoption report.
- Do not install Agent Reach in Android or production until platform/browser compatibility, dependency licences and security are independently tested.


## Campaign clipping operations

- Use campaign-clipping-operations and psf_eval.campaigns for campaign brief, audience, objective, core message, CTA, rights-cleared source assets, selected platforms and per-platform clip profiles.
- Keep campaign facts/proof points separate from audience research hypotheses and creative interpretation.
- Every clip must retain source asset and exact in/out timecodes; context and source fidelity are hard gates.
- Each destination has an explicit versioned platform profile. Do not assume one export fits all platforms.
- Require technical, factual, brand, accessibility and human review of the rendered clip before approval.
- Campaign approval is not publication authorization. Keep public publishing disabled unless a separate authorized distribution gate passes.
- See ADR-007 for campaign orchestration and mission sequence.


- Use `psf_eval.campaign_workspace.SQLiteCampaignWorkspace` to join campaign briefs, rights-matched registered source assets, durable job IDs, timecoded clip candidates and human review outcomes.
- Campaign workspace and asset/job repositories must share the same SQLite database in the local pilot. Do not create shadow copies of asset or job records.
- Require registered source media and matching rights record IDs before campaign creation; clip ranges must fit the independently probed source duration.
- Preserve reviewer identity and review notes. Campaign approval requires every clip to be approved; internal delivery authorization requires an explicit authorization reference. This is not social-platform publishing authorization.
- Campaign manifest must preserve source hashes, job snapshots, clip metadata, state and audit events. Never store credentials, cookies or private platform tokens in campaign records.


- Use `CampaignBatchPlanner` to create a persistent, source-hash-verified plan; use `CampaignBatchExecutor` only when the campaign is in processing.
- Batch submission requires explicit operator rights confirmation and the exact campaign rights-record reference. Recheck source hashes before upload.
- Persist a local job for each accepted engine job and attach it to the campaign. Do not blindly retry submitted or submitted-unverified tasks.
- Campaign manifests may expose source hashes and engine IDs but must not expose local filesystem source paths, credentials or cookies.
- Fake adapter CI is not proof of live OpenShorts execution. Keep polling, artifact retrieval, candidate normalization and rendered output QA as separate gates.


## Ultra Pro production standard

- Apply ADR-008 and the ultra-pro-production skill to professional campaign outputs.
- Use psf_eval.ultra_pro.evaluate_ultra_pro as an evidence gate, not a media-quality oracle.
- Require all seven dimensions: technical, visual, audio, captions, editorial, brand and accessibility.
- Missing evidence, failed checks, mismatched profiles, unresolved major defects, failed decode, unverified source fidelity or missing human review cannot pass.
- A blocker is a hard failure; a major defect requires remediation/review. Never average away a critical defect.
- Preserve source media, processing lineage and matched controls. Do not equate resolution, bitrate or model scores with perceived quality.
- Do not claim Ultra Pro, broadcast-ready or streaming-grade compliance until representative real outputs pass independent technical and human evaluation against an explicit profile.


## Finishing graph planning

- Use psf_eval.finishing_graph only after source diagnostics; only confirmed defects with evidence references select operations.
- Require exact source hash and rights-record continuity, target profile, matching capability operation and capability evidence state of contract-passed, quality-passed or approved.
- Preserve operator rejections; never silently substitute a worker.
- Keep the original immutable; every planned stage has explicit dependencies and derived output identity.
- A finishing graph is a plan, not execution or proof of improvement. Compare every executed stage against a matched untouched control and independently validate outputs.
