from __future__ import annotations

import pytest

from hybrid_risk.phase2.orchestrator import HybridRetrievalOrchestrator
from hybrid_risk.phase2.types import RetrievalRequest
from hybrid_risk.phase2.vector_retriever import VectorRetriever


def _sample_sql_rows():
    return [
        {"customer_gid": "cust_1", "segment": "retail", "dpd": 0, "region": "IN"},
        {"customer_gid": "cust_2", "segment": "retail", "dpd": 45, "region": "IN"},
        {"customer_gid": "cust_3", "segment": "sme", "dpd": 5, "region": "US"},
    ]


def _sample_graph_edges():
    return [
        {"source": "cust_2", "target": "dev_1", "rel": "LINKED_TO_DEVICE", "props": {"confidence": 0.99}},
        {"source": "dev_1", "target": "cust_9", "rel": "CONNECTED_TO", "props": {"confidence": 0.88}},
    ]


def _sample_vector_docs():
    return [
        {
            "doc_id": "d1",
            "text": "customer had repeated missed payments",
            "metadata": {"segment": "retail", "region": "IN"},
            "embedding": [1.0, 0.0, 0.0],
        },
        {
            "doc_id": "d2",
            "text": "customer paid on time",
            "metadata": {"segment": "sme", "region": "US"},
            "embedding": [0.0, 1.0, 0.0],
        },
    ]


# ---------------------------
# Simple scenario
# ---------------------------


def test_phase2_simple_sql_route_and_filter() -> None:
    orch = HybridRetrievalOrchestrator()
    req = RetrievalRequest(intent="exact_customer_profile", filters={"customer_gid": "cust_2"}, top_k=3)
    out = orch.retrieve(req, _sample_sql_rows(), _sample_graph_edges(), _sample_vector_docs())
    assert out["routes"] == ["sql"]
    assert out["responses"][0]["count"] == 1
    assert out["responses"][0]["records"][0]["customer_gid"] == "cust_2"


# ---------------------------
# Complex scenario
# ---------------------------


def test_phase2_complex_full_investigation_runs_all_sources() -> None:
    orch = HybridRetrievalOrchestrator()
    req = RetrievalRequest(
        intent="full_investigation",
        customer_gid="cust_2",
        filters={"segment": "retail", "region": "IN"},
        query_embedding=[1.0, 0.0, 0.0],
        top_k=5,
    )
    out = orch.retrieve(req, _sample_sql_rows(), _sample_graph_edges(), _sample_vector_docs())
    assert out["routes"] == ["sql", "graph", "vector"]
    sources = [r["source"] for r in out["responses"]]
    assert sources == ["sql", "graph", "vector"]
    assert out["responses"][2]["count"] >= 1


# ---------------------------
# Edge scenarios
# ---------------------------


def test_phase2_edge_vector_missing_embedding_in_request() -> None:
    orch = HybridRetrievalOrchestrator()
    req = RetrievalRequest(intent="semantic_notes", filters={"segment": "retail"}, query_embedding=None, top_k=5)
    out = orch.retrieve(req, _sample_sql_rows(), _sample_graph_edges(), _sample_vector_docs())
    assert out["routes"] == ["vector"]
    assert out["responses"][0]["count"] == 0
    assert out["responses"][0]["notes"] == "query_embedding_missing"


def test_phase2_edge_vector_zero_norm_raises() -> None:
    vr = VectorRetriever()
    with pytest.raises(ValueError):
        vr.search(_sample_vector_docs(), query_embedding=[0.0, 0.0, 0.0], metadata_filter={}, top_k=3)
