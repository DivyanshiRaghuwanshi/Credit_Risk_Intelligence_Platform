# Phase 0 Tracker - Bootstrap and Migration

Last updated: 2026-05-07
Owner: Project Team

## Phase 0 Objective
Create a clean new workspace that preserves the best working capabilities from the prior implementation while preparing for enterprise hybrid architecture (SQL + graph + vector + agentic orchestration).

## Why Phase 0 Matters
- Avoid rework: reuse validated components.
- Reduce migration risk: keep a runnable baseline before adding complexity.
- Enable phased delivery: architecture can evolve without breaking existing analyst workflows.

## Scope for Phase 0
1. Create new enterprise folder structure.
2. Migrate proven API/UI/notebook assets.
3. Patch path/layout issues caused by migration.
4. Validate baseline compile/tests.
5. Document all actions and rationale.

## Action Log

### 1) Created new root workspace
- Path: `PROJECT_ROOT` (workspace root)
- Why: clean separation from legacy workspace and future enterprise extensibility.

### 2) Scaffolded architecture folders
- Created:
  - `data/raw`, `data/processed`
  - `pipelines/notebooks`, `pipelines/feature_factory`, `pipelines/ingestion`
  - `services/api`, `services/ui`
  - `orchestration/langgraph`
  - `models/artifacts`, `models/registry`
  - `infra/docker`, `infra/k8s`
  - `docs/architecture`, `docs/governance`
  - `observability`, `tests`
- Why: aligns to production responsibilities (data, serving, orchestration, governance).

### 3) Migrated baseline assets
- From `MAIN_RULE_EXTRACTION/nl_sql_qa` copied:
  - `app.py` -> `services/api/app.py`
  - `requirements.txt` -> `services/api/requirements.txt`
  - `pytest.ini` -> `services/api/pytest.ini`
  - `README.md` -> `services/api/README_legacy.md`
  - `streamlit_app.py` -> `services/ui/streamlit_app.py`
  - `tests/` -> `tests/nl_sql_qa_tests`
- From `MAIN_RULE_EXTRACTION` copied:
  - `DPD_Future_Target_Creation_HomeCredit.ipynb` -> `pipelines/notebooks/`
  - `FinancialServicesEntities.rdf` -> `docs/architecture/`
- Why: preserve working EWS/rule/SHAP workflows as initial operating baseline.

### 4) Patched migrated API data path behavior
- File: `services/api/app.py`
- Change: `default_data_dir()` now resolves in this order:
  1. `RAW_DATA_DIR` env var
  2. `data/raw`
  3. `raw_kaggle_data` under project root
  4. legacy `../MAIN_RULE_EXTRACTION/raw_kaggle_data`
- Why: old path assumptions broke in new folder layout; this keeps backward compatibility while supporting new structure.

### 5) Patched test import path
- File: `tests/nl_sql_qa_tests/conftest.py`
- Change: prepend `services/api` to `sys.path` for `import app`.
- Why: tests were copied from legacy layout and pointed to old root.

### 6) Added project-level README
- File: `README.md`
- Includes workspace map, quick start, data path behavior, and status pointer.
- Why: onboarding clarity for new contributors.

### 7) Added environment template and startup scripts
- Files:
  - `.env.example`
  - `scripts/start_api.ps1`
  - `scripts/start_ui.ps1`
- Why: remove ambiguity in local startup and make baseline reproducible.

### 8) Validated migrated baseline
- Checks run:
  - `python -m py_compile services/api/app.py` (pass)
  - `python -m py_compile services/ui/streamlit_app.py` (pass)
  - `python -m pytest tests/nl_sql_qa_tests/test_rule_utils.py -q` (pass, 7 tests)
- Why: ensure copied assets are operational in the new workspace before Phase 1 refactors.

## Phase 0 Deliverables (Current)
- [x] New workspace created
- [x] Modular folder scaffold created
- [x] Baseline API/UI migrated
- [x] EWS notebook migrated
- [x] FIBO source artifact migrated
- [x] Migration path patches applied
- [x] Phase tracking document created
- [x] Startup scripts and env template added
- [x] Baseline compile/test validation passed

## Deferred to Next Phases
- LangGraph multi-agent orchestration implementation
- Neo4j graph schema + ingestion
- Vector store schema/index + metadata filters
- Unified evidence fusion contract
- Model registry hardening + CI/CD + drift jobs
- RBAC middleware + PII masking enforcement + audit sinks

## Risks / Notes
- Legacy API still contains phase-specific naming (`lime` aliases) though backend uses SHAP.
- Current baseline is functional but not yet refactored into domain modules.
- Tests copied from legacy project include suites that may require environment dependencies.

## Definition of Done for Phase 0
- Workspace is isolated and understandable.
- Baseline components are migrated and path-compatible.
- Team can run API/UI from the new root with minimal setup.
- Documentation explains what was moved and why.

## Next Immediate Step (Phase 1)
- Finalize canonical entity model + ID crosswalk strategy + data contracts and governance controls.
