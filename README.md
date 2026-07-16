# Project 01 — GCP Warehouse Modernization

## The situation

A legacy analytical warehouse has grown into several overlapping pipelines. The same business metric is calculated in multiple places, migration work is happening in parallel, and no one wants to be the person who turns off the old system too early.

I built this project to demonstrate how I would move a Snowflake-style warehouse to a GCP-native platform without treating the migration as a blind table copy.

The core idea is simple:

> Move one domain at a time, run both paths in parallel, reconcile business-level results, and retire the legacy path only when the evidence is strong enough.

## What this project includes

- A Python migration runner that normalizes legacy records
- BigQuery DDL and incremental `MERGE` patterns
- dbt staging, dimensional, and fact models
- Airflow orchestration with retries, SLAs, quality gates, and cutover checks
- ClickHouse DDL for low-latency event exploration
- Terraform examples for the GCP foundation
- Dual-run reconciliation logic with row, key, and metric comparisons
- Tests for clean cutover and mismatch detection

## Architecture

```mermaid
flowchart LR
    LEGACY[Legacy warehouse / Snowflake] --> EXTRACT[Incremental extract]
    API[Third-party SaaS APIs] --> LAND[Cloud Storage landing]
    EXTRACT --> LAND
    LAND --> NORMALIZE[Python / Dataflow normalization]
    NORMALIZE --> BQRAW[BigQuery raw]
    BQRAW --> DBT[dbt transformations]
    DBT --> BQCURATED[BigQuery curated marts]
    BQCURATED --> CH[ClickHouse serving]
    LEGACY --> RECON[Dual-run reconciliation]
    BQCURATED --> RECON
    RECON --> CUTOVER{Quality gates pass?}
    CUTOVER -->|Yes| RETIRE[Retire shadow pipeline]
    CUTOVER -->|No| INVESTIGATE[Keep dual-run and investigate]
```

## Why I made these choices

### BigQuery becomes the analytical source of truth

The target is not a one-for-one copy of Snowflake. The models are reorganized around clear grains, partitioning, clustering, and incremental processing so the new platform is easier to operate and cheaper to query.

### ClickHouse is a serving layer, not another source of truth

ClickHouse is useful where product or operations teams need fast interactive queries over recent event data. BigQuery remains authoritative, and the ClickHouse copy can be rebuilt.

### Airflow coordinates; it does not hide business logic

The DAG calls versioned Python and dbt commands. Reconciliation rules stay testable outside the scheduler.

### Cutover is evidence-based

The cutover gate checks:

- Row-count variance
- Missing and unexpected business keys
- Revenue/control-total variance
- Duplicate-key rate
- Freshness
- dbt test results

A green pipeline run alone is not enough.

## Local demo

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

python -m htb_modernization.cli \
  --legacy sample_data/legacy_activity.csv \
  --target output/canonical_activity.csv \
  --report output/reconciliation_report.json

pytest -q
```

The sample data intentionally contains one duplicate legacy record. The migration runner applies deterministic deduplication and records the decision in the report.

## Production trade-offs

| Decision | Why | Trade-off |
|---|---|---|
| Domain-by-domain migration | Limits blast radius and creates faster feedback | Temporary dual-running cost |
| BigQuery `MERGE` for curated tables | Safe incremental updates and late-arriving corrections | Must control scanned partitions |
| Immutable raw landing | Enables replay and auditability | Additional storage |
| ClickHouse as rebuildable serving copy | Fast interactive workloads without splitting ownership | Requires replication monitoring |
| Metric reconciliation before cutover | Protects business trust | Slower than a lift-and-shift |

## Repository map

```text
src/htb_modernization/       migration and reconciliation logic
airflow/dags/                Cloud Composer DAG
dbt/                         transformation models and tests
sql/bigquery/                target DDL and MERGE examples
sql/clickhouse/              analytical serving DDL
infra/terraform/             GCP foundation
sample_data/                 synthetic records
tests/                       local correctness checks
```
