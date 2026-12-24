# Retail Medallion ETL Stack (`dlt` + `dbt` + `Dagster` + `Docker` + `PostgreSQL`)

A containerized, AI-ready Modern Data Stack following the **Medallion Architecture (`bronze` → `silver` → `gold`)**.

---

## Project Structure & File Purposes

### Core ETL Stack
| Path | Purpose | Who Touches It |
| :--- | :--- | :--- |
| `docker-compose.yml`, `Dockerfile`, `init-db.sql` | Infrastructure: PostgreSQL 16 (`brz`, `silver`, `gold` schemas) + Dagster UI & Daemon | Platform setup (rarely edited) |
| `.env` / `.env.example` | Environment config (`EXTERNAL_INCOMING_DIR=../External_Data/incoming` → `/data/incoming`) | Platform / Ops |
| `ingestion/engines/file_loader.py` | Generic `dlt` Excel/CSV engine reading from `/data/incoming` | Platform setup |
| `ingestion/configs/retail_files.yml` | **Declarative Excel/CSV source mapping** (`file` + `sheet_name` tab) | **Developers / Analysts (add new tables here)** |
| `ingestion/sources/` | Auto-discovered custom Python `dlt` sources (for future REST APIs / SQL DBs) | Developers |
| `transformation/models/bronze/sources.yml` | Declares `brz.bronze_*` tables + raw regex checks | **Developers (add new sources here)** |
| `transformation/models/silver/` | Cleaned, typed, deduplicated `slv_*.sql` models + `schema.yml` tests | **Developers / Analysts (SQL)** |
| `transformation/models/gold/` | Business Star Schema (`dim_products`, `dim_customers`, `fct_sales`) + `schema.yml` | **Developers / Analysts (SQL)** |
| `transformation/tests/generic/assert_matches_regex.sql` | Universal reusable regex test for Excel typos / dirty values | Platform / Analysts |
| `orchestration/assets/` | Auto-discovers YAML configs, custom `dlt` sources, blocking `not_empty` checks, & `dbt` models | Platform setup |
| `orchestration/jobs.py` & `sensors.py` | `full_medallion_job`, `daily_medallion_schedule` (`Asia/Kuala_Lumpur`), & `incoming_files_sensor` | Platform / Scheduling |
| `orchestration/definitions.py` | Minimal Dagster entry point wiring assets, checks, jobs, schedules, & sensors | Platform setup |

### AI Standards & Presenter Utilities
| Path | Purpose |
| :--- | :--- |
| `AGENTS.md` & `.cursorrules` | Team-wide AI coding standards (naming, top-of-file headers, tests) |
| `prompts/` | Copy-paste prompt templates for adding Excel/CSV sources, APIs, dbt models, or Python assets |
| `scripts/validate_standards.py` | Runs `ruff`, `sqlfluff`, `dbt parse`, and `dagster definitions validate` |
| `scripts/reset_demo.ps1` | Resets PostgreSQL & Dagster containers for live demos |

---

## Quick Start

1. Ensure your raw Excel files (`More Data.xlsx` with `Categories` & `Products` tabs, and `Sales Data.xlsx` with `Orders` tab) are in `../External_Data/incoming/`.
2. Start the stack:
   ```powershell
   docker compose up -d --build
   ```
3. Open the UIs in your browser:
   - **Dagster UI (Full End-to-End Lineage & Orchestration)**: `http://localhost:3001`
   - **dbt Docs (Standalone dbt Lineage & Data Dictionary)**: `http://localhost:8081`

## Making Changes Live
- **YAML config (`ingestion/configs/*.yml`) or SQL model (`transformation/models/**/*.sql`)**: Save the file and click **"Reload Definitions"** in Dagster UI (`http://localhost:3001`).
- **dbt Docs (`http://localhost:8081`) — Do I need to run a command every time?**
  - **Initial startup (`docker compose up -d`)**: **No** — the `dbt-docs` container runs `dbt docs generate` and `dbt docs serve` automatically on startup.
  - **After adding/editing dbt `.sql` models, `schema.yml`, or running your first materialization**: Run **one** of the following only when you want `http://localhost:8081` to refresh with new models or updated PostgreSQL column stats:
    ```powershell
    docker compose restart dbt-docs
    ```
    *(or without restarting the container:)*
    ```powershell
    docker compose exec dbt-docs dbt docs generate --project-dir /opt/dagster/app/transformation --profiles-dir /opt/dagster/app/transformation
    ```
- **Python dependencies (`requirements.txt` or `Dockerfile`)**: Run `docker compose up -d --build`.
- **Validate standards**:
  ```powershell
  docker compose exec dagster-webserver python scripts/validate_standards.py
  ```
