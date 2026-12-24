# ==============================================================================
# File: ingestion/engines/api_loader.py
# Purpose: Generic dlt ingestion engine for REST API endpoints declared in
#          `ingestion/configs/*.yml`.
# Layer:   Bronze Ingestion (dlt -> PostgreSQL `brz` schema)
# How to Extend:
#   - To add a new REST API table, add a YAML file in `ingestion/configs/`:
#       domain: crm
#       base_url: https://api.example.com/v1
#       tables:
#         - name: bronze_customers
#           endpoint: /customers
#           auth_env_var: CRM_API_TOKEN
#           data_path: data.items
#           write_disposition: replace
# ==============================================================================

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import dlt
import requests
import yaml

from ingestion.engines.file_loader import DEFAULT_CONFIG_DIR

# --- Default HTTP Settings ---
DEFAULT_API_TIMEOUT = int(os.getenv("API_TIMEOUT_SECONDS", "30"))


# --- Configuration Discovery ---
def load_api_configs(config_dir: Path | None = None) -> list[dict[str, Any]]:
    """Read all `*.yml` / `*.yaml` files in `ingestion/configs/` and return
    a normalized list of REST API table definitions.

    Supports both:
      1. Multi-table domain configs (`tables:` list, optional top-level `base_url`)
      2. Single-table configs (`name:` and `url:` at top level)
    """
    target_dir = config_dir or DEFAULT_CONFIG_DIR
    if not target_dir.exists():
        return []

    table_defs: list[dict[str, Any]] = []
    for cfg_path in sorted(target_dir.glob("*.y*ml")):
        with cfg_path.open("r", encoding="utf-8") as handle:
            raw = yaml.safe_load(handle) or {}

        base_url = str(raw.get("base_url", "")).rstrip("/")
        entries = raw.get("tables", [raw] if ("url" in raw or "endpoint" in raw) else [])
        domain = raw.get("domain", cfg_path.stem)

        for entry in entries:
            if "url" not in entry and "endpoint" not in entry:
                continue

            table_name = entry["name"]
            if not table_name.startswith("bronze_"):
                table_name = f"bronze_{table_name}"

            url = entry.get("url")
            if not url:
                endpoint = str(entry["endpoint"]).lstrip("/")
                url = f"{base_url}/{endpoint}" if base_url else endpoint

            table_defs.append(
                {
                    "domain": domain,
                    "config_file": cfg_path.name,
                    "name": table_name,
                    "url": url,
                    "method": str(entry.get("method", "GET")).upper(),
                    "params": entry.get("params") or {},
                    "headers": entry.get("headers") or {},
                    "auth_env_var": entry.get("auth_env_var") or raw.get("auth_env_var"),
                    "data_path": entry.get("data_path"),
                    "write_disposition": entry.get("write_disposition", "replace"),
                    "primary_key": entry.get("primary_key"),
                    "timeout": int(entry.get("timeout", DEFAULT_API_TIMEOUT)),
                    "description": entry.get("description", ""),
                }
            )

    return table_defs


# --- Helper: Traverse Dot-Separated JSON Path ---
def _extract_by_path(payload: Any, data_path: str | None) -> list[dict[str, Any]]:
    """Extract a list of raw record dicts from a JSON response payload."""
    current = payload
    if data_path:
        for key in data_path.split("."):
            if not isinstance(current, dict) or key not in current:
                raise KeyError(f"JSON path '{data_path}' not found at segment '{key}'.")
            current = current[key]

    if isinstance(current, list):
        return current
    if isinstance(current, dict):
        return [current]
    raise ValueError(f"Expected JSON list or object at path '{data_path}', got {type(current).__name__}.")


# --- Raw API Reader ---
def read_raw_api(table_def: dict[str, Any]) -> list[dict[str, Any]]:
    """Fetch raw JSON records from a REST API endpoint without renaming or
    cleaning columns (preserving raw values for Bronze).
    """
    headers = dict(table_def.get("headers") or {})
    auth_env_var = table_def.get("auth_env_var")
    if auth_env_var:
        token = os.getenv(auth_env_var)
        if not token:
            raise OSError(
                f"Missing API credential environment variable '{auth_env_var}' "
                f"required for {table_def['name']}."
            )
        headers.setdefault("Authorization", f"Bearer {token}")

    response = requests.request(
        method=table_def.get("method", "GET"),
        url=table_def["url"],
        params=table_def.get("params") or None,
        headers=headers or None,
        timeout=table_def.get("timeout", DEFAULT_API_TIMEOUT),
    )
    response.raise_for_status()

    return _extract_by_path(response.json(), table_def.get("data_path"))


# --- dlt Resource & Source Builders ---
def build_api_dlt_source(table_def: dict[str, Any]) -> dlt.sources.DltSource:
    """Create a dlt source for a single configured REST API table."""
    table_name = table_def["name"]
    write_disposition = table_def.get("write_disposition", "replace")
    primary_key = table_def.get("primary_key")

    @dlt.resource(
        name=table_name,
        table_name=table_name,
        write_disposition=write_disposition,
        primary_key=primary_key,
    )
    def _extract_rows() -> Iterator[dict[str, Any]]:
        rows = read_raw_api(table_def)
        yield from rows

    @dlt.source(name=f"api_source_{table_name}")
    def _source() -> dlt.sources.DltResource:
        return _extract_rows

    return _source()
