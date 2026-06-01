# Data Contracts and Data Quality SLA - Phase 1

## Purpose
Define source-level contracts so ingestion, features, and decisions are reproducible and trustworthy.

## Contract Scope
Applies to all raw sources feeding SQL, graph, vector metadata, and ML features.

## Minimum Contract Sections
1. Source owner and stewardship contact.
2. Schema (column names, types, nullable).
3. Primary keys and foreign keys.
4. Refresh cadence and freshness SLA.
5. Valid value ranges and business constraints.
6. Backfill and correction policy.
7. Breaking change protocol.

## DQ Rule Categories
1. Schema rules: required columns, type validation.
2. Volume rules: row count delta thresholds.
3. Key rules: uniqueness and referential integrity.
4. Distribution rules: null rates, percentile drift.
5. Business rules: non-negative amounts, valid DPD bands.

## SLA Matrix (Initial)

| Data Domain | Freshness SLA | Null threshold | Criticality |
|---|---|---|---|
| Loan/payment facts | Daily by 06:00 local | < 2% on critical fields | P0 |
| Bureau records | Daily by 08:00 local | < 5% on critical fields | P0 |
| Application profile | Daily by 07:00 local | < 3% on critical fields | P1 |
| Analyst notes/docs metadata | Hourly or daily | < 10% optional fields | P1 |
| Device/fraud linkage | Near real-time preferred | < 5% | P0 |

## Incident thresholds
- P0: critical contract breach affecting decisions; fail closed on dependent services.
- P1: degraded quality; allow read-only with warning banner.
- P2: non-critical drift; monitor and remediate.

## Why this improves retrieval quality vs vanilla RAG
- Retrieval runs on validated structured facts, not uncontrolled text alone.
- Metadata filters stay accurate because contract enforces field integrity.
- Agent tool routing can trust freshness and completeness signals.

## Required Artifacts
- Contract file per source table using template in `templates/data_contract_template.md`.
- DQ dashboard metrics with daily trend retention.
