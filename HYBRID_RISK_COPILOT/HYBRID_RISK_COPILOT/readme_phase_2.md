# Phase 2 Tracker - Hybrid Retrieval Fabric (SQL + Graph + Vector)

Last updated: 2026-05-07

## Phase 2 Objective
Build deterministic hybrid retrieval components that can combine structured facts, relationship traversal, and semantic evidence in one orchestrated workflow.

## What is being done in Phase 2
1. Build a SQL retriever for exact filter/range-based retrieval.
2. Build a graph retriever for multi-hop relationship traversal.
3. Build a vector retriever with metadata filtering and cosine similarity.
4. Build a deterministic orchestrator to route by intent (`sql`, `graph`, `vector`, or all).
5. Expose retrieval orchestration via API endpoint.
6. Validate with simple/complex/edge tests.

## Why these components matter
- SQL: precision and exactness for financial facts.
- Graph: explainable linkage discovery for fraud and relationship risk.
- Vector: semantic context from notes/investigation artifacts.
- Orchestrator: controlled composition and lower hallucination risk.

## Code Deliverables
- `services/api/hybrid_risk/phase2/types.py`
- `services/api/hybrid_risk/phase2/sql_retriever.py`
- `services/api/hybrid_risk/phase2/graph_retriever.py`
- `services/api/hybrid_risk/phase2/vector_retriever.py`
- `services/api/hybrid_risk/phase2/orchestrator.py`
- API endpoint in `services/api/app.py`:
  - `POST /phase2/retrieve`

## Endpoint Behavior (`/phase2/retrieve`)
Input includes:
- intent
- optional customer id
- filters
- optional query embedding
- top_k
- sql_rows / graph_edges / vector_docs payloads

Output includes:
- selected routes
- source-wise responses with latency, count, notes, and records

## Test Coverage
- `tests/phase2/test_phase2_retrieval.py`
  - simple: SQL route + filter
  - complex: full investigation across all 3 retrievers
  - edge: missing embedding and zero-norm embedding handling
- `tests/phase2/test_phase2_endpoints.py`
  - simple: SQL-only endpoint route
  - complex: full investigation endpoint orchestration
  - edge: invalid vector request returns 400

## Validation Snapshot
- Combined phase tests:
  - `python -m pytest tests/phase0/test_phase0_bootstrap.py tests/phase1/test_phase1_foundation.py tests/phase1/test_phase1_endpoints.py tests/phase2/test_phase2_retrieval.py tests/phase2/test_phase2_endpoints.py -q`
  - Result: 24 passed

## Interview Questions (Phase 2)
1. Why should `exact_customer_profile` route to SQL instead of vector by default?
2. How do you reconcile conflicting evidence between SQL and graph outputs?
3. How do metadata filters improve precision in vector search?
4. Why deterministic routing first, then adaptive routing later?
5. What latency budgets would you set per retriever and why?

## Next (Phase 3)
- Persisted backends (real Postgres/Neo4j/pgvector adapters)
- retrieval quality metrics (precision@k, evidence coverage)
- async parallel fan-out + cache layer
