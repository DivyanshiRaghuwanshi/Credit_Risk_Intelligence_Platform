from __future__ import annotations

import asyncio

from hybrid_risk.phase3.adapters import InMemoryGraphAdapter, InMemorySqlAdapter, InMemoryVectorAdapter
from hybrid_risk.phase3.service import Phase3HybridService
from hybrid_risk.phase3.types import Phase3RetrievalRequest


# simple

def test_phase3_simple_sql_only_retrieval() -> None:
    svc = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[{"customer_gid": "c1", "segment": "retail"}]),
        graph_adapter=InMemoryGraphAdapter(edges=[]),
        vector_adapter=InMemoryVectorAdapter(docs=[]),
    )
    req = Phase3RetrievalRequest(intent="exact_customer_profile", customer_gid="c1", include_graph=False, include_vector=False)
    out = asyncio.run(svc.retrieve(req))
    assert out["routes"] == ["sql"]
    assert out["responses"][0]["count"] == 1


# complex

def test_phase3_complex_all_sources() -> None:
    svc = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[{"customer_gid": "c2", "segment": "retail", "region": "IN"}]),
        graph_adapter=InMemoryGraphAdapter(edges=[{"source": "c2", "target": "dev1", "rel": "LINKED_TO_DEVICE"}]),
        vector_adapter=InMemoryVectorAdapter(docs=[{"doc_id": "d1", "metadata": {"segment": "retail", "region": "IN"}, "text": "risk note"}]),
    )
    req = Phase3RetrievalRequest(intent="full_investigation", customer_gid="c2", filters={"segment": "retail", "region": "IN"})
    out = asyncio.run(svc.retrieve(req))
    assert out["routes"] == ["sql", "graph", "vector"]
    assert len(out["responses"]) == 3
    assert all("latency_ms" in r for r in out["responses"])


# edge

def test_phase3_edge_graph_without_customer_gid() -> None:
    svc = Phase3HybridService(
        sql_adapter=InMemorySqlAdapter(rows=[]),
        graph_adapter=InMemoryGraphAdapter(edges=[{"source": "x", "target": "y", "rel": "CONNECTED_TO"}]),
        vector_adapter=InMemoryVectorAdapter(docs=[]),
    )
    req = Phase3RetrievalRequest(intent="fraud_investigation", customer_gid=None, include_sql=False, include_vector=False)
    out = asyncio.run(svc.retrieve(req))
    assert out["routes"] == ["graph"]
    assert out["responses"][0]["note"] == "customer_gid_missing"
