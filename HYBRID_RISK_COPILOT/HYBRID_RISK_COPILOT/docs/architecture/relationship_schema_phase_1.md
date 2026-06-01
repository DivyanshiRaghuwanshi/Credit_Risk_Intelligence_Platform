# Relationship Schema - Phase 1

## Purpose
Ensure graph relationships and SQL foreign-key semantics represent the same business logic.

## Relationship Definitions

1. `(:Customer)-[:APPLIED_FOR]->(:Application)`
- Meaning: customer submitted application.
- SQL analog: `application.sk_id_curr = customer.source_id`.

2. `(:Customer)-[:OWNS_LOAN]->(:Loan)`
- Meaning: customer is liable for loan.
- SQL analog: previous/current loan linkage by customer key.

3. `(:Customer)-[:DEFAULTED_ON]->(:Loan)`
- Meaning: customer crossed default rule for this loan.
- Event-based edge with `event_ts` and `definition_version`.

4. `(:Customer)-[:HAS_BUREAU_RECORD]->(:BureauRecord)`
- Meaning: external bureau line belongs to customer.

5. `(:Customer)-[:WORKS_AT]->(:Employer)`
- Meaning: employment relation from verified application data.

6. `(:Customer)-[:LIVES_IN]->(:Region)`
- Meaning: primary residence/registration region.

7. `(:Customer)-[:LINKED_TO_DEVICE]->(:Device)`
- Meaning: observed usage or authentication linkage.

8. `(:Customer)-[:CONNECTED_TO]->(:Customer)`
- Meaning: derived risk relationship (shared device/address/employer/phone).
- Must include edge provenance and confidence.

9. `(:Application)-[:HAS_STATUS]->(:Decision)`
- Meaning: approved/refused/canceled lifecycle event.

10. `(:Customer)-[:MENTIONED_IN]->(:AnalystDocument)`
- Meaning: document contains customer evidence.

## Edge Property Minimums
- `source_system`
- `source_record_id`
- `confidence`
- `effective_from_ts`
- `effective_to_ts`
- `last_updated_ts`

## Tradeoffs
- Rich edges improve explainability but increase graph size and update cost.
- Strict edge provenance improves trust but requires stronger ingestion contracts.

## Quality checks
1. No orphan nodes for high-value entities.
2. Edge confidence must exist for derived links.
3. Temporal windows must not overlap inconsistently.
