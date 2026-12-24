# 10-Minute Live Client Demo Script (`dlt` + `dbt` + `Dagster` + `Docker`)

## Pre-Demo Checklist
- `More Data.xlsx` (`Categories`, `Products` tabs) and `Sales Data.xlsx` (`Orders` tab) are in `../External_Data/incoming/`.
- `docker compose up -d` is running and `http://localhost:3000` is open.

---

## Moment 1: 1-Command Startup ("Zero Server Setup")
- **Show**: `docker-compose.yml` and run `docker compose ps`.
- **Message**: *"No Visual Studio SSDT, no SSISDB, no Windows Excel ACE driver headaches—one command brings up PostgreSQL, Dagster UI, and the full pipeline identically on any laptop or server."*

## Moment 2: End-to-End Live Onboarding (Add `Suppliers` across Bronze → Silver → Gold)
- **Show**: `ingestion/configs/retail_files.yml` (currently mapping `Categories`, `Products`, and `Sales Data`).
- **Action (Live)**:
  1. **Bronze (`dlt`)** — Append this block to `ingestion/configs/retail_files.yml`:
     ```yaml
       # --- Suppliers (Added Live During Demo from More Data.xlsx -> Suppliers tab) ---
       - name: bronze_suppliers
         file: More Data.xlsx
         sheet_name: Suppliers
         write_disposition: replace
         description: Raw supplier master from More Data.xlsx (Suppliers tab).
     ```
  2. **Bronze (`dbt` source)** — Append under `tables:` in `transformation/models/bronze/sources.yml`:
     ```yaml
           - name: bronze_suppliers
             description: Raw Suppliers tab from More Data.xlsx.
     ```
  3. **Silver (`dbt`)** — Create `transformation/models/silver/slv_suppliers.sql`:
     ```sql
     -- Simple Silver model selecting key Supplier columns
     SELECT DISTINCT
         NULLIF(NULLIF(TRIM(supplier_id::TEXT), '-'), '')::NUMERIC::INTEGER AS supplier_id,
         TRIM(supplier::TEXT) AS supplier_name,
         TRIM(supplier_country::TEXT) AS supplier_country
     FROM {{ source('bronze', 'bronze_suppliers') }}
     WHERE NULLIF(NULLIF(TRIM(supplier_id::TEXT), '-'), '') IS NOT NULL
     ```
  4. **Gold (`dbt`)** — Create `transformation/models/gold/dim_suppliers.sql`:
     ```sql
     -- Simple Gold Supplier dimension
     SELECT
         supplier_id,
         supplier_name,
         supplier_country
     FROM {{ ref('slv_suppliers') }}
     ```
  5. **See It Live in Dagster (`http://localhost:3000`)**:
     - Click **Reload Definitions** → **`bronze/bronze_suppliers`** (+ its blocking `not_empty` check) → **`slv_suppliers`** (`silver` group) → **`dim_suppliers`** (`gold` group) appear automatically!
     - Materialize the new branch to populate PostgreSQL.
  6. **See It Live in dbt Docs (`http://localhost:8080`)**:
     - Run `docker compose restart dbt-docs` and refresh `http://localhost:8080` to show `bronze_suppliers → slv_suppliers → dim_suppliers` in the dbt lineage graph.
- **Message**: *"Adding a brand-new Excel tab all the way to Gold takes ~5 lines of YAML and ~10 lines of plain SQL—zero Python orchestration code."*
- **Post-Demo Reset**: Run `.\scripts\reset_demo.ps1` after the presentation to remove `bronze_suppliers`, `slv_suppliers.sql`, and `dim_suppliers.sql`, restore the baseline YAMLs, and reset PostgreSQL/Dagster/dbt-docs cleanly.

## Moment 3: Bronze Layer Data Quality Check (`assert_matches_regex`)
- **Show**: `transformation/models/bronze/sources.yml` (`bronze_orders` regex rules on `order_id`, and `longitude_latitude` with `severity: warn`) and `transformation/tests/generic/assert_matches_regex.sql`.
- **Action**: Materialize **`slv_orders`** (or **`bronze/bronze_orders` → `slv_orders`**) in Dagster UI (`http://localhost:3000`).
- **What to Highlight**:
  - `bronze.bronze_orders` lands all raw rows without crashing (including dirty values like `"-"` in `order_id` and `"hu"` / `"-"` in `longitude_latitude`).
  - `assert_matches_regex` runs automatically against `bronze.bronze_orders` and flags malformed values (`"-"`, `"hu"`) with **`WARN`** in the Dagster run logs / asset observations—alerting the team without breaking the pipeline.
- **Message**: *"Instead of a single bad cell crashing an entire nightly SSIS job, raw data lands safely in Bronze and reusable YAML regex checks automatically flag format anomalies as warnings."*

## Moment 4: Orchestrator Superpowers Beyond SQL Agent / Cron
1. **Live Schedule & Timezone**: Edit `cron_schedule` in `orchestration/jobs.py` (`Asia/Kuala_Lumpur`), click **Reload Definitions**, and show **Next Tick** update live.
2. **Blocking Empty-File Gate & Fault Isolation**: Swap an incoming file with an empty header-only file → `not_empty` (`blocking=True`) halts `slv_orders` / `fct_sales` while `dim_products` still succeeds! Restore the file and click **Re-execute from Failure**.
3. **Event-Driven File Sensor**: Toggle `incoming_files_sensor` on and drop/update a file in `../Source/` to trigger an automatic run.

## Moment 5: 30-Second AI Prompt Demo
- **Action**: Copy `prompts/03_add_medallion_dbt_model.md`, ask an AI assistant to generate a Gold KPI model, then run:
  ```powershell
  docker compose exec dagster-webserver python scripts/validate_standards.py
  ```
- **Message**: *"Every collaborator prompting AI gets consistent naming, header comments, and automated tests—enforced before merge."*
