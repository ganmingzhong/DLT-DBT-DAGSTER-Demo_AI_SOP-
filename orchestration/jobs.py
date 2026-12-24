# ==============================================================================
# File: orchestration/jobs.py
# Purpose: Defines the end-to-end Medallion job (`brz -> silver -> gold`) and
#          its scheduled execution frequency (`Asia/Kuala_Lumpur`).
# Layer:   Orchestration Jobs & Schedules (Dagster)
# ==============================================================================

from __future__ import annotations

import dagster as dg

# --- Full End-to-End Medallion Job ---
full_medallion_job = dg.define_asset_job(
    name="full_medallion_job",
    selection=dg.AssetSelection.all(),
    description="Runs Bronze dlt ingestion, blocking quality checks, and Silver/Gold dbt models.",
)


# --- Daily Scheduled Run (Edit cron_schedule & Reload Definitions to demo Next Tick) ---
daily_medallion_schedule = dg.ScheduleDefinition(
    name="daily_medallion_schedule",
    job=full_medallion_job,
    cron_schedule="0 9 * * *",
    execution_timezone="Asia/Kuala_Lumpur",
)
