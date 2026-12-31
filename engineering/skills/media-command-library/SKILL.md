---
name: media-command-library
description: Operate media inspection and transformation command libraries safely with explicit tool discovery, structured outputs, provenance and post-operation validation.
---

# Media Command Library

## Mission
Use deterministic media commands as controlled instruments. A command's successful exit is not proof that its output is correct.

## Trigger
Use when invoking FFprobe, FFmpeg, media command wrappers, audio/image tools, transcription utilities or a repository-provided media CLI.

## Inputs
- Rights-cleared media path and immutable source hash.
- Intended operation and output contract.
- Toolchain manifest with exact executable versions and verified script paths.
- Resource, workspace and output constraints.

## Procedure
1. Resolve the exact skill/script directory and verify the target script exists. Never guess paths or pass placeholder paths literally.
2. Check binaries with command -v and versions before execution. Distinguish missing executables from permission failures; do not escalate privileges to solve a missing binary.
3. Run read-only inspection first. Record format/container, stream metadata, duration, dimensions, frame rate (both average and nominal), time base, pixel format, bit depth, colour metadata, rotation, audio channels/sample rate and file size.
4. Treat container and stream duration separately. For VFR footage, do not assume nominal frame rate is the actual presentation cadence.
5. Use a command library's structured JSON output where available. Validate its schema and exit code; do not parse human-formatted terminal output if a stable machine interface exists.
6. Record exact command arguments, executable version, environment, source hash, output path and timestamps. Redact credentials and private paths from logs.
7. Write to a new candidate path. Never overwrite the original or an accepted artifact. Use bounded timeouts, disk checks and safe path handling.
8. After transformation, probe the candidate, verify non-zero size, decode the full output when practical, compare duration/streams/geometry and inspect representative frames/audio.
9. Use a matched baseline for quality comparisons. Record what changed and what may have been lost; do not assume scaling or restoration improves perceived quality.
10. Promote output only after its technical contract, visual/audio inspection and required human review pass.

## Command patterns

Read-only FFprobe baseline:
~~~bash
ffprobe -v error -show_format -show_streams -of json INPUT
~~~

Compare source and candidate:
~~~bash
ffprobe -v error -show_format -show_streams -of json SOURCE
ffprobe -v error -show_format -show_streams -of json CANDIDATE
~~~

Use repository-specific wrappers only after inspecting their script contract, dependencies and output schema. Example command libraries may return JSON with success flag, operation, data and output paths; verify the actual library's documented schema and version rather than assuming every tool uses this shape.

## Required output
A command execution manifest with tool/version, arguments, source/output hashes, probe summaries, validation, review state, errors and promotion decision.

## Stop conditions
Stop if the executable or script path is unresolved, source rights are unclear, the command would overwrite protected media, output schema is invalid, the process exceeds resource limits, or post-operation validation fails.
