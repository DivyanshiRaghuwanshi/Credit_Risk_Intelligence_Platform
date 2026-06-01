#!/usr/bin/env python
"""Fix directory permissions for models and rules."""

import os
from pathlib import Path

def fix_permissions():
    """Ensure models and rules directories exist and are writable."""
    api_dir = Path(__file__).resolve().parent / "services" / "api"
    
    dirs_to_fix = [
        api_dir / "models",
        api_dir / "rules",
        api_dir / "logs",
    ]
    
    for directory in dirs_to_fix:
        try:
            directory.mkdir(parents=True, exist_ok=True)
            print(f"✓ Created/verified: {directory}")
            
            # Check if writable
            test_file = directory / ".write_test"
            test_file.write_text("test", encoding="utf-8")
            test_file.unlink()
            print(f"  ✓ Write permission verified")
        except PermissionError as e:
            print(f"✗ Permission denied for {directory}: {e}")
            print(f"  Try running: icacls \"{directory}\" /grant:r *S-1-1-0:F")
        except Exception as e:
            print(f"✗ Error with {directory}: {e}")
    
    print("\nDone!")

if __name__ == "__main__":
    fix_permissions()
