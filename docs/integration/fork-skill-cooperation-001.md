# Fork Skill Cooperation 001

**Status:** Research-backed integration plan; no new engine dependency approved.

## Objective

Cooperate with the actual skills, operational documentation and execution interfaces in PSF's existing engine forks. PSF remains the control plane. The engines remain replaceable execution components.

## Audited source material

| Fork | Native material found | Useful contribution | PSF control |
|---|---|---|---|
| `richardsowusu35-max/openshorts` | `skills/openshorts/SKILL.md`, `skills/openshorts/reference.md`, MCP/API | Async jobs, webhooks, clip listing, re-cut, subtitle restyle, layouts | Rights ledger, webhook validation, artifact QA, human review; publishing excluded |
| `richardsowusu35-max/clippyme` | `docs/architecture/pipeline.md`, `docs/architecture/jobs.md` | Preflight, durable jobs, checkpoint recovery, retries, output QA, boundary snapping, compose order | PSF job state, adapter contracts, recovery tests, independent acceptance |
| `richardsowusu35-max/AI-Youtube-Shorts-Generator` | `.claude/skills/youtube-shorts-generator/SKILL.md`, pipeline modules | Chunked candidate ranking, overlap/deduplication, scoring and crop pipeline | Ground-truth evaluation, context/fidelity scoring, no virality guarantees |

OpenShorts contains a native Agent Skill. The expected `skills/clippyme/SKILL.md` path was not found in the ClippyMe fork; ClippyMe's architecture documents are used instead. AI-Youtube-Shorts-Generator contains a dedicated Agent Skill.

## Local PSF skills added

- `engineering/skills/openshorts-engine-adapter/SKILL.md`
- `engineering/skills/clippyme-engine-adapter/SKILL.md`
- `engineering/skills/highlight-engine-benchmark/SKILL.md`

These are original PSF integration procedures, not copied upstream skill files.

## Cooperation architecture

```text
PSF Rights + Intake + Job Ledger
             |
       Engine-neutral Job Contract
             |
    +--------+---------+
    |        |         |
OpenShorts ClippyMe  Highlight
adapter    adapter   benchmark
    |        |         |
    +--------+---------+
             |
   Artifact/Transcript/Clip
        Normalization
             |
  PSF Independent QA + Human Review
             |
   Approved Export (publishing off)
```

No engine should write directly into PSF's accepted-output store. It returns candidate artifacts and metadata. PSF validates and promotes accepted outputs.

## Minimum engine-neutral contracts

- `JobRequest`: source reference/hash, rights-record reference, output profile, language, clip constraints, engine options.
- `JobHandle`: engine ID, engine revision, external job ID, current state.
- `JobEvent`: normalized state transition, timestamp, idempotency/event identity, safe diagnostic.
- `CandidateClip`: source-relative start/end, title/hook candidates, score with named scale, transcript/caption reference, artifact reference.
- `ArtifactRecord`: content hash, media probe, engine provenance, validation results.
- `ReviewDecision`: reviewer, accepted/rejected/changes-requested, reasons and revision.
- `PublicationAuthorization`: separate explicit gate; no adapter can set it automatically.

## Adoption gates

1. Pin fork commit and review licence, dependencies, models, data flows and security.
2. Run native tests in isolation.
3. Pass adapter contract and failure-mode tests.
4. Pass the same authorized fixture through the candidate engine.
5. Validate media outputs and editorial context independently.
6. Measure runtime, cost, resource use, repeatability and recovery.
7. Review results and approve a narrow capability, not an entire application.
8. Keep rollback to the previous engine/adapter possible.

## Explicit non-decisions

- No engine is newly selected or installed by this document.
- No hosted API is approved for private media.
- No engine publishing tool is exposed to PSF.
- No candidate virality score is treated as a forecast.
- No existing OpenShorts/ClippyMe/AI-YouTube fork code is modified by this integration plan.
