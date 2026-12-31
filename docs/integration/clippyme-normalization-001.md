# ClippyMe response normalization 001

**Status:** pure response normalizers implemented and tested; no HTTP client or running ClippyMe service is connected.

## Pinned source evidence

Fork snapshot: richardsowusu35-max/clippyme at 00b2f3a9d2b0cca8a77e7a51bc002f026d46d7ce.

Inspected source:
- src/clippyme/api/app.py: POST /api/process accepts multipart file field file, returns job_id and queued status; GET /api/status/{job_id} returns status, logs and result.
- src/clippyme/jobs/job_results.py: result clips contain original_index and video_url under /videos/{job_id}/...
- src/clippyme/core/clip_schema.py: candidate source fields include start, end, viral_score, viral_reason, viral_hook_text and video_title_for_youtube_short.
- src/clippyme/api/security.py and docs/reference/api.md: API token may be configured; static /videos mount is not protected by that token.
- The process endpoint requires X-Gemini-Key. This is a runtime secret, not an engine option.

## Implemented

Code: src/psf_eval/clippyme_normalizer.py

- Maps ClippyMe queued, processing, paused, stopped, completed, failed and cancelled states to PSF states. Unknown states remain UNKNOWN.
- Maps start/end to source-relative timestamps.
- Preserves original_index as engine_clip_index.
- Normalizes viral_score 1-100 into a 0-1 numeric field with an explicit named scale. This is not a probability.
- Accepts only relative /videos/{expected_job_id}/{visible-mp4} locators; rejects external hosts, query strings, path traversal and cross-job paths.
- Validates candidate time ranges against known source duration.

## Security boundary

The normalizer does not fetch artifacts. A later transport adapter must resolve the relative media locator against a pinned, trusted local ClippyMe origin, enforce a configured output-root boundary, and hash/probe the downloaded/copied artifact. The static /videos mount may be reachable without the API token, so keep the service loopback/private and never expose it publicly without a separate access-control design.

X-Gemini-Key and X-API-Token must be read from runtime secret handling only. Never serialize them into JobRequest, engine_options, manifests, logs or Git.

## Not yet implemented

- Multipart HTTP upload.
- API-token and Gemini-key injection.
- Polling, timeouts and retries.
- Artifact retrieval and filesystem containment.
- Actual ClippyMe runtime test or media output.
