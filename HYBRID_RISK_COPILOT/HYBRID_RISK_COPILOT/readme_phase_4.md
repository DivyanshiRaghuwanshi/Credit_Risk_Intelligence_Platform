# Phase 4 Tracker - Investigation Layer (Retrieval + Model + Explainability)

Last updated: 2026-05-07

## Phase 4 Objective
Unify evidence retrieval and model reasoning into one investigation contract so bankers get:
1. retrieved evidence (SQL/graph/vector),
2. risk probability,
3. calibrated output,
4. local feature contributions,
5. human-readable explanation.

## What was implemented
1. New `phase4` package with strict contracts:
   - `phase4/types.py`
   - `phase4/adapters.py`
   - `phase4/service.py`
2. Model adapter layer:
   - `InMemoryModelAdapter` for deterministic local tests/demos.
   - `ShapModelArtifactAdapter` to load persisted SHAP artifacts and score live customers.
3. Calibration hook:
   - identity calibration by default,
   - optional Platt-style transform if model artifact contains calibration params.
4. Endpoints:
   - `GET /phase4/health`
   - `GET /phase4/health-real`
   - `POST /phase4/investigate-live`
   - `POST /phase4/investigate-real`
5. Streamlit page for analyst testing:
   - `Phase 4 Investigation`

## Why this matters
- Provides one explainable investigation payload instead of disconnected outputs.
- Keeps a clean migration path:
  - local tests on in-memory data,
  - production mode on Postgres + Neo4j + SHAP artifact.
- Supports banker-friendly review with explicit risk band and top drivers.

## Test Coverage
- `tests/phase4/test_phase4_service.py`
  - simple: retrieval-only investigation
  - complex: retrieval + model scoring + contributions
  - edge: model invocation without customer context
- `tests/phase4/test_phase4_endpoints.py`
  - simple: health endpoint
  - complex: end-to-end `/phase4/investigate-live`
  - edge: investigation with model disabled

## Next Step (Phase 5)
Add orchestration policies (LangGraph agents), deterministic retrieval path controls, and governance-grade trace objects for each decision.

