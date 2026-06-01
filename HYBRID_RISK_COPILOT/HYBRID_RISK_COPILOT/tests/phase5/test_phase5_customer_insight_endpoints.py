from __future__ import annotations

from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


def _payload() -> dict:
    return {
        "customer_id": 302629,
        "customer_gid": "302629",
        "table_name": "missing_table_for_test",
        "id_column": "SK_ID_CURR",
        "include_all_rules": False,
        "intent": "customer_risk_reasoning",
        "role": "analyst",
        "strict_route_policy": True,
        "filters": {"segment": "retail"},
        "query_embedding": [1.0, 0.0, 0.0],
        "include_explanation": True,
        "sql_rows": [{"customer_gid": "302629", "segment": "retail", "dpd": 72}],
        "graph_edges": [{"source": "302629", "target": "dev-302629", "rel": "LINKED_TO_DEVICE"}],
        "vector_docs": [{"doc_id": "d1", "metadata": {"segment": "retail"}, "text": "risk note"}],
    }


# simple
def test_phase5_customer_insight_simple_live() -> None:
    r = client.post("/phase5/customer-insight-live", json=_payload())
    assert r.status_code == 200
    body = r.json()
    assert body["customer_id"] == 302629
    assert "overall_risk_level" in body
    assert "recommended_actions" in body


# complex
def test_phase5_customer_insight_complex_contains_hybrid_blocks() -> None:
    r = client.post("/phase5/customer-insight-live", json=_payload())
    assert r.status_code == 200
    body = r.json()
    assert "model_summary" in body
    assert "rules_summary" in body
    assert "graph_summary" in body
    assert "hybrid_detail" in body
    assert len(body.get("next_questions", [])) >= 1


# edge
def test_phase5_customer_insight_edge_unknown_role() -> None:
    payload = _payload()
    payload["role"] = "intern"
    r = client.post("/phase5/customer-insight-live", json=payload)
    assert r.status_code == 400
    body = r.json()
    assert "Unknown role" in str(body.get("detail", ""))

