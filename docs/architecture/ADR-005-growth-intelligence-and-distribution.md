# ADR-005 — Audience Growth Intelligence and Distribution System

**Status:** Accepted for incremental implementation  
**Date:** 2026-12-31  
**Scope:** PSF growth and distribution control plane  
**Publishing:** Disabled by default; no platform account connected by this ADR.

## Context

A technically clean clip is not automatically a clip people want to watch or share. PSF needs a measurable feedback loop that connects audience demand, editorial decisions, hook design, platform-specific packaging and first-party performance data.

The objective is to improve the probability of audience fit and sustained viewer value, not to promise virality or reverse-engineer an opaque recommendation algorithm.

## Architecture

1. **Audience and trend intelligence**
   - Define a specific audience and its needs, language, questions and interests.
   - Collect dated, source-linked public examples and first-party analytics exports.
   - Identify outlier posts against the same creator/account, platform, format and comparable time window.
   - Use median baselines; record sample size and confidence.
   - Separate durable audience demand from transient trends and record geography, freshness and decay risk.
   - Never use unauthorized scraping, account cookies or private user data.

2. **Editorial intelligence**
   - Discover candidate moments from authorized source material.
   - Preserve complete narrative context and evidence.
   - Create story structure: opening, setup, escalation, payoff and optional CTA.
   - Preserve factual integrity and the speaker's intent.

3. **Hook experiment laboratory**
   - Generate distinct opening hypotheses across visual, verbal and on-screen text layers.
   - Score clarity, relevance, specificity, curiosity, visual strength, payoff alignment and source fidelity.
   - Source fidelity and fulfilled payoff are hard gates, not dimensions that can be compensated by a high average.
   - Maintain a control; vary one principal factor where feasible.
   - Human approval is required before a candidate enters a public experiment.

4. **Platform-native packaging**
   - Maintain one clean editorial master and separate platform-specific derivatives.
   - Adapt opening frame, captions/safe zones, cover, title, description, CTA and permitted audio independently.
   - Create a distinct post record for each account/platform destination.
   - Use official platform APIs or an explicitly reviewed provider only after current policy, scope, quota, licence and security checks.

5. **Distribution and observation**
   - Publishing is a separate, disabled capability. No growth experiment can bypass rights, destination authorization, human approval or release policy.
   - Record each post's platform, account key, media hash, publication time, post reference and status.
   - Capture analytics at consistent elapsed-time windows, retaining source/provenance and raw export references.
   - Treat missing metrics as unknown, not zero.

6. **Learning and optimization**
   - Compare performance only within appropriate account/platform/format cohorts.
   - Measure early attention, average view duration, completion, rewatch where available, shares, saves, comments, follows and conversion.
   - Detect retention drops only when actual time-series retention data is available.
   - Keep views separate from reach and distinguish views from engaged views when platform definitions differ.
   - Promote a pattern only after repeated observations; retain negative tests and uncertainty.
   - Never interpret correlation or a single outlier as causal proof.

## Data architecture

- growth_experiments: hypothesis, target audience, platform, format, objective and lifecycle.
- hook_variants: control/treatment identity, three hook layers, payoff, review score and human approver.
- growth_posts: one record per destination, account key, platform post reference, media hash and status.
- metrics_snapshots: append-only time-stamped metric observations with elapsed post age, source type and source reference.
- growth_intelligence.py: hook review rubric, same-cohort median analysis and outlier classification.
- growth_store.py: local SQLite persistence and append-only snapshot repository.
- growth_csv.py: explicit, provenance-preserving normalization of owner-supplied analytics CSV exports.
- Future: trend observations, comment/theme evidence, official analytics API adapters, experiment analysis and operator dashboard.

The first-party database stores account keys as local aliases, not passwords, cookies or OAuth secrets. Credentials belong in a secret manager. Raw exports and source evidence remain in controlled storage; the database stores provenance references.

## Repository research and adoption

The source-adoption report records selected methods from:
- [ScrapeCreators/social-media-research-skills](https://github.com/ScrapeCreators/social-media-research-skills) — outlier research, comment mining, transcript intelligence, competitor teardown and trend discovery. Its live data collection depends on a separate API; PSF adapts workflows only.
- [vyralcontent/content-skills](https://github.com/vyralcontent/content-skills) — multi-layer hook design and narrative progression.
- [Virlo-AI/openshortform](https://github.com/Virlo-AI/openshortform) — account-specific baseline and trend-analysis patterns; research reference only.
- [riccivr/retention-analyzer](https://github.com/riccivr/retention-analyzer) — local FFmpeg pacing/contact-sheet and retention-drop correlation concepts. Its repository's example performance claims are not independently verified and are not used as benchmarks.
- [gitroomhq/postiz-app](https://github.com/gitroomhq/postiz-app) — platform adapter, scheduling, analytics and approval workflow reference. AGPL-3.0 and provider app approvals require review before any code or runtime adoption.

Popularity is a discovery signal, not evidence of correctness, adoption, security or audience lift. Exact stars, licences and research dates are tracked in the source-adoption report and must be refreshed before dependency adoption.

## Decision

Implement PSF-native contracts and skills first. Keep platform data collection and publishing behind replaceable adapters. No paid scraping provider, browser automation, third-party publisher, social account or new runtime dependency is enabled in this mission.

## Acceptance criteria

- Every experiment has a falsifiable hypothesis, audience, platform and format.
- Every hook has three layers, a stated payoff and a human source-fidelity review.
- Every public post is linked to an approved variant and media hash.
- Every analytics observation has capture time, elapsed age, source and source reference.
- Duplicate observations are idempotent; conflicting reuse is rejected.
- Performance analysis never mixes account/platform/format cohorts.
- Missing or unsupported metrics remain unknown.
- Publishing stays disabled until independent rights, security, platform and human-approval gates pass.
