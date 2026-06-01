#!/usr/bin/env python
"""List all tables in PostgreSQL database with row counts."""

import os
from sqlalchemy import create_engine, inspect, text

def build_pg_url() -> str:
    """Build PostgreSQL connection URL from environment variables."""
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    database = os.getenv("POSTGRES_DB", "postgres")
    return f"postgresql://{user}:{password}@{host}:{port}/{database}"

def list_tables():
    """Connect to PostgreSQL and list all tables with row counts."""
    pg_url = build_pg_url()
    
    try:
        engine = create_engine(pg_url)
        
        # Test connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✓ Connected to PostgreSQL successfully\n")
        
        # Get table names
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        
        if not tables:
            print("No tables found in database.")
            return
        
        print(f"Found {len(tables)} table(s):\n")
        print(f"{'Table Name':<50} {'Row Count':<15} {'Columns'}")
        print("-" * 80)
        
        total_rows = 0
        with engine.connect() as conn:
            for table_name in sorted(tables):
                # Get row count
                result = conn.execute(text(f'SELECT COUNT(*) FROM "{table_name}"'))
                row_count = result.scalar()
                total_rows += row_count
                
                # Get column count
                columns = inspector.get_columns(table_name)
                col_count = len(columns)
                
                print(f"{table_name:<50} {row_count:<15,} {col_count}")
        
        print("-" * 80)
        print(f"Total rows across all tables: {total_rows:,}\n")
        
        # Show column details for each table
        print("\nDetailed column information:\n")
        for table_name in sorted(tables):
            columns = inspector.get_columns(table_name)
            print(f"Table: {table_name}")
            print(f"  Columns ({len(columns)}):")
            for col in columns[:10]:  # Show first 10 columns
                col_type = str(col['type'])
                nullable = "NULL" if col['nullable'] else "NOT NULL"
                print(f"    - {col['name']:<40} {col_type:<20} {nullable}")
            if len(columns) > 10:
                print(f"    ... and {len(columns) - 10} more columns")
            print()
        
    except Exception as e:
        print(f"✗ Error connecting to PostgreSQL: {e}")
        print(f"\nConnection URL: {pg_url}")
        print("\nMake sure:")
        print("  - PostgreSQL is running")
        print("  - Environment variables are set correctly:")
        print(f"    POSTGRES_USER={os.getenv('POSTGRES_USER', 'postgres')}")
        print(f"    POSTGRES_HOST={os.getenv('POSTGRES_HOST', 'localhost')}")
        print(f"    POSTGRES_PORT={os.getenv('POSTGRES_PORT', '5432')}")
        print(f"    POSTGRES_DB={os.getenv('POSTGRES_DB', 'hybrid_risk_db')}")

if __name__ == "__main__":
    list_tables()
