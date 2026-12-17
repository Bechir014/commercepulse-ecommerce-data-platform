# Pipeline operations

`commercepulse_pipeline(mode="synthetic", full_refresh=False)` performs these ordered steps:

1. Validate all nine source contracts (and generate fixtures only in synthetic mode).
2. Ingest raw tables and write `raw.ingestion_logs`.
3. Verify every raw dataset has rows.
4. Build staging, intermediate, and mart layers with dbt.
5. Run dbt generic and singular quality tests.
6. Export a warehouse-sourced KPI snapshot.
7. train RFM/K-Means and replace `analytics.customer_segments`.
8. Record a successful execution in `monitoring.pipeline_runs`.

Prefect runs ephemerally and needs no server. Tasks use bounded timeouts; ingestion and dbt build
tasks retry transient failures. A failed task stops downstream work, so a success report cannot be
written for a partial run. Normal mode uses repeatable table replacement; `-FullRefresh` also tells
dbt to rebuild incremental models if they are introduced later.

