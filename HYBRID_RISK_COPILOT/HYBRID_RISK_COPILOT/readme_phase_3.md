# Phase 3 Tracker - Adapterized Live Retrieval and Service Layer

Last updated: 2026-05-07

## Phase 3 Objective
Move from pure simulation-oriented retrieval to an adapterized service architecture that can run with in-memory mocks now and real Postgres/Neo4j/pgvector backends next.

## What was implemented
1. Phase 3 typed contracts for retrieval requests/responses.
2. Adapter interface layer and in-memory adapters for SQL/Graph/Vector.
3. Real adapter implementations scaffolded:
   - Postgres SQL adapter
   - Neo4j graph adapter (optional dependency)
   - pgvector adapter
4. Async fan-out hybrid service that runs enabled adapters in parallel and aggregates results.
5. API endpoints:
   - `GET /phase3/health`
   - `POST /phase3/retrieve-live`
6. Test suites for Phase 3 service + endpoints.

## Why this matters
- Decouples retrieval logic from backend technology choices.
- Allows safe local development using in-memory adapters.
- Prepares production migration path to real infrastructure with minimal API changes.

## Code Deliverables
- `services/api/hybrid_risk/phase3/types.py`
- `services/api/hybrid_risk/phase3/adapters.py`
- `services/api/hybrid_risk/phase3/real_adapters.py`
- `services/api/hybrid_risk/phase3/service.py`
- API wiring in `services/api/app.py`
  - `GET /phase3/health-real`
  - `POST /phase3/retrieve-real`
- UI wiring in `services/ui/streamlit_app.py`
  - New page: `Phase 3 Live`
  - Buttons for real/in-memory health checks
  - Form + execution for `/phase3/retrieve-real`

## Test Coverage
- `tests/phase3/test_phase3_service.py`
  - simple: sql-only route
  - complex: all-source retrieval
  - edge: graph retrieval without `customer_gid`
- `tests/phase3/test_phase3_endpoints.py`
  - simple: health endpoint
  - complex: full endpoint retrieval
  - edge: only vector route enabled

## Validation Results
- `python -m pytest tests/phase0/test_phase0_bootstrap.py tests/phase1/test_phase1_foundation.py tests/phase1/test_phase1_endpoints.py tests/phase2/test_phase2_retrieval.py tests/phase2/test_phase2_endpoints.py tests/phase3/test_phase3_service.py tests/phase3/test_phase3_endpoints.py -q`
  - 30 passed
- `python -m pytest tests/nl_sql_qa_tests/test_rule_utils.py -q`
  - 7 passed
- Live infra smoke:
  - fresh Neo4j container created (`neo4j:5`, ports `7474/7687`)
  - Postgres + Neo4j health checked through `/phase3/health-real`
  - combined SQL+Graph retrieval validated via `/phase3/retrieve-real`

## Next step (Phase 4)
Integrate model scoring + calibration + SHAP explanation contract into the same retrieval evidence flow.
