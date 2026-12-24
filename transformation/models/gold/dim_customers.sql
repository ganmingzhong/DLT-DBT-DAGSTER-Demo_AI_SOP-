-- =============================================================================
-- File: transformation/models/gold/dim_customers.sql
-- Purpose: Deduplicated Customer & Geography dimension (Star Schema).
-- Layer:   Gold (`gold` schema)
-- =============================================================================

WITH orders AS (
    -- 1. Read cleaned Silver orders
    SELECT
        customer_id,
        customer_name,
        contact_name,
        address,
        city,
        postal_code,
        country,
        country_code,
        phone,
        last_update
    FROM {{ ref('slv_orders') }}
),

ranked_customers AS (
    -- 2. Keep the most recent profile per customer_id
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY customer_id
            ORDER BY last_update DESC NULLS LAST
        ) AS row_num
    FROM orders
)

SELECT
    customer_id,
    customer_name,
    contact_name,
    address,
    city,
    postal_code,
    country,
    country_code,
    phone
FROM ranked_customers
WHERE row_num = 1
