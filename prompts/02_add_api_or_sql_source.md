# Prompt Template 02: Add a REST API or SQL DB Source

Copy and paste this prompt to your AI assistant, replacing `<PLACEHOLDERS>`:

```text
Follow AGENTS.md. Create a new custom dlt source at `ingestion/sources/<SOURCE_NAME>.py`:
- Include the standard top-of-file header comment and block comments.
- Expose `SOURCE_NAME = "<SOURCE_NAME>"` and `build_source()` returning a `dlt.sources.DltSource`.
- Fetch data from `<API_ENDPOINT_OR_SQL_QUERY>` and yield records to resource `bronze_<TABLE_NAME>`.
- Add the new table to `transformation/models/bronze/sources.yml` under `sources: brz`.
Do not edit `orchestration/definitions.py`; Dagster auto-discovers `ingestion/sources/*.py`.
```
