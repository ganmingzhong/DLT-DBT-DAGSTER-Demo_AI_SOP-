-- =============================================================================
-- File: transformation/models/gold/fct_sales.sql
-- Purpose: Order-line Sales Fact table (Star Schema) with calculated profit
--          margin percentage for BI dashboards.
-- Layer:   Gold (`gold` schema)
-- =============================================================================

WITH orders AS (
    -- 1. Read cleaned Silver order lines
    SELECT
        order_id,
        product_id,
        customer_id,
        order_date,
        quantity,
        sales,
        cost_of_sale,
        discount,
        gross_profit,
        freight
    FROM {{ ref('slv_orders') }}
)

SELECT
    order_id,
    product_id,
    customer_id,
    order_date,
    quantity,
    sales,
    cost_of_sale,
    discount,
    gross_profit,
    freight,
    CASE
        WHEN sales IS NOT NULL AND sales > 0
            THEN ROUND((gross_profit / sales) * 100, 2)
        ELSE 0
    END AS profit_margin_pct
FROM orders
