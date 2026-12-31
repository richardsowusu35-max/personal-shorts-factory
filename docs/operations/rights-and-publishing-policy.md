# Rights, privacy, and publishing policy

## Source-media eligibility

A source may enter a job only when at least one of these is true:
- the operator created and owns the source;
- the rights holder gave explicit permission covering the intended edits and distribution; or
- a documented license permits the exact intended use and its conditions are satisfied.

A publicly viewable URL is not evidence of permission. Record the permission basis and any restrictions before processing. If rights are unclear, stop.

## Minimum rights record

For each source, record outside public Git:
- internal source ID;
- source owner / rights holder;
- source location in private storage;
- permission basis and evidence location;
- allowed edits and platforms;
- attribution requirements;
- territory, duration, and expiry if applicable;
- reviewer and date of verification.

Never commit private contracts, permission emails, source URLs containing access tokens, or personal information.

## Review gates

Before a clip can be approved:
1. Verify the selected moment preserves meaning and context.
2. Check that captions match the audio and remain readable.
3. Check crop, speaker visibility, audio, transitions, and complete playback.
4. Check for private information, confidential material, and third-party rights issues.
5. Record reviewer identity, decision, timestamp, and reason for rejection or approval.

## Publishing controls

- Default state is **not approved for public publication**.
- First validate exports locally or in a private/unlisted test.
- Publish only to accounts and platforms for which the operator has valid authorization.
- Verify current platform API terms, app review, account eligibility, and content rules before enabling automation.
- Require explicit human approval per clip and destination.
- Store upload receipts and platform IDs privately.
- Use idempotency keys or equivalent duplicate-prevention controls where supported.
- Do not automatically retry an ambiguous upload until its status has been checked.

## Secrets and retention

Keep OAuth credentials, API keys, refresh tokens, cookies, and platform account identifiers in a secret manager or protected environment variables. Never place them in source code, notebooks, issues, logs, or example configuration.

Keep source media and rendered clips in private storage, not this repository. Define a retention period before collecting user or audience analytics.
