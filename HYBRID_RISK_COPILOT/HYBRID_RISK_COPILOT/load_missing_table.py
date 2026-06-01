#!/usr/bin/env python
"""Load the missing home_credit_future_dpd_labels table into PostgreSQL."""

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
csv_env = os.getenv("HOME_CREDIT_FUTURE_DPD_CSV", "").strip()
if csv_env:
    csv_path = Path(csv_env)
else:
    csv_path = Path(__file__).resolve().parent / "data" / "processed" / "home_credit_future_dpd_labels.csv"

print(f"Loading {csv_path}...")
df = pd.read_csv(csv_path)
print(f"✓ Loaded {len(df)} rows")

print("Writing to PostgreSQL table: public.home_credit_future_dpd_labels...")
df.to_sql(
    "home_credit_future_dpd_labels",
    engine,
    schema="public",
    if_exists="replace",
    index=False,

)
print("✓ Table home_credit_future_dpd_labels loaded successfully!")
