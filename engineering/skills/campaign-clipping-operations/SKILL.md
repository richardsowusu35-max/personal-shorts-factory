---
name: campaign-clipping-operations
description: Plan and operate an authorized campaign from brief and source footage through multi-platform short-form clips, review, export and performance learning.
---

# Campaign Clipping Operations

## Purpose
Turn a campaign brief and authorized long-form media into a controlled batch of platform-ready short clips with traceable source context, brand consistency, human approval and measurable outcomes.

## Trigger
Use when a user wants to clip interviews, product launches, events, creator partnerships, webinars, podcasts, educational campaigns or other authorized campaign footage into short-form deliverables.

## Required inputs
- Campaign name, objective, audience and core message.
- Desired CTA and campaign dates.
- Target platforms and approved platform profiles.
- Source media and rights evidence covering editing and each intended destination.
- Brand kit: logo, colours, fonts, visual rules and prohibited claims.
- Language, caption and accessibility requirements.
- Review owner, delivery deadline and export location.

If the user has not supplied a campaign type or source media, build the campaign plan and ask for the single missing input that blocks production. Never invent campaign claims or rights.

## Operating procedure

### A. Campaign setup
1. Create a campaign ID and immutable brief revision.
2. Separate objective, audience, core message, proof points, CTA and prohibited claims.
3. Confirm source, talent, music, location, stock and third-party rights for processing and intended platforms.
4. Create a platform deliverable matrix using versioned profiles; do not assume identical duration, safe-area, caption or metadata requirements.
5. Record campaign owner, approver, deadline and export destinations.

### B. Research and message intelligence
1. Use Agent Reach only for bounded public research where it fills a retrieval gap; prefer official sources and public anonymous access.
2. Capture audience questions, recurring pain points, exact public language and topic freshness with source URLs and retrieval dates.
3. Separate verified campaign facts from research hypotheses and creative interpretation.
4. Never fabricate testimonials, statistics, endorsements, results, scarcity or urgency.
5. For political or issue advocacy content, do not infer sensitive traits or build targeting around sensitive personal attributes; retain context and factual integrity.

### C. Media intake and story discovery
1. Register source files, hash, probe and rights record; never alter the original.
2. Transcribe with language/model provenance and word-level timestamps where available.
3. Identify complete story units: question/problem, evidence, demonstration, result, explanation or human moment.
4. Generate candidate ranges with enough lead-in and follow-through to preserve meaning.
5. Rank for audience relevance, clarity, specificity, emotional/demonstrative strength, visual potential, payoff and source fidelity.
6. Keep a transcript/timecode link for every factual statement and quoted passage.

### D. Hook and clip design
1. Generate multiple opening hypotheses for selected moments: result-first, question, contradiction, demonstration, stakes, transformation or story-in-progress.
2. Align visual, verbal and on-screen text layers.
3. Keep the same underlying claim when comparing hook variants.
4. Reject misleading splices, removed qualifications, false endorsements, synthetic quotes or unfulfilled promises.
5. Preserve a control edit and record why each alternative exists.

### E. Production
1. Use one primary editorial engine for the clip; do not serially run multiple clippers by default.
2. Reframe for each platform only where composition requires it; preserve faces, slides, products, captions and meaningful visual evidence.
3. Generate captions from reviewed transcript; inspect names, numbers, timing, line breaks and safe areas.
4. Apply brand graphics and CTA from approved assets.
5. Use FFmpeg for deterministic finishing and avoid repeated lossy encoding.
6. Keep platform-native exports separate when specifications differ.

### F. Quality and approval
For every output, verify:
- Source identity and exact in/out points.
- Claim accuracy and context completeness.
- Rights and brand compliance.
- Correct aspect ratio, duration, codec, audio and caption sync.
- Readability on a mobile screen and platform UI safe areas.
- CTA and campaign identity.
- Human approval of the rendered artifact itself.

No rendered output is public-ready merely because the engine returned success.

### G. Delivery and learning
1. Export approved media, thumbnails, titles/captions, CTA, subtitles when required, hashes and provenance manifest.
2. Keep publishing disabled unless a separate authorized adapter has been approved.
3. Ingest first-party analytics or owner-provided exports with source and capture time.
4. Compare performance only within relevant account/platform/format cohorts and preserve native metric definitions.
5. Report sample size, exposure, observation window, uncertainty and missing metrics.
6. Feed learning into the next campaign brief; do not claim causality or guaranteed virality from a single post.

## Required outputs
- Versioned campaign brief.
- Rights and source-asset manifest.
- Research brief with citations and freshness.
- Transcript and candidate timecode list.
- Hook/clip decision sheet.
- Platform-specific render/export matrix.
- Quality and human approval records.
- Campaign delivery manifest and post-publication learning report when data exists.

## Stop conditions
Stop processing if rights are missing, a claim cannot be substantiated, source context is incomplete, platform profile is unknown, a render fails independent validation, or human approval is absent. Stop distribution if platform authorization, destination scope or explicit operator approval is missing.


## Using the persistent campaign workspace

1. Initialize `SQLiteCampaignWorkspace` with the same file-backed SQLite path and repository instances used by `SQLiteAssetRegistry` and `SQLiteJobStore`.
2. Register and independently probe source media before creating the campaign. Campaign source assets must carry the same registered rights record reference as the campaign brief.
3. Create the campaign; identical brief replay is idempotent and conflicting reuse of a campaign ID is rejected.
4. Attach only jobs already present in the durable job journal.
5. Add clip candidates with exact source in/out timecodes. The workspace checks source duration, selected destination scope, hooks, context and fidelity.
6. Record review outcome, reviewer identity and meaningful notes. Review decisions appear in the manifest and event history.
7. Move the campaign through its gated state machine. Campaign approval is blocked until every clip is human-approved. Internal delivery authorization requires an explicit authorization reference.
8. Export `get_manifest(campaign_id)` as the campaign's traceable state snapshot.

The current SQLite implementation is single-node pilot infrastructure. It is not a web workspace, distributed scheduler, cloud object store or publisher. Do not describe the internal delivery-authorized state as permission to post to a social platform.


## Batch planning before engine execution

1. Move the campaign to `ready` only after brief, source rights and platform scope have been checked.
2. Build a persisted batch with `CampaignBatchPlanner.plan`.
3. Use bounded clip count and duration values supported by the OpenShorts adapter.
4. Re-check each source file's SHA-256 and byte size; a changed file invalidates the plan.
5. Store and inspect the plan before any external engine submission.
6. Treat `planned` as a request specification only, not as a queued or running job.


## Controlled engine submission

1. Confirm the campaign is in `processing`, not merely `ready`.
2. Inspect the persisted batch plan and verify source hashes.
3. Obtain explicit operator confirmation that each source may be processed; pass the campaign's exact registered rights-record ID as the evidence reference.
4. Submit through `CampaignBatchExecutor`. It rechecks source integrity immediately before upload.
5. Inspect local PSF job IDs, remote engine IDs and task status in the campaign manifest.
6. Do not resubmit tasks already marked `submitted`. Treat `submitted-unverified` as an incident requiring reconciliation, not a retry.
7. Remember that mocked adapter tests do not prove a live OpenShorts service works. Polling, artifact retrieval, clip normalization and human review are separate gates.
