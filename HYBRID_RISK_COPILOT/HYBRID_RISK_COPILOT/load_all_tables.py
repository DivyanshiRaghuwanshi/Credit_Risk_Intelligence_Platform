#!/usr/bin/env python3
"""
Load all required tables into PostgreSQL for Phase 3 & Phase 5 endpoints.
Loads: master_ews_fibo, home_credit_future_dpd_labels
"""

import os
import sys
import pandas as pd
from sqlalchemy import create_engine, text
from pathlib import Path

def build_pg_url() -> str:
    """Build PostgreSQL connection URL from environment variables."""
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "postgres")
    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{db}"

def load_csv_to_db(
    csv_path: str,
    table_name: str = "master_ews_fibo",
    if_exists: str = "replace",
    chunksize: int = 1000,
) -> None:
    """
    Load CSV file into PostgreSQL table.
    
    Args:
        csv_path: Path to CSV file
        table_name: PostgreSQL table name
        if_exists: {'fail', 'replace', 'append'}
        chunksize: Rows per insert batch
    """
    csv_path = Path(csv_path).resolve()
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    
    print(f"Loading {csv_path.name} into table '{table_name}'...")
    
    # Read CSV
    df = pd.read_csv(csv_path)
    print(f"  ├─ Rows: {len(df):,}")
    print(f"  ├─ Columns: {len(df.columns)}")
    print(f"  └─ Size: {df.memory_usage(deep=True).sum() / 1024**2:.1f} MB")
    
    # Connect and load
    url = build_pg_url()
    engine = create_engine(url)
    
    try:
        # Check if table exists
        with engine.connect() as conn:
            result = conn.execute(
                text(f"""
                    SELECT EXISTS(
                        SELECT FROM information_schema.tables 
                        WHERE table_name = '{table_name}'
                    )
                """)
            )
            table_exists = result.scalar()
        
        if table_exists and if_exists == "replace":
            print(f"  Dropping existing table '{table_name}'...")
            with engine.connect() as conn:
                conn.execute(text(f'DROP TABLE IF EXISTS "{table_name}"'))
                conn.commit()
        
        # Load data
        print(f"  Inserting data into PostgreSQL...")
        df.to_sql(
            table_name,
            engine,
            if_exists=if_exists,
            method="multi",
            chunksize=chunksize,
            index=False,
        )
        
        # Verify
        with engine.connect() as conn:
            result = conn.execute(
                text(f'SELECT COUNT(*) FROM "{table_name}"')
            )
            count = result.scalar()
        
        print(f"  ✓ Successfully loaded {count:,} rows\n")
        engine.dispose()
        
    except Exception as exc:
        engine.dispose()
        raise

def main():
    """Load all required tables."""
    base_path = Path(__file__).parent / "data" / "processed"
    
    tables_to_load = [
        ("master_ews_fibo.csv", "master_ews_fibo"),
        ("home_credit_future_dpd_labels.csv", "home_credit_future_dpd_labels"),
    ]
    
    print("=" * 70)
    print("PostgreSQL Table Loader")
    print("=" * 70)
    print(f"Database: {os.getenv('POSTGRES_HOST', 'localhost')}:{os.getenv('POSTGRES_DB', 'hybrid_risk')}\n")
    
    for csv_file, table_name in tables_to_load:
        csv_path = base_path / csv_file
        if csv_path.exists():
            try:
                load_csv_to_db(
                    str(csv_path),
                    table_name=table_name,
                    if_exists="replace",
                    chunksize=1000,
                )
            except Exception as exc:
                print(f"✗ Error loading {csv_file}: {exc}\n")
                return 1
        else:
            print(f"✗ File not found: {csv_path}\n")
            return 1
    
    print("=" * 70)
    print("✓ All tables loaded successfully!")
    print("=" * 70)
    return 0

if __name__ == "__main__":
    sys.exit(main())
