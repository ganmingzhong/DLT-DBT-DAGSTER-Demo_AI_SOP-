# Prompt Template 01: Add an Excel or CSV Source

Copy and paste this prompt to your AI assistant, replacing `<PLACEHOLDERS>`:

```text
Follow AGENTS.md. Add a new Excel/CSV table to `ingestion/configs/retail_files.yml`:
- Table name: `bronze_<TABLE_NAME>`
- Source file in `/data/incoming`: `<FILENAME.xlsx>`
- Excel tab name (`sheet_name`): `<TAB_NAME>`
- Write disposition: `replace`

Also add the source declaration to `transformation/models/bronze/sources.yml` under `sources: brz` with an `assert_matches_regex` (`severity: warn`) test on the primary ID column.
Do not modify `orchestration/definitions.py` or `ingestion/engines/file_loader.py`.
```
