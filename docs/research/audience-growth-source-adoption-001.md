# Audience Growth Source Adoption 001

**Date:** 2026-12-31  
**Decision:** Adapt selected methods into PSF-native skills and contracts; do not install external runtime dependencies or connect paid scraping APIs in this mission.

## Repository assessment

| Repository | Observed GitHub stars | License | Useful methods | Decision |
|---|---:|---|---|---|
| [ScrapeCreators/social-media-research-skills](https://github.com/ScrapeCreators/social-media-research-skills) | 10,472 | MIT | Outlier post discovery, account-specific median baselines, comment mining, competitor teardowns, evidence-linked swipe files | Adapt analysis procedure. Its live data collection depends on ScrapeCreators API/key; not enabled or adopted as a dependency. |
| [vyralcontent/content-skills](https://github.com/vyralcontent/content-skills) | 623 | MIT | Multi-layer visual/verbal/text hooks, hook archetypes, hook→escalation→payoff→CTA, honest critique | Adapt original local skill workflow; do not copy proprietary or unverified performance claims. |
| [Virlo-AI/openshortform](https://github.com/Virlo-AI/openshortform) | 14 | MIT | Per-creator baseline, outlier detection, own analytics export, hook and niche trend intelligence | Research reference only; low star count and some skills depend on paid Virlo data/API. |
| [maxxyart/viral-tiktok-skills](https://github.com/maxxyart/viral-tiktok-skills) | 12 | MIT | Visual hook/account analysis, comment clusters, CSV/HTML audit artifacts | Secondary reference, not a dependency. |

Star counts are a snapshot from GitHub repository metadata on the date above, not a quality or adoption guarantee. Re-check before future dependency decisions.

## Adopted mechanisms
1. Multi-layer hook design: visual + verbal + on-screen text.
2. Multiple distinct hook hypotheses rather than one generated line.
3. Promise-to-payoff and source-fidelity hard gates.
4. Outlier analysis relative to the creator's own median, segmented by platform and format.
5. Comment mining for repeated questions, objections and unmet needs.
6. Separate platform-native packaging and analytics.
7. Feedback loop from first-party analytics to future topic and hook selection.

## Explicit non-adoptions
- No ScrapeCreators/Virlo paid API, API key, account or subscription.
- No unofficial login scraping, cookie reuse or bot evasion.
- No auto-publishing.
- No copying other creators' footage, scripts, distinctive expression or music.
- No claim that any hook score predicts virality.

## PSF implementation
- `src/psf_eval/growth_intelligence.py`: editorial hook scoring and performance/outlier analysis contracts.
- `tests/test_growth_intelligence.py`: contract tests.
- `engineering/skills/audience-growth-intelligence/SKILL.md`
- `engineering/skills/hook-experiment-engineering/SKILL.md`
- `engineering/skills/platform-native-distribution/SKILL.md`

## Limitations
These are measurement and workflow foundations. No platform accounts are connected, no audience dataset is loaded, no clips are published, and no viral performance has been measured. Hook scores are human-review rubrics, not predictions. Platform metrics and API capabilities must be checked against current official documentation before a live integration.


## CI verification
- Unit workflow #180: **125 passed, 7 skipped** (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52945232245).
- FFmpeg-enabled workflow #28: **132 passed** with FFmpeg 8.0.1 and FFprobe installed (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52945232251).
- These tests verify contracts and analytics calculations. They do not prove that any clip has gained audience reach or that social-platform analytics ingestion is live.
