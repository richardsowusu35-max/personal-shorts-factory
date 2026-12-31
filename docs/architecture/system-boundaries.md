# System boundaries — Mission 001

## Intended flow

```text
Authorized source
    |
    v
Rights & source record
    |
    v
Job request / configuration
    |
    v
Video engine (OpenShorts candidate)
    |
    +--> transcript and timestamps
    +--> candidate moments
    +--> reframed clips
    +--> captions and rendered MP4s
    |
    v
Factory quality checks
    |
    v
Human review and approval
    |
    v
Private/unlisted test delivery
    |
    v
Platform-specific publishing adapter (later)
    |
    v
Publication receipt and performance record
```

## Ownership

| Component | Responsibility |
|---|---|
| Source owner/operator | Rights, source selection, intended audience |
| Factory control layer | Job configuration, rights ledger, gates, audit trail, experiment metrics |
| Processing engine | Transcription, moment detection, reframing, editing, rendering |
| Reviewer | Context, factual integrity, captions, framing, final approval |
| Publishing adapter | Authorized upload, metadata, retry safety, publication receipt |

## Integration contract (target, not implemented)

A future adapter should accept:
- a stable job identifier;
- a reference to an authorized source file;
- a versioned, non-secret configuration;
- a rights-record identifier.

It should return:
- job status and timestamps;
- output file references;
- machine-readable quality results;
- structured errors and retryability;
- engine name and version.

Do not pass secrets or private media through Git-tracked configuration. Do not assume an engine API or CLI contract until verified against its current source and a real test.

## Deployment principle

Android is the operator's control device, not the expected video-rendering host. Colab may be used for bounded experiments. Reliable unattended processing requires a persistent compute environment and explicit operational monitoring.
