# Project Architecture (`retail_medallion`)

## Folder Pattern & Naming Conventions
- **Layout:** By Tool / Layer (`ingestion/`, `transformation/`, `orchestration/`, `docs/`, `scripts/`).
- **Medallion Layers:**
  - **Bronze (`bronze` schema):** Raw tables loaded by `dlt` (`bronze_<entity>`). All raw Excel/CSV cells are ingested as strings (`dtype=str`) with `write_disposition: replace`.
  - **Silver (`silver` schema):** Cleaned, typed, deduplicated `dbt` tables (`slv_<entity>`). Dirty `'-'` placeholders are standardized via `NULLIF(NULLIF(TRIM(col), '-'), '')`.
  - **Gold (`gold` schema):** Star Schema business tables (`dim_<entity>`, `fct_<entity>`).
- **Orchestration:** `dlt` loaders and `dbt` models are orchestrated inside Dagster (`orchestration/assets/`). New YAML-configured tables are discovered automatically without editing `orchestration/definitions.py`.

## PostgreSQL 16 Databases & Schemas
Hosted in Docker (`postgres:16-alpine`, port `5434 -> 5432`):
- **`warehouse` database:**
  - `bronze` — raw tables loaded by `dlt`
  - `silver` — cleaned and validated `dbt` tables
  - `gold` — final Star Schema tables
- **`dagster_meta` database:** Dagster run, event, and schedule metadata storage (`dagster.yaml`).

## Baseline Sources, Lineage & Schedules
- **Excel/CSV Sources** (`ingestion/configs/retail_files.yml`, mounted read-only from `EXTERNAL_INCOMING_DIR` to `/data/incoming`):
  - `More Data.xlsx` (`Categories`) → `bronze.bronze_categories` → `silver.slv_categories` → `gold.dim_products`
  - `More Data.xlsx` (`Products`) → `bronze.bronze_products` → `silver.slv_products` → `gold.dim_products`
  - `Sales Data.xlsx` (`Sales Data`) → `bronze.bronze_orders` → `silver.slv_orders` → `gold.dim_customers`, `gold.fct_sales`
- **REST API Engine:** `ingestion/engines/api_loader.py` supports declarative YAML API sources (`url`/`endpoint`, `auth_env_var`, `data_path`, `write_disposition`).
- **Asset Checks & Quality Gates:**
  - Blocking `not_empty` Dagster `@asset_check` per file-configured Bronze table (`orchestration/assets/bronze_checks.py`).
  - `assert_matches_regex` (`severity: warn`) on Bronze sources; `unique`, `not_null`, and `relationships` tests on Silver & Gold models.
- **Schedules & Sensors:**
  - `daily_medallion_schedule`: runs `full_medallion_job` daily at `09:00` (`Asia/Kuala_Lumpur`).
  - `incoming_files_sensor`: polls `/data/incoming` every 15 seconds for `.xlsx`, `.xls`, and `.csv` modification changes.

## Environments & Runtime Conventions
- **Local Dev (Docker Compose):**
  - Dagster UI: `http://localhost:3001`
  - dbt Docs: `http://localhost:8081`
  - PostgreSQL: `localhost:5434`
- **Future Staging & Production:** Managed via GitHub Environments (`main` → `staging` auto-deploy → `production` manual approval) with isolated PostgreSQL credentials.
- **Timezone:** `Asia/Kuala_Lumpur` (`TZ` env var).
