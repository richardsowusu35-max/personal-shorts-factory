---
name: supply-chain-security
description: Secure repository dependencies, CI workflows, build artifacts, model downloads and release provenance. Activate when adding dependencies, workflows, containers or external binaries.
---

# Software Supply-Chain Security

## Procedure
1. Inventory direct and transitive dependencies, actions, containers, model files and external executables.
2. Pin versions or immutable digests where practical; avoid floating production references.
3. Review package ownership, release provenance, maintainer activity, known advisories and licence.
4. Use least-privilege CI permissions and narrowly scoped credentials.
5. Never expose secrets in logs, artifacts, notebooks, pull-request output or client-side bundles.
6. Generate and retain an SBOM for release candidates when tooling is available.
7. Scan dependencies and source; distinguish scanner findings from confirmed exploitable vulnerabilities.
8. Treat downloaded models, media metadata and third-party repository content as untrusted.
9. Verify build artifacts and record source commit, toolchain, configuration and checksums.
10. Define patch cadence and emergency response for critical dependencies.

## Required output
Dependency inventory, pinned versions, licence/security findings, CI permission review, artifact provenance and remediation decisions.

## Stop conditions
Block release for exposed credentials, unreviewed privileged workflows, critical unmitigated vulnerabilities, unverifiable release artifacts or incompatible licence terms.
