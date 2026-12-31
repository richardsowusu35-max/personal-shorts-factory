# Mission 001 — experiment and acceptance plan

## Baseline acceptance target

Use one 30-minute source video with documented rights. Produce five candidate clips. Every accepted output must:
- be a playable MP4;
- have deliberate 9:16 framing;
- keep the active speaker or subject visible;
- have readable, synchronized captions;
- preserve a complete thought and sufficient context;
- have intelligible audio without unexpected silence or clipping;
- pass human review before publication.

Record actual results. Do not mark a test as passed because a command completed.

## Experiments

### E01 — Transcription
Measure word accuracy against a manually checked sample, timestamp alignment, language handling, and failure cases.

### E02 — Moment intelligence
Have a human rate candidate relevance, completeness, novelty, and usefulness. Record false positives and missed moments. Compare ranking against human selections.

### E03 — Reframing
Inspect subject visibility, face/speaker tracking, crop stability, headroom, and transitions. Record failure examples.

### E04 — Editorial quality
Check caption spelling and timing, safe margins, font size, cuts, audio continuity, context, frame integrity, and full MP4 playback.

### E05 — Publishing
Only after earlier gates pass: verify platform authorization, private/unlisted test delivery, metadata, upload receipts, duplicate prevention, and safe recovery from ambiguous failures. Public publishing remains disabled until separately approved.

## Result record

For every run capture:
- experiment ID and run ID;
- engine name, version, and configuration version;
- source ID (not a public source URL);
- start/end time and compute environment;
- expected and actual outputs;
- measured quality observations;
- errors, retries, and manual interventions;
- pass/fail decision and evidence location.

## Stop conditions

Stop the run if rights are unclear, secrets appear in logs, output cannot be traced to its source, the renderer produces corrupt media, or a publishing action could create an unreviewed public post.

## Current status

No end-to-end run is verified. All five experiments are planned, not passed.
