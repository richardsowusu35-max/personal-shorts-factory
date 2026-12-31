---
name: media-quality-evaluation
description: Measure whether generated clips are actually useful, coherent, and technically sound.
---

# Media quality evaluation

## Trigger
Changing transcription, highlight selection, reframing, captions, audio, rendering, or clip ranking.

## Procedure
1. Define the evaluation set and obtain permission for every source.
2. Freeze engine/model versions and configuration for comparable runs.
3. Create human-checked reference annotations for a representative sample.
4. Score each dimension independently; do not collapse all quality into one opaque score.
5. Preserve failure examples and annotate why each failed.
6. Compare engine output with human judgment and prior baseline.
7. Change one major variable at a time where practical.
8. Re-run the same evaluation set after changes.

## Scorecard dimensions
- Transcript word fidelity and timestamp alignment
- Highlight relevance and standalone context completeness
- Start/end boundary quality
- Speaker/subject visibility and crop stability
- Caption correctness, synchronization, readability, and safe margins
- Audio continuity, intelligibility, and loudness consistency
- Render integrity, frame rate, resolution, aspect ratio, and playback
- Reviewer accept/reject decision and reason

Use a defined scale and rubric for each dimension. Record sample size and reviewer disagreement. A model confidence score is not a substitute for human quality assessment.

## Output
Versioned evaluation set description, scorecard, failure taxonomy, baseline comparison, and go/no-go recommendation.

## Stop conditions
Do not tune on a test set and then report it as independent validation. Do not publish a clip that fails rights or human-review gates.
