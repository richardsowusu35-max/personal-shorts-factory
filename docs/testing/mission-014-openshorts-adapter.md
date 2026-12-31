# Mission 014 — OpenShorts Editorial Adapter

**Status:** Adapter implemented; mocked contract tests passed in CI; live self-hosted execution pending.
**Branch:** mission-001/integration-foundation

## Source interface reviewed
The user's OpenShorts fork's native `skills/openshorts/SKILL.md` and `skills/openshorts/reference.md` were inspected. Documented API:
- `POST /api/process` with multipart `file`, `acknowledged=true`, `output_format=vertical`, clip duration and layout fields.
- `GET /api/status/{job_id}` with queued/processing/completed/failed states and `result.clips`.

## Added
- `src/psf_eval/openshorts_adapter.py`: bounded local upload, rights gate, HTTPS requirement for remote endpoints, async status polling, safe errors, candidate clip metadata normalization. No publishing method.
- `tests/test_openshorts_adapter.py`: fake-transport contract tests for multipart payload, rights denial, endpoint security, upload cap, status normalization, failure diagnostics, quality gate and clip timing.
- Updated OpenShorts adapter skill and README/roadmap.

## Exclusions
No publishing, no auto low-quality override, no hosted endpoint default, no artifact download/promotion, and no live OpenShorts engine execution.

## Acceptance gates
1. CI proves adapter contract tests.
2. Pin exact OpenShorts commit and server build.
3. Run self-hosted endpoint in isolation with authentication/network restrictions.
4. Process a rights-cleared fixture and retrieve candidate artifacts securely.
5. Independently probe/decode clips and measure highlight relevance, caption sync, framing and quality.
6. Human review before release.

## Evidence
Dedicated FFmpeg-enabled workflow #18 passed **107 tests in 1.18s** (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52943818008). The ordinary unit workflow #152 passed **100 tests and skipped 7 FFmpeg-dependent tests** (https://github.com/richardsowusu35-max/personal-shorts-factory/actions/runs/52943818013). The seven new adapter tests executed in the dedicated workflow. No live OpenShorts server execution or output-quality claim is made.
