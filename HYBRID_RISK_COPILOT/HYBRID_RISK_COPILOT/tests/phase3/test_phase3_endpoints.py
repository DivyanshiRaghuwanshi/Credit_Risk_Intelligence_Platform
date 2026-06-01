from __future__ import annotations

from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def _payload() -> dict:
    return {
        "intent": "full_investigation",
        "customer_gid": "c2",
        "filters": {"segment": "retail", "region": "IN"},
        "query_embedding": [1.0, 0.0, 0.0],
        "top_k": 5,
        "include_sql": True,
        "include_graph": True,
        "include_vector": True,
        "sql_rows": [
            {"customer_gid": "c2", "segment": "retail", "region": "IN", "dpd": 40},
            {"customer_gid": "c9", "segment": "sme", "region": "US", "dpd": 2},
        ],
        "graph_edges": [
            {"source": "c2", "target": "dev1", "rel": "LINKED_TO_DEVICE"},
            {"source": "dev1", "target": "c7", "rel": "CONNECTED_TO"},
        ],
        "vector_docs": [
            {"doc_id": "d1", "metadata": {"segment": "retail", "region": "IN"}, "text": "risk note"},
            {"doc_id": "d2", "metadata": {"segment": "sme", "region": "US"}, "text": "stable"},
        ],
    }


# simple

def test_phase3_endpoint_simple_health() -> None:
    r = client.get("/phase3/health")
    assert r.status_code == 200
    body = r.json()
    assert "ok" in body and "checks" in body


# complex

def test_phase3_endpoint_complex_full_retrieve() -> None:
    r = client.post("/phase3/retrieve-live", json=_payload())
    assert r.status_code == 200
    out = r.json()
    assert out["routes"] == ["sql", "graph", "vector"]
    assert len(out["responses"]) == 3


# edge

def test_phase3_endpoint_edge_only_vector_enabled() -> None:
    payload = _payload()
    payload["include_sql"] = False
    payload["include_graph"] = False
    r = client.post("/phase3/retrieve-live", json=payload)
    assert r.status_code == 200
    out = r.json()
    assert out["routes"] == ["vector"]
