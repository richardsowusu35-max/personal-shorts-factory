# PSF Build Roadmap 001 — Complete System, Fast Verified Delivery

**Date:** 2026-12-31
**Branch:** mission-001/integration-foundation
**Principle:** Parallelize independent work; serialize irreversible integration gates. Every mission ends with code, tests, evidence and a decision.

## Mission sequence

| Mission | Deliverable | Exit evidence |
|---|---|---|
| 010 | FFprobe source inspector | Real generated fixture inspected by CI; malformed inputs fail safely |
| 011 | FFmpeg execution worker | Real transcode, progress parsing, cancellation/timeout, output probe + full decode, immutable source | **Implemented; FFmpeg-enabled CI passed 89 tests** |
| 012 | Durable job/event runtime | Persisted state machine, ordered events, idempotency, restart recovery tests | **Local SQLite pilot implemented; 97-test FFmpeg-enabled CI passed. PostgreSQL/broker/scheduler remain.** |
| 013 | Local private vertical slice | Authorized source -> inspect -> transcode -> artifact manifest -> private preview | **Implemented and verified; 100 FFmpeg-enabled tests passed** |
| 014 | Primary editorial adapter (OpenShorts) | Async submit/poll/cancel, candidate normalization, rights gate, fixture end-to-end |
| 015 | Transcription + highlight evaluation | Word timing, transcript provenance, human-labelled benchmark and selection quality |
| 016 | Reframe/caption production | Vertical crop, speaker tracking, captions, timing and readable-output QA |
| 017 | Operator review interface | Job timeline, event stream, candidate player, annotations and explicit approval |
| 018 | Production persistence/security | PostgreSQL, object storage, authentication, worker sandbox, backups and audit |
| 019 | Private production pilot | Repeated real workloads, recovery drills, cost/resource measurements and acceptance |
| 020 | Secondary workers | ClippyMe challenger; restoration/motion/animation adapters only where validated |
| 021 | Live segment workflows | Authorized segment ingest, timecode continuity, rolling buffer, latency/recovery tests |
| 022 | Controlled delivery | Export manifests, destination-specific policy and approval tokens; publishing remains separately gated |

## Fast execution strategy

### Parallel workstreams
A. Runtime contracts and scheduler.
B. FFmpeg and media signal pipeline.
C. Editorial intelligence and adapter evaluation.
D. Review/quality and human workflow.
E. Security, rights, storage and operations.

Workstreams may proceed in parallel once interfaces are stable. Integration occurs only against versioned contracts and synthetic fixtures first.

### Do not parallelize these risky steps
- Do not connect two full editorial engines in the same pipeline before one has passed.
- Do not add restoration, interpolation and generative stages before a baseline is measured.
- Do not implement publishing before rights, security, quality and review are proven.
- Do not build distributed infrastructure before a local vertical slice establishes workload needs.

## Definition of done for every mission
1. Requirement and failure modes stated.
2. Tests written before or alongside implementation.
3. Source files read back from the target branch.
4. Unit tests and realistic integration tests run.
5. Logs and test counts checked; skipped tests reported.
6. Security/rights/licence implications documented.
7. README and skill routing updated.
8. Commit SHA and rollback path recorded.
9. Explicitly list what is still not proven.

## First 3 immediate actions
1. Run and confirm the FFprobe fixture test in CI (the previous 66-test run preceded its inclusion).
2. Implement FFmpeg worker using -progress pipe:1, -nostdin, fixed argument arrays, bounded timeout, cancellation and unique partial output.
3. Independently FFprobe and fully decode output; hash source before/after; write an artifact manifest.

## Performance and cost gates
Measure wall time, CPU, peak memory, VRAM, temporary disk, output size, queue wait, retries and cost per approved minute. Do not state an SLA or production throughput before representative workload measurements.


## Mission 013 implementation note

`src/psf_eval/private_workflow.py` now connects rights preflight, the SQLite event journal, measured FFmpeg progress, independent media validation and a private provenance manifest. Successful jobs stop at `review_required`; they are not auto-approved, completed or published. Integration tests cover the real FFmpeg path, rights denial and cancellation persistence. This remains a local single-worker vertical slice; it is not a distributed scheduler or production deployment.


## Mission 014 implementation note

The OpenShorts REST adapter is implemented in `src/psf_eval/openshorts_adapter.py`. It supports bounded local-file multipart submission, explicit rights confirmation, HTTPS for remote endpoints, async status normalization and candidate clip metadata validation. It has no publishing method and does not yet retrieve artifacts. Mocked HTTP contract tests are in `tests/test_openshorts_adapter.py`. The live self-hosted engine and quality gates remain outstanding.


## Mission 016 implementation note

Added `SQLiteAssetRegistry` and tests. It stores source/derived asset metadata, hashes, rights references, job links and transformation lineage in the same SQLite database as the event journal. Registration re-hashes the file, rejects mismatched size/hash, requires an existing job, enforces parent-before-child lineage and rights continuity, and supports idempotent re-registration. This is a single-node persistence foundation, not a distributed production asset service. CI evidence pending.


## Audience growth system — Mission 018 (foundation added)
Added three cooperating skills and the `psf_eval.growth_intelligence` contract module:
- audience/competitor outlier research using account-specific medians;
- hook variants with visual, verbal and text layers, fidelity/payoff gates;
- platform-native post packaging and separate analytics records.
Source adoption report evaluates ScrapeCreators, Vyral Content Skills, OpenShortForm and Viral Camp. No paid API, scraper, social account or publisher was connected. CI passed: unit workflow 125 passed/7 skipped and FFmpeg-enabled workflow 132 passed. Next: build first-party post/experiment persistence and ingest authorized platform analytics exports.


## Mission 019 — persistent growth experiment and analytics store

Added src/psf_eval/growth_store.py, tests, and src/psf_eval/growth_csv.py. The SQLite pilot persists experiment hypotheses, control/treatment variants, approved per-platform post records and append-only analytics snapshots with elapsed post age and source provenance. CSV normalization requires explicit mappings and preserves missing values, file hash and row provenance. Lifecycle gates require approved variants, running experiments, a platform post receipt and published posts before analytics can be recorded. See ADR-005. No platform account, analytics API, scraper or publisher is connected. Unit CI #217 passed 146 tests (7 skips); FFmpeg-enabled CI #40 passed all 153 tests.

## Next growth milestones

- Mission 020: first-party analytics CSV normalization (explicit mappings, export hash and row provenance); implemented and verified in psf_eval.growth_csv.
- Mission 021: official analytics API adapters and platform-specific metric dictionaries, subject to current official documentation and account scopes.
- Mission 022: audience comment/topic evidence store, trend freshness/decay model and source-linked research briefs.
- Mission 023: controlled hook experiment analysis with exposure-aware comparisons, confidence/uncertainty and repeated-test promotion rules.
- Mission 024: operator growth dashboard and human review workflow.
- Mission 025: optional authorized distribution adapters after platform policy, rights, account authorization, idempotency and human release checks. Publishing remains disabled until separately approved.


## Mission 026 — cross-platform research intelligence connector

Reviewed Panniantong/Agent-Reach at commit 6b0b283ef90c6078ba1e49d84bfd8b1b24b05722. Adapted its source-routing and evidence-gathering patterns into ADR-006 and the agent-reach-research-intelligence skill. Scope includes public web, video transcripts, community discussions, creator examples and GitHub engineering research. Upstream documentation contains a browser-session import inconsistency; PSF prohibits cookie import regardless. Runtime installation, authenticated channels and hosted-service use are deferred pending security, licence, policy and compatibility gates. No live channel test or audience lift is claimed.


## Mission 027 — campaign clipping architecture and contracts

Added `src/psf_eval/campaigns.py` with campaign brief, objective/state, per-platform clip profile and clip-candidate contracts. Validation enforces known source assets and rights records, unique platform/source declarations, finite in/out points within source duration, selected destination scope, explicit hook layers, source fidelity, context review and human reviewer identity for approved clips. Added tests, ADR-007 and campaign-clipping-operations skill. This is the campaign control contract, not yet a batch execution engine or UI.

### Campaign delivery sequence

- **M027:** campaign brief, platform clip profiles and candidate contracts — implemented; CI pending.
- **M028:** campaign workspace/manifest joining asset registry, rights and job records.
- **M029:** campaign batch planner and editorial candidate queue; one source to multiple reviewed clips.
- **M030:** platform-specific render matrix and export manifests.
- **M031:** review/approval workspace and campaign brand/factual QA.
- **M032:** official first-party analytics adapters or owner-provided exports and campaign report.
- **M033:** controlled scheduling/distribution only after policy, OAuth scopes, idempotency, platform receipts and explicit operator authorization.

First pilot acceptance: one campaign, authorized source media, five timecoded candidates, alternative source-faithful hooks, one platform profile, private verified exports, human decisions and a complete provenance manifest. No automatic public publishing.



## Mission 028 — persistent campaign workspace

Implemented `src/psf_eval/campaign_workspace.py` and integration tests. The workspace shares the existing SQLite database with `SQLiteAssetRegistry` and `SQLiteJobStore`; it does not duplicate their records. It creates idempotent campaign briefs with source/rights checks, attaches existing jobs, persists timecoded clip candidates, records human reviewer identity and notes, and generates a campaign manifest containing source hashes, job snapshots, clips and append-only events. Campaign transitions are gated: all clips must be human-approved before campaign approval, and an explicit authorization reference is required for the internal delivery-authorized state. Public publishing remains disabled. Unit CI is running; FFmpeg-enabled CI is a separate gate. SQLite remains a single-node pilot, not a multi-user production database.

### Next implementation steps

- **M029:** campaign batch planner — turn registered source assets into queued editorial jobs and a reviewable candidate queue; use one primary editorial engine per clip.
- **M030:** platform render planner and export manifest — generate per-platform render requests from versioned profiles and validate every output.
- **M031:** review workspace — media preview, notes, revisions, approval, accessibility and brand/factual checks.
- **M032:** campaign analytics — ingest owner-authorized platform exports, connect post receipts, and produce cohort-aware campaign reports.
- **M033:** authorized delivery — separate opt-in publishing adapters, official scopes, idempotency, receipts and operator release. No publishing before explicit authorization and platform-policy verification.



## Mission 029 — persistent campaign batch planner

Added `src/psf_eval/campaign_batch.py` and tests. The planner creates a durable, idempotent batch plan with one task per registered campaign source. It re-verifies actual file size and SHA-256 against the asset registry, checks campaign readiness and rights-reference continuity, validates probed duration and enforces bounded OpenShorts clip count/duration parameters. Each task contains the local source reference, verified hash, rights record and engine request bounds. No engine submission occurs yet. Unit CI passed 180 tests with 7 FFmpeg-dependent skips; FFmpeg-enabled CI passed all 187 tests with FFmpeg 8.0.1 and FFprobe installed.

### Updated campaign execution sequence

- **M027:** campaign contracts — implemented and CI-verified.
- **M028:** persistent campaign workspace, asset/job links, review audit and campaign manifest — implemented; 169 unit tests and 176 FFmpeg-enabled tests passed at the workspace verification checkpoint.
- **M029:** persistent campaign batch planner — implemented; 180 unit tests passed, 7 skipped; latest FFmpeg-enabled verification pending.
- **M030:** controlled OpenShorts batch submission, durable local job records, status polling and candidate normalization.
- **M031:** per-platform render matrix and verified export manifests.
- **M032:** rendered-artifact review interface and factual/brand/accessibility QA.
- **M033:** first-party campaign analytics and cohort-aware reporting.
- **M034:** separately authorized distribution adapters; public publishing remains disabled until all authorization and quality gates pass.



## Mission 030 — controlled campaign batch submission

Implemented `src/psf_eval/campaign_batch_executor.py` and tests. The executor requires a processing campaign, explicit operator rights confirmation and an evidence reference exactly matching the campaign's registered rights record. It rechecks source integrity immediately before submission, submits one planned task per source through the existing OpenShorts adapter, creates a durable local PSF job, links it to the campaign and stores the remote engine job ID. Submission outcomes are reflected in the campaign manifest and append-only event history; filesystem source paths are omitted from the manifest. Duplicate submissions are not repeated; uncertain remote acceptance is marked `submitted-unverified` and quarantined from automatic retry.

Verification: unit CI passed 187 tests (7 FFmpeg-dependent skips); FFmpeg-enabled CI passed all 194 tests using FFmpeg 8.0.1 and FFprobe. The OpenShorts adapter is tested with a fake server/client boundary; no live OpenShorts service has been run. This is controlled submission orchestration, not proof of actual engine output.

### Next missions

- **M031:** remote job polling, restart-safe reconciliation, candidate normalization and secure artifact retrieval/asset registration.
- **M032:** platform-specific render matrix and export manifests, using verified candidate artifacts.
- **M033:** rendered-clip review workspace and factual/brand/accessibility QA.
- **M034:** first-party campaign analytics and cohort-aware reporting.
- **M035:** separately authorized distribution adapters; no automatic public publishing before platform policy, account scopes, receipts, rights and human release are verified.


## Mission 036 — Ultra Pro production and finishing standard

Added src/psf_eval/ultra_pro.py, acceptance tests, ADR-008 and the ultra-pro-production skill. The contracts cover seven dimensions (technical, visual, audio, captions, editorial, brand and accessibility), evidence references, verification states, defect severity, source-fidelity confirmation, full-decode verification, word-sync verification and human reviewer identity. Profiles validate dimensions, frame-rate bounds and score thresholds. A blocker is a hard failure; major defects, missing dimensions/evidence and threshold failures require review. Scores cannot compensate for missing or failed hard gates.

**Scope limitation:** this mission establishes the acceptance contract only. It does not render picture/audio/captions, connect a finishing engine, measure perceptual quality automatically, implement a review UI or establish broadcast/streaming certification. Real media pilot evidence is still required.

### Ultra Pro implementation sequence

- **M036:** production profile and quality-gate contracts — implemented; CI verification pending.
- **M037:** finishing graph planner with stage inputs/outputs, tool/model versions, parameter digests, hashes and rollback.
- **M038:** audio, caption and picture finishing workers selected by defect-driven benchmarks.
- **M039:** independent QA report, frame/timecode defect annotations and human review interface.
- **M040:** matched-source benchmark and professional review pilot across dialogue, motion, text, faces, low light and mixed-quality footage.
- **M041:** private campaign export acceptance; only outputs passing the versioned Ultra Pro profile may be labelled Ultra Pro.

M036 is an additional quality-control workstream. It does not mark the earlier live-engine, artifact-recovery, render-matrix or review milestones complete.


## Mission 037 — defect-driven Ultra Pro finishing graph planner

Implemented `src/psf_eval/finishing_graph.py`, `tests/test_finishing_graph.py`, ADR-009 and the `finishing-graph-planning` skill. The planner maps confirmed source defects to narrowly scoped operations; requires confidence and diagnostic evidence; checks source SHA-256 and rights continuity; requires a matching registered worker capability at contract-passed, quality-passed or approved state; preserves operator exclusions; and emits deterministic ordered nodes with explicit input/output asset IDs, dependencies, parameter digests, diagnostic references and graph digest. Unconfirmed defects are bypassed; clean sources receive no enhancement. No media worker is executed in M037.

### Remaining Ultra Pro missions

- **M038:** benchmark and implement specialist audio, caption and picture finishing workers.
- **M039:** independent per-stage QA reports, defect annotations and human review workspace.
- **M040:** matched-source professional benchmark and complete Ultra Pro campaign pilot.

M037 is a planning contract, not a renderer, job scheduler or quality certification.


## PSF Ultimate System Architecture 001

The integrated target architecture is now documented in [PSF-ULTIMATE-SYSTEM-ARCHITECTURE-001.md](PSF-ULTIMATE-SYSTEM-ARCHITECTURE-001.md). It consolidates campaign, rights, asset/provenance, research, editorial, capability routing, durable runtime, specialist production, Ultra Pro QA, human review, private export, authorized distribution, analytics and learning into one control-plane architecture. It defines bounded contexts, canonical entities, state machines, worker interfaces, deployment evolution, security, observability and the M038–M050 delivery sequence.

This document is the target architecture. It does not mark incomplete milestones as implemented. Use the ultimate-system-delivery skill to verify the branch, map work to existing code and execute one testable vertical slice at a time.
