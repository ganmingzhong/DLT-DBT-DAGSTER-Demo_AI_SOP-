-- =============================================================================
-- File: transformation/models/gold/dim_products.sql
-- Purpose: Business-ready Product dimension (Star Schema) combining product
--          and category attributes.
-- Layer:   Gold (`gold` schema)
-- =============================================================================

WITH products AS (
    -- 1. Read cleaned Silver products
    SELECT
        product_id,
        product_name,
        category_id,
        category_name,
        category_description,
        supplier_id
    FROM {{ ref('slv_products') }}
)

SELECT
    product_id,
    product_name,
    category_id,
    category_name,
    category_description,
    supplier_id
FROM products
