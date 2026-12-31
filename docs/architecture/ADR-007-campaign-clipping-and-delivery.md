# ADR-007 — Campaign-Oriented Clipping and Delivery

**Status:** Accepted for incremental implementation  
**Date:** 2026-12-31  
**Branch:** mission-001/integration-foundation

## Context

PSF has media-processing contracts, an OpenShorts adapter, private FFmpeg workflow, hook evaluation, first-party analytics storage, CSV ingestion and cross-platform research skills. These pieces are not yet joined by a campaign-level operating model. A campaign needs a shared brief, audience, objective, message, source rights, source assets, platform-specific deliverables, approval records and outcome measurement.

## Decision

Add a campaign orchestration layer above the existing media and growth subsystems. It coordinates them; it does not replace them.

A campaign is the unit of planning and reporting. A clip is a reviewed creative asset. A platform package is a destination-specific representation of that asset. A publication record is a platform receipt. Analytics snapshots are observations tied to that publication.

## Architecture

1. **Campaign control:** brief, objective, audience, core message, CTA, campaign dates, brand constraints, prohibited claims, platforms and approval owner.
2. **Research:** Agent Reach and approved sources collect public audience questions, topic signals, competitor/creator examples and language. Evidence is source-linked and time-bounded; it informs hypotheses, not factual claims.
3. **Rights and asset intake:** register authorized source assets, usage scope, territory, time window, talent/music/third-party rights and destination permissions. Rights are checked per asset and intended use.
4. **Editorial intelligence:** transcribe, segment, identify story moments, score hooks and preserve context. Generate candidate clips with source timecodes and evidence.
5. **Platform profile registry:** each destination gets an explicit versioned profile: duration range, aspect ratio, safe areas, caption policy, title/description needs, audio rules and export codec. Do not hardcode current platform limits into the campaign brief.
6. **Production:** choose one primary editorial engine per clip; render platform variants only when required. Use FFmpeg for deterministic finishing. Avoid repeated lossy encoding and duplicate caption burn-in.
7. **Quality and brand review:** technical validation, source fidelity, context, factual claims, brand/visual rules, accessibility, CTA and human approval.
8. **Distribution:** produce approved export packages and manifests. Scheduling/upload remains a separate gated capability. No automatic posting in this mission.
9. **Measurement:** ingest authorized platform exports or APIs, preserve native metric names and capture times, compare within account/platform/format cohorts, and evaluate campaign objectives without conflating reach, views and conversions.
10. **Learning:** update topic, hook, format and CTA hypotheses only from adequate evidence; retain negative results and uncertainty.

## Canonical flow

`Campaign brief → research brief → rights-cleared assets → transcript/timecodes → story candidates → hook variants → human selection → platform-specific renders → technical/editorial/brand QA → approval → export package → authorized publication → first-party metrics → campaign learning`

## Campaign-level invariants

- No source asset enters processing without a rights record and scope check.
- Every clip retains source asset identity, exact source in/out points and transformation lineage.
- A hook may not misrepresent the source or promise an undelivered payoff.
- A campaign's audience is a content-design context, not a license to infer sensitive traits or target individuals.
- Platform-specific variants have separate profiles and quality checks.
- No public delivery from a candidate, rendered or unreviewed clip.
- No post is treated as published without a platform receipt.
- No performance comparison mixes unrelated accounts, platforms, formats or metric definitions.
- No view count or hook score is described as a virality probability.

## Non-goals

- Guaranteeing trending/viral performance.
- Scraping private accounts or importing browser cookies.
- Automated engagement, comments, likes, follows or DMs.
- Automated publication in this mission.
- Political persuasion targeting, sensitive-trait inference or deceptive editing.
- Replacing OpenShorts, FFmpeg or the existing media engine adapters.

## Delivery sequence

- **M027:** campaign brief, platform clip profiles and candidate contracts; tests.
- **M028:** campaign workspace/manifest joining asset registry, rights and job records.
- **M029:** campaign batch planner and editorial candidate queue; one source to multiple reviewed clips.
- **M030:** platform-specific render matrix and export manifests.
- **M031:** review/approval workspace and campaign brand/factual QA.
- **M032:** official first-party analytics adapters or owner-provided exports and campaign report.
- **M033:** controlled scheduling/distribution only after platform policy, OAuth scopes, idempotency, receipts and explicit operator authorization are verified.

## Acceptance for first campaign pilot

- One campaign brief with one objective, one audience and a defined CTA.
- One or more source assets with verified usage permission for intended platforms.
- Five candidate clips with source timecodes and surrounding-context review.
- At least two alternative hooks for the strongest candidate, preserving the same underlying claim.
- One platform export profile and one rendered private output per selected clip.
- Every output passes FFprobe, full decode, duration, aspect ratio, audio and caption checks.
- Human approves/rejects each clip with notes.
- A campaign manifest ties assets, jobs, variants, approvals and output hashes together.
- No automatic public publishing.

## Reversal criteria

Defer campaign-level complexity if the first pilot cannot demonstrate repeated use across at least two campaign briefs. Keep the contract layer but do not add distributed services, a new database or a campaign microservice until workload and multi-user needs justify them.


## Mission 028 implementation note

`SQLiteCampaignWorkspace` shares the existing file-backed SQLite database with `SQLiteAssetRegistry` and `SQLiteJobStore`. It persists campaign briefs, ordered source references, job attachments, clip candidates, review outcomes/notes and append-only campaign events. The manifest joins source hashes, job snapshots, clip records and campaign state. Creation validates registered source assets and matching rights record IDs; clip insertion validates timecodes against the source's probed duration and selected platform scope. Campaign approval requires every registered clip to be human-approved. Internal delivery authorization requires an explicit authorization reference and does not authorize platform publication. This is single-node pilot persistence; no web UI, distributed queue or multi-user production deployment is claimed.


## Mission 029 implementation note

`CampaignBatchPlanner` persists a plan and one task per registered source in the campaign's SQLite database. It verifies the campaign is ready/processing, checks rights-reference consistency, re-hashes each source and checks byte size against the asset registry, requires probed duration, and enforces OpenShorts target-clip and duration bounds. Plan IDs are idempotent only when the full plan payload matches. The planner does not submit jobs or make a live-engine claim.


## Mission 030 implementation note

The controlled batch executor submits planned source tasks through the existing OpenShorts REST adapter. It requires a processing campaign, explicit rights confirmation and a rights evidence reference matching the campaign's registered rights-record ID. Each accepted engine request gets a durable local PSF job and campaign link; engine IDs and task outcomes are reflected in the campaign manifest and append-only events. The manifest excludes local source paths. Duplicate submissions are suppressed; uncertain remote acceptance is quarantined as `submitted-unverified`. The adapter boundary has fake-client tests only: no live OpenShorts server, remote polling or artifact retrieval has been verified.
