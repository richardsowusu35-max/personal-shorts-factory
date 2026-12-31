# Evaluation harness v0.1

## Scope

The first code-bearing milestone is an engine-neutral evaluation package. It does not download videos, call an LLM, edit media, or publish content. It measures deterministic properties and validates metadata so identical evidence can compare engines.

## Implemented primitives

- Reference-based word error rate (WER), with explicit empty-reference handling.
- Transcript timestamp sanity checks.
- Versioned candidate-clip manifest validation, rights-record linkage, unique IDs, absolute runtime paths and review state.
- Bounded FFprobe invocation without shell interpolation; portrait video and audio-stream checks.

## Not established by these checks

Semantic relevance, complete context, caption readability, synchronization quality, factual accuracy, audio intelligibility and legal permission. Those require additional analysis and/or human review. Portrait dimensions do not prove good composition.

## Local execution

Install with: python -m pip install -e '.[test]' ; run: pytest -q

FFprobe is required only for media probing. Unit tests for transcript and manifest validation do not require FFmpeg.

## Next increments

1. Synthetic test media and FFprobe integration tests.
2. Caption timing/readability and safe-area geometry.
3. Human annotation schema for relevance, context and editorial quality.
4. Adapter contract and OpenShorts dry-run/integration test.
5. Reproducible benchmark reports across candidate engines.
