# ==============================================================================
# File: orchestration/definitions.py
# Purpose: Minimal Dagster entry point wiring together Bronze/Silver/Gold assets,
#          blocking asset checks, jobs, schedules, sensors, and resources.
# Layer:   Orchestration Entry Point (Dagster)
# ==============================================================================

from __future__ import annotations

import dagster as dg
from dagster_dbt import DbtCliResource
from dagster_dlt import DagsterDltResource

from orchestration.assets.bronze_checks import bronze_asset_checks
from orchestration.assets.bronze_ingestion import bronze_assets
from orchestration.assets.silver_gold_transformation import (
    dbt_project,
    silver_gold_transformation_assets,
)
from orchestration.jobs import daily_medallion_schedule, full_medallion_job
from orchestration.sensors import incoming_files_sensor

# --- Wire All Dagster Definitions ---
defs = dg.Definitions(
    assets=[*bronze_assets, *silver_gold_transformation_assets],
    asset_checks=bronze_asset_checks,
    jobs=[full_medallion_job],
    schedules=[daily_medallion_schedule],
    sensors=[incoming_files_sensor],
    resources={
        "dlt_resource": DagsterDltResource(),
        "dbt": DbtCliResource(project_dir=dbt_project),
    },
)
