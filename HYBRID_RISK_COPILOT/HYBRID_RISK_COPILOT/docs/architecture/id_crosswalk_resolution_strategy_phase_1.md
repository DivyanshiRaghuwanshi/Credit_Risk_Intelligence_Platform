# ID Crosswalk and Entity Resolution Strategy - Phase 1

## Purpose
Resolve identity conflicts safely by mapping many source identifiers to one golden identifier (`customer_gid`).

## Why this exists
Simple row merges are unsafe when source systems have duplicate names, stale IDs, reused devices, or incomplete records.

## Golden ID Architecture

### 1) Crosswalk table
- Table: `identity_customer_crosswalk`
- Fields:
  - `customer_gid`
  - `source_system`
  - `source_customer_id`
  - `match_rule_id`
  - `match_confidence`
  - `match_status` (`auto_accepted`, `manual_review`, `rejected`)
  - `effective_from_ts`, `effective_to_ts`

### 2) Match strategy tiers
1. Tier A (strong deterministic): exact high-trust keys (regulatory ids where available)
2. Tier B (high confidence): exact combinations (phone+dob, document hash+address)
3. Tier C (probabilistic): weighted score from fuzzy attributes
4. Tier D: unresolved, route to manual review

### 3) Confidence policy
- `>= 0.98`: auto-accept
- `0.90 - 0.98`: queue for human review
- `< 0.90`: reject merge

### 4) Survivorship rules
When attributes conflict across sources:
1. trust-ranked source precedence
2. most recent verified timestamp
3. non-null authoritative field wins
4. retain lineage in audit trail

## Operational controls
- Every merge action is auditable.
- Manual override requires approver role and reason code.
- Backfill jobs re-evaluate old low-confidence links.

## Scalability concerns
- Crosswalk table grows quickly: partition by source and effective period.
- Build index on `(source_system, source_customer_id)` and `customer_gid`.

## Failure cases and mitigation
1. False positive merges:
- Mitigation: conservative thresholds + manual review zone.
2. False negative splits (same person not merged):
- Mitigation: periodic re-link with improved features.
3. Cascading corruption after wrong merge:
- Mitigation: versioned mapping + reversible merge ledger.

## Interview prompts
1. Why is deterministic matching not enough in real banks?
2. How do you rollback bad merges safely?
3. How do you balance precision vs recall in entity resolution?
