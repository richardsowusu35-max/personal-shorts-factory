# Agent Reach Source Adoption 001

**Review date:** 2026-12-31  
**Upstream:** [Panniantong/Agent-Reach](https://github.com/Panniantong/Agent-Reach)  
**Reviewed main revision:** `6b0b283ef90c6078ba1e49d84bfd8b1b24b05722`  
**Decision:** ADAPT WORKFLOWS; DEFER RUNTIME INSTALLATION

## Why this source matters to PSF

PSF growth intelligence currently relies on its own post records and owner-provided analytics exports. Agent Reach can broaden research into public creator posts, community discussions, video transcripts, niche forums, GitHub engineering material and public web sources. It can help answer why an audience cares, what it asks for, how creators structure content and what topics are gaining attention.

It is not an analytics truth source for a creator's private account, a publishing system or a guarantee of complete platform coverage.

## Primary-source files inspected

| File | Blob SHA | What was checked |
|---|---|---|
| `README.md` | `9e166cbbd3a1555b627639c1b199c49ba2b45507` | Platform matrix, local vs hosted edition, installation, security claims |
| `docs/README_en.md` | `38aacab611ee480443d70b85b6311835f94ade5b` | English platform descriptions and usage examples |
| `docs/install.md` | `ceda54e4c515c759fe423d90fdacb6fd626ab88a` | Current installer flow and user-run command requirements |
| `agent_reach/skill/SKILL.md` | `64842e1838b3814bc340664857d3a02e43fc13e9` | Read-only boundary, source routing, error handling |
| `agent_reach/skill/references/sessions.md` | `97a97d8e4839d7b0cf6c027db413d5a1cfe79e0a` | Dedicated browser and session behavior |
| `agent_reach/skill/references/capabilities.md` | `024b78ea286936e5452babdec3687cd9e622ba9b` | Declared vs verified coverage and per-platform limitations |
| `docs/troubleshooting.md` | `e8f580c3fcbcbdf012e70490050375049f0ae6db` | Failure modes, rate limits, platform blocks and browser caveats |
| `docs/cloakbrowser.md` | `ab4ff5941b1705531436be42287039309262b4a4` | Dedicated browser, per-site cookie/session behavior |
| `agent_reach/runtime/manage.py` | `e783f403df2fa3e63080d45e4566f8edd89f3057` | Channel setup, session reuse and cookie-domain management |
| `tests/test_unified_entry.py` | `c83d6e09fed3eea21f164b3e3be90c0541bed544` | Explicit import-existing session test |
| `CHANGELOG.md` | `33a40676a343ba2157ea5d0163094156a76cc203` | Historical browser-cookie behavior and security fixes |
| `LICENSE` | `85cfac9168cbcc87f55dc3939311e7f612e5c648` | Top-level MIT licence |

## Popularity and maturity signal

The live GitHub search result showed more than 120,000 stars and over 11,000 forks at retrieval time. This is a strong discovery/adoption signal, not proof of data correctness, stability, platform permission or commercial fitness. Counts change and must be refreshed before a new decision.

## Declared channel coverage

The inspected README distinguishes:
- **Default:** web, YouTube, GitHub, V2EX and Bilibili.
- **Optional:** Reddit, LinkedIn, XiaoHongShu, Xueqiu, BOSS/job search, Xiaoyuzhou/podcasts.
- **Experimental:** X/Twitter, Facebook and Instagram.
- **Hosted edition:** advertised 60+ sources including TikTok and WeChat-related channels; this is a separately operated paid service, not equivalent to the local MIT implementation.

The capability reference explicitly warns that declared capability is not proof of complete retrieval. It also states examples of missing or partial capability: no universal YouTube comments action, no universal Bilibili comments action, partial X thread visibility, partial Reddit replies, and text-only limitations for some image/video-centric sources. This should be represented in PSF's source-quality metadata.

## Important security inconsistency found

The current upstream docs disagree:
- README and `agent_reach/skill/references/sessions.md` say the local browser can copy a site's cookie from Chrome into the dedicated browser.
- `docs/troubleshooting.md` says personal Chrome sessions are never imported.

Additional source-level review found that the current docs/cloakbrowser.md describes read-only reuse of site cookies through a connected Browser Bridge, the skill reference includes an explicit `--import-existing` path, and tests include an import-existing session test. The changelog also records historical cookie-import behavior and a Bilibili-specific hardening change. Therefore the conflict is substantive, not merely wording: session behavior is channel-, release- and configuration-dependent. The exact runtime behavior must be reviewed per channel before any deployment. PSF will not import or handle browser cookies either way. The PSF integration boundary will use public anonymous retrieval, official APIs and owner-provided exports only.

Other upstream guidance says the tool is read-only and does not post/comment/like/message, recommends caution with account login, and stops on platform blocks and rate limits. PSF preserves and strengthens these rules.

## Installation and deployment caveats

- The documented local installation requires a terminal, uv and channel-specific tools/browser dependencies.
- Android support and Android browser runtime compatibility are not established by the reviewed sources.
- The upstream README warns that an unrelated PyPI package has the same name. If installation is later approved, use the upstream official GitHub release instructions only.
- Agent Reach Cloud is a separate hosted service. Its data-source catalogue, terms, pricing, retention, OAuth and subprocessors need separate review before use.
- Top-level MIT does not establish the licence or terms for every upstream tool, dependency, website, dataset or hosted service.

## PSF adoption map

| Agent Reach capability | PSF use | Decision |
|---|---|---|
| Web search/read | Find source material and primary evidence | Adapt workflow |
| YouTube search/transcripts | Discover topics, narrative patterns, source context | Adapt; verify transcript provenance |
| Reddit threads/comments | Audience pains, questions and objections | Optional source; sample/completeness limits |
| X/Twitter | Public discussion and creator examples | Experimental; defer runtime |
| Bilibili | Cross-language video/topic discovery | Optional research source |
| XiaoHongShu/Instagram/Facebook | Audience language and format observation | Login/experimental constraints; defer |
| GitHub/Issues/PRs | Engineering patterns, tools and adoption signals | Use for technical research |
| Podcast transcripts | Long-form topic and audience research | Optional source |
| Hosted 60+ source catalogue | Potential broader discovery | Separate commercial/vendor review |

## PSF implementation

Created:
- `docs/architecture/ADR-006-agent-reach-research-connector.md`
- `engineering/skills/agent-reach-research-intelligence/SKILL.md`

The skill specifies research planning, bounded retrieval, provenance, transcript/comment completeness checks, cross-source verification, audience-theme extraction, trend freshness and stop conditions.

## What is not done

- Agent Reach is not installed in the user's environment or PSF runtime.
- No account is connected and no browser session is imported.
- No live channel checks were run.
- No social posts, comments or private account metrics were collected.
- No official API integration was implemented.
- No publishing or write capability was enabled.
- No audience-growth improvement has been measured.

## Re-evaluation triggers

Reassess when upstream changes browser/session behavior, adds a channel PSF needs, changes licence/dependencies, introduces a stable official API backend, or PSF has an isolated worker and test fixtures for a bounded connector experiment.
