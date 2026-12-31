# Mission 016 — Persistent Asset Registry

**Status:** Implemented; CI verification pending.
**Branch:** mission-001/integration-foundation

## Added
- `src/psf_eval/asset_registry.py`
- `tests/test_asset_registry.py`
- Updated media workflow execution skill, README and build roadmap.

## Capabilities
- Metadata-only SQLite asset registry shares database with durable job journal.
- Source and derived assets linked to existing PSF jobs.
- Verifies actual file SHA-256 and byte size at registration time.
- Enforces unique asset IDs and storage references.
- Requires parent asset to exist before registering derived output.
- Enforces rights-record continuity from parent to derived asset.
- Requires transformation, capability, parameter digest and validation reference for derived assets.
- Supports idempotent same-asset/job/role registration.
- Includes a registration bridge for independently decoded OpenShorts artifacts; it verifies the decode flag, source asset and rights continuity, then registers the output as a derived child with engine-job/clip provenance.
- Provides get, list-for-job and children-of queries.
- Transactional registration and foreign keys.

## Limits
- SQLite is for local/single-node pilot only, not multi-node production.
- Media bytes remain in filesystem/object storage; this registry does not copy or protect files.
- Artifact retriever is not yet wired to automatically register every OpenShorts result.
- No PostgreSQL repository, object storage, access-control service or retention/deletion lifecycle yet.
- Live OpenShorts execution remains unproven.

## Tests
Ten tests cover persistence/reopen, idempotency, changed file detection, job foreign keys, parent ordering, derived lineage, rights continuity, per-job asset listing and the validated-artifact registration bridge.

The first CI attempt exposed a test-fixture issue: the changed file had a different byte size, so the size check correctly failed before the hash check. The fixture was corrected to mutate the bytes without changing length; the corrected workflow is running.
