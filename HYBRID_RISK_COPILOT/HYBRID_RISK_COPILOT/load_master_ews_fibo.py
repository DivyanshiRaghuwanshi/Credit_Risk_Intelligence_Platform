#!/usr/bin/env python
"""
Load master_ews_fibo.csv as master_ews_fibo table in PostgreSQL.
"""

import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
from pathlib import Path
import os

load_dotenv()

# Setup connection (read from environment or defaults)
user = os.getenv("POSTGRES_USER", "postgres")
password = os.getenv("POSTGRES_PASSWORD", "postgres")
host = os.getenv("POSTGRES_HOST", "localhost")
port = os.getenv("POSTGRES_PORT", "5432")
db = os.getenv("POSTGRES_DB", "postgres")
url = f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"

engine = create_engine(url)

# Resolve CSV path: prefer env override, otherwise project-relative data/processed
csv_env = os.getenv("MASTER_EWS_FIBO_CSV", "").strip()
if csv_env:
    csv_path = Path(csv_env)
else:
    csv_path = Path(__file__).resolve().parent / "data" / "processed" / "master_ews_fibo.csv"

try:
    print(f"Loading {csv_path}...")
    df = pd.read_csv(csv_path)
    print(f"✓ Loaded {len(df):,} rows, {len(df.columns)} columns")
    print(f"\nColumns: {', '.join(df.columns.tolist())}")
    print(f"\nFirst row:")
    print(df.head(1).to_string())
    
    print(f"\nWriting to PostgreSQL table: public.master_ews_fibo...")
    df.to_sql(
        "master_ews_fibo",
        engine,
        schema="public",
        if_exists="replace",
        index=False,
        chunksize=10000,
    )
    
    print("✓ master_ews_fibo created successfully!")
    
    # Verify
    result = pd.read_sql(
        "SELECT COUNT(*) as row_count, COUNT(DISTINCT \"SK_ID_CURR\") as customer_count FROM public.master_ews_fibo",
        engine
    )
    print(f"\nTable Stats:")
    print(f"  Total rows: {result['row_count'][0]:,}")
    print(f"  Unique customers: {result['customer_count'][0]:,}")
    
except Exception as e:
    print(f"✗ Error: {e}")
    raise
