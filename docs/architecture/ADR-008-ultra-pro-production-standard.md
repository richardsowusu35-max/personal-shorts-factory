# ADR-008 — Ultra Pro Production and Finishing Standard

**Status:** Accepted for incremental implementation  
**Date:** 2026-12-31  
**Branch:** mission-001/integration-foundation

## Decision

Adopt Ultra Pro as the PSF production acceptance standard. Quality is multidimensional and evidence-backed; output resolution, bitrate, render completion or a model score cannot independently establish production quality.

## Production pipeline

1. **Source integrity and diagnostics:** immutable source, rights scope, hashes, FFprobe profile, representative frame/audio inspection and defect map.
2. **Editorial construction:** transcript with provenance, candidate moments, story context, opening hook, pacing, payoff and source-fidelity review.
3. **Picture finishing:** crop/reframe, stabilization, exposure/white balance, colour management, restrained denoise/sharpening/restoration and temporal consistency.
4. **Audio finishing:** dialogue intelligibility, noise control, loudness consistency, peak/clipping checks, music/dialogue balance and A/V sync.
5. **Caption finishing:** transcript correction, word timing, line breaks, typography, contrast, safe areas, speaker identification where justified and synchronization checks.
6. **Graphics and brand:** motion graphics, transitions, logos, CTA, brand constraints, asset/font/music provenance and accessibility.
7. **Platform mastering:** versioned platform profile, dimensions, frame-rate policy, codec/container, audio format, safe areas and metadata.
8. **Independent QA:** probe, full decode, duration, geometry, frame rate, audio, captions, source fidelity, defect review and human approval.
9. **Release packaging:** immutable master, platform variants, hashes, provenance manifest, review record and private delivery by default.

## Quality dimensions

Every release assessment covers technical integrity, visual quality, audio quality, captions, editorial quality, brand compliance and accessibility. Each dimension carries a score, verification state, evidence references and failed checks. Scores are diagnostic aids, not substitutes for hard gates.

## Hard acceptance gates

- Correct source and rights scope for the intended edit and destination.
- Source remains immutable and output lineage is recorded.
- Full output decode and required technical checks pass.
- No unresolved blocker or major defect.
- All required dimensions have verified evidence and meet the profile threshold.
- Caption timing and readability pass when captions are required.
- Source meaning and context are preserved.
- Human reviewer identity and decision are recorded.
- Public publishing remains disabled unless a separate authorized distribution mission enables it.

A blocker is a hard failure. Missing evidence, a major defect, or a failed dimension requires remediation/review. A high score in one dimension cannot compensate for a failure in another.

## Profile strategy

Profiles are versioned by destination and creative format. The initial vertical profile targets 1080x1920 where source quality supports it, preserves appropriate frame cadence, requires word-synchronized captions, full decode and human review. Exact platform constraints must be verified from current official specifications before a profile is marked production-approved. Higher resolution is not inherently higher quality.

## Implementation scope

Mission 036 introduces the profile and quality-gate contracts. It does not yet render media, measure perceptual quality automatically, implement an editor UI or certify broadcast/streaming compliance. Those capabilities require worker integrations, representative footage, matched baseline comparisons and human evaluations.

## Rollout

- M036: Ultra Pro profile, quality evidence and gate contracts.
- M037: finishing graph planner and stage provenance.
- M038: audio/caption/picture finishing workers with controlled fixtures.
- M039: independent QA reports and human review workspace.
- M040: matched-source benchmark, professional review panel and production pilot.
- M041: enable private campaign exports only after the pilot acceptance criteria pass.

## Reversal and downgrade policy

A profile may be revised when platform specifications or measured production needs change. The system may emit a lower-tier draft for review, but may not label it Ultra Pro or release it as accepted. Every downgrade must be explicit and recorded.
