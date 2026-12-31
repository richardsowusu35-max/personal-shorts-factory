---
name: verification-release
description: Prove a change works and is safe before merging or releasing.
---

# Verification and release

## Trigger
A feature, fix, dependency update, configuration change, or release candidate is ready for review.

## Procedure
1. Re-read acceptance criteria and inspect the complete diff.
2. Run focused unit tests, integration tests, type/static checks, lint, and security scans applicable to the change.
3. Run a fresh-context review for correctness, maintainability, security, rights, and regression risk.
4. For media changes, probe and play the actual generated artifact; inspect representative frames, captions, and audio.
5. Confirm secrets, private media, credentials, and personal data are absent from the diff and logs.
6. Verify documentation and example configuration match actual behavior.
7. Record exact commands, environment, versions, results, and skipped checks.
8. Confirm rollback/recovery procedure and feature flags.
9. Merge/release only when required gates pass and approvals are present.

## Output
Verification report, reviewed diff, artifact evidence, known limitations, and rollback steps.

## Stop conditions
A green process exit code alone is insufficient. Do not label a release ready if mandatory checks were skipped, rights are uncertain, output artifacts were not inspected, or publishing controls are bypassed.
