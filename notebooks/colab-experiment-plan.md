# Colab experiment plan — do not treat as production deployment

## Purpose

Use Colab only to test whether a selected engine can process one authorized sample in a temporary runtime. This guide is a test plan, not a claim of compatibility.

## Preconditions

- Use a source video you own or have explicit permission to edit.
- Keep the source in private storage.
- Do not mount or expose a folder containing unrelated personal files.
- Never paste API keys, OAuth tokens, cookies, or passwords into notebook cells or Git.
- Confirm the engine's current installation instructions, Python version, FFmpeg requirements, GPU requirements, and license before running it.

## Test sequence

1. Record the Colab runtime type and Python version.
2. Install only the documented dependencies for the chosen engine.
3. Verify FFmpeg is available and record its version.
4. Place one authorized test file in a temporary/private runtime path.
5. Run the smallest documented processing command; do not start publishing.
6. Confirm output files exist, are non-empty, and play fully.
7. Inspect framing, captions, audio, and context manually.
8. Record logs with secrets and private paths removed.
9. Delete temporary media and disconnect the runtime when finished.

## Compatibility questions to resolve

- Does the engine support headless/CLI operation?
- Can it accept a local input file without downloading from a third-party platform?
- Which Python and FFmpeg versions are supported?
- Can dependencies install within Colab's runtime and storage limits?
- Does processing survive a runtime interruption, or must the job restart?
- Are outputs retrievable before the temporary runtime expires?

## Not allowed in this experiment

No public publishing, no unattended scheduler, no processing of unapproved third-party URLs, and no claim of production reliability.
