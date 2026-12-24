-- =============================================================================
-- File: transformation/models/silver/slv_orders.sql
-- Purpose: Cleans `brz.bronze_orders` by converting '-' placeholders to NULL,
--          filtering non-order rows, casting numeric/date types, and
--          deduplicating by (order_id, product_id).
-- Layer:   Silver (`silver` schema)
-- =============================================================================

WITH source_orders AS (
    -- 1. Read raw Bronze orders (preserves dirty '-' values safely)
    SELECT *
    FROM {{ source('bronze', 'bronze_orders') }}
),

cleaned AS (
    -- 2. Cast via ::TEXT before TRIM so it works whether dlt typed columns as TEXT, NUMERIC, or TIMESTAMPTZ
    SELECT
        NULLIF(NULLIF(TRIM(order_id::TEXT), '-'), '')::NUMERIC::INTEGER AS order_id,
        NULLIF(NULLIF(TRIM(product_id::TEXT), '-'), '')::NUMERIC::INTEGER AS product_id,
        NULLIF(NULLIF(TRIM(customer_id::TEXT), '-'), '')::NUMERIC::INTEGER AS customer_id,
        NULLIF(NULLIF(TRIM(employee_id::TEXT), '-'), '')::NUMERIC::INTEGER AS employee_id,
        NULLIF(NULLIF(TRIM(shipper_id::TEXT), '-'), '')::NUMERIC::INTEGER AS shipper_id,
        NULLIF(NULLIF(TRIM(order_date::TEXT), '-'), '')::DATE AS order_date,
        NULLIF(NULLIF(TRIM(last_update::TEXT), '-'), '')::DATE AS last_update,
        TRIM(customer::TEXT) AS customer_name,
        TRIM(contact_name::TEXT) AS contact_name,
        TRIM(address::TEXT) AS address,
        TRIM(city::TEXT) AS city,
        NULLIF(TRIM(postal_code::TEXT), '') AS postal_code,
        TRIM(country::TEXT) AS country,
        TRIM(country_code::TEXT) AS country_code,
        NULLIF(NULLIF(TRIM(phone::TEXT), '-'), '') AS phone,
        NULLIF(NULLIF(TRIM(quantity::TEXT), '-'), '')::NUMERIC::INTEGER AS quantity,
        NULLIF(NULLIF(TRIM(sales::TEXT), '-'), '')::NUMERIC(18, 4) AS sales,
        NULLIF(NULLIF(TRIM(cost_of_sale::TEXT), '-'), '')::NUMERIC(18, 4) AS cost_of_sale,
        NULLIF(NULLIF(TRIM(discount::TEXT), '-'), '')::NUMERIC(18, 4) AS discount,
        NULLIF(NULLIF(TRIM(gross_profit::TEXT), '-'), '')::NUMERIC(18, 4) AS gross_profit,
        NULLIF(NULLIF(TRIM(freight::TEXT), '-'), '')::NUMERIC(18, 4) AS freight
    FROM source_orders
    WHERE
        NULLIF(NULLIF(TRIM(order_id::TEXT), '-'), '') IS NOT NULL
        AND NULLIF(NULLIF(TRIM(product_id::TEXT), '-'), '') IS NOT NULL
),

deduplicated AS (
    -- 3. Keep the latest record per (order_id, product_id)
    SELECT
        *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id, product_id
            ORDER BY last_update DESC NULLS LAST
        ) AS row_num
    FROM cleaned
)

SELECT
    order_id,
    product_id,
    customer_id,
    employee_id,
    shipper_id,
    order_date,
    last_update,
    customer_name,
    contact_name,
    address,
    city,
    postal_code,
    country,
    country_code,
    phone,
    quantity,
    sales,
    cost_of_sale,
    discount,
    gross_profit,
    freight
FROM deduplicated
WHERE row_num = 1
