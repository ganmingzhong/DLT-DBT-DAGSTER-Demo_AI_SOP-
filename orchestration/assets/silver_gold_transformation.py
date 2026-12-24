# ==============================================================================
# File: orchestration/assets/silver_gold_transformation.py
# Purpose: Exposes each dbt Silver (`slv_*`) and Gold (`dim_*`, `fct_*`) model
#          as an independent Dagster asset step with live row-count metadata
#          for true branch-level fault isolation.
# Layer:   Silver & Gold Orchestration (Dagster + dbt)
# ==============================================================================

import json
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Any

import dagster as dg
from dagster import AssetExecutionContext
from dagster_dbt import DagsterDbtTranslator, DbtCliResource, DbtProject, dbt_assets


# --- Custom Translator: Separate dbt Models into `silver` and `gold` Asset Groups ---
class MedallionDbtTranslator(DagsterDbtTranslator):
    """Maps dbt models into `silver` and `gold` Dagster asset groups instead of `default`."""

    def get_group_name(self, dbt_resource_props: Mapping[str, Any]) -> str | None:
        fqn = dbt_resource_props.get("fqn", [])
        if "silver" in fqn:
            return "silver"
        if "gold" in fqn:
            return "gold"
        return super().get_group_name(dbt_resource_props)


# --- dbt Project & Auto-Refreshing Manifest ---
DBT_PROJECT_DIR = Path(__file__).resolve().parents[2] / "transformation"

dbt_project = DbtProject(
    project_dir=DBT_PROJECT_DIR,
    profiles_dir=DBT_PROJECT_DIR,
)

# Always refresh manifest.json on code reload (works in dagster-webserver & dagster dev)
dbt_project.preparer.prepare(dbt_project)

_manifest: dict[str, Any] = json.loads(
    dbt_project.manifest_path.read_text(encoding="utf-8")
)


# --- Per-Model dbt Asset Factory (Branch-Level Fault Isolation) ---
def _make_dbt_model_asset(model_name: str) -> dg.AssetsDefinition:
    """Create a standalone Dagster @dbt_assets step for a single dbt model."""

    @dbt_assets(
        manifest=_manifest,
        select=model_name,
        name=f"dbt_{model_name}",
        dagster_dbt_translator=MedallionDbtTranslator(),
    )
    def _dbt_model_asset(
        context: AssetExecutionContext,
        dbt: DbtCliResource,
    ) -> Iterator[dg.AssetObservation | dg.AssetMaterialization | dg.AssetCheckResult]:
        """Run `dbt build` for this single Silver/Gold model and stream row counts."""
        yield from dbt.cli(["build"], context=context).stream().fetch_row_counts()

    return _dbt_model_asset


def _build_dbt_model_assets() -> list[dg.AssetsDefinition]:
    """Generate one independent Dagster asset step per dbt model in manifest.json."""
    model_names = sorted(
        node["name"]
        for node in _manifest.get("nodes", {}).values()
        if node.get("resource_type") == "model"
    )
    return [_make_dbt_model_asset(model_name) for model_name in model_names]


# --- Exported Silver & Gold dbt Assets (One Independent Step per Model) ---
silver_gold_transformation_assets = _build_dbt_model_assets()
