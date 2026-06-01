# Phase 1 Implementation - Foundation, Data Contracts, and Governance

Last updated: 2026-05-07
Owner: Project Team

## Objective
Design the non-negotiable foundation for Hybrid Risk Copilot so later SQL/Graph/Vector/Agent layers are consistent, auditable, and secure.

## Scope
1. Canonical entity model and relationships.
2. Golden ID crosswalk and entity resolution policy.
3. Data contracts and data quality SLAs.
4. Security, RBAC, PII masking, and audit requirements.
5. Interview question bank for architectural defense.

## Important Steps (What + Why)

| Step | What we do | Why it is needed | Output |
|---|---|---|---|
| 1 | Freeze domain vocabulary and entity definitions | Prevent same-name/different-meaning confusion across teams | Canonical model doc |
| 2 | Define global IDs and source-to-golden crosswalk | Prevent unsafe joins and identity collisions | ID crosswalk spec |
| 3 | Publish relationship schema for SQL + graph compatibility | Ensure graph traversal and SQL joins represent same business reality | Relationship schema |
| 4 | Create data contracts per source table | Detect schema drift and quality degradation early | Contract template + source contracts |
| 5 | Set data quality SLAs and incident thresholds | Keep model and retrieval trustworthy in production | DQ SLA matrix |
| 6 | Define RBAC and PII masking policy by role | Meet regulatory constraints while keeping analyst utility | Security policy |
| 7 | Define mandatory audit event schema | Enable investigation replay and governance reviews | Audit log spec |
| 8 | Define deterministic retrieval safety rules | Reduce hallucination and unsupported claims in high-stakes flows | Guardrail policy |

## Phase 1 Deliverables in this repo
- [canonical_entity_model_phase_1.md](../architecture/canonical_entity_model_phase_1.md)
- [id_crosswalk_resolution_strategy_phase_1.md](../architecture/id_crosswalk_resolution_strategy_phase_1.md)
- [relationship_schema_phase_1.md](../architecture/relationship_schema_phase_1.md)
- [data_contracts_and_quality_sla_phase_1.md](data_contracts_and_quality_sla_phase_1.md)
- [security_governance_phase_1.md](security_governance_phase_1.md)
- [interviewer_questions_phase_1.md](interviewer_questions_phase_1.md)
- [templates/data_contract_template.md](templates/data_contract_template.md)

## Definition of Done
- Canonical entity and relationship model approved.
- Golden ID strategy documented with confidence and manual review rules.
- Data contract template created and baseline contracts drafted.
- Security/governance controls are explicit and actionable.
- Team can answer interviewer-level design and tradeoff questions.

## Key Risks if Skipped
- Wrong customer merges and incorrect risk decisions.
- Silent schema changes causing model drift and false alerts.
- Non-reproducible analyst outcomes.
- Compliance and audit failure.

## Interview Angle for Phase 1
For each architecture decision, be ready to answer:
1. What failure does this control prevent?
2. What tradeoff does it introduce?
3. How will we monitor whether it is working?
4. What is the rollback/fallback if it fails?
