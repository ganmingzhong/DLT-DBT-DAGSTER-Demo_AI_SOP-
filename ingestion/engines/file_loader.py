# ==============================================================================
# File: ingestion/engines/file_loader.py
# Purpose: Generic dlt ingestion engine for Excel (.xlsx/.xls) and CSV (.csv)
#          files declared in `ingestion/configs/*.yml`.
# Layer:   Bronze Ingestion (dlt -> PostgreSQL `brz` schema)
# How to Extend:
#   - To add a new Excel/CSV table: edit or add a YAML file in
#     `ingestion/configs/` (no Python changes needed).
#   - For REST APIs or SQL DBs: create a dedicated reusable engine in
#     `ingestion/engines/` (e.g., `api_loader.py`, `sql_loader.py`) and wire
#     its asset factory in `orchestration/assets/bronze_ingestion.py`.
# ==============================================================================

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import dlt
import pandas as pd
import yaml

# --- Directory & Schema Defaults ---
DEFAULT_INCOMING_DIR = Path(os.getenv("INCOMING_DATA_DIR", "/data/incoming"))
DEFAULT_CONFIG_DIR = Path(__file__).resolve().parent.parent / "configs"
DEFAULT_BRONZE_SCHEMA = os.getenv("BRONZE_SCHEMA", "bronze")


# --- Configuration Discovery ---
def load_file_configs(config_dir: Path | None = None) -> list[dict[str, Any]]:
    """Read all `*.yml` / `*.yaml` files in `ingestion/configs/` and return
    a normalized list of table definitions.

    Supports both:
      1. Multi-table domain configs (`tables:` list in one YAML file)
      2. Single-table configs (`name:` and `file:` at top level)
    """
    target_dir = config_dir or DEFAULT_CONFIG_DIR
    if not target_dir.exists():
        return []

    table_defs: list[dict[str, Any]] = []
    for cfg_path in sorted(target_dir.glob("*.y*ml")):
        with cfg_path.open("r", encoding="utf-8") as handle:
            raw = yaml.safe_load(handle) or {}

        # Normalize both multi-table and single-table YAML formats
        entries = raw.get("tables", [raw] if "file" in raw else [])
        domain = raw.get("domain", cfg_path.stem)

        for entry in entries:
            if "file" not in entry:
                continue

            table_name = entry["name"]
            if not table_name.startswith("bronze_"):
                table_name = f"bronze_{table_name}"

            table_defs.append(
                {
                    "domain": domain,
                    "config_file": cfg_path.name,
                    "name": table_name,
                    "file": entry["file"],
                    "sheet_name": entry.get("sheet_name"),
                    "write_disposition": entry.get("write_disposition", "replace"),
                    "description": entry.get("description", ""),
                }
            )

    return table_defs


# --- Raw File Reader (Excel & CSV) ---
def read_raw_file(
    file_path: Path,
    sheet_name: str | int | None = None,
) -> list[dict[str, Any]]:
    """Read an Excel (.xlsx/.xls) or CSV (.csv) file as strings/raw values
    without crashing on dirty placeholders like '-' or stray Excel rows.
    """
    if not file_path.exists():
        raise FileNotFoundError(
            f"Source file not found: {file_path}. "
            f"Ensure it exists in EXTERNAL_INCOMING_DIR (mounted at {DEFAULT_INCOMING_DIR})."
        )

    suffix = file_path.suffix.lower()
    if suffix in {".xlsx", ".xls"}:
        # Read all cells as object/string to preserve raw values for Bronze
        df = pd.read_excel(
            file_path,
            sheet_name=sheet_name if sheet_name is not None else 0,
            dtype=str,
            keep_default_na=False,
        )
    elif suffix == ".csv":
        df = pd.read_csv(
            file_path,
            dtype=str,
            keep_default_na=False,
        )
    else:
        raise ValueError(f"Unsupported file format '{suffix}' for {file_path.name}")

    # Drop completely empty columns/rows that often appear in Excel exports
    df = df.dropna(how="all")
    df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed:")]

    return df.to_dict(orient="records")


# --- dlt Resource & Source Builders ---
def build_file_dlt_source(
    table_def: dict[str, Any],
    incoming_dir: Path | None = None,
) -> dlt.sources.DltSource:
    """Create a dlt source for a single configured Excel/CSV table."""
    base_dir = incoming_dir or DEFAULT_INCOMING_DIR
    file_path = base_dir / table_def["file"]
    table_name = table_def["name"]
    sheet_name = table_def.get("sheet_name")
    write_disposition = table_def.get("write_disposition", "replace")

    @dlt.resource(
        name=table_name,
        table_name=table_name,
        write_disposition=write_disposition,
    )
    def _extract_rows() -> Iterator[dict[str, Any]]:
        rows = read_raw_file(file_path=file_path, sheet_name=sheet_name)
        yield from rows

    @dlt.source(name=f"file_source_{table_name}")
    def _source() -> dlt.sources.DltResource:
        return _extract_rows

    return _source()


def get_postgres_credentials() -> str:
    """Build a PostgreSQL connection URL from environment variables for dlt."""
    host = os.getenv("POSTGRES_HOST", "postgres")
    port = os.getenv("POSTGRES_PORT", "5432")
    user = os.getenv("POSTGRES_USER", "postgres")
    password = os.getenv("POSTGRES_PASSWORD", "postgres")
    db = os.getenv("POSTGRES_WAREHOUSE_DB", "warehouse")
    return f"postgresql://{user}:{password}@{host}:{port}/{db}"
