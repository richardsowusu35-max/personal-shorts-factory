# Mission 015 — Secure OpenShorts Artifact Ingestion

**Status:** Implemented; FFmpeg-enabled CI verified.
**Branch:** mission-001/integration-foundation

## Added
- `src/psf_eval/artifact_retrieval.py`
- `tests/test_artifact_retrieval.py`
- Updated `engineering/skills/openshorts-engine-adapter/SKILL.md`

## Security and validation
- Accepts only same-origin artifact references and rejects cross-origin redirects.
- Requires HTTPS for remote origins; local HTTP is allowed for local development.
- Bounded response size and timeouts.
- Uses PSF-generated filenames, not engine-supplied filenames.
- Refuses overwrite and writes to a temporary file in the destination directory.
- Requires non-empty output, independent FFprobe inspection and expected clip-duration agreement when source timestamps are present.
- Runs independent full FFmpeg decode before atomic no-overwrite promotion.
- Computes SHA-256 and records engine job, clip index, title and source time range in the returned artifact record.
- Temporary partial files are cleaned after failure.

## CI evidence
- FFmpeg-enabled workflow #26 passed **125 tests** with FFmpeg 8.0.1 and FFprobe installed: https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52944905656.
- This verifies the fixture-based artifact retrieval/validation tests, not a live OpenShorts server or actual AI-generated clip.

## Limits
- No durable asset-registry persistence yet; caller must persist the returned artifact record.
- The retriever currently accepts only same-origin artifacts. External object-storage URLs require an explicit allowlist and credential-isolation design, not a relaxed URL check.
- Mocked HTTP and decoder tests do not prove a live OpenShorts server works.
