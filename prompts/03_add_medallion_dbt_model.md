# Prompt Template 03: Add a Medallion `dbt` Model (Silver or Gold)

Copy and paste this prompt to your AI assistant, replacing `<PLACEHOLDERS>`:

```text
Follow AGENTS.md. Create a new <silver|gold> dbt model:
- File: `transformation/models/<silver|gold>/<slv_NAME|dim_NAME|fct_NAME>.sql`
- Include the standard top-of-file SQL header comment and numbered CTE comments (`-- 1. ...`).
- Read from `{{ source('brz', '...') }}` (if Silver) or `{{ ref('slv_...') }}` (if Gold).
- Safely handle `'-'` placeholders with `NULLIF(NULLIF(TRIM(col), '-'), '')` if reading from Bronze.
- Add model documentation and `unique` / `not_null` / `relationships` tests in `transformation/models/<silver|gold>/schema.yml`.
```
