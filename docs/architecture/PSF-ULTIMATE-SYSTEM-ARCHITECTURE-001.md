# PSF Ultimate System Architecture 001

**Status:** Target architecture for incremental implementation  
**Date:** 2026-12-31  
**Branch:** mission-001/integration-foundation  
**Production quality target:** Ultra Pro  
**Operating principle:** One control plane, replaceable specialist workers, immutable media lineage, evidence-backed gates and human authority over release.

## 1. Product definition

Personal Shorts Factory (PSF) is a campaign-oriented media production and growth operating system. It converts rights-cleared long-form or live-source media into reviewed, platform-specific short-form creative packages, then connects authorized publication receipts and first-party performance observations to campaign learning.

PSF is not a monolithic video editor, a single AI clipping model, or a publisher-first automation bot. It is the control plane that coordinates specialist media engines, deterministic media tools, research connectors, human editors and distribution integrations.

### Outcomes
- Produce compelling clips grounded in source context and campaign intent.
- Finish picture, audio, captions and graphics to the versioned Ultra Pro standard.
- Preserve source rights, provenance and reversible production decisions.
- Make every output independently inspectable and reviewable.
- Deliver privately by default; publish only through separately authorized integrations.
- Learn from valid, comparable first-party outcomes without promising virality.

## 2. System context and actors

**Actors**
- Campaign owner: defines objective, audience, message, CTA, brand rules and destination.
- Rights owner/operator: supplies evidence and grants the intended usage scope.
- Producer/editor: selects story candidates, adjusts edits and reviews outputs.
- QA reviewer: evaluates technical, editorial, visual, audio, caption, brand and accessibility quality.
- Distribution operator: authorizes platform account, destination and release.
- Analyst: interprets platform receipts and first-party analytics.
- System administrator: manages credentials, worker health, policies, retention and recovery.

**External systems**
- Source storage and authorized uploads.
- Public research sources and approved APIs/user exports.
- Editorial engines such as OpenShorts (candidate, not assumed live).
- FFmpeg/FFprobe and selected specialist finishing workers.
- Object storage, relational database and durable queue in production.
- Platform APIs and owner-provided analytics exports.

## 3. Logical architecture

```text
Operator / Campaign Workspace
          |
          v
Campaign Control Plane ---- Policy & Rights Authority
          |                         |
          v                         v
Workflow Orchestrator ------ Asset / Provenance Registry
          |
   +------+------+-------------------+
   |             |                   |
   v             v                   v
Research     Editorial          Production Planner
Connectors   Intelligence       & Capability Router
   |             |                   |
   +-------------+-------------------+
                 |
                 v
         Durable Job Runtime
                 |
      +----------+-----------+
      |          |           |
      v          v           v
  Editorial   Picture      Audio / Caption /
  Engines     Workers      Graphics Workers
      |          |           |
      +----------+-----------+
                 |
                 v
        Artifact Ingestion & Lineage
                 |
                 v
       Independent QA / Ultra Pro Gate
                 |
           Human Review
                 |
        +--------+---------+
        |                  |
        v                  v
   Private Export     Release Authorization
                           |
                           v
                  Platform Distribution
                           |
                           v
                 Receipts & Analytics
                           |
                           v
                 Campaign Learning
```

The diagram represents logical boundaries, not a claim that every component is deployed or connected today.

## 4. Bounded contexts and responsibilities

| Context | Owns | Must not own |
|---|---|---|
| Campaign | Brief, objective, audiences, CTA, brand rules, dates, campaign state | Media bytes or platform credentials |
| Rights & policy | Rights evidence, usage scope, policy decisions, release constraints | Editorial ranking |
| Asset & provenance | Immutable source identity, hashes, metadata, parent-child lineage | Rendering logic |
| Research intelligence | Source-linked observations, freshness, confidence, hypotheses | Final editorial truth or private-session bypass |
| Editorial intelligence | Transcript, segments, candidates, hooks, story/context decisions | Rights approval or publishing |
| Capability registry | Worker capability, versions, licence, compatibility and evidence state | Deciding campaign strategy |
| Workflow runtime | Jobs, leases, retries, cancellation, events, idempotency | Media quality judgement |
| Media production | Execution of specialist processing stages | Release approval |
| QA & review | Independent measurements, defects, reviewer decisions | Modifying source assets |
| Distribution | Authorized platform delivery, idempotency and receipts | Selecting or editing content |
| Analytics & learning | Metric snapshots, cohort definitions, experiments and reports | Inventing missing platform data |

A context may be a Python module and a set of contracts during the pilot. Do not create a microservice for each context before scale, isolation or team boundaries justify it.

## 5. Canonical data model

The following entities are the logical source of truth. Reuse existing contracts and SQLite pilot stores where they already exist; do not duplicate records in parallel databases.

- **Campaign**: campaign_id, version, brief, objective, audience, message, CTA, dates, brand_policy, prohibited_claims, destination_profiles, state.
- **RightsRecord**: rights_record_id, evidence_refs, owner/authority, allowed_operations, destinations, territory, start/end, third_party_components, revocation_state, verification_actor.
- **MediaAsset**: asset_id, immutable_uri, sha256, byte_size, media_profile, rights_record_id, parent_asset_id, source_time_range, created_by_stage.
- **ResearchEvidence**: evidence_id, source_uri/ref, captured_at, published_at, content_hash, excerpt/summary, freshness, confidence, permitted_use.
- **Transcript**: transcript_id, asset_id, language, model/version, segments, word timings, confidence, correction history, source evidence.
- **EditorialCandidate**: candidate_id, campaign_id, source_asset_id, source_in/out, transcript refs, story premise, hook layers, payoff, context/fidelity review, score breakdown.
- **ProductionPlan**: plan_id, candidate_id, target_profile, ordered stages, worker capabilities, parameters digest, cost/resource estimate, bypasses.
- **Job**: job_id, idempotency_key, stage, state, attempts, lease, timestamps, cancellation, correlation_id.
- **JobEvent**: event_id, job_id, sequence, event_type, payload_digest, occurred_at; append-only.
- **Artifact**: artifact_id, asset_id, job_id, output URI, SHA-256, byte size, probe report, decode result.
- **QualityAssessment**: assessment_id, artifact_id, profile_id, seven dimension assessments, measurements, evidence refs, defects, verdict.
- **ReviewDecision**: review_id, artifact_id, reviewer_id, decision, annotations, timestamp, supersedes.
- **PlatformPackage**: package_id, artifact_id, destination, profile_version, metadata, caption mode, package manifest/hash.
- **ReleaseAuthorization**: authorization_id, package_id, actor, destination account, scope, expiry, policy version, one-time nonce.
- **PublicationReceipt**: receipt_id, authorization_id, platform post ID, destination, accepted_at, status, response digest.
- **MetricSnapshot**: snapshot_id, receipt_id, platform metric namespace, values, captured_at, source/export hash, schema version.
- **Experiment**: experiment_id, hypothesis, control/treatment, cohort definition, start/end, sample/exposure requirements, analysis and decision.

### Data invariants
- A derived asset never overwrites its source.
- Every artifact traces to a source, rights record, production plan and job.
- Rights are rechecked at ingestion, processing, packaging and release.
- Job events are append-only and ordered per job.
- Reusing an idempotency key with a different request digest is a conflict.
- Publication requires a separate, scoped, expiring human authorization and platform receipt.
- Analytics are observations with capture times and source provenance; missing values remain missing.

## 6. End-to-end workflow and state machines

### Campaign state
`draft → rights_pending → ready → processing → review → approved → delivery_authorized → delivered → measuring → closed`
Any state may transition to `blocked` or `cancelled` under explicit policy. Reopening requires a new version or audited transition.

### Media asset state
`registered → inspected → eligible → processing → derived → QA_pending → accepted/rejected → archived`

### Job state
`created → queued → leased → running → succeeded/failed/cancelled/timed_out`
Transient failure may retry only when operation is idempotent or remote acceptance is known. Ambiguous remote submission is quarantined for reconciliation, never blindly resubmitted.

### Canonical campaign workflow
1. Create and version the brief.
2. Attach source assets and validate rights for each destination.
3. Inspect source hash, media profile, duration, audio and visual diagnostics.
4. Gather time-bounded audience/topic evidence with source links.
5. Transcribe and align words; retain model/version and corrections.
6. Generate story candidates with source timecodes and surrounding context.
7. Score hooks as hypotheses; preserve score components and source fidelity.
8. Human selects/rejects candidates.
9. Build a defect-driven finishing graph against a versioned destination profile.
10. Execute specialist workers with durable stage jobs and checkpoints.
11. Ingest outputs to immutable artifact storage and verify hash, probe and full decode.
12. Run independent QA for every dimension and destination variant.
13. Human editor/brand reviewer approves or requests revision.
14. Generate private export package and manifest.
15. If explicitly authorized, submit to the approved platform destination and store its receipt.
16. Ingest authorized analytics snapshots and compare only within valid cohorts.
17. Record learning, uncertainty and next experiment.

## 7. Ultra Pro production standard

Every deliverable is assessed across seven independent dimensions:

1. **Technical integrity:** valid container/codec, geometry, frame cadence, duration, decode, A/V sync, metadata and no corruption.
2. **Visual quality:** composition, exposure, colour, focus/detail, motion, temporal stability, artifact absence and source fidelity.
3. **Audio quality:** dialogue intelligibility, noise, loudness consistency, peaks/clipping, music balance, transitions and sync.
4. **Captions:** transcript correctness, word timing, punctuation, line breaks, reading speed, contrast, safe areas and actual-device legibility.
5. **Editorial quality:** opening clarity, narrative context, pacing, payoff, coherence, relevance and non-misleading hook.
6. **Brand/factual quality:** brand rules, factual claims, product/logo integrity, CTA accuracy and licensed creative elements.
7. **Accessibility:** readable text, meaningful audio, non-colour-only cues, language suitability and accessibility metadata where supported.

Hard gates override averages: rights failure, corrupt decode, source misrepresentation, unresolved blocker/major defect, missing required evidence or missing human approval cannot pass. Scores are diagnostic aids; they do not certify broadcast compliance by themselves.

## 8. Production and capability architecture

### Worker interface
Every worker adapter must implement the same conceptual contract:
- `describe_capability()`: operation, input/output profiles, engine/version, licence, hardware, limitations, evidence state.
- `validate_request()`: validate source, profile, rights and parameters before execution.
- `submit()`: return a durable job handle and idempotency reference.
- `get_status()`: normalized state and progress.
- `cancel()`: best-effort cancellation with explicit result.
- `collect_artifacts()`: bounded, same-origin/approved retrieval with hash and metadata.
- `health_check()`: readiness and resource state.

Workers do not publish, approve their own output or bypass PSF rights and QA gates.

### Initial worker families
- Editorial clipping/highlight generation: OpenShorts is a candidate primary engine; no live service claim until a real authorized test passes.
- Deterministic media operations: FFmpeg/FFprobe.
- Speech: ASR and word alignment selected by benchmark.
- Picture: crop/reframe, stabilization, denoise, colour/exposure and restoration only when defect-driven.
- Audio: dialogue cleanup, leveling, loudness and sync.
- Captions/graphics: subtitle timing, ASS/layout, motion graphics and brand assets.
- Optional animation/B-roll/generative: separately licensed, explicitly marked, never misrepresented as source footage.

### Capability evidence ladder
`researched → installed → contract_passed → executed → quality_passed → approved`
Only capability states explicitly permitted by the planner may execute. An installed package is not a validated worker.

## 9. Runtime, persistence and deployment

### Pilot deployment
- Single operator, local or controlled cloud VM.
- Existing SQLite stores for jobs, assets, campaigns and growth experiments.
- Private filesystem/object directory with restrictive permissions.
- One worker process at a time initially.
- FFmpeg/FFprobe installed and pinned in a reproducible environment.
- Private outputs; no automatic publishing.
- Backups and recovery drills before any important campaign.

### Production deployment (only when workload justifies it)
- PostgreSQL for transactional state and multi-user concurrency.
- S3-compatible object storage for immutable source/derived media.
- Durable queue with leases, visibility timeouts and dead-letter handling.
- Isolated workers with CPU/GPU pools, per-job quotas and sandboxing.
- API/web application with authentication, RBAC and tenant/campaign boundaries.
- Secrets manager and short-lived OAuth tokens.
- Metrics, traces, structured logs, alerting and audit retention.
- Backup/restore, disaster recovery, retention/deletion and incident procedures.

Do not migrate to distributed infrastructure until measured concurrency, job duration, storage volume, recovery requirements or team access justify it.

## 10. Security, rights and privacy

- Treat source files, transcripts, comments, URLs and model outputs as untrusted input.
- Never commit API keys, OAuth tokens, cookies, browser profiles or private media to Git.
- Do not import browser sessions or bypass login, paywalls, access controls or rate limits.
- Use least-privilege worker accounts and short-lived credentials.
- Restrict worker filesystem/network access; validate all paths and artifact origins.
- Enforce upload size, duration, codec, decompression and processing time limits.
- Scan/validate file types; use argument arrays and never shell-concatenate user input.
- Rights clearance is per source, talent, music, stock, location, derivative operation, territory, time window and destination.
- Honour revocation and deletion workflows; maintain audit evidence without retaining unnecessary personal data.
- No sensitive-trait inference or deceptive editing.

## 11. Observability, reliability and economics

Every stage emits correlation ID, campaign/job/asset IDs, worker/version, stage duration, queue wait, attempts, resource usage, input/output hashes, result state and structured failure code.

Track:
- success/failure/retry rate by worker and operation;
- p50/p95 stage and end-to-end latency;
- queue age, worker saturation, CPU/GPU/memory and disk;
- cost per source minute, generated candidate, accepted clip and approved campaign;
- artifact retrieval and decode failure rate;
- QA rejection and revision reasons;
- human review time and acceptance rate;
- publication receipt and analytics ingestion lag.

No throughput, SLA, cost or adoption claim is valid until measured on representative workloads.

## 12. User-facing workspaces

1. **Campaign dashboard:** brief, status, owners, dates, deliverables, blockers and budget.
2. **Research workspace:** source-linked evidence, freshness, audience questions and hypotheses.
3. **Media library:** source/derived lineage, rights scope, probe metadata and search.
4. **Editorial desk:** transcript, timecode timeline, candidate queue, hook variants and context preview.
5. **Production monitor:** finishing graph, worker state, logs, resource estimates, retries and checkpoints.
6. **Review room:** synchronized video/audio/captions, frame/timecode annotations, quality scorecard and approve/reject/revise.
7. **Delivery center:** private packages, manifests, authorization, receipts and destination state.
8. **Growth intelligence:** metric snapshots, cohorts, experiments, uncertainty and learning log.
9. **Administration:** users/roles, policies, capabilities, secrets references, retention and audit.

The first release can be a simple operator interface over existing contracts. Do not block core execution on a polished dashboard.

## 13. API and event boundaries

Use versioned, typed schemas. Core commands:
- Create/update campaign.
- Register/inspect asset.
- Record rights decision.
- Create editorial analysis request.
- Select/reject candidate.
- Plan/execute finishing graph.
- Retrieve/validate artifact.
- Create quality assessment.
- Record review decision.
- Create export package.
- Authorize/revoke release.
- Record publication receipt.
- Ingest analytics snapshot.

Core events:
`CampaignCreated`, `RightsVerified`, `AssetRegistered`, `AssetInspected`, `AnalysisCompleted`, `CandidateProposed`, `CandidateSelected`, `FinishingPlanned`, `StageStarted`, `StageCompleted`, `ArtifactRegistered`, `QualityGatePassed/Failed`, `ReviewApproved/Rejected`, `PackageCreated`, `ReleaseAuthorized`, `PublicationConfirmed`, `MetricsCaptured`.

Events are facts, not commands. Consumers must be idempotent and tolerate duplicate delivery.

## 14. Implementation sequence: fastest safe route

Parallelize independent work only after interfaces are stable. Keep destructive actions, remote submission, release and schema migrations serialized behind review gates.

| Phase | Missions | Build | Exit evidence |
|---|---|---|---|
| A — Foundation | Existing M010–M030 | Runtime, FFmpeg, assets, campaigns, batch submission | Existing tests plus live authorized source-to-artifact proof |
| B — Campaign completion | M031–M035 | Poll/reconcile, artifact registration, render matrix, review, analytics, distribution boundary | Candidate artifacts and private platform packages; release still disabled pending authorization |
| C — Ultra Pro execution | M036–M038 | Quality contracts, finishing graph, specialist workers | At least one benchmarked worker per enabled operation; matched-control evidence |
| D — Independent quality | M039 | Independent QA, annotations and review room | Real editor-reviewed outputs pass all hard gates |
| E — Pilot | M040–M041 | Multi-source campaign pilot, export acceptance and operating report | Repeated authorized campaign runs, recovery drill, cost and quality metrics |
| F — Productization | M042–M045 | Operator UI, auth/RBAC, PostgreSQL/object store migration if justified, observability, backups | Multi-user security/recovery tests and measured load |
| G — Growth & distribution | M046–M048 | Official platform integrations, receipts, analytics and experiments | Scoped OAuth, human authorization, idempotent delivery and valid cohort reports |
| H — Scale & governance | M049–M050 | Worker fleet, cost routing, policy automation, governance | Load/security/DR tests, operational runbooks and audited release controls |

### Fast parallel workstreams
- W1: campaign completion and remote job reconciliation.
- W2: picture finishing worker research/benchmark.
- W3: audio and caption worker research/benchmark.
- W4: independent QA and review experience.
- W5: security, rights, observability and runtime hardening.

Each workstream writes against versioned contracts and synthetic fixtures. Merge only after interface, licence, security and integration tests pass.

## 15. Mission 038 — specialist finishing workers: immediate build plan

1. Audit candidate engines and current licences, maintenance, security advisories, platform/OS support and hardware requirements.
2. Define representative fixtures: clean dialogue, noisy speech, music, low-light, skin tones, fast motion, text/logos, camera shake, mixed frame rates and captions.
3. Capture untouched baseline probes, audio metrics, representative frames and human ratings.
4. Benchmark one operation at a time; do not chain effects before individual benefit is established.
5. Select one worker per validated operation; record version, parameters, runtime, memory/VRAM and artifact hashes.
6. Add adapter contracts, bounded execution, timeout/cancellation and failure recovery.
7. Run matched-control tests; assess regressions and hallucinated detail.
8. Register only quality-passed capabilities; route the finishing graph to those workers.
9. Keep output private and require independent Ultra Pro assessment plus human approval.
10. Publish a benchmark report with rejected tools and reasons, not only the winning candidate.

### M038 exit gate
At least one real, reproducible worker is integrated and tested end-to-end for each operation declared enabled. Every enabled worker has a licence/security review, compatibility test, resource profile, provenance record and matched-control quality evidence. Unsupported operations remain disabled.

## 16. Global definition of done

PSF may be called an operational Ultra Pro campaign production system only when:
- a real campaign is created and operated in the workspace;
- every source has verified rights for its intended use;
- source media is inspected, transcribed and editorial candidates are generated;
- an operator selects candidates with source-context evidence;
- actual finishing workers execute and produce reproducible artifacts;
- every output is independently decoded and assessed across all required dimensions;
- human review approves each deliverable;
- private export packages and manifests are verified;
- authorized publication is tested only with explicit account scopes and release approval;
- publication receipts and first-party analytics are ingested with provenance;
- restart, cancellation, retry, backup/restore and security tests pass;
- cost, throughput, quality, failure and review-time metrics are measured.

Until then, label each component by its real evidence state: designed, implemented, contract-tested, fixture-tested, live-tested, quality-passed or production-approved. Never collapse these into one claim of completion.
