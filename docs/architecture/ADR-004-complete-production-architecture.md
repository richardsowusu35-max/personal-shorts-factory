# ADR-004: Complete PSF Production Architecture

**Status:** Proposed target architecture; incremental adoption required.
**Date:** 2026-12-31
**Extends:** ADR-002 and ADR-003.

## 1. Decision

PSF is a modular production control plane with isolated specialist workers. It owns canonical job state, rights and release policy, asset identity, workflow graph, capability registry, provenance, quality decisions and operator experience. Workers execute bounded transformations and return candidate artifacts plus evidence. Workers never own rights decisions, overwrite source assets, or publish directly.

Start as a modular monolith for the control plane and independently deployable workers. Do not start with microservices or Kubernetes. Split services only when measured throughput, isolation, scaling or team boundaries justify the operational cost.

## 2. System boundaries

### PSF control plane
1. Identity and access: operator, reviewer, administrator and service identities; role permissions and audit.
2. Rights and policy: grantor, evidence, permitted transformations, destinations, territory, term, commercial use and restrictions.
3. Asset registry: immutable source/derived IDs, SHA-256, storage URI, probe, parent lineage and retention.
4. Capability registry: engine/adapter/version, operation, accepted input profile, output profile, licence, model/checkpoint/data provenance, resource needs, evidence and approval.
5. Workflow compiler: converts creative intent and source diagnostics into a versioned acyclic processing graph with bypass reasons and acceptance criteria.
6. Scheduler: queue admission, priorities, resource reservations, CPU/GPU pools, concurrency, cancellation, retries and deadlines.
7. Job/event service: durable state, ordered events, idempotency keys, checkpoints, diagnostics and recovery.
8. Artifact/provenance service: output hashes, stage parameters, engine revisions, model hashes, parent assets and validation evidence.
9. Quality/review: technical validation, perceptual metrics, human annotations, review and release gates.
10. Delivery: private export and later platform connectors. Publishing remains disabled until separately approved.

### Specialist worker plane
- Intake/probe and media validation.
- FFmpeg decode, trim, transcode, mux, audio and colour finishing.
- Transcription and word alignment.
- Editorial intelligence: scene/shot analysis, hook and highlight candidates, source-context preservation.
- Clip rendering, reframing, face/speaker tracking, captions and graphics.
- Restoration/upscaling, denoise/deblur/inpainting.
- Motion/stabilization/interpolation.
- 2D animation, 3D/VFX, compositing and generative workflows.
- Independent technical and perceptual QA.

Workers are replaceable. Each has an adapter, declared capability, resource envelope, health check, timeout, cancellation policy and isolated runtime. A worker can propose a result but cannot approve it.

## 3. Logical architecture

    OPERATOR / REVIEWER UI
       | HTTPS API + SSE progress
       v
    API GATEWAY + AUTH + RATE LIMIT
       |
    MODULAR CONTROL PLANE
       |-- Rights & Policy
       |-- Asset / Provenance Registry
       |-- Capability Registry
       |-- Workflow Compiler (DAG)
       |-- Scheduler / Resource Admission
       |-- Job State + Event / Audit Service
       |-- QA / Human Review / Release
       |
       +---- Transactional outbox ----> EVENT / JOB BROKER
                                         |
                     +-------------------+-------------------+
                     |                   |                   |
                 CPU WORKERS          GPU WORKERS         LIVE INGEST
                 FFmpeg/ASR           vision/AI           segmenter
                 editorial            restoration          timestamping
                     |                   |                   |
                     +-------------------+-------------------+
                                         |
                               ARTIFACT VALIDATION
                                         |
                    OBJECT STORAGE + POSTGRES METADATA
                                         |
                            REVIEW / PRIVATE DELIVERY

Cross-cutting: secrets management, observability, cost/resource telemetry, licence/SBOM, audit, backups, retention and incident response.

## 4. Canonical production workflows

### Live-action editorial
Rights intake -> immutable copy/hash -> FFprobe -> decode/signal diagnostics -> transcript and scene map -> candidate moments -> one primary editorial worker -> normalize candidate metadata -> human selection -> reframe/edit -> captions/graphics/B-roll -> optional defect-driven restoration/motion -> colour/audio finishing -> delivery encode -> independent decode/probe/quality assessment -> human approval -> private export.

### Animation / authored production
Creative brief and rights-cleared assets -> script/board -> storyboard -> animatic -> asset/scene authoring -> 2D OR 3D OR motion graphics OR approved generative shots -> render worker -> compositing -> sound/captions -> master -> independent QA -> human approval -> private export.

### Live or near-live segments
Authorized live input -> timestamped segment ring buffer -> immutable segment IDs -> incremental probe/transcript/scene analysis -> candidate highlights -> operator review -> bounded render -> QA -> private preview. This mode has separate source authorization, platform terms, retention and latency objectives. It is not automatically connected to publishing.

### Defect-driven restoration
Source diagnosis -> defect classification -> baseline sample -> select one operation (denoise, deblur, upscale, deinterlace, stabilization, interpolation, repair) -> compare matched control -> temporal/perceptual QA -> accept or bypass. Never stack enhancement tools merely because they exist. AI-generated detail is not recovered ground truth.

## 5. Canonical domain objects

- RightsRecord: source, grantor, evidence reference, permitted operations, destinations, territory, term, commercial use, restrictions, reviewer and status.
- MediaAsset: immutable asset ID, storage URI, hash, byte size, probe, rights record, parent IDs and provenance.
- Capability: operation, engine/adapter revision, licence, model/checkpoint hashes, accepted profiles, resource envelope, evidence and approval.
- WorkflowPlan: schema version, DAG, stage parameters, dependencies, idempotency, retry/deadline, bypass reasons and acceptance criteria.
- Job: owner, source, plan, lifecycle, priority, deadline, resource budget, idempotency and terminal reason.
- StageRun: stage attempt, worker identity, state, timings, progress, checkpoint, resource usage and diagnostics.
- JobEvent: ordered immutable event with sequence, type, timestamp, stage, attempt, measured progress, safe metadata and correlation IDs.
- Artifact: output URI/hash/probe, parent assets, producing stage, exact engine/model versions and validation.
- QualityAssessment: metrics, comparison baseline, sample frames/time ranges, human reviewer and verdict.
- ReviewDecision: reviewer, asset/version, accept/reject/changes requested, notes and timestamp.
- Delivery: destination, package manifest, approval token, export result and retention.

Media bytes live outside the relational database. Metadata references immutable object keys and hashes.

## 6. Job and stage state machines

Job: created -> validating -> queued -> running -> review_required -> approved -> completed. Terminal alternatives: failed, cancelled, rejected. A job returns from review to running only through a new revision/plan, never by mutating an already-reviewed artifact.

Stage: pending -> ready -> running -> succeeded. Other terminal states: failed, skipped, cancelled. Retries create a new attempt record. A succeeded artifact is immutable. A downstream stage starts only after dependencies succeed and compatibility checks pass.

Persist every state transition before emitting its event. Use a transactional outbox to avoid state/event divergence. Consumers deduplicate by event ID and idempotency key.

## 7. Data and storage architecture

- Relational metadata: PostgreSQL for users, rights, assets, plans, jobs, attempts, reviews, capabilities, event sequence and audit.
- Object storage: S3-compatible store for source, proxies, intermediate artifacts, renders, thumbnails and reports; immutable object versions and lifecycle/retention policies.
- Broker: evaluate Redis Streams, RabbitMQ or a managed queue against workload and operations; none is selected as a dependency yet.
- Cache/ephemeral coordination: Redis only where measured need exists; never the source of truth.
- Local development: filesystem + SQLite may support tests and single-user experiments behind repository interfaces.
- Search/index: defer until asset volume requires it. Transcript text and timecodes retain source references; embeddings are never authoritative transcript evidence.

## 8. API and operator experience

Versioned API resources: /v1/sources, /v1/rights, /v1/assets, /v1/capabilities, /v1/plans, /v1/jobs, /v1/jobs/{id}/events, /v1/reviews and /v1/deliveries.

Operator UI:
- intake and rights evidence;
- job board with queued/running/review/failed states;
- live stage timeline with measured progress;
- source player and candidate comparison;
- transcript/timecode editor;
- crop/caption preview;
- quality warnings and reviewer annotations;
- resource/cost report;
- audit/provenance and retry/recovery controls.

SSE is the initial progress transport; WebSocket only if bidirectional low-latency interaction is later required. Progress is not proof of quality.

## 9. Security, rights and safety

- Default-deny rights and destination policy; no permission inferred from a public URL.
- Private storage, short-lived signed URLs, least privilege, job isolation and encryption in transit/at rest.
- Secrets in a secret manager/runtime environment, never job payloads, Git or logs.
- Run untrusted media parsers/workers in constrained containers: non-root, read-only base filesystem, bounded temp volume, CPU/memory/GPU/time quotas, restricted network and validated output paths.
- Prevent path traversal, symlink escape, archive bombs, oversized media, decompression bombs, SSRF and malicious subtitle/font/plugin inputs.
- Pin image digests and dependencies; generate SBOM; scan vulnerabilities; review code, model, checkpoint, dataset, plugin and output licences separately.
- Audit rights changes, source access, job launch, review and delivery.
- Human approval for edited/restored/generative masters. Publishing is separately permissioned and stays disabled.

## 10. Observability and reliability

Structured logs carry job/stage/attempt/asset/correlation IDs. Measure queue wait, processing speed, stage duration, failure class, retries, worker saturation, disk, memory, VRAM, output size, cost per source minute and cost per approved minute. Trace API -> scheduler -> worker -> artifact validation.

SLOs must be measured before being promised. Recovery uses durable stage attempts and verified checkpoints. Retry only transient errors with bounded backoff and jitter. Invalid input, rights failure, incompatibility and deterministic render errors are not blindly retried. Worker output is written to a unique partial object and atomically promoted only after independent validation.

## 11. Deployment topology

### Developer/test
One repository, local filesystem, synthetic fixtures, FFmpeg/FFprobe, fake adapters. No credentials or private media.

### Private pilot
One secured control-plane host, PostgreSQL, object storage, one bounded CPU worker and optional isolated GPU worker. TLS, authentication, backups, monitoring, private network and operator approval. Avoid Kubernetes.

### Production scale
Separate worker pools by resource/capability, durable broker, autoscaling by queue depth and resource availability, multi-tenant isolation, disaster recovery, regional data controls and formal on-call/incident response. Kubernetes is optional and justified only by operations.

Android is an operator/control surface. Heavy rendering runs on controlled compute. Colab is for experiments, not unattended orchestration.

## 12. Quality attributes
Correctness: immutable lineage and independent verification. Interoperability: normalized profiles and time mapping. Reliability: durable state, idempotency and recovery. Security: least privilege and sandboxed workers. Quality: defect-driven processing and human review. Cost: admission budgets and cost per approved minute. Extensibility: new workers without rewriting control plane. Usability: transparent progress/review. Portability: local development and private cloud execution.

## 13. Decisions deliberately deferred

No permanent choice yet for API framework, broker/orchestrator, UI framework, cloud provider, object-store vendor, ASR model, GPU fleet, tenant billing or public publishing. Select after a vertical slice and workload measurements, not by trend.

## 14. Operational acceptance

Architecture is operational only when a real authorized source passes through a persisted job, at least one real worker, measured progress, restart recovery, immutable artifact lineage, independent decode/probe, human review and private export. Documentation and fake adapters do not satisfy this criterion.
