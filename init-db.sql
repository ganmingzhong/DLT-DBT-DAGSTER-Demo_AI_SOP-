-- =============================================================================
-- File: init-db.sql
-- Purpose: Initializes PostgreSQL databases and Medallion schemas on first
--          container startup.
-- Layer:   Infrastructure (PostgreSQL 16)
-- =============================================================================

-- --- 1. Create Dagster Metadata Database ---
CREATE DATABASE dagster_meta;

-- --- 2. Create Medallion Schemas inside the Warehouse Database ---
\c warehouse;

CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;
