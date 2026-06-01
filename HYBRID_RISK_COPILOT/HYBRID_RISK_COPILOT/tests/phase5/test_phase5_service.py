from __future__ import annotations

import asyncio

from hybrid_risk.phase3.adapters import InMemoryGraphAdapter, InMemorySqlAdapter, InMemoryVectorAdapter
from hybrid_risk.phase3.service import Phase3HybridService
from hybrid_risk.phase4.adapters import InMemoryModelAdapter
from hybrid_risk.phase4.service import Phase4InvestigationService
from hybrid_risk.phase5.service import Phase5CopilotService
from hybrid_risk.phase5.types import Phase5CopilotRequest


# simple
def test_phase5_simple_credit_fast_policy() -> None:
    phase3 = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[{"customer_gid": "c1", "dpd": 10}]),
        graph_adapter=InMemoryGraphAdapter(edges=[{"source": "c1", "target": "d1", "rel": "LINKED_TO_DEVICE"}]),
        vector_adapter=InMemoryVectorAdapter(docs=[]),
    )
    phase4 = Phase4InvestigationService(phase3_service=phase3, model_adapter=InMemoryModelAdapter())
    svc = Phase5CopilotService(phase4_service=phase4)
    req = Phase5CopilotRequest(
        intent="exact_customer_profile",
        customer_gid="c1",
        policy_profile="credit_fast",
        strict_route_policy=True,
    )
    out = asyncio.run(svc.investigate(req))
    assert out["trace"]["profile_selected"] == "credit_fast"
    assert out["routes"] == ["sql", "model"]
    assert "audit_event" in out


# complex
def test_phase5_complex_fraud_profile_with_claims() -> None:
    phase3 = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[{"customer_gid": "c2", "segment": "retail", "dpd": 80}]),
        graph_adapter=InMemoryGraphAdapter(edges=[{"source": "c2", "target": "d1", "rel": "LINKED_TO_DEVICE"}]),
        vector_adapter=InMemoryVectorAdapter(docs=[{"doc_id": "d1", "metadata": {"segment": "retail"}, "text": "shared device"}]),
    )
    phase4 = Phase4InvestigationService(phase3_service=phase3, model_adapter=InMemoryModelAdapter())
    svc = Phase5CopilotService(phase4_service=phase4)
    req = Phase5CopilotRequest(
        intent="fraud_investigation",
        customer_gid="c2",
        role="risk_manager",
        strict_route_policy=True,
    )
    out = asyncio.run(svc.investigate(req))
    assert out["trace"]["profile_selected"] == "fraud_deep_dive"
    assert out["routes"] == ["sql", "graph", "vector", "model"]
    assert len(out["claims"]) >= 3
    assert all(len(ids) >= 1 for ids in out["evidence_map"].values())
    assert out["trace"]["unsupported_claims"] == []


# edge
def test_phase5_edge_unknown_role_fails() -> None:
    phase3 = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[{"customer_gid": "c3", "dpd": 5}]),
        graph_adapter=InMemoryGraphAdapter(edges=[]),
        vector_adapter=InMemoryVectorAdapter(docs=[]),
    )
    phase4 = Phase4InvestigationService(phase3_service=phase3, model_adapter=InMemoryModelAdapter())
    svc = Phase5CopilotService(phase4_service=phase4)
    req = Phase5CopilotRequest(intent="full_investigation", customer_gid="c3", role="intern")
    try:
        _ = asyncio.run(svc.investigate(req))
        assert False, "Expected ValueError for unknown role"
    except ValueError as exc:
        assert "Unknown role" in str(exc)

