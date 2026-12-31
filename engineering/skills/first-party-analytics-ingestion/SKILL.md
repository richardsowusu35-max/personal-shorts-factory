---
name: first-party-analytics-ingestion
description: Use when importing creator-owned platform analytics exports or normalizing authorized first-party post metrics into PSF.
---

# First-Party Analytics Ingestion

## Purpose
Import creator-authorized analytics exports into PSF with explicit field mappings, immutable source provenance and no fabricated zero values.

## Trigger
Use when an operator provides a CSV export from a platform or an approved analytics provider and wants to compare posts, diagnose retention or evaluate a hook experiment.

## Inputs
- Local analytics export supplied by the account owner or authorized operator.
- Existing PSF post records and their platform/account/format identity.
- Explicit CSV column mapping for post ID, capture time, post age and selected metrics.
- Export source label and a non-sensitive provenance reference.

## Procedure
1. Confirm the export belongs to an account the operator is authorized to analyze.
2. Never request or store account passwords, browser cookies or session tokens.
3. Inspect file size, encoding and headers before parsing.
4. Use explicit column mappings; do not guess column names or merge platform metric definitions.
5. Preserve capture time, elapsed post age, source label, file hash and row reference.
6. Keep blank metric cells missing; never convert missing values to zero.
7. Reject negative/non-finite values, malformed timestamps, duplicate headers, unexpected extra columns and malformed rows.
8. Review parsed snapshots before persistence; persist with SQLiteGrowthStore and retain the original export in controlled storage.
9. Compare only like-for-like platform/account/format cohorts and label sample size/confidence.
10. Keep raw metrics and derived rates separate; document each platform's metric definition.

## Required output
Parsed metrics snapshots, import summary, source file hash, explicit field mapping, row-level errors and an analytics provenance reference.

## Stop conditions
- Account authorization is unclear.
- Export source or column meanings are unknown.
- Post IDs cannot be mapped to existing PSF records.
- The file is malformed, too large or contains invalid metrics.
- Platform metric definitions are mixed or unsupported.

## Limits
The CSV parser does not connect to platform APIs, publish posts, scrape logged-in accounts or establish causal impact. API adapters require a separate official-platform policy and permission review.
