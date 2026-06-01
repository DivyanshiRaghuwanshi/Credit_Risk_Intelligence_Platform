"""
End-to-end tests: POST /ask for each benchmark question.

Requires:
    - Postgres with loaded tables + metadata_column_descriptions
    - OpenAI-compatible LLM env vars (same as app)

Run from raw_kaggle_data/nl_sql_qa:
  pytest tests/test_nl_questions.py -v
  pytest tests/test_nl_questions.py -v --tb=short -q

Skip: questions whose required_tables are not all present in public schema.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app import app, get_db_schema, get_engine

client = TestClient(app)


def _available_tables() -> set[str]:
    return set(get_db_schema(get_engine()).keys())


# (id, question, required_tables) — empty required_tables = only needs app + metadata + whatever LLM picks from schema
QUESTION_CASES: list[tuple[str, str, frozenset[str]]] = [
    (
        "unique_customers_application_train",
        "How many unique customers are there in application_train?",
        frozenset({"application_train"}),
    ),
    (
        "avg_median_amt_credit_by_contract_type",
        "What is the average and median AMT_CREDIT by NAME_CONTRACT_TYPE?",
        frozenset({"application_train"}),
    ),
    (
        "default_rate_by_gender",
        "What is the default rate (TARGET=1) by CODE_GENDER?",
        frozenset({"application_train"}),
    ),
    (
        "default_rate_income_education",
        "What is the default rate by NAME_INCOME_TYPE and NAME_EDUCATION_TYPE?",
        frozenset({"application_train"}),
    ),
    (
        "default_rate_organization_type",
        "Which ORGANIZATION_TYPE groups have the highest default rate?",
        frozenset({"application_train"}),
    ),
    (
        "default_rate_income_decile",
        "What is the default rate by income decile (AMT_INCOME_TOTAL)?",
        frozenset({"application_train"}),
    ),
    (
        "default_rate_days_employed_buckets",
        "How does default rate vary with DAYS_EMPLOYED buckets?",
        frozenset({"application_train"}),
    ),
    (
        "ext_source_default_relationship",
        "What is the relationship between EXT_SOURCE_1/2/3 and default rate?",
        frozenset({"application_train"}),
    ),
    (
        "top10_features_mean_diff",
        "What are the top 10 features with strongest difference between defaulters and non-defaulters (mean comparison)?",
        frozenset({"application_train"}),
    ),
    (
        "default_rate_no_bureau",
        "For customers with no credit bureau history, what is the default rate?",
        frozenset({"application_train", "bureau"}),
    ),
    (
        "total_amt_credit_sum_debt_per_customer",
        "For each customer, what is total AMT_CREDIT_SUM_DEBT in bureau records?",
        frozenset({"application_train", "bureau"}),
    ),
    (
        "credit_day_overdue_correlation",
        "Does higher CREDIT_DAY_OVERDUE in bureau correlate with higher default rate?",
        frozenset({"application_train", "bureau"}),
    ),
    (
        "credit_active_by_default",
        "What is the distribution of CREDIT_ACTIVE status by customer default class?",
        frozenset({"application_train", "bureau"}),
    ),
    (
        "avg_bureau_loans_per_customer",
        "Among customers with bureau records, what is average number of bureau loans per customer?",
        frozenset({"application_train", "bureau"}),
    ),
    (
        "bureau_balance_status_default",
        "How many customers have any STATUS 3/4/5 in bureau_balance and what is their default rate?",
        frozenset({"application_train", "bureau", "bureau_balance"}),
    ),
    (
        "avg_previous_applications_per_customer",
        "How many previous applications does each customer have on average?",
        frozenset({"application_train", "previous_application"}),
    ),
    (
        "default_rate_prev_name_contract_status",
        "What is default rate by NAME_CONTRACT_STATUS of previous applications?",
        frozenset({"application_train", "previous_application"}),
    ),
    (
        "pct_rejected_prev_application",
        "What percent of customers had a previously rejected application (CODE_REJECT_REASON not null)?",
        frozenset({"application_train", "previous_application"}),
    ),
    (
        "gap_amt_application_credit_default",
        "Do customers with higher AMT_APPLICATION - AMT_CREDIT gaps have higher default rate?",
        frozenset({"application_train", "previous_application"}),
    ),
    (
        "default_rate_channel_type_prev",
        "What is default rate by CHANNEL_TYPE from previous applications?",
        frozenset({"application_train", "previous_application"}),
    ),
    (
        "avg_days_late_installments",
        "For each customer, what is average days late (DAYS_ENTRY_PAYMENT - DAYS_INSTALMENT)?",
        frozenset({"installments_payments", "application_train"}),
    ),
    (
        "fraction_underpaid_installments",
        "What fraction of installments were underpaid (AMT_PAYMENT < AMT_INSTALMENT)?",
        frozenset({"installments_payments"}),
    ),
    (
        "chronic_late_installments_default",
        "Is chronic late payment in installments_payments associated with higher current default?",
        frozenset({"application_train", "installments_payments"}),
    ),
    (
        "riskiest_instalment_version",
        "Which installment version (NUM_INSTALMENT_VERSION) patterns are riskiest?",
        frozenset({"installments_payments", "application_train"}),
    ),
    (
        "top_customers_installment_shortfall",
        "Top customers by total installment shortfall amount.",
        frozenset({"installments_payments", "application_train"}),
    ),
    (
        "avg_sk_dpd_pos_per_customer",
        "What is average SK_DPD and SK_DPD_DEF by customer in POS_CASH_balance?",
        frozenset({"pos_cash_balance", "application_train"}),
    ),
    (
        "high_dpd_pos_default_rate",
        "Do customers with frequent high DPD in POS cash have higher default rate?",
        frozenset({"pos_cash_balance", "application_train"}),
    ),
    (
        "utilization_credit_card_trend",
        "What is utilization proxy (AMT_BALANCE / AMT_CREDIT_LIMIT_ACTUAL) trend in credit_card_balance?",
        frozenset({"credit_card_balance"}),
    ),
    (
        "credit_card_status_linked_default",
        "Which NAME_CONTRACT_STATUS in credit card history is most linked to default?",
        frozenset({"credit_card_balance", "application_train"}),
    ),
    (
        "most_months_credit_card_risk",
        "Customers with highest count of months in credit card data and their risk profile.",
        frozenset({"credit_card_balance", "application_train"}),
    ),
    (
        "default_with_without_prev_home_credit",
        "Compare default rate for customers with and without any previous Home Credit loan.",
        frozenset({"application_train", "previous_application"}),
    ),
    (
        "default_with_without_bureau_debt",
        "Compare default rate for customers with and without any bureau-reported debt.",
        frozenset({"application_train", "bureau"}),
    ),
    (
        "customer_aggregates_top_risk_segments",
        "Build customer-level aggregates (bureau debt, avg DPD, installment lateness) and rank top risk segments.",
        frozenset(
            {
                "application_train",
                "bureau",
                "installments_payments",
            }
        ),
    ),
    (
        "demographics_bureau_installment_separation",
        "Which combination of application_train demographics + bureau debt + installment lateness best separates defaulters?",
        frozenset({"application_train", "bureau", "installments_payments"}),
    ),
    (
        "top20_combined_risk_score",
        "Top 20 customers by combined risk score from bureau overdue + installment lateness + POS DPD.",
        frozenset(
            {
                "application_train",
                "bureau",
                "installments_payments",
                "pos_cash_balance",
            }
        ),
    ),
]


@pytest.fixture(scope="module")
def available_tables() -> set[str]:
    return _available_tables()


@pytest.mark.parametrize("qid,question,required", QUESTION_CASES)
def test_ask_question(qid: str, question: str, required: frozenset[str], available_tables: set[str]) -> None:
    missing = required - available_tables
    if missing:
        pytest.skip(f"Missing tables in DB: {sorted(missing)}")

    response = client.post(
        "/ask",
        json={"question": question, "limit_rows": 200, "profile": True},
    )
    assert response.status_code == 200, f"{qid}: {response.text}"
    data = response.json()
    assert data.get("conversation_id"), f"{qid}: missing conversation_id"
    assert "sql" in data and data["sql"], f"{qid}: empty sql"
    assert "answer" in data, f"{qid}: missing answer"
    assert "row_count" in data, f"{qid}: missing row_count"
    assert isinstance(data["row_count"], int), f"{qid}: row_count type"
    timings = data.get("timings_ms")
    assert isinstance(timings, dict) and timings, f"{qid}: missing timings_ms (use profile)"
    assert "total_ms" in timings, f"{qid}: missing total_ms in timings"
    out_dir = Path(__file__).resolve().parent / "timing_artifacts"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{qid}.json").write_text(json.dumps(timings, indent=2), encoding="utf-8")
