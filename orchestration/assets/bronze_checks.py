# ==============================================================================
# File: orchestration/assets/bronze_checks.py
# Purpose: Auto-creates a blocking `not_empty` @asset_check for every Bronze
#          table. If an incoming Excel/CSV file has 0 data rows, the check
#          fails and blocks downstream Silver/Gold models on that branch.
# Layer:   Data Quality Gate (Dagster Asset Checks)
# ==============================================================================

import os
from typing import Any

import dagster as dg
import psycopg2

from ingestion.engines.file_loader import (
    DEFAULT_BRONZE_SCHEMA,
    get_postgres_credentials,
    load_file_configs,
)


# --- Asset Check Factory ---
def _make_not_empty_check(table_def: dict[str, Any]) -> dg.AssetChecksDefinition:
    """Create a blocking `not_empty` check for a single Bronze table."""
    table_name = table_def["name"]
    bronze_schema = os.getenv("BRONZE_SCHEMA", DEFAULT_BRONZE_SCHEMA)

    @dg.asset_check(
        asset=dg.AssetKey([bronze_schema, table_name]),
        name="not_empty",
        blocking=True,
        description=f"Blocks downstream Silver/Gold models if {bronze_schema}.{table_name} has 0 rows.",
    )
    def _not_empty_check() -> dg.AssetCheckResult:
        conn = psycopg2.connect(get_postgres_credentials())
        try:
            with conn.cursor() as cur:
                cur.execute(f'SELECT COUNT(*) FROM "{bronze_schema}"."{table_name}"')
                row = cur.fetchone()
                row_count = int(row[0]) if row else 0
        finally:
            conn.close()

        return dg.AssetCheckResult(
            passed=row_count > 0,
            metadata={
                "row_count": dg.MetadataValue.int(row_count),
                "target_table": dg.MetadataValue.text(f"{bronze_schema}.{table_name}"),
            },
        )

    return _not_empty_check


# --- Exported Bronze Asset Checks ---
bronze_asset_checks = [_make_not_empty_check(cfg) for cfg in load_file_configs()]
