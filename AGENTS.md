# ==============================================================================
# File: AGENTS.md
# Purpose: Repository-wide AI coding standards so multiple collaborators
#          prompting AI assistants produce consistent, Medallion-compliant code.
# ==============================================================================

# AI Development Standards (`dlt` + `dbt` + `Dagster` + `Docker`)

## 1. Folder Map & Placement Rules
- `ingestion/configs/` — declarative YAML configs for Excel/CSV & REST API sources
- `ingestion/engines/` & `ingestion/sources/` — reusable `dlt` loader engines and custom Python sources
- `transformation/models/` — `dbt` Medallion models (`bronze/sources.yml`, `silver/`, `gold/`)
- `orchestration/` — Dagster `definitions.py`, `assets/`, `jobs.py`, `sensors.py`
- `docs/architecture.md` — Postgres schemas, sources, lineage, schedules, and conventions (read before adding new pipelines)
- `scripts/` — validation (`validate_standards.py`) and demo reset utilities
- Do NOT create new top-level folders without asking first.

## 2. Medallion & Star Schema Naming Conventions
- **Bronze (`bronze` schema)**: Raw tables ingested by `dlt` must be prefixed `bronze_` (e.g., `bronze.bronze_orders`). Never rename or clean columns in Bronze; let `dlt` preserve raw values.
- **Silver (`silver` schema)**: Cleaned, typed, deduplicated `dbt` models must be prefixed `slv_` (e.g., `slv_orders.sql`). Always handle `'-'` placeholders with `NULLIF(NULLIF(TRIM(col), '-'), '')`.
- **Gold (`gold` schema)**: Star Schema `dbt` models must be prefixed `dim_` (dimensions) or `fct_` (facts) (e.g., `dim_products.sql`, `fct_sales.sql`).

## 3. Mandatory Commenting Standard
Every new or modified `.py`, `.sql`, and `.yml` file MUST include:
1. **Top-of-File Header Comment**: File name, Purpose, Layer (`Bronze` / `Silver` / `Gold` / `Orchestration`), and How to Extend.
2. **Section/Block Comments**: Concise comments above every function, Dagster asset/check/job block, and SQL CTE (`-- 1. ...`, `-- 2. ...`).
3. **Keep Docs Fresh**: Whenever you modify code or SQL, update or remove related comments and `schema.yml` descriptions so they never go stale.

## 4. Mandatory Data Quality Tests
- Every `dbt` model in `silver/` and `gold/` MUST have an entry in its folder's `schema.yml` with at least `not_null` and `unique` (or `relationships`) tests.
- Use `assert_matches_regex` with `severity: warn` on `bronze` sources in `transformation/models/bronze/sources.yml` when validating raw Excel/CSV formats.

## 5. Where to Make Changes
- **New Excel/CSV table**: Add an entry to `ingestion/configs/<domain>.yml` with `name`, `file`, and `sheet_name` (matching the Excel tab name). Do NOT edit `orchestration/definitions.py`.
- **New API or SQL DB engine**: Add a reusable engine in `ingestion/engines/` (e.g., `api_loader.py`, `sql_loader.py`), wire its asset factory in `orchestration/assets/bronze_ingestion.py`, and configure tables via YAML in `ingestion/configs/`.
- **New Silver/Gold model**: Add `.sql` + `schema.yml` entry in `transformation/models/silver/` or `transformation/models/gold/`.

## 6. Commands to Run After Editing
- **All-in-one standards check (Ruff + SQLFluff + dbt parse + Dagster validate):**
  `docker compose exec dagster-webserver python scripts/validate_standards.py`
- **Python lint only:**
  `docker compose exec dagster-webserver ruff check ingestion orchestration scripts`
- **SQL lint (single changed model):**
  `docker compose exec dagster-webserver sqlfluff lint transformation/models/<changed_file>.sql`
- **Build & test a single changed dbt model:**
  `docker compose exec dagster-webserver dbt build --project-dir transformation --profiles-dir transformation --select <model_name>`
- **Dagster definitions check only:**
  `docker compose exec dagster-webserver dagster definitions validate -f orchestration/definitions.py`

## 7. Hard Rules (Never Break)
- Never read or commit `.env`, `.env.*`, `**/secrets.toml`, `*.pem`, `*.key`, or real passwords.
- Never run against production Postgres; test locally against Docker Postgres.
- Never run `DROP TABLE`, `TRUNCATE`, `WHERE`-less `DELETE`, or `--full-refresh` without asking.
- Always work on a short-lived feature branch (`feat/...`); never push directly to `main`.
