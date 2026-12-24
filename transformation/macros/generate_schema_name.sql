-- =============================================================================
-- File: transformation/macros/generate_schema_name.sql
-- Purpose: Ensures dbt writes models directly into `silver` and `gold` schemas
--          instead of prefixing with the default profile schema (`silver_gold`).
-- Layer:   Transformation (dbt Macro)
-- =============================================================================

{% macro generate_schema_name(custom_schema_name, node) -%}
    {%- if custom_schema_name is none -%}
        {{ target.schema }}
    {%- else -%}
        {{ custom_schema_name | trim }}
    {%- endif -%}
{%- endmacro %}
