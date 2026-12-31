---
name: media-workflow-execution
description: Operate PSF media tasks as verified, resumable stages with explicit input/output contracts, tool checks, media probes and human review. Use when running or designing multi-step ingest, transcription, clipping, captioning, reframing, rendering or export workflows.
---

# Media workflow execution

## Purpose

Turn a media-production request into a controlled sequence of independently verified operations. This skill governs execution discipline; specialist skills decide the technical method for each stage.

## Inputs

- Authorized source-media path or approved source reference.
- Rights record and permitted destinations.
- Requested deliverable specification: duration, aspect ratio, resolution, frame rate, audio, captions and output formats.
- Current toolchain inventory and exact versions.
- Workspace location, storage budget and available compute.
- Relevant specialist skill outputs.

## Procedure

1. **Check authority and scope.** Confirm rights for processing, transformation and intended destination. A public URL is not proof of permission. If authority is unclear, stop before downloading or processing.
2. **Check the environment.** Verify required executables and versions (including FFmpeg/FFprobe where applicable). Distinguish missing binaries from permission errors. Never invent a skill or script path.
3. **Inspect before transforming.** Probe streams, codecs, duration, dimensions, frame rate, pixel format, audio layout, time base, rotation, colour metadata and file integrity. Preserve the source.
4. **Create a stage plan.** For each operation specify: immutable inputs, parameters, expected outputs, output paths, resource limits, timeout, retry policy, idempotency key and acceptance checks.
5. **Execute one stage at a time.** Persist stage state and provenance. Do not pass an output to the next stage until its contract and media checks pass.
6. **Verify every output.** Require successful process status, non-empty output, FFprobe inspection, full or representative decode, duration/stream checks and task-specific inspection. Exit code zero alone is insufficient.
7. **Inspect semantic quality.** For ASR, inspect transcript samples and timestamps. For highlight detection, review source context. For captions, inspect synchronization and readability. For reframing, inspect faces and scene boundaries. For enhancement, inspect temporal consistency and identity/text preservation.
8. **Record failures honestly.** Preserve error details without secrets. Retry only when the failure is transient and the operation is safe to repeat. Quarantine partial outputs; never silently overwrite the source or a previously accepted artifact.
9. **Human review.** Require a reviewer to approve the actual rendered clips, not merely a report or score. Record reviewer decision and defect notes.
10. **Gate delivery.** Verify final format, destination policy, rights, privacy, captions, audio, playback and manifest. Publishing remains disabled unless a separate explicit authorization and platform gate pass.

## Stage contract

Every stage record must include:
- stage ID and status;
- input hashes and provenance;
- tool/model name, exact version and relevant model/checkpoint hash;
- parameters and environment;
- start/end times and resource usage where available;
- output paths, hashes and media probe;
- validation results and failure details;
- next-stage eligibility.

## Command-library discipline

Use media-command-library before operating command wrappers or repository-provided scripts. Prefer read-only inspection first; verify exact script paths and executable versions; validate structured output; write to candidate paths; then independently probe, decode and inspect results. Missing binaries are not permission failures. Do not install a command library or upload private media to a hosted service without a separate dependency/security/rights decision.

## Required output

A machine-readable stage manifest, human-readable run report, verified artifacts, unresolved defects and an explicit state: blocked, failed, needs review, accepted, or publication-authorized.

## Stop conditions

- Rights, destination or credentials are unclear.
- Source integrity fails or the input changes during processing.
- Tool/version or model provenance cannot be established for a quality-critical operation.
- An output violates its declared contract.
- A retry could duplicate or corrupt an artifact.
- Human review or publication authorization is missing.

## Provenance

Adapted conceptually from the strict tool discovery, inspect-before-transform, stage chaining and verify-before-delivery patterns in [timelapsetech/mediaskills](https://github.com/timelapsetech/mediaskills) and the workflow capabilities described by [video-db/skills](https://github.com/video-db/skills). No upstream scripts, SDK code or provider-specific assumptions are copied. VideoDB is not an approved PSF dependency.


## Mission 016 — persistent asset registry
Use `SQLiteAssetRegistry` during the local/single-node pilot. It shares the durable job-journal database and stores metadata only; media bytes remain in controlled storage. Before registration, verify the referenced file's byte size and SHA-256. Require an existing PSF job. Derived assets require a previously registered parent, matching rights record, and complete transformation/capability/parameter-digest/validation references. Registration is idempotent for the same asset/job/role and rejects conflicting identity or storage references. Use PostgreSQL only after a repository implementation and migration plan are validated; SQLite is not the multi-node production database.
