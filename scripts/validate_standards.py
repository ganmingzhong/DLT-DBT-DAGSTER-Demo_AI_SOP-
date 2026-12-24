# ==============================================================================
# File: scripts/validate_standards.py
# Purpose: Automated quality & standards gate checking Python formatting (ruff),
#          dbt manifest compilation (dbt parse), and Dagster definitions.
# Layer:   Ops / CI Utility (Separate from Core ETL Stack)
# Usage:   docker compose exec dagster-webserver python scripts/validate_standards.py
# ==============================================================================

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]


def _run(cmd: list[str], cwd: Path | None = None) -> bool:
    """Run a validation command and stream its status."""
    print(f"\n>>> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=cwd or ROOT_DIR, check=False)
    return result.returncode == 0


def main() -> int:
    """Execute all repository standard checks."""
    checks = [
        (["ruff", "check", "ingestion", "orchestration", "scripts"], ROOT_DIR),
        (["sqlfluff", "lint", "transformation/models"], ROOT_DIR),
        (["dbt", "parse", "--profiles-dir", "."], ROOT_DIR / "transformation"),
        (["dagster", "definitions", "validate", "-f", "orchestration/definitions.py"], ROOT_DIR),
    ]

    all_passed = True
    for cmd, cwd in checks:
        if not _run(cmd, cwd=cwd):
            all_passed = False

    if all_passed:
        print("\n[PASS] All standards checks passed!")
        return 0

    print("\n[FAIL] One or more standards checks failed.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
