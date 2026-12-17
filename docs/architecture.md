# Architecture

```mermaid
flowchart LR
  A[Olist CSV or labelled synthetic CSV] --> B[Python contract validation]
  B --> C[(PostgreSQL raw schema)]
  C --> D[dbt staging views]
  D --> E[dbt intermediate models]
  E --> F[(Analytics star schema and KPI views)]
  F --> G[Prefect local flow]
  F --> H[RFM + K-Means]
  H --> F
  F --> I[FastAPI read-only API]
  I --> J[Streamlit dashboard]
  F --> K[Power BI]
```

PostgreSQL is the only container required. Python services run in the local Python 3.11 virtual
environment, keeping the normal development footprint appropriate for an 8 GB workstation.
Raw loads replace a source table inside a transaction, making reruns repeatable. Each row records
its execution ID, ingestion timestamp, and `real` or `synthetic` provenance.

Fact tables never join to one another to calculate revenue. Item, payment, and review facts are
first aggregated independently to the order grain, preventing multiplicative joins.

