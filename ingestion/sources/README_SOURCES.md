<!-- =========================================================================
  File: ingestion/sources/README_SOURCES.md
  Purpose: Explains how to add future REST API or SQL Database dlt sources.
  Layer:   Bronze Ingestion
========================================================================== -->

# Custom Python `dlt` Sources (`ingestion/sources/`)

Use this folder when you are ready to ingest from **REST APIs** or **SQL Databases** that need custom Python logic (authentication, pagination, incremental cursors).

## How Auto-Discovery Works
Any `.py` file in `ingestion/sources/` (excluding `__init__.py`) that exposes:
- `SOURCE_NAME` (e.g., `"crm_api"`), and
- `build_source()` returning a `dlt.sources.DltSource`

is automatically discovered by `orchestration/assets/bronze_ingestion.py` and exposed as Dagster assets in the `brz` schema.

## Example Skeleton
```python
import dlt

SOURCE_NAME = "example_api"

def build_source():
    @dlt.resource(name="bronze_api_items", write_disposition="replace")
    def items():
        yield {"id": 1, "name": "Sample"}

    @dlt.source(name=SOURCE_NAME)
    def _source():
        return items

    return _source()
```
