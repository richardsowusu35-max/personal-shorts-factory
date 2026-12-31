# ADR-006 — Agent Reach Research and Cross-Platform Intelligence Connector

**Status:** Accepted as a research-source and optional connector architecture; runtime integration deferred  
**Date:** 2026-12-31  
**Upstream reviewed:** [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)  
**Reviewed upstream revision:** `6b0b283ef90c6078ba1e49d84bfd8b1b24b05722`

## Context

PSF's audience-growth loop needs evidence from more than its own published metrics. Useful signals live in video transcripts, public discussion threads, creator posts, comments, technical repositories, forums, podcasts and web pages.

Agent Reach offers a unified read-oriented CLI and agent skill for multiple sources. It is a promising research connector, not a video engine, audience analytics truth source or publishing system.

## Decision

Adopt Agent Reach as an **optional, replaceable research connector** behind a PSF source-adapter boundary. First adapt its workflows and evaluate its data quality. Do not install it, copy its runtime, connect accounts or run its browser as part of PSF production until a separate implementation gate is approved.

PSF remains responsible for provenance, rights, normalization, evidence quality, audience insight, experiment design and editorial decisions.

## Source capabilities reviewed

The upstream README and English documentation describe:
- Default channels: web, YouTube, GitHub, V2EX and Bilibili.
- Optional channels: Reddit, LinkedIn, XiaoHongShu, Xueqiu, job search and podcast sources.
- Experimental channels: X/Twitter, Facebook and Instagram.
- A hosted offering with a larger advertised source catalogue, including TikTok and WeChat sources; this is a separate service, not the local MIT codebase.
- A local dedicated browser for selected browser-based channels, with read-only actions.

Channel availability is not the same as complete data coverage. Each action must be tested independently. A transcript listing is not transcript content; a page shell is not the article; visible comment samples are not a complete comment tree; indexed public posts do not prove account-wide reach.

## PSF research domains

1. **Audience language:** repeated questions, frustrations, desired outcomes, misconceptions and vocabulary.
2. **Trend and topic signals:** recurring topics, velocity, novelty, geographic/language context and freshness/decay.
3. **Creator and format research:** public creator examples, content structure, format patterns and outlier candidates.
4. **Video and podcast intelligence:** source-linked transcripts, timestamps where available, claims, examples and narrative structures.
5. **Comment intelligence:** themes, objections, questions, audience requests and evidence of unmet needs.
6. **Platform differences:** differences in audience language, native formats, content conventions and available measurement.
7. **Engineering and tool research:** GitHub repositories, issues, PR discussions, releases, licences and implementation patterns.
8. **Cross-source verification:** compare claims across primary sources, community discussion and first-party evidence.

## Proposed data flow

`Research brief → source plan → connector calls → raw evidence records → normalization → deduplication → evidence grading → topic/theme analysis → human research review → editorial brief → hook experiments`

Agent Reach results must not flow directly into public scripts or publishing. Every editorial claim must retain a source reference and context check.

## Normalized evidence envelope

Each observation should carry:
- observation_id and deduplication key;
- source platform and connector/backend;
- canonical URL and native content ID where available;
- title, author/public handle if public, language and published_at if provided;
- observed_at, retrieved_at and source revision;
- text/transcript/comment excerpt, plus timestamp/parent reference where available;
- raw platform metrics with their original names and capture time;
- acquisition method and whether login was used;
- source-rights basis, access restrictions and retention class;
- evidence grade, completeness limitations and reviewer state.

Do not infer missing publication dates, reach, view counts, geography, creator identity or comment completeness. Preserve raw metric names; do not normalize unlike platform metrics into false equivalence.

## Browser and account safety

The upstream repository is read-only by design; it does not publish, comment, like or message. PSF preserves that boundary.

The reviewed upstream documentation is internally inconsistent about browser-session import:
- `README.md` and `agent_reach/skill/references/sessions.md` describe copying a site's cookies from the user's Chrome into the dedicated browser.
- `docs/troubleshooting.md` says personal Chrome sessions are never imported.

This conflict is an explicit upstream audit finding. Resolve against the exact pinned release implementation before any session feature is used. Until then, PSF policy is stricter:
- prefer public, anonymous and official sources;
- do not import, request, log, store or transmit browser cookies or passwords;
- do not automate login, CAPTCHA solving, rate-limit evasion, profile rotation or blocked access;
- do not run experimental/login-gated channels in production;
- if a source requires authentication, defer to a separately approved official API or owner-provided export;
- respect platform terms, robots/access controls, rate limits, retention and deletion requests.

The local upstream setup requires a terminal and installs channel tools/browser dependencies. Android compatibility is not established. Do not install it into a phone environment or a PSF production worker without a separate platform/compute test. The upstream README explicitly warns against installing the unrelated PyPI package with the same name; if later approved, use only the upstream installation instructions and pinned release artifact.

## Licence and dependency decision

The reviewed repository's top-level licence is MIT. This does not automatically license each upstream CLI, browser runtime, transitive dependency, service, platform dataset or hosted API. Review every component and platform terms independently. Do not copy the whole repository into PSF.

## Acceptance gates before runtime integration

1. Pin a release and commit; record hashes for the README, skill and relevant implementation.
2. Audit install scripts, subprocess calls, network destinations, browser storage, telemetry, update mechanism and transitive dependencies.
3. Resolve the session-import documentation conflict.
4. Test public, anonymous web/YouTube/GitHub/Reddit source retrieval with synthetic or public fixtures.
5. Verify source URL, publication time, transcript/comment completeness and error states.
6. Test rate-limit, login-required, blocked, timeout and upstream-broken handling; no retry loops or backend/account switching.
7. Normalize records into PSF evidence envelopes and verify deduplication/provenance.
8. Review platform terms, licence obligations, privacy and retention.
9. Human-review evidence before it influences editorial decisions.
10. Keep publishing and account write actions unavailable.

## Alternatives considered

- **Native web search only:** safest and useful for public sources, but often lacks complete transcripts, comment threads or structured source output.
- **Official platform APIs:** preferred for durable first-party and authorized analytics, but coverage and scopes differ by platform.
- **Agent Reach:** useful unified research access and fallback, but some channels depend on upstream browser tooling and experimental access.
- **Custom scrapers per platform:** rejected for now due maintenance, policy and security burden.

## Consequences

PSF gains a cross-platform research design without binding the production pipeline to a fragile scraping dependency. The cost is that no Agent Reach runtime or live source coverage is claimed yet. Official APIs and owner-provided exports remain preferred for first-party performance metrics.
