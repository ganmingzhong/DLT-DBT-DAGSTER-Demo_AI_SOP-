---
marp: true
theme: default
paginate: true
---

# Modernizing Your Data Pipeline
### Faster, AI-Ready, Zero License Lock-In (`dlt` + `dbt` + `Dagster` + `Docker`)

---

## Slide 2: The Pain Today
- Brittle legacy ETL packages (e.g., `.dtsx` XML in SSIS)
- High USD per-seat / enterprise licensing
- Slow change requests & Windows/driver lock-in
- Zero AI coding assistant support (LLMs cannot reliably edit GUI XML)

---

## Slide 3: ETL Landscape Comparison
| Capability | Legacy ETL (SSIS / Talend / Informatica) | `dlt + dbt + Dagster + Docker` |
| :--- | :--- | :--- |
| **Licensing** | High USD / Enterprise tiers | **100% Open-Source Core** |
| **AI Coding Support** | Poor (opaque XML/GUI) | **Native (Python + SQL + YAML)** |
| **Dirty Data & Schema Drift** | Crashes / manual remapping | **Auto schema evolution + SQL cleaning** |
| **Portability** | Windows / vendor server | **Any laptop, on-prem, or cloud** |

---

## Slide 4: Why This Stack Wins (5 Pillars)
1. **Zero USD per-seat tax**
2. **AI-Ready from day one**
3. **Resilient to dirty Excel/CSV data & schema drift**
4. **Built-in Git version control & automated data tests**
5. **1-command Docker portability**

---

## Slide 5: Meet `dlt` (Data Load Tool)
```yaml
# ingestion/configs/retail_files.yml
tables:
  - name: bronze_orders
    file: Sales Data.xlsx
    sheet_name: Orders
```
- Reads Excel/CSV (or APIs/SQL DBs) into PostgreSQL `brz` schema with automatic column normalization and schema evolution.

---

## Slide 6: Meet `dbt` (Data Build Tool)
```sql
-- transformation/models/gold/fct_sales.sql
SELECT order_id, product_id, customer_id, sales, gross_profit,
       ROUND((gross_profit / NULLIF(sales, 0)) * 100, 2) AS profit_margin_pct
FROM {{ ref('slv_orders') }}
```
- Plain SQL `SELECT` + YAML data quality tests (`unique`, `not_null`, `relationships`).

---

## Slide 7: Meet `Dagster` (Orchestrator)
- Visual `brz → silver → gold` asset lineage in your browser (`http://localhost:3000`).
- Blocking quality gates (`not_empty`), file sensors, schedules (`Asia/Kuala_Lumpur`), and **Re-execute from Failure**.

---

## Slide 8: Architecture & Responsibility Split
- **Our Team**: Core Docker, PostgreSQL (`brz`, `silver`, `gold`), `dlt` engines, Dagster auto-discovery, and quality guardrails.
- **Your Team**: 4-line YAML entries for new Excel tabs, plain SQL `SELECT` models, and AI-assisted extensions.

---

## Slide 9: AI-Powered Development with Guardrails
- `AGENTS.md` + `.cursorrules` + `prompts/` templates + `validate_standards.py` ensure every collaborator's AI-generated code follows the exact same standard.
- **Why `dlt` over Airbyte?** Lightweight Python library inside the same container—zero extra JVM/Kubernetes overhead.

---

## Slide 10: Live Demo Agenda
1. 1-Command Docker Startup (`docker compose up -d`)
2. No-Code YAML Excel Onboarding (`More Data.xlsx`, `Sales Data.xlsx`)
3. Dirty Data Resilience & `assert_matches_regex` Typo Detection
4. Blocking Empty-File Gate & Re-Execute from Failure
5. Event-Driven File Sensor & Live Schedule Edit
6. 30-Second AI Prompt Demo + `validate_standards.py`

---

## Slide 11: "Wait—Isn't Code-Based ETL Harder?"
- **4-line YAML** for new Excel sheets
- **Plain SQL `SELECT`** for business logic
- **Visual Dagster UI** for monitoring, lineage, and 1-click re-runs

---

## Slide 12: Low-Risk Adoption Roadmap
1. **Weeks 1–2**: Pilot 1–2 high-pain Excel/SSIS pipelines in Docker
2. **Weeks 3–4**: Co-build Silver/Gold Star Schema + AI prompt templates
3. **Week 5+**: Handover & scale with your team
