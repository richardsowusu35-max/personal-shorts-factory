---
name: agent-reach-research-intelligence
description: Use Agent Reach as an optional read-only source connector to research public audience conversations, creator formats, video transcripts, platform trends, GitHub engineering sources and cross-platform evidence for PSF.
---

# Agent Reach Research Intelligence

## Purpose
Expand PSF research coverage across public web pages, video transcripts, community discussions, creator content and engineering sources while preserving source provenance and platform boundaries.

## Trigger
Use when a PSF research task needs material that native search cannot adequately retrieve: video transcripts, full public discussion context, public creator posts, selected community comments, niche forums, or structured GitHub issues and pull requests.

## Inputs
- A specific research question and target audience/topic.
- Allowed platforms and date/freshness window.
- Required evidence type: post, transcript, comment, thread, repository, issue, release or public page.
- Existing PSF research brief and source ledger.
- Access basis and retention requirements.

## Source routing
1. Prefer official platform APIs and first-party exports for account analytics.
2. Prefer native web search/read for public sources where adequate.
3. Use Agent Reach only for a specific retrieval gap and only for channels/actions verified in the pinned version.
4. Treat default, optional and experimental channels as different reliability classes.
5. Use public/anonymous access first. Do not install a channel or request login just because a platform is named.

## Research procedure
1. Define the audience, question, geography/language, timeframe and decision the research must inform.
2. Create a source plan: platform, query, content type, date window, expected evidence and stop condition.
3. Retrieve a bounded sample. Record the exact query, source URL, platform, retrieval time, publication time if provided and connector/backend.
4. Read the actual source content. A search snippet, page shell, title, comment count or subtitle-track listing is not the underlying evidence.
5. For videos/podcasts, retrieve the actual transcript where available; retain timestamps and mark ASR-generated text as machine-derived.
6. For comments, preserve parent/child context where available and record that the sample may be partial. Do not claim all comments were retrieved.
7. Deduplicate by canonical URL/content ID and near-duplicate text. Retain separate observations when they represent distinct audience contexts.
8. Classify observations into questions, pains, desired outcomes, objections, language, formats, claims, proof, and calls to action.
9. Separate direct evidence, repeated patterns, inference and unknowns. Preserve contradictory evidence.
10. Cross-check important claims with primary sources and independent sources. A creator's claim about their own performance is not independent verification.
11. Produce a research brief with representative citations, sample size, collection window, channel coverage, limitations and confidence.
12. Send only human-reviewed findings to audience-growth-intelligence and hook-experiment-engineering.

## Required output
- Research question and audience definition.
- Dated source inventory and exact queries.
- Evidence records with canonical URLs and retrieval timestamps.
- Topic/question/pain clusters and audience wording.
- Trend freshness and decay notes where repeated time-series observations exist.
- Creator/format examples with clear distinction between observed facts and interpretation.
- Contradictions, source-quality grades, sample-size limits and unknowns.
- Recommended editorial hypotheses, not unverified claims or guaranteed viral formulas.

## Browser and account boundaries
- Agent Reach is read-only; never use it to post, comment, like, follow, message, subscribe or alter accounts.
- Prefer public anonymous retrieval.
- Do not ask for, import, expose, log or store cookies, passwords, session tokens or browser profiles.
- Do not automate login, solve CAPTCHAs, rotate accounts/backends to evade blocks, bypass rate limits or defeat access controls.
- Stop on platform block, rate limit, login requirement, suspicious verification or unclear permission.
- Do not repeatedly retry. Respect retry-after values and platform policy.
- Do not store private user data or sensitive personal information in PSF research records.
- If access requires authentication, use an approved official API or a user-supplied export under a separate rights/privacy review.

## Reliability and evidence rules
- Pin exact Agent Reach release/commit and verify the requested channel action before relying on it.
- Record backend and version because upstream tools can change independently.
- A configured channel is not a verified channel. A successful search does not prove read, comments, transcript or profile actions work.
- Preserve errors such as NEED_LOGIN, RATE_LIMITED, PLATFORM_BLOCKED, TIMEOUT, NOT_FOUND and UPSTREAM_BROKEN as distinct outcomes.
- Do not interpret missing data as zero or absent audience interest.
- Do not compare raw view counts across accounts or platforms.
- Never turn one high-performing post into a causal rule.

## Stop conditions
Stop when the source cannot be read, its provenance is missing, the required access basis is unclear, platform policy prohibits the method, a login or block is encountered, or the retrieved content is incomplete for the claim being evaluated.

## Upstream review note
The upstream Agent Reach documentation reviewed on 2026-12-31 contains conflicting descriptions of whether Chrome cookies are copied into its dedicated browser. PSF's stricter no-cookie-import rule applies regardless. See ADR-006 and the source-adoption report.
