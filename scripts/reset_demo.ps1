# ==============================================================================
# File: scripts/reset_demo.ps1
# Purpose: Presenter utility to reset the demo environment cleanly after a
#          client presentation:
#            1. Restores baseline YAML configs (`retail_files.yml`, `sources.yml`,
#               `silver/schema.yml`, `gold/schema.yml`).
#            2. Deletes live-added Suppliers demo models (`slv_suppliers.sql`,
#               `dim_suppliers.sql`) even if Git is not initialized.
#            3. If inside a Git repo, reverts any other demo edits in
#               `orchestration/jobs.py` and `transformation/models/`.
#            4. Wipes PostgreSQL/Dagster Docker volumes and restarts the stack.
# Layer:   Ops / Presenter Utility (Separate from Core ETL Stack)
# Usage:   .\scripts\reset_demo.ps1
# ==============================================================================

Write-Host ">>> 1. Restoring baseline YAML configs (removing demo Suppliers config)..." -ForegroundColor Cyan
Copy-Item -Path "scripts/baseline/retail_files.yml" -Destination "ingestion/configs/retail_files.yml" -Force
Copy-Item -Path "scripts/baseline/sources.yml" -Destination "transformation/models/bronze/sources.yml" -Force
Copy-Item -Path "scripts/baseline/silver_schema.yml" -Destination "transformation/models/silver/schema.yml" -Force
Copy-Item -Path "scripts/baseline/gold_schema.yml" -Destination "transformation/models/gold/schema.yml" -Force

Write-Host ">>> 2. Removing live-added Suppliers demo SQL models (if present)..." -ForegroundColor Cyan
Remove-Item -Path "transformation/models/silver/slv_suppliers.sql" -Force -ErrorAction SilentlyContinue
Remove-Item -Path "transformation/models/gold/dim_suppliers.sql" -Force -ErrorAction SilentlyContinue

# --- Optional: Clean up any other Git-tracked edits or untracked AI demo models ---
$isGitRepo = (git rev-parse --is-inside-work-tree 2>$null)
if ($isGitRepo -eq "true") {
    Write-Host ">>> 3. Cleaning up any extra demo edits via Git..." -ForegroundColor Cyan
    git checkout -- orchestration/jobs.py transformation/models/ 2>$null
    git clean -fd transformation/models/ 2>$null
}

Write-Host ">>> 4. Stopping containers and wiping PostgreSQL & Dagster demo volumes..." -ForegroundColor Yellow
docker compose down -v

Write-Host ">>> 5. Starting fresh stack (Postgres + Dagster + dbt-docs)..." -ForegroundColor Cyan
docker compose up -d

Write-Host ">>> Done! Stack is reset to the 3 baseline tables (categories, products, orders)." -ForegroundColor Green
Write-Host "    Dagster UI: http://localhost:3000 | dbt Docs: http://localhost:8080"
