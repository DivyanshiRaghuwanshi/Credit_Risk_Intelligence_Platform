#!/usr/bin/env python
"""Create PostgreSQL database if it doesn't exist."""

import os
import sys
from sqlalchemy import create_engine, text, exc, inspect

def build_pg_url(database: str = None) -> str:
    """Build PostgreSQL connection URL from environment variables."""
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = os.getenv("POSTGRES_PORT", "5432")
    db = database or os.getenv("POSTGRES_DB", "postgres")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"

def create_database():
    """Create the hybrid_risk_db database if it doesn't exist."""
    try:
        import psycopg2
        from psycopg2 import sql
    except ImportError:
        print("psycopg2 not installed. Install with: pip install psycopg2-binary")
        return False
    
    db_name = os.getenv("POSTGRES_DB", "hybrid_risk_db")
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    host = os.getenv("POSTGRES_HOST", "localhost")
    port = int(os.getenv("POSTGRES_PORT", "5432"))
    
    try:
        # Connect to default 'postgres' database to create our database
        conn = psycopg2.connect(
            dbname="postgres",
            user=user,
            password=password,
            host=host,
            port=port
        )
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
        if cursor.fetchone():
            print(f"✓ Database '{db_name}' already exists")
            cursor.close()
            conn.close()
            return True
        
        # Create database
        print(f"Creating database '{db_name}'...")
        cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(db_name)))
        print(f"✓ Database '{db_name}' created successfully")
        cursor.close()
        conn.close()
        return True
            
    except Exception as e:
        print(f"✗ Error connecting to PostgreSQL: {e}")
        print("\nMake sure:")
        print("  - PostgreSQL is running")
        print("  - Connection parameters are correct:")
        print(f"    Host: {host}")
        print(f"    Port: {port}")
        print(f"    User: {user}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def list_tables():
    """List all tables in the database."""
    pg_url = build_pg_url()
    
    engine = None
    try:
        engine = create_engine(pg_url)
        
        # Test connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✓ Connected to database successfully\n")
        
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
                
                print(f"{table_name:<50} {row_count:<15} {col_count}")
        
        print("-" * 80)
        print(f"{'TOTAL':<50} {total_rows:<15}")
        
    except exc.OperationalError as e:
        print(f"✗ Error connecting to database: {e}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False
    finally:
        if engine:
            engine.dispose()

if __name__ == "__main__":
    print("PostgreSQL Database Setup\n" + "="*50)
    
    # Step 1: Create database
    if not create_database():
        sys.exit(1)
    
    print("\n" + "="*50)
    print("Tables in Database\n" + "="*50 + "\n")
    
    # Step 2: List tables
    list_tables()
