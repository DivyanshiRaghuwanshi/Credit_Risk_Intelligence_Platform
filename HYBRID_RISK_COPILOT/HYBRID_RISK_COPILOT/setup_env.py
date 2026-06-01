#!/usr/bin/env python
"""Print environment setup commands for proper model/rule storage."""

from pathlib import Path
import sys

api_dir = Path(__file__).resolve().parent / "services" / "api"

print("Copy and paste these commands in your terminal BEFORE running the API:\n")
print(f"# Set model artifact directory")
print(f'$env:LIME_MODEL_DIR = "{str(api_dir / "models")}"')
print()
print(f"# Set rule registry path")  
print(f'$env:RULE_REGISTRY_PATH = "{str(api_dir / "rules" / "approved_rules.json")}"')
print()
print(f"# Set PostgreSQL connection")
print(f'$env:POSTGRES_DB = "postgres"')
print(f'$env:POSTGRES_USER = "postgres"')
print(f'$env:POSTGRES_PASSWORD = "postgres"')
print(f'$env:POSTGRES_HOST = "localhost"')
print(f'$env:POSTGRES_PORT = "5432"')
print()
print("Then start the API:")
print("python -m uvicorn services.api.app:app --host 0.0.0.0 --port 8000 --reload")
