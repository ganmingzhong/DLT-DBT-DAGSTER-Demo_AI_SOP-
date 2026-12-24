-- =============================================================================
-- File: transformation/models/silver/slv_products.sql
-- Purpose: Cleans products from `brz.bronze_products` and enriches them with
--          standardized category names from `slv_categories`.
-- Layer:   Silver (`silver` schema)
-- How to Extend: Join additional product attributes (e.g., supplier) here.
-- =============================================================================

WITH source_products AS (
    -- 1. Read raw Bronze products
    SELECT *
    FROM {{ source('bronze', 'bronze_products') }}
),

categories AS (
    -- 2. Reference Silver categories for enrichment
    SELECT
        category_id,
        category_name,
        category_description
    FROM {{ ref('slv_categories') }}
),

cleaned AS (
    -- 3. Cast via ::TEXT before TRIM and enrich with category info
    SELECT DISTINCT
        NULLIF(NULLIF(TRIM(p.product_id::TEXT), '-'), '')::NUMERIC::INTEGER AS product_id,
        NULLIF(NULLIF(TRIM(p.category_id::TEXT), '-'), '')::NUMERIC::INTEGER AS category_id,
        TRIM(p.product_name::TEXT) AS product_name,
        NULLIF(NULLIF(TRIM(p.supplier_id::TEXT), '-'), '')::NUMERIC::INTEGER AS supplier_id,
        c.category_name,
        c.category_description
    FROM source_products AS p
    LEFT JOIN categories AS c
        ON NULLIF(NULLIF(TRIM(p.category_id::TEXT), '-'), '')::NUMERIC::INTEGER = c.category_id
    WHERE NULLIF(NULLIF(TRIM(p.product_id::TEXT), '-'), '') IS NOT NULL
)

SELECT
    product_id,
    category_id,
    product_name,
    supplier_id,
    category_name,
    category_description
FROM cleaned
