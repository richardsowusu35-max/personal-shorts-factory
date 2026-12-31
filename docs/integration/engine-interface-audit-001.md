# Engine Interface Audit 001

**Audit date:** 2026-12-31  
**Control repository branch:** `mission-001/integration-foundation`  
**Audited upstream snapshots:**
- OpenShorts: `mutonby/openshorts@7e6334359287e5fdf1c48facdb08bc1f51d00759`
- ClippyMe: `fralapo/clippyme@00b2f3a9d2b0cca8a77e7a51bc002f026d46d7ce`
- AI-Youtube-Shorts-Generator: `richardsowusu35-max/AI-Youtube-Shorts-Generator@c37c47be524451ce0cb961dcf6d607f15ccf89ff`

This is a source-interface audit, not a runtime compatibility test.

## 1. Findings

### OpenShorts

Verified from `cli/README.md`, `cli/openshorts_cli.py`, and `docker-compose.yml`:

- CLI submits a URL to `POST /api/process`, polls `GET /api/status/{job_id}`, retrieves clip metadata, and exposes a publish command at `POST /api/social/post`.
- CLI output can be machine-readable JSON. A completion result contains a clip list and download/video URLs.
- CLI's process command constructs `{"url": ..., "acknowledged": true}`. The acknowledgement is set by the client automatically; this is not an adequate rights-verification control for this project.
- The documented CLI accepts a video URL, not a local file upload. A separate file-upload API contract has not yet been verified.
- The self-hosted Compose configuration binds the backend and frontend to loopback by default and explicitly documents that the self-hosted edition has no login. Do not expose it to a network without an independent authentication/access-control layer.
- Publishing is exposed directly by the CLI. The Personal Shorts Factory must not invoke this command in the initial experiment.

**Assessment:** Keep OpenShorts as a comparison candidate. Do not connect its publishing command. Before selecting it as the first fixture engine, verify the exact API upload contract, acknowledgement semantics, and output download behavior from the server implementation.

### ClippyMe

Verified from `README.md`, `docs/reference/api.md`, `src/clippyme/api/app.py`, `src/clippyme/api/schemas.py`, `src/clippyme/jobs/job_results.py`, and `src/clippyme/jobs/job_submission.py`:

- `POST /api/process` accepts a multipart video file or a URL.
- File uploads are streamed under a configured size limit; client filenames are discarded, extensions are allow-listed, and empty uploads are rejected.
- Submission requires an `X-Gemini-Key` header. This is an integration prerequisite even when other runtime configuration exists.
- The response returns a `job_id` and queued state. `GET /api/status/{job_id}` returns status, logs, and result data.
- Completed clip results expose stable `original_index` values and relative media paths under `/videos/{job_id}/...`.
- The job system uses a queue, bounded retry configuration, a durable journal, restart recovery, and a checkpointed orchestrator.
- The pipeline supports local file input, 9:16 output, transcription, moment selection, reframing, post-processing and output QA.
- The API token is optional unless configured. The documented safe default is loopback-only. Static media mounts are not protected by the API token, so keep the service local/private and treat output URLs as sensitive.
- Runtime is Python 3.11+ with a substantial CV/ML/FFmpeg stack. The host-test dependency group is not the full video runtime.

**Assessment:** ClippyMe is the stronger first candidate for a controlled local-file fixture because its documented API supports multipart uploads and its job/result contract is explicit. This is a provisional test priority, not a final engine-selection decision. Its runtime, credentials, upload behavior, and actual output quality still need to be tested.

### AI-Youtube-Shorts-Generator

Verified from `shorts_generator/pipeline.py`:

- Exposes a Python `generate_shorts(...)` function with local and API modes.
- Local mode downloads, transcribes, selects highlights, crops clips and returns a structured result.
- It is a useful algorithm benchmark, but the inspected pipeline does not provide the same durable job API, upload/status contract, or publication controls needed for the orchestration layer.

**Assessment:** Keep as an algorithm benchmark. Do not make it the orchestration engine.

## 2. Provisional decision

Run the first integration experiment against **ClippyMe's local-file upload and job-status interface**, while retaining OpenShorts for a later same-fixture comparison after its upload contract is verified.

Reason: the first experiment should start from a media file the operator already controls, not from a public URL whose permissions are unclear. ClippyMe exposes that path directly.

No engine repository has been modified. No engine has been run end-to-end by this audit.

## 3. Adapter boundary

The Personal Shorts Factory adapter should normalize engine-specific behavior into these internal concepts:

- `SourceAsset`: operator-supplied local media path, media hash, media type, byte size, and rights-record reference.
- `EngineSubmission`: engine identifier/version, submission id, submitted-at timestamp, and sanitized configuration.
- `EngineJobState`: queued, running, completed, failed, cancelled, or unknown.
- `EngineClip`: engine job id, stable original index, start/end time when supplied, title, local/relative media locator, and metadata reference.
- `EngineResult`: normalized job state, clips, logs summary, warnings, and source provenance.

The adapter must not:
- download media from arbitrary URLs in the first experiment;
- infer or assert media rights;
- store API keys in manifests or logs;
- publish, schedule, or invoke social-platform endpoints;
- trust a returned path without constraining it to the engine's approved output directory;
- mark a clip approved automatically.

## 4. First experiment contract

1. Operator supplies one media file they own or are explicitly authorized to edit.
2. Record a SHA-256 digest and a separate rights record before upload.
3. Upload to a private, loopback-bound ClippyMe instance with a configured API token and the required Gemini key supplied only at runtime.
4. Poll the returned job id with bounded intervals and an overall timeout.
5. On completion, normalize the returned clip list; resolve media only through the engine's documented output mount.
6. Copy accepted candidate outputs into a controlled experiment directory; do not publish.
7. Run FFprobe and the existing Personal Shorts Factory validation checks.
8. Human-review the five best candidates for context, captions, framing, audio, and factual integrity.
9. Record success and failure evidence, including engine commit, configuration, media digest, elapsed time, and quality scores.

## 5. Blocking checks before adapter implementation

- Verify the exact ClippyMe multipart form fields and required request headers against the pinned source.
- Verify how the Gemini key is stored/handled and ensure it is not written to the job journal or logs.
- Verify API-token enforcement and the fact that static media mounts are separately reachable.
- Verify the container output mount and path mapping.
- Determine the actual full-runtime dependency and model footprint before selecting a compute host.
- Test one upload, one job poll, one output retrieval, restart recovery, and malformed/oversized upload rejection.
- Confirm that the output MP4s are playable and meet the acceptance criteria.

## 6. Evidence status

| Claim | Status |
|---|---|
| Personal Shorts Factory unit-test workflow | GitHub Actions run #14 completed successfully for the audited branch head |
| ClippyMe multipart upload interface exists | Source-verified |
| ClippyMe durable job journal/recovery exists | Source-verified |
| OpenShorts CLI JSON interface exists | Source-verified |
| OpenShorts CLI auto-sets acknowledgement true | Source-verified |
| ClippyMe works in Colab | Not tested |
| OpenShorts works in Colab | Not tested |
| Any engine produced an accepted clip for this mission | Not tested |
| Public publishing is safe/authorized | Not tested; disabled |

## 7. Source links

- [OpenShorts CLI documentation](https://github.com/mutonby/openshorts/blob/7e6334359287e5fdf1c48facdb08bc1f51d00759/cli/README.md)
- [OpenShorts CLI implementation](https://github.com/mutonby/openshorts/blob/7e6334359287e5fdf1c48facdb08bc1f51d00759/cli/openshorts_cli.py)
- [OpenShorts Compose configuration](https://github.com/mutonby/openshorts/blob/7e6334359287e5fdf1c48facdb08bc1f51d00759/docker-compose.yml)
- [ClippyMe API documentation](https://github.com/fralapo/clippyme/blob/00b2f3a9d2b0cca8a77e7a51bc002f026d46d7ce/docs/reference/api.md)
- [ClippyMe API implementation](https://github.com/fralapo/clippyme/blob/00b2f3a9d2b0cca8a77e7a51bc002f026d46d7ce/src/clippyme/api/app.py)
- [ClippyMe job command/result contract](https://github.com/fralapo/clippyme/blob/00b2f3a9d2b0cca8a77e7a51bc002f026d46d7ce/src/clippyme/jobs/job_results.py)
- [AI-Youtube-Shorts-Generator pipeline](https://github.com/richardsowusu35-max/AI-Youtube-Shorts-Generator/blob/c37c47be524451ce0cb961dcf6d607f15ccf89ff/shorts_generator/pipeline.py)
