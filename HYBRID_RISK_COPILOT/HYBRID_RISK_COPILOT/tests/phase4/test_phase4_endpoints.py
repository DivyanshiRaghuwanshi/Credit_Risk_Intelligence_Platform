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
        "include_model": True,
        "include_explanation": True,
        "apply_calibration": True,
        "sql_rows": [{"customer_gid": "c2", "segment": "retail", "region": "IN", "dpd": 65}],
        "graph_edges": [{"source": "c2", "target": "dev1", "rel": "LINKED_TO_DEVICE"}],
        "vector_docs": [{"doc_id": "d1", "metadata": {"segment": "retail", "region": "IN"}, "text": "risk note"}],
    }


# simple
def test_phase4_endpoint_simple_health() -> None:
    r = client.get("/phase4/health")
    assert r.status_code == 200
    body = r.json()
    assert "ok" in body and "checks" in body


# complex
def test_phase4_endpoint_complex_investigate_live() -> None:
    r = client.post("/phase4/investigate-live", json=_payload())
    assert r.status_code == 200
    out = r.json()
    assert out["routes"] == ["sql", "graph", "vector", "model"]
    model_resp = [x for x in out["responses"] if x.get("source") == "model"][0]
    assert model_resp["ok"] is True
    assert model_resp["count"] == 1


# edge
def test_phase4_endpoint_edge_without_model() -> None:
    payload = _payload()
    payload["include_model"] = False
    r = client.post("/phase4/investigate-live", json=payload)
    assert r.status_code == 200
    out = r.json()
    assert out["routes"] == ["sql", "graph", "vector"]
    assert all(item.get("source") != "model" for item in out["responses"])

