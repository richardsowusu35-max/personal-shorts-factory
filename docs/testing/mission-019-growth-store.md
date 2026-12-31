# Mission 019 — Persistent Growth Experiment and Analytics Store

**Status:** Implementation committed; CI verification pending  
**Branch:** mission-001/integration-foundation

## Purpose
Turn the existing growth-intelligence scoring contracts and three growth skills into a restart-safe system of record for controlled hook experiments, per-platform posts and first-party analytics observations.

## Added
- src/psf_eval/growth_store.py
- tests/test_growth_store.py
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
Ten tests cover restart persistence, approval gates, experiment/variant consistency, platform/format consistency, append-only idempotency, metric validation, foreign keys, lifecycle transitions, hook-layer completeness and timezone validation.

## Not yet proven
No real platform analytics export has been ingested; no platform account is connected; no A/B audience experiment has run; no audience lift or viral result has been measured.
