-- =============================================================================
-- File: transformation/models/silver/slv_categories.sql
-- Purpose: Cleans and standardizes product categories from `brz.bronze_categories`.
-- Layer:   Silver (`silver` schema)
-- How to Extend: Add new derived category attributes in the `cleaned` CTE.
-- =============================================================================

WITH source_data AS (
    -- 1. Read raw Bronze table loaded by dlt
    SELECT *
    FROM {{ source('bronze', 'bronze_categories') }}
),

cleaned AS (
    -- 2. Cast via ::TEXT before TRIM so it works regardless of dlt's inferred column types
    SELECT DISTINCT
        NULLIF(NULLIF(TRIM(cat_id::TEXT), '-'), '')::NUMERIC::INTEGER AS category_id,
        TRIM(category_name::TEXT) AS category_name,
        TRIM(description::TEXT) AS category_description,
        NULLIF(NULLIF(TRIM(last_update::TEXT), '-'), '')::NUMERIC::INTEGER AS last_update_seq
    FROM source_data
    WHERE NULLIF(NULLIF(TRIM(cat_id::TEXT), '-'), '') IS NOT NULL
)

SELECT
    category_id,
    category_name,
    category_description,
    last_update_seq
FROM cleaned
