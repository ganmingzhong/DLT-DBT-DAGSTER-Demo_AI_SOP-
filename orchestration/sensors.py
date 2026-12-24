# ==============================================================================
# File: orchestration/sensors.py
# Purpose: Event-driven file sensor that watches `/data/incoming` and triggers
#          `full_medallion_job` whenever an Excel/CSV file is added or updated.
# Layer:   Orchestration Sensors (Dagster)
# ==============================================================================

import json
import os
from pathlib import Path

import dagster as dg
from dagster import SensorEvaluationContext

from orchestration.jobs import full_medallion_job

WATCHED_EXTENSIONS = {".xlsx", ".xls", ".csv"}


# --- Event-Driven Incoming File Sensor ---
@dg.sensor(
    name="incoming_files_sensor",
    job=full_medallion_job,
    minimum_interval_seconds=15,
    description="Triggers full_medallion_job when files in /data/incoming are added or modified.",
)
def incoming_files_sensor(context: SensorEvaluationContext) -> dg.SensorResult:
    """Track file modification timestamps via cursor so unchanged files never re-trigger."""
    incoming_dir = Path(os.getenv("INCOMING_DATA_DIR", "/data/incoming"))
    if not incoming_dir.exists():
        return dg.SensorResult(skip_reason=f"Directory not found: {incoming_dir}")

    previous_state: dict[str, float] = json.loads(context.cursor) if context.cursor else {}
    current_state: dict[str, float] = {}
    changed_files: list[str] = []

    for path in sorted(incoming_dir.iterdir()):
        if path.is_file() and path.suffix.lower() in WATCHED_EXTENSIONS:
            mtime = path.stat().st_mtime
            current_state[path.name] = mtime
            if previous_state.get(path.name) != mtime:
                changed_files.append(path.name)

    if not changed_files:
        return dg.SensorResult(
            skip_reason="No new or modified Excel/CSV files detected in /data/incoming.",
            cursor=json.dumps(current_state),
        )

    run_key = f"incoming_{'_'.join(changed_files)}_{int(max(current_state.values()))}"
    return dg.SensorResult(
        run_requests=[
            dg.RunRequest(
                run_key=run_key,
                tags={"triggered_by": "incoming_files_sensor", "files": ", ".join(changed_files)},
            )
        ],
        cursor=json.dumps(current_state),
    )
