# ==============================================================================
# File: Dockerfile
# Purpose: Container image for dagster-webserver and dagster-daemon, bundling
#          Python 3.11, dlt, dbt-postgres, Dagster, and Excel/CSV libraries.
# ==============================================================================

FROM python:3.11-slim

# --- System Dependencies (PostgreSQL client libs + Git for dbt) ---
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# --- Working Directory & Environment ---
WORKDIR /opt/dagster/app
ENV DAGSTER_HOME=/opt/dagster/app \
    PYTHONPATH=/opt/dagster/app \
    PYTHONUNBUFFERED=1

# --- Install Python Dependencies ---
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# --- Copy Application Code (overridden by live volume mount in dev) ---
COPY . .

EXPOSE 3000
