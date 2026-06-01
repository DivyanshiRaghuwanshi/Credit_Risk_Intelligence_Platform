from __future__ import annotations

import pandas as pd
import pytest

from hybrid_risk.phase1.canonical import CustomerEntity
from hybrid_risk.phase1.data_contracts import ColumnContract, DataContract, validate_dataframe_contract
from hybrid_risk.phase1.entity_resolution import EntityResolver
from hybrid_risk.phase1.governance import MASKED, create_audit_event, enforce_no_unsupported_claims, mask_pii


# ---------------------------
# Phase 1 - Simple scenarios
# ---------------------------


def test_phase1_simple_canonical_entity_creation() -> None:
    c = CustomerEntity(customer_gid="cust_001", source_customer_id="SK_1001", age_years=35.0)
    assert c.customer_gid == "cust_001"
    assert c.source_customer_id == "SK_1001"


def test_phase1_simple_entity_resolution_auto_accept() -> None:
    resolver = EntityResolver()
    a = {"gov_id": "ABC123", "phone": "999", "dob": "1990-01-01", "email": "a@x.com", "address_hash": "h1"}
    b = {"gov_id": "ABC123", "phone": "999", "dob": "1990-01-01", "email": "a@x.com", "address_hash": "h1"}
    decision = resolver.score_pair(a, b)
    assert decision.status == "auto_accepted"
    assert decision.confidence == pytest.approx(1.0)


def test_phase1_simple_data_contract_passes() -> None:
    df = pd.DataFrame({"sk_id_curr": [1, 2, 3], "dpd": [0, 30, 60]})
    contract = DataContract(
        source_name="home_credit",
        table_name="sample",
        columns=[
            ColumnContract(name="sk_id_curr", dtype="int", nullable=False, unique=True, critical=True, max_null_ratio=0.0),
            ColumnContract(name="dpd", dtype="int", nullable=False, min_value=0, max_value=365, critical=True),
        ],
    )
    ok, issues = validate_dataframe_contract(df, contract)
    assert ok is True
    assert issues == []


# ---------------------------
# Phase 1 - Complex scenarios
# ---------------------------


def test_phase1_complex_cluster_resolution_manual_review() -> None:
    resolver = EntityResolver()
    rows = [
        {"gov_id": "X1", "phone": "111", "dob": "1988-01-01", "email": "u1@mail.com", "address_hash": "a"},
        {"gov_id": "X1", "phone": "111", "dob": "1988-01-01", "email": "u2@mail.com", "address_hash": "a"},
        {"gov_id": "X1", "phone": "111", "dob": "1988-01-01", "email": "u3@mail.com", "address_hash": "a"},
    ]
    # each pair score = 0.94 (gov_id + phone + dob + address)
    decision = resolver.resolve_cluster(rows)
    assert decision.status == "manual_review"
    assert decision.confidence == pytest.approx(0.94)


def test_phase1_complex_data_contract_multiple_violations() -> None:
    df = pd.DataFrame(
        {
            "sk_id_curr": [1, 1, 3, None],
            "dpd": [0, -5, 30, 999],
        }
    )
    contract = DataContract(
        source_name="home_credit",
        table_name="sample",
        columns=[
            ColumnContract(name="sk_id_curr", dtype="int", nullable=False, unique=True, critical=True, max_null_ratio=0.0),
            ColumnContract(name="dpd", dtype="int", nullable=False, min_value=0, max_value=90, critical=True, max_null_ratio=0.0),
        ],
    )
    ok, issues = validate_dataframe_contract(df, contract)
    codes = {i.code for i in issues}
    assert ok is False
    assert "unique_violation" in codes
    assert "non_nullable_has_null" in codes
    assert "min_value_violation" in codes
    assert "max_value_violation" in codes


def test_phase1_complex_governance_unmask_for_manager_and_audit_hash() -> None:
    rec = {"name": "Person A", "customer_id": "SK123", "region": "IN"}
    unmasked = mask_pii(rec, role="risk_manager")
    assert unmasked["name"] == "Person A"

    event = create_audit_event(
        user_id="u-01",
        role="risk_manager",
        request_id="req-01",
        tool_calls=["sql", "graph"],
        evidence_ids=["sql:123", "graph:456"],
        response_text="risk is elevated",
    )
    assert len(event["response_hash"]) == 64


# ---------------------------
# Phase 1 - Edge scenarios
# ---------------------------


def test_phase1_edge_entity_resolution_reject_on_gov_id_conflict() -> None:
    resolver = EntityResolver()
    a = {"gov_id": "A1", "phone": "111", "dob": "1990-01-01"}
    b = {"gov_id": "B2", "phone": "111", "dob": "1990-01-01"}
    d = resolver.score_pair(a, b)
    assert d.status == "rejected"
    assert d.confidence == pytest.approx(0.0)


def test_phase1_edge_missing_critical_column_fails() -> None:
    df = pd.DataFrame({"dpd": [0, 1, 2]})
    contract = DataContract(
        source_name="home_credit",
        table_name="sample",
        columns=[ColumnContract(name="sk_id_curr", dtype="int", nullable=False, critical=True)],
    )
    ok, issues = validate_dataframe_contract(df, contract)
    assert ok is False
    assert any(i.code == "missing_column" for i in issues)


def test_phase1_edge_mask_and_claim_guardrails() -> None:
    rec = {"name": "A", "customer_id": "X", "email": "a@x.com", "segment": "retail"}
    masked = mask_pii(rec, role="analyst")
    assert masked["name"] == MASKED
    assert masked["customer_id"] == MASKED
    assert masked["email"] == MASKED
    assert masked["segment"] == "retail"

    with pytest.raises(ValueError):
        enforce_no_unsupported_claims(
            claims=["customer is linked to fraud ring"],
            evidence_map={"customer has high dpd": ["sql:1"]},
        )
