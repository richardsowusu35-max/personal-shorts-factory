---
name: highlight-engine-benchmark
description: Benchmark highlight detection approaches from OpenShorts, ClippyMe and AI-Youtube-Shorts-Generator using source-grounded editorial criteria, chunk-boundary tests, deduplication and human ratings. Use when comparing candidate moment-selection engines or prompts.
---

# Highlight engine benchmark

## Purpose

Compare candidate highlight generators on editorial usefulness, context fidelity and clip boundaries. Do not equate a model's virality score with predicted reach or business value.

## Research sources

- OpenShorts fork: https://github.com/richardsowusu35-max/openshorts
- ClippyMe fork: https://github.com/richardsowusu35-max/clippyme
- AI-Youtube-Shorts-Generator fork: https://github.com/richardsowusu35-max/AI-Youtube-Shorts-Generator
- Native skill in AI-Youtube-Shorts-Generator: `.claude/skills/youtube-shorts-generator/SKILL.md`

Read the exact source files at the pinned fork revisions before reproducing any algorithm or prompt.

## Candidate signals

Evaluate independently, then in combination:
- Immediate clarity: can a viewer understand the subject without hidden context?
- Hook strength: does the opening create a credible reason to continue?
- Value: insight, explanation, story, demonstration or useful emotion.
- Narrative completeness: does the excerpt preserve setup, claim, evidence and conclusion?
- Source fidelity: does the candidate preserve what the speaker actually meant?
- Editability: are the start/end boundaries clean and are there natural visual/audio cuts?
- Audience fit: is the subject relevant to the explicitly selected audience?
- Redundancy: does this candidate repeat another selected clip?

Use emotional intensity, disagreement, novelty and quotability as candidate signals, not universal quality rules. Do not optimize for outrage or misrepresentation.

## Long-source handling

- Test overlapping chunks so moments crossing chunk boundaries are not lost.
- Deduplicate overlapping candidates using temporal intersection and semantic similarity.
- Preserve the full candidate pool, rejected candidates and rejection reasons.
- Compare chunk sizes and overlap on the same source fixtures.
- Snap final boundaries to word/sentence/silence only when doing so preserves meaning.

## Evaluation protocol

1. Select rights-cleared sources representing interviews, solo explanations, demonstrations and multi-speaker conversations.
2. Create a human-labeled reference set of useful moments with start/end ranges and short rationales.
3. Run each engine with matched sources, language, requested clip count and duration constraints.
4. Save all candidate scores and rationales, including discarded candidates.
5. Evaluate recall of reference moments, precision of selected candidates, boundary error, context completeness, redundancy and reviewer usefulness.
6. Blind human reviewers to engine identity where practical. Score each candidate on clarity, value, fidelity, completeness and editability.
7. Measure runtime, model/API cost, failure rate and repeatability.
8. Test stability across repeated runs and prompt/model versions.
9. Report disagreements and examples where a high model score was editorially poor.
10. Select an engine only when it wins on predeclared criteria and no critical fidelity or rights failure occurs.

## Required output

A benchmark report with source/rights IDs, exact engine SHAs, model/prompt revisions, candidate dataset, scoring rubric, boundary metrics, human ratings, runtime/cost, failure cases and decision.

## Stop conditions

- Source rights are not established.
- Ground-truth labels are missing or reviewers cannot judge context.
- Scores are compared across engines with incompatible scales without normalization.
- A candidate removes essential setup or materially distorts a speaker's meaning.
- The report claims virality or reach from editorial scores alone.

## Provenance

This PSF procedure is original. It adapts the candidate scoring, long-video chunking, overlap and deduplication concepts described in the user's fork of AI-Youtube-Shorts-Generator and the other PSF engine forks. It does not copy their implementation or claim to predict platform performance.
