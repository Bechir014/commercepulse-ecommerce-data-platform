# Power BI guide

See [`powerbi/README.md`](../powerbi/README.md) for connection, relationships, recommended pages,
and DAX. Use a read-only PostgreSQL user outside local development. Import mode is recommended.
Refresh only after `monitoring.pipeline_runs.status` reports success. Do not enable bidirectional
relationships between multiple facts: this can duplicate item and payment values.

