from __future__ import annotations

import argparse
import os
import time
from typing import Dict, Iterable, List, Optional

import pandas as pd
import sqlalchemy as sa
from neo4j import GraphDatabase
from neo4j.exceptions import ClientError
from sqlalchemy import text


def _pg_engine() -> sa.Engine:
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "postgres")
    user = os.getenv("POSTGRES_USER", "postgres")
    pwd = os.getenv("POSTGRES_PASSWORD", "postgres")
    url = f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}"
    return sa.create_engine(url)


def _neo4j_driver():
    uri = os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687")
    user = os.getenv("NEO4J_USER", "neo4j")
    pwd = os.getenv("NEO4J_PASSWORD", "password123")
    return GraphDatabase.driver(uri, auth=(user, pwd))


def _run_cypher(driver, cypher: str, params: Optional[Dict] = None) -> None:
    db = os.getenv("NEO4J_DATABASE", "neo4j")
    with driver.session(database=db) as s:
        s.run(cypher, params or {})


def _create_constraints(driver) -> None:
    stmts = [
        "CREATE CONSTRAINT customer_gid_unique IF NOT EXISTS FOR (c:Customer) REQUIRE c.customer_gid IS UNIQUE",
        "CREATE CONSTRAINT app_gid_unique IF NOT EXISTS FOR (a:Application) REQUIRE a.application_gid IS UNIQUE",
        "CREATE CONSTRAINT prev_app_gid_unique IF NOT EXISTS FOR (p:PreviousApplication) REQUIRE p.prev_application_gid IS UNIQUE",
        "CREATE CONSTRAINT bureau_gid_unique IF NOT EXISTS FOR (b:BureauRecord) REQUIRE b.bureau_record_gid IS UNIQUE",
        "CREATE CONSTRAINT employer_name_unique IF NOT EXISTS FOR (e:Employer) REQUIRE e.name IS UNIQUE",
        "CREATE CONSTRAINT region_key_unique IF NOT EXISTS FOR (r:Region) REQUIRE r.region_key IS UNIQUE",
    ]
    for q in stmts:
        try:
            _run_cypher(driver, q)
        except ClientError as exc:
            code = getattr(exc, "code", "")
            if code in {
                "Neo.ClientError.Schema.ConstraintAlreadyExists",
                "Neo.ClientError.Schema.IndexAlreadyExists",
                "Neo.ClientError.Schema.EquivalentSchemaRuleAlreadyExists",
            }:
                # Safe to continue when equivalent schema objects already exist.
                continue
            raise


def _purge_graph(driver) -> None:
    _run_cypher(driver, "MATCH (n) DETACH DELETE n")


def _iter_sql_chunks(engine: sa.Engine, sql: str, chunksize: int) -> Iterable[pd.DataFrame]:
    with engine.connect() as conn:
        for chunk in pd.read_sql(text(sql), conn, chunksize=chunksize):
            yield chunk


def _to_records(df: pd.DataFrame) -> List[dict]:
    return df.where(pd.notnull(df), None).to_dict(orient="records")


def ingest_customers_and_context(engine: sa.Engine, driver, chunksize: int = 20000) -> int:
    sql = """
    SELECT
      "SK_ID_CURR"::text AS customer_gid,
      "CODE_GENDER",
      "AMT_INCOME_TOTAL",
      "AMT_CREDIT",
      "NAME_INCOME_TYPE",
      "NAME_EDUCATION_TYPE",
      "ORGANIZATION_TYPE",
      "REGION_RATING_CLIENT",
      "REGION_RATING_CLIENT_W_CITY",
      "TARGET"::text AS target_label,
      'train'::text AS split
    FROM application_train
    UNION ALL
    SELECT
      "SK_ID_CURR"::text AS customer_gid,
      "CODE_GENDER",
      "AMT_INCOME_TOTAL",
      "AMT_CREDIT",
      "NAME_INCOME_TYPE",
      "NAME_EDUCATION_TYPE",
      "ORGANIZATION_TYPE",
      "REGION_RATING_CLIENT",
      "REGION_RATING_CLIENT_W_CITY",
      NULL::text AS target_label,
      'test'::text AS split
    FROM application_test
    """
    cypher = """
    UNWIND $rows AS row
    MERGE (c:Customer {customer_gid: row.customer_gid})
    SET c.code_gender = row.CODE_GENDER,
        c.amt_income_total = row.AMT_INCOME_TOTAL,
        c.amt_credit = row.AMT_CREDIT,
        c.name_income_type = row.NAME_INCOME_TYPE,
        c.name_education_type = row.NAME_EDUCATION_TYPE,
        c.target_label = row.target_label,
        c.split = row.split

    FOREACH (_ IN CASE WHEN row.ORGANIZATION_TYPE IS NOT NULL THEN [1] ELSE [] END |
      MERGE (e:Employer {name: row.ORGANIZATION_TYPE})
      MERGE (c)-[:WORKS_AT]->(e)
    )

    FOREACH (_ IN CASE WHEN row.REGION_RATING_CLIENT IS NOT NULL THEN [1] ELSE [] END |
      MERGE (r:Region {region_key: 'REGION_RATING_CLIENT:' + toString(row.REGION_RATING_CLIENT)})
      SET r.rating_type = 'REGION_RATING_CLIENT',
          r.rating_value = row.REGION_RATING_CLIENT
      MERGE (c)-[:LIVES_IN]->(r)
    )
    """
    total = 0
    for chunk in _iter_sql_chunks(engine, sql, chunksize):
        rows = _to_records(chunk)
        _run_cypher(driver, cypher, {"rows": rows})
        total += len(rows)
    return total


def ingest_current_application_edges(engine: sa.Engine, driver, chunksize: int = 20000) -> int:
    sql = """
    SELECT
      "SK_ID_CURR"::text AS customer_gid,
      ('curr-' || "SK_ID_CURR"::text) AS application_gid,
      "NAME_CONTRACT_TYPE",
      "AMT_CREDIT",
      "AMT_ANNUITY",
      "AMT_GOODS_PRICE",
      "WEEKDAY_APPR_PROCESS_START",
      "HOUR_APPR_PROCESS_START",
      'CURRENT'::text AS app_kind,
      "TARGET"::text AS target_label
    FROM application_train
    UNION ALL
    SELECT
      "SK_ID_CURR"::text AS customer_gid,
      ('curr-' || "SK_ID_CURR"::text) AS application_gid,
      "NAME_CONTRACT_TYPE",
      "AMT_CREDIT",
      "AMT_ANNUITY",
      "AMT_GOODS_PRICE",
      "WEEKDAY_APPR_PROCESS_START",
      "HOUR_APPR_PROCESS_START",
      'CURRENT'::text AS app_kind,
      NULL::text AS target_label
    FROM application_test
    """
    cypher = """
    UNWIND $rows AS row
    MERGE (a:Application {application_gid: row.application_gid})
    SET a.contract_type = row.NAME_CONTRACT_TYPE,
        a.amt_credit = row.AMT_CREDIT,
        a.amt_annuity = row.AMT_ANNUITY,
        a.amt_goods_price = row.AMT_GOODS_PRICE,
        a.weekday_start = row.WEEKDAY_APPR_PROCESS_START,
        a.hour_start = row.HOUR_APPR_PROCESS_START,
        a.app_kind = row.app_kind,
        a.target_label = row.target_label

    MERGE (c:Customer {customer_gid: row.customer_gid})
    MERGE (c)-[:APPLIED_FOR]->(a)
    """
    total = 0
    for chunk in _iter_sql_chunks(engine, sql, chunksize):
        rows = _to_records(chunk)
        _run_cypher(driver, cypher, {"rows": rows})
        total += len(rows)
    return total


def ingest_previous_applications(engine: sa.Engine, driver, chunksize: int = 25000, max_rows: Optional[int] = None) -> int:
    sql = """
    SELECT
      "SK_ID_PREV"::text AS prev_application_gid,
      "SK_ID_CURR"::text AS customer_gid,
      "NAME_CONTRACT_STATUS",
      "NAME_CONTRACT_TYPE",
      "AMT_APPLICATION",
      "AMT_CREDIT",
      "AMT_ANNUITY",
      "DAYS_DECISION",
      "NAME_CLIENT_TYPE",
      "CHANNEL_TYPE"
    FROM previous_application
    ORDER BY "SK_ID_PREV"
    """
    cypher = """
    UNWIND $rows AS row
    MERGE (p:PreviousApplication {prev_application_gid: row.prev_application_gid})
    SET p.contract_status = row.NAME_CONTRACT_STATUS,
        p.contract_type = row.NAME_CONTRACT_TYPE,
        p.amt_application = row.AMT_APPLICATION,
        p.amt_credit = row.AMT_CREDIT,
        p.amt_annuity = row.AMT_ANNUITY,
        p.days_decision = row.DAYS_DECISION,
        p.client_type = row.NAME_CLIENT_TYPE,
        p.channel_type = row.CHANNEL_TYPE

    MERGE (c:Customer {customer_gid: row.customer_gid})
    MERGE (c)-[:APPLIED_FOR]->(p)
    """
    total = 0
    for chunk in _iter_sql_chunks(engine, sql, chunksize):
        if max_rows is not None and total >= max_rows:
            break
        if max_rows is not None and total + len(chunk) > max_rows:
            chunk = chunk.iloc[: max_rows - total].copy()
        rows = _to_records(chunk)
        _run_cypher(driver, cypher, {"rows": rows})
        total += len(rows)
    return total


def ingest_bureau_records(engine: sa.Engine, driver, chunksize: int = 25000, max_rows: Optional[int] = None) -> int:
    sql = """
    SELECT
      "SK_ID_BUREAU"::text AS bureau_record_gid,
      "SK_ID_CURR"::text AS customer_gid,
      "CREDIT_ACTIVE",
      "CREDIT_TYPE",
      "CREDIT_DAY_OVERDUE",
      "AMT_CREDIT_SUM",
      "AMT_CREDIT_SUM_DEBT",
      "AMT_CREDIT_SUM_OVERDUE",
      "DAYS_CREDIT",
      "DAYS_CREDIT_ENDDATE",
      "DAYS_CREDIT_UPDATE"
    FROM bureau
    ORDER BY "SK_ID_BUREAU"
    """
    cypher = """
    UNWIND $rows AS row
    MERGE (b:BureauRecord {bureau_record_gid: row.bureau_record_gid})
    SET b.credit_active = row.CREDIT_ACTIVE,
        b.credit_type = row.CREDIT_TYPE,
        b.credit_day_overdue = row.CREDIT_DAY_OVERDUE,
        b.amt_credit_sum = row.AMT_CREDIT_SUM,
        b.amt_credit_sum_debt = row.AMT_CREDIT_SUM_DEBT,
        b.amt_credit_sum_overdue = row.AMT_CREDIT_SUM_OVERDUE,
        b.days_credit = row.DAYS_CREDIT,
        b.days_credit_enddate = row.DAYS_CREDIT_ENDDATE,
        b.days_credit_update = row.DAYS_CREDIT_UPDATE

    MERGE (c:Customer {customer_gid: row.customer_gid})
    MERGE (c)-[:HAS_BUREAU_RECORD]->(b)

    FOREACH (_ IN CASE WHEN row.CREDIT_DAY_OVERDUE IS NOT NULL AND row.CREDIT_DAY_OVERDUE >= 90 THEN [1] ELSE [] END |
      MERGE (c)-[:DEFAULTED_ON]->(b)
    )
    """
    total = 0
    for chunk in _iter_sql_chunks(engine, sql, chunksize):
        if max_rows is not None and total >= max_rows:
            break
        if max_rows is not None and total + len(chunk) > max_rows:
            chunk = chunk.iloc[: max_rows - total].copy()
        rows = _to_records(chunk)
        _run_cypher(driver, cypher, {"rows": rows})
        total += len(rows)
    return total


def compute_counts(driver) -> Dict[str, int]:
    q = """
    CALL {
      MATCH (c:Customer) RETURN count(c) AS customers
    }
    CALL {
      MATCH (a:Application) RETURN count(a) AS applications
    }
    CALL {
      MATCH (p:PreviousApplication) RETURN count(p) AS prev_apps
    }
    CALL {
      MATCH (b:BureauRecord) RETURN count(b) AS bureau_records
    }
    CALL {
      MATCH ()-[r:APPLIED_FOR]->() RETURN count(r) AS applied_for
    }
    CALL {
      MATCH ()-[r:WORKS_AT]->() RETURN count(r) AS works_at
    }
    CALL {
      MATCH ()-[r:LIVES_IN]->() RETURN count(r) AS lives_in
    }
    CALL {
      MATCH ()-[r:HAS_BUREAU_RECORD]->() RETURN count(r) AS has_bureau
    }
    CALL {
      MATCH ()-[r:DEFAULTED_ON]->() RETURN count(r) AS defaulted_on
    }
    RETURN customers, applications, prev_apps, bureau_records, applied_for, works_at, lives_in, has_bureau, defaulted_on
    """
    db = os.getenv("NEO4J_DATABASE", "neo4j")
    with driver.session(database=db) as s:
        rec = s.run(q).single()
        return {k: int(rec[k]) for k in rec.keys()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Populate Neo4j from Home Credit data in Postgres")
    parser.add_argument("--reset", action="store_true", help="Delete existing Neo4j graph before ingestion")
    parser.add_argument("--chunksize", type=int, default=25000)
    parser.add_argument("--max-prev", type=int, default=None)
    parser.add_argument("--max-bureau", type=int, default=None)
    args = parser.parse_args()

    t0 = time.perf_counter()
    engine = _pg_engine()
    driver = _neo4j_driver()

    try:
        _create_constraints(driver)
        if args.reset:
            print("Resetting Neo4j graph...")
            _purge_graph(driver)
            _create_constraints(driver)

        print("Ingesting customers + employer + region...")
        n_customers = ingest_customers_and_context(engine, driver, chunksize=args.chunksize)
        print("  rows processed:", n_customers)

        print("Ingesting current application edges...")
        n_curr = ingest_current_application_edges(engine, driver, chunksize=args.chunksize)
        print("  rows processed:", n_curr)

        print("Ingesting previous applications...")
        n_prev = ingest_previous_applications(engine, driver, chunksize=args.chunksize, max_rows=args.max_prev)
        print("  rows processed:", n_prev)

        print("Ingesting bureau records...")
        n_buro = ingest_bureau_records(engine, driver, chunksize=args.chunksize, max_rows=args.max_bureau)
        print("  rows processed:", n_buro)

        counts = compute_counts(driver)
        print("\nNeo4j counts:")
        for k, v in counts.items():
            print(f"  {k}: {v}")

        print(f"\nDone in {time.perf_counter() - t0:.1f}s")
    finally:
        driver.close()


if __name__ == "__main__":
    main()
