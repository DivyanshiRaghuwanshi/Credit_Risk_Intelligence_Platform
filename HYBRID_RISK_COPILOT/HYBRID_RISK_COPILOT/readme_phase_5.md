# Phase 5 Tracker - Copilot Orchestration, Policy, and Governance Trace

Last updated: 2026-05-07

## Phase 5 Objective
Add a policy-driven copilot layer on top of Phase 4 so every investigation is:
1. route-controlled,
2. evidence-linked,
3. auditable,
4. role-aware with PII masking.

## What was implemented
1. New `phase5` service package:
   - `services/api/hybrid_risk/phase5/types.py`
   - `services/api/hybrid_risk/phase5/service.py`
2. Policy profiles:
   - `balanced`
   - `fraud_deep_dive`
   - `credit_fast`
   - `semantic_review`
3. Intent-to-policy routing map with strict/non-strict route policy mode.
4. Governance outputs in one response:
   - `claims`
   - `evidence_map`
   - `trace` (selected profile, route decisions, unsupported claims)
   - `audit_event` (hashed response, tools used, evidence ids)
5. Role-aware PII masking for analysts/auditors in output records.
6. New API endpoints:
   - `GET /phase5/health`
   - `GET /phase5/health-real`
   - `POST /phase5/investigate-live`
   - `POST /phase5/investigate-real`
   - `POST /phase5/customer-insight-live`
   - `POST /phase5/customer-insight-real`
7. Streamlit UI page:
   - `Phase 5 Copilot`
   - `Customer Insight`

## Test Coverage
- `tests/phase5/test_phase5_service.py`
  - simple: strict `credit_fast` policy behavior
  - complex: `fraud_deep_dive` claims + evidence map
  - edge: unknown role rejected
- `tests/phase5/test_phase5_endpoints.py`
  - simple: health endpoint
  - complex: end-to-end live copilot response with masking check
  - edge: unknown role via API returns 400

## Why this matters
- Makes the system investigation-grade for risk teams.
- Prevents ad-hoc route drift by policy.
- Improves governance posture with deterministic traceability.

## Next Step (Phase 6)
Implement explicit LangGraph node orchestration + retry/backoff controls + observability metrics exports (latency, token, route hit rate, unsupported-claim rate).
