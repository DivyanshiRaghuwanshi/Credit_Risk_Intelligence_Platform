from __future__ import annotations

from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def _payload() -> dict:
    return {
        "intent": "fraud_investigation",
        "customer_gid": "c2",
        "role": "analyst",
        "user_id": "u1",
        "request_id": "r1",
        "strict_route_policy": True,
        "query_embedding": [1.0, 0.0, 0.0],
        "include_explanation": True,
        "sql_rows": [{"customer_gid": "c2", "segment": "retail", "dpd": 70}],
        "graph_edges": [{"source": "c2", "target": "dev1", "rel": "LINKED_TO_DEVICE"}],
        "vector_docs": [{"doc_id": "d1", "metadata": {"segment": "retail"}, "text": "shared device"}],
    }


# simple
def test_phase5_endpoint_simple_health() -> None:
    r = client.get("/phase5/health")
    assert r.status_code == 200
    body = r.json()
    assert "ok" in body and "checks" in body


# complex
def test_phase5_endpoint_complex_investigate_live() -> None:
    r = client.post("/phase5/investigate-live", json=_payload())
    assert r.status_code == 200
    out = r.json()
    assert out["trace"]["profile_selected"] == "fraud_deep_dive"
    assert "audit_event" in out
    assert len(out["claims"]) >= 3
    # analyst role should mask customer id style fields in returned records
    sql_resp = [x for x in out["responses"] if x.get("source") == "sql"][0]
    if sql_resp["records"]:
        assert sql_resp["records"][0].get("customer_gid") == "***MASKED***"


# edge
def test_phase5_endpoint_edge_unknown_role() -> None:
    payload = _payload()
    payload["role"] = "intern"
    r = client.post("/phase5/investigate-live", json=payload)
    assert r.status_code == 400
    body = r.json()
    assert "Unknown role" in str(body.get("detail", ""))

