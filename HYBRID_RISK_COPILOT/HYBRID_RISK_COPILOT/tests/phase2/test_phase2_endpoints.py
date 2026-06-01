from __future__ import annotations

from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def _payload_base():
    return {
        "intent": "full_investigation",
        "customer_gid": "cust_2",
        "filters": {"segment": "retail", "region": "IN"},
        "query_embedding": [1.0, 0.0, 0.0],
        "top_k": 5,
        "sql_rows": [
            {"customer_gid": "cust_2", "segment": "retail", "region": "IN", "dpd": 40},
            {"customer_gid": "cust_3", "segment": "sme", "region": "US", "dpd": 2},
        ],
        "graph_edges": [
            {"source": "cust_2", "target": "dev_1", "rel": "LINKED_TO_DEVICE", "props": {"confidence": 0.95}},
            {"source": "dev_1", "target": "cust_9", "rel": "CONNECTED_TO", "props": {"confidence": 0.88}},
        ],
        "vector_docs": [
            {
                "doc_id": "d1",
                "text": "repeated missed payments",
                "metadata": {"segment": "retail", "region": "IN"},
                "embedding": [1.0, 0.0, 0.0],
            },
            {
                "doc_id": "d2",
                "text": "on time",
                "metadata": {"segment": "sme", "region": "US"},
                "embedding": [0.0, 1.0, 0.0],
            },
        ],
    }


# simple

def test_phase2_endpoint_simple_sql_only_route() -> None:
    payload = _payload_base()
    payload["intent"] = "exact_customer_profile"
    r = client.post("/phase2/retrieve", json=payload)
    assert r.status_code == 200
    out = r.json()
    assert out["routes"] == ["sql"]


# complex

def test_phase2_endpoint_complex_full_investigation() -> None:
    payload = _payload_base()
    r = client.post("/phase2/retrieve", json=payload)
    assert r.status_code == 200
    out = r.json()
    assert out["routes"] == ["sql", "graph", "vector"]
    assert len(out["responses"]) == 3


# edge

def test_phase2_endpoint_edge_invalid_query_embedding_zero_norm() -> None:
    payload = _payload_base()
    payload["intent"] = "semantic_notes"
    payload["query_embedding"] = [0.0, 0.0, 0.0]
    r = client.post("/phase2/retrieve", json=payload)
    assert r.status_code == 400
