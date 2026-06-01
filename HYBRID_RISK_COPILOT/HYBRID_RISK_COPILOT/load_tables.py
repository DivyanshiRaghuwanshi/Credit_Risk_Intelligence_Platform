#!/usr/bin/env python
"""Load CSV/Parquet files into PostgreSQL database."""

import os
import sys
from pathlib import Path

def load_tables():
    """Load master_ews_fibo and home_credit_future_dpd_labels into PostgreSQL."""
    try:
        import pandas as pd
        from sqlalchemy import create_engine
    except ImportError:
        print("Required packages missing. Install with: pip install pandas sqlalchemy psycopg2-binary")
        return False
    
    # Build connection string
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = os.getenv("POSTGRES_DB", "hybrid_risk_db")
    
    pg_url = f"postgresql://{user}:{password}@{host}:{port}/{db}"
    
    try:
        engine = create_engine(pg_url)
        
        # Test connection
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        print("✓ Connected to PostgreSQL\n")
        
    except Exception as e:
        print(f"✗ Failed to connect to PostgreSQL: {e}")
        return False
    
    base_path = Path(__file__).parent / "data" / "processed"
    
    # Table 1: master_ews_fibo
    print("Loading tables...\n")
    
    master_csv = base_path / "master_ews_fibo.csv"
    if master_csv.exists():
        print(f"1. Loading {master_csv.name}...")
        try:
            df = pd.read_csv(master_csv)
            print(f"   Shape: {df.shape}")
            print(f"   Columns: {len(df.columns)}")
            df.to_sql("master_ews_fibo", engine, if_exists="replace", index=False, chunksize=1000, method="multi")
            print(f"   ✓ Loaded {len(df)} rows into 'master_ews_fibo'\n")
        except Exception as e:
            print(f"   ✗ Error: {e}\n")
            return False
    else:
        print(f"   ✗ File not found: {master_csv}\n")
        return False
    
    # Table 2: home_credit_future_dpd_labels (try both CSV and Parquet)
    home_credit_csv = base_path / "home_credit_future_dpd_labels.csv"
    home_credit_parquet = base_path / "home_credit_future_dpd_labels.parquet"
    
    print("2. Loading home_credit_future_dpd_labels...")
    if home_credit_parquet.exists():
        try:
            df = pd.read_parquet(home_credit_parquet)
            print(f"   Source: {home_credit_parquet.name}")
            print(f"   Shape: {df.shape}")
            print(f"   Columns: {len(df.columns)}")
            df.to_sql("home_credit_future_dpd_labels", engine, if_exists="replace", index=False, chunksize=1000, method="multi")
            print(f"   ✓ Loaded {len(df)} rows into 'home_credit_future_dpd_labels'\n")
        except Exception as e:
            print(f"   ✗ Error: {e}\n")
            return False
    elif home_credit_csv.exists():
        try:
            df = pd.read_csv(home_credit_csv)
            print(f"   Source: {home_credit_csv.name}")
            print(f"   Shape: {df.shape}")
            print(f"   Columns: {len(df.columns)}")
            df.to_sql("home_credit_future_dpd_labels", engine, if_exists="replace", index=False, chunksize=1000, method="multi")
            print(f"   ✓ Loaded {len(df)} rows into 'home_credit_future_dpd_labels'\n")
        except Exception as e:
            print(f"   ✗ Error: {e}\n")
            return False
    else:
        print(f"   ✗ File not found: {home_credit_csv} or {home_credit_parquet}\n")
        print("   (This table is optional for basic testing)\n")
    
    # Verify tables
    print("="*70)
    print("Verification\n")
    
    try:
        with engine.connect() as conn:
            from sqlalchemy import inspect
            inspector = inspect(engine)
            tables = inspector.get_table_names()
            
            print(f"Found {len(tables)} table(s) in database:\n")
            print(f"{'Table Name':<40} {'Rows':<15} {'Columns'}")
            print("-"*70)
            
            for table_name in sorted(tables):
                result = conn.execute(f'SELECT COUNT(*) FROM "{table_name}"')
                row_count = result.scalar()
                columns = inspector.get_columns(table_name)
                col_count = len(columns)
                print(f"{table_name:<40} {row_count:<15} {col_count}")
            
            print("-"*70)
            print("\n✓ All tables loaded successfully!")
            return True
            
    except Exception as e:
        print(f"✗ Verification failed: {e}")
        return False
    finally:
        engine.dispose()

if __name__ == "__main__":
    print("PostgreSQL Table Loader")
    print("="*70 + "\n")
    
    if not load_tables():
        sys.exit(1)
