# Mission 019 — Persistent Growth Experiment and Analytics Store

**Status:** Implemented; unit and FFmpeg-enabled CI passed  
**Branch:** mission-001/integration-foundation

## Purpose
Turn the existing growth-intelligence scoring contracts and three growth skills into a restart-safe system of record for controlled hook experiments, per-platform posts and first-party analytics observations.

## Added
- src/psf_eval/growth_store.py
- tests/test_growth_store.py
- src/psf_eval/growth_csv.py and tests/test_growth_csv.py
- engineering/skills/first-party-analytics-ingestion/SKILL.md
- docs/architecture/ADR-005-growth-intelligence-and-distribution.md

## Data model
- Growth experiment and lifecycle.
- Control/treatment hook variants with visual, verbal and on-screen text layers.
- Per-destination social post record linked to the experiment and approved variant.
- Append-only analytics snapshots with elapsed post age, capture timestamp, source type and source reference.

## Safety and integrity
- Human approval is mandatory before a post record can be created.
- A post's platform and format must match its experiment.
- Media SHA-256 is required.
- Metrics must be finite and non-negative; missing metrics remain absent.
- Metric snapshots are append-only and idempotent; conflicting snapshot IDs are rejected.
- Timestamps must be timezone-aware ISO-8601.
- No OAuth tokens, cookies or credentials are stored.
- No scraping, platform API integration or publishing is implemented.
- SQLite is a single-node pilot repository; PostgreSQL is a later migration.

## Tests
Thirteen store tests cover restart persistence, approval gates, experiment/variant consistency, platform/format consistency, append-only idempotency, metric validation, foreign keys, lifecycle transitions, hook-layer completeness, timezone validation, experiment immutability, platform post receipts and published-only metrics. Eight CSV tests cover explicit mappings, missing-value preservation, malformed columns/rows, invalid metrics, file limits and timestamps.

## CI evidence
- Unit workflow #202: **135 passed, 7 skipped** (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52946124487).
- FFmpeg-enabled workflow #32: **142 passed** with FFmpeg 8.0.1 and FFprobe installed (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52946124517).
- The initial run found a fixture/type mismatch and a diagnostic assertion mismatch; both were corrected before the successful run.

## CI evidence
- Unit workflow #217: **146 passed, 7 skipped** (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52946818906).
- FFmpeg-enabled workflow #40: **153 passed** with FFmpeg 8.0.1 and FFprobe installed (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52946818839).
- The test sequence exposed fixture-ordering issues; the final test set passed after isolating each gate and correcting the test data.

## Not yet proven
No real platform analytics export has been ingested yet; the CSV normalizer and field-mapping contracts are implemented. No platform account is connected; no A/B audience experiment has run; no audience lift or viral result has been measured.
