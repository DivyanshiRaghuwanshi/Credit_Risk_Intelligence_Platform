from __future__ import annotations

import asyncio

from hybrid_risk.phase3.adapters import InMemoryGraphAdapter, InMemorySqlAdapter, InMemoryVectorAdapter
from hybrid_risk.phase3.service import Phase3HybridService
from hybrid_risk.phase4.adapters import InMemoryModelAdapter
from hybrid_risk.phase4.service import Phase4InvestigationService
from hybrid_risk.phase4.types import Phase4InvestigationRequest


# simple
def test_phase4_simple_retrieval_only() -> None:
    phase3 = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[{"customer_gid": "c1", "segment": "retail"}]),
        graph_adapter=InMemoryGraphAdapter(edges=[]),
        vector_adapter=InMemoryVectorAdapter(docs=[]),
    )
    svc = Phase4InvestigationService(phase3_service=phase3, model_adapter=InMemoryModelAdapter())
    req = Phase4InvestigationRequest(
        intent="exact_customer_profile",
        customer_gid="c1",
        include_graph=False,
        include_vector=False,
        include_model=False,
    )
    out = asyncio.run(svc.investigate(req))
    assert out["routes"] == ["sql"]
    assert out["summary"]["risk_band"] == "unknown"


# complex
def test_phase4_complex_retrieval_plus_model() -> None:
    phase3 = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[{"customer_gid": "c2", "segment": "retail", "dpd": 90}]),
        graph_adapter=InMemoryGraphAdapter(edges=[{"source": "c2", "target": "dev1", "rel": "LINKED_TO_DEVICE"}]),
        vector_adapter=InMemoryVectorAdapter(docs=[{"doc_id": "d1", "metadata": {"segment": "retail"}, "text": "risk note"}]),
    )
    svc = Phase4InvestigationService(phase3_service=phase3, model_adapter=InMemoryModelAdapter())
    req = Phase4InvestigationRequest(
        intent="full_investigation",
        customer_gid="c2",
        filters={"segment": "retail"},
        include_model=True,
        explanation_top_k=5,
    )
    out = asyncio.run(svc.investigate(req))
    assert out["routes"] == ["sql", "graph", "vector", "model"]
    model_resp = [r for r in out["responses"] if r.get("source") == "model"][0]
    model_record = model_resp["records"][0]
    assert float(model_record["predicted_probability"]) >= 0.50
    assert model_record["risk_band"] in {"medium", "high"}
    assert len(model_record["feature_contributions"]) >= 1


# edge
def test_phase4_edge_model_without_customer_context() -> None:
    phase3 = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[]),
        graph_adapter=InMemoryGraphAdapter(edges=[]),
        vector_adapter=InMemoryVectorAdapter(docs=[]),
    )
    svc = Phase4InvestigationService(phase3_service=phase3, model_adapter=InMemoryModelAdapter())
    req = Phase4InvestigationRequest(
        intent="customer_risk_reasoning",
        customer_gid=None,
        customer_id=None,
        include_model=True,
    )
    out = asyncio.run(svc.investigate(req))
    model_resp = [r for r in out["responses"] if r.get("source") == "model"][0]
    assert model_resp["ok"] is True
    assert model_resp["count"] == 0
    assert model_resp["note"] == "customer_missing"

