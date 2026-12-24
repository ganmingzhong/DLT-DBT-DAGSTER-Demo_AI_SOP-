# ==============================================================================
# File: orchestration/assets/bronze_ingestion.py
# Purpose: Builds Bronze Dagster assets in the `brz` schema from declarative
#          YAML configs in `ingestion/configs/*.yml` using reusable engines in
#          `ingestion/engines/`.
# Layer:   Bronze Orchestration (Dagster + dlt)
# How to Extend:
#   - New Excel/CSV table: add an entry to `ingestion/configs/*.yml`.
#   - New engine type (e.g. REST API, SQL DB): add an engine in
#     `ingestion/engines/` and wire a factory function here.
# ==============================================================================

import os
from typing import Any

import dagster as dg
import dlt
import psycopg2
from dagster import AssetExecutionContext
from dagster_dlt import DagsterDltResource

from ingestion.engines.api_loader import (
    build_api_dlt_source,
    load_api_configs,
)
from ingestion.engines.file_loader import (
    DEFAULT_BRONZE_SCHEMA,
    build_file_dlt_source,
    get_postgres_credentials,
    load_file_configs,
)


# --- Helper: Query Row Count in PostgreSQL for Dagster Plots ---
def _fetch_pg_row_count(schema_name: str, table_name: str) -> int:
    """Return exact row count of `schema_name.table_name` from PostgreSQL."""
    conn = psycopg2.connect(get_postgres_credentials())
    try:
        with conn.cursor() as cur:
            cur.execute(f'SELECT COUNT(*) FROM "{schema_name}"."{table_name}"')
            row = cur.fetchone()
            return int(row[0]) if row else 0
    finally:
        conn.close()


# --- Asset Factory: YAML-Configured Excel/CSV Assets ---
def _make_file_asset(table_def: dict[str, Any]) -> dg.AssetsDefinition:
    """Build a Dagster asset for a single Excel/CSV table config."""
    table_name = table_def["name"]
    bronze_schema = os.getenv("BRONZE_SCHEMA", DEFAULT_BRONZE_SCHEMA)

    @dg.asset(
        key=dg.AssetKey([bronze_schema, table_name]),
        group_name="bronze",
        kinds={"dlt", "excel", "postgres"},
        description=table_def.get("description") or f"Ingest {table_def['file']} into {bronze_schema}.{table_name}",
    )
    def _bronze_file_asset(
        context: AssetExecutionContext,
        dlt_resource: DagsterDltResource,
    ) -> dg.MaterializeResult:
        pipeline = dlt.pipeline(
            pipeline_name=f"pipeline_{table_name}",
            destination=dlt.destinations.postgres(credentials=get_postgres_credentials()),
            dataset_name=bronze_schema,
        )
        source = build_file_dlt_source(table_def)
        load_info = pipeline.run(source)
        context.log.info(f"dlt load completed for {bronze_schema}.{table_name}: {load_info}")

        row_count = _fetch_pg_row_count(bronze_schema, table_name)
        return dg.MaterializeResult(
            metadata={
                "dagster/row_count": dg.MetadataValue.int(row_count),
                "source_file": dg.MetadataValue.text(table_def["file"]),
                "sheet_name": dg.MetadataValue.text(str(table_def.get("sheet_name") or "default")),
                "target_table": dg.MetadataValue.text(f"{bronze_schema}.{table_name}"),
            }
        )

    return _bronze_file_asset


# --- Asset Factory: YAML-Configured REST API Assets ---
def _make_api_asset(table_def: dict[str, Any]) -> dg.AssetsDefinition:
    """Build a Dagster asset for a single REST API table config."""
    table_name = table_def["name"]
    bronze_schema = os.getenv("BRONZE_SCHEMA", DEFAULT_BRONZE_SCHEMA)

    @dg.asset(
        key=dg.AssetKey([bronze_schema, table_name]),
        group_name="bronze_ingestion",
        kinds={"dlt", "api", "postgres"},
        description=table_def.get("description") or f"Ingest {table_def['url']} into {bronze_schema}.{table_name}",
    )
    def _bronze_api_asset(
        context: AssetExecutionContext,
        dlt_resource: DagsterDltResource,
    ) -> dg.MaterializeResult:
        pipeline = dlt.pipeline(
            pipeline_name=f"pipeline_{table_name}",
            destination=dlt.destinations.postgres(credentials=get_postgres_credentials()),
            dataset_name=bronze_schema,
        )
        source = build_api_dlt_source(table_def)
        load_info = pipeline.run(source)
        context.log.info(f"dlt API load completed for {bronze_schema}.{table_name}: {load_info}")

        row_count = _fetch_pg_row_count(bronze_schema, table_name)
        return dg.MaterializeResult(
            metadata={
                "dagster/row_count": dg.MetadataValue.int(row_count),
                "source_url": dg.MetadataValue.text(table_def["url"]),
                "target_table": dg.MetadataValue.text(f"{bronze_schema}.{table_name}"),
            }
        )

    return _bronze_api_asset


# --- Exported Bronze Assets ---
def build_bronze_assets() -> list[dg.AssetsDefinition]:
    """Build all Bronze Dagster assets from YAML-configured engines."""
    file_assets = [_make_file_asset(cfg) for cfg in load_file_configs()]
    api_assets = [_make_api_asset(cfg) for cfg in load_api_configs()]
    return file_assets + api_assets


bronze_assets = build_bronze_assets()
