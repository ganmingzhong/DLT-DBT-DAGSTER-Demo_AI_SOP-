-- =============================================================================
-- File: transformation/tests/generic/assert_matches_regex.sql
-- Purpose: Universal reusable dbt generic test to catch Excel typos, stray
--          drag-down numbers (e.g., 1461 in dates), or placeholder strings ('-').
-- Layer:   Data Quality (dbt Generic Test)
-- Usage in schema.yml:
--   tests:
--     - assert_matches_regex:
--         pattern: '^[0-9]+$'
--         config:
--           severity: warn
-- =============================================================================

{% test assert_matches_regex(model, column_name, pattern) %}

-- Return any non-null rows whose string representation does not match `pattern`
SELECT
    {{ column_name }} AS invalid_value
FROM {{ model }}
WHERE {{ column_name }} IS NOT NULL
  AND CAST({{ column_name }} AS TEXT) !~ '{{ pattern }}'

{% endtest %}
