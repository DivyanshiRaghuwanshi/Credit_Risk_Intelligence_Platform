from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app import app


client = TestClient(app)


# ---------------------------
# Phase 0 endpoint scenarios
# ---------------------------


def test_phase0_endpoint_simple_valid_workspace() -> None:
    root = Path(__file__).resolve().parents[2]
    r = client.post(
        "/phase0/validate-workspace",
        json={"project_root": str(root), "env_raw_data_dir": ""},
    )
    assert r.status_code == 200
    body = r.json()
    assert "is_valid" in body
    assert "resolved_data_dir" in body


def test_phase0_endpoint_edge_invalid_root() -> None:
    r = client.post("/phase0/validate-workspace", json={"project_root": "Z:/not_exists_root_12345"})
    # function still returns because it checks required dirs/files on this path; no hard fail on missing root
    assert r.status_code == 200
    assert r.json()["is_valid"] is False


# ---------------------------
# Phase 1 endpoint scenarios
# ---------------------------


def test_phase1_endpoint_simple_resolve_pair() -> None:
    payload = {
        "record_a": {"gov_id": "AA1", "phone": "999", "dob": "1990-01-01"},
        "record_b": {"gov_id": "AA1", "phone": "999", "dob": "1990-01-01"},
    }
    r = client.post("/phase1/entity/resolve-pair", json=payload)
    assert r.status_code == 200
    assert r.json()["status"] in {"auto_accepted", "manual_review", "rejected"}


def test_phase1_endpoint_complex_contract_validation() -> None:
    payload = {
        "source_name": "hc",
        "table_name": "sample",
        "columns": [
            {
                "name": "sk_id_curr",
                "dtype": "int",
                "nullable": False,
                "unique": True,
                "critical": True,
                "max_null_ratio": 0.0,
            },
            {
                "name": "dpd",
                "dtype": "int",
                "nullable": False,
                "min_value": 0,
                "max_value": 90,
                "critical": True,
                "max_null_ratio": 0.0,
            },
        ],
        "rows": [
            {"sk_id_curr": 1, "dpd": 0},
            {"sk_id_curr": 1, "dpd": -1},
            {"sk_id_curr": None, "dpd": 150},
        ],
    }
    r = client.post("/phase1/contracts/validate", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["is_valid"] is False
    assert body["issue_count"] >= 3


def test_phase1_endpoint_edge_governance_unknown_role() -> None:
    payload = {
        "role": "unknown_role",
        "record": {"name": "abc", "customer_id": "123"},
        "claims": ["c1"],
        "evidence_map": {},
    }
    r = client.post("/phase1/governance/check", json=payload)
    assert r.status_code == 400
