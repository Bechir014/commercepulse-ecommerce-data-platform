# CommercePulse

CommercePulse is a production-oriented local data engineering and AI analytics platform for the
Brazilian Olist e-commerce dataset. It demonstrates contract-driven ingestion, a dimensional
warehouse, tested dbt transformations, workflow orchestration, customer segmentation, a read-only
API, an interactive dashboard, and Power BI-ready models.

## Business problem and objectives

Commerce teams need one trustworthy definition of sales, customers, products, delivery, payments,
and satisfaction. CommercePulse centralizes operational CSV data and explicitly separates order,
item, payment, and review grains so that business reports do not double-count revenue. It supports
sales trends, delivery performance, product performance, repeat behavior, and interpretable RFM
segments while retaining dataset provenance.

## Architecture

```mermaid
flowchart LR
  CSV[Olist or synthetic CSV] --> ING[Python ingestion]
  ING --> RAW[(PostgreSQL RAW)]
  RAW --> DBT[dbt staging + intermediate]
  DBT --> DW[(Star schema + KPI views)]
  DW --> ML[RFM / K-Means]
  ML --> DW
  PF[Prefect 3] -. orchestrates .-> ING
  PF -. orchestrates .-> DBT
  PF -. orchestrates .-> ML
  DW --> API[FastAPI]
  API --> ST[Streamlit]
  DW --> PBI[Power BI]
```

Detailed design: [architecture](docs/architecture.md), [data dictionary](docs/data_dictionary.md),
[metric definitions](docs/business_metrics.md), and [pipeline operations](docs/pipeline_documentation.md).

## Technology

Python 3.11, Pandas, NumPy, SQLAlchemy 2, PostgreSQL 16, dbt Core/dbt-postgres, Prefect 3,
scikit-learn, FastAPI, Pydantic, Streamlit, Plotly, Docker Compose, Pytest, and Ruff.

## Windows 11 quick start

Prerequisites: VS Code, Python 3.11, Docker Desktop with Linux containers, and PowerShell.

```powershell
cd commercepulse
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\setup.ps1
notepad .env
.\scripts\start.ps1
.\scripts\run_pipeline.ps1 -Mode synthetic
```

The setup script creates `.venv`, installs the package and development tools, and copies
`.env.example` only when `.env` is absent. Change the local password before use. Docker data is
persistent; `scripts/stop.ps1` stops services without deleting the volume.

## Dataset installation

The real source is the [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/olistbr/brazilian-ecommerce),
which is anonymized and published under **CC BY-NC-SA 4.0**. Comply with attribution,
non-commercial, and share-alike requirements; review the current Kaggle data card before
redistribution. This repository does not redistribute the real CSV files.

Download through the Kaggle website, extract the nine CSV files, and put them directly in:

```text
data/raw/olist/
```

Then run:

```powershell
.\scripts\run_pipeline.ps1 -Mode real -FullRefresh
```

When real data is absent, synthetic mode writes deterministic fixtures to `data/sample/olist/` and
adds `SYNTHETIC_DATA.txt`. Every ingested row also contains `_source_mode`. Never combine modes in a
report; each run atomically replaces each raw table.

## Running individual components

```powershell
# Generate fixtures and ingest only
.\.venv\Scripts\commercepulse.exe generate-sample
.\.venv\Scripts\commercepulse.exe ingest --mode synthetic

# dbt manual execution
.\.venv\Scripts\dbt.exe debug --project-dir dbt --profiles-dir dbt
.\.venv\Scripts\dbt.exe build --project-dir dbt --profiles-dir dbt

# Full Prefect pipeline (no Prefect server required)
.\scripts\run_pipeline.ps1 -Mode synthetic -FullRefresh

# API and OpenAPI/Swagger at http://localhost:8000/docs
.\.venv\Scripts\uvicorn.exe apps.api.main:app --reload --port 8000

# In another terminal: dashboard at http://localhost:8501
.\.venv\Scripts\streamlit.exe run apps/dashboard/Home.py

# Optional Prefect UI; configure a local server only if desired
.\.venv\Scripts\prefect.exe server start

# Optional pgAdmin profile at http://localhost:5050
docker compose --profile tools up -d
```

The API exposes `/health`, KPI overview, monthly/category sales, customer segments, top products,
delivery performance, review summary, monitoring endpoints, and Swagger documentation. List
endpoints enforce bounded pagination. The dashboard contains Executive, Sales, Customer, Product,
Delivery, Satisfaction, and Platform Monitoring pages.

## Power BI

Connect the PostgreSQL connector to `localhost:15432`, database `commercepulse`, and import relations
from `analytics`. Apply `powerbi/views.sql` after the pipeline if friendly aliases are wanted.
Relationships, measures, visuals, and security advice are documented in [the Power BI guide](powerbi/README.md).
No `.pbix` is claimed or included.

## Tests and quality

```powershell
.\scripts\run_tests.ps1
$env:CP_RUN_INTEGRATION = "1"
.\.venv\Scripts\pytest.exe -m integration
.\.venv\Scripts\dbt.exe test --project-dir dbt --profiles-dir dbt
```

Unit/API tests run without PostgreSQL. Integration tests are opt-in and require the Compose database.
GitHub Actions runs Ruff and the non-integration suite on Windows. Ingestion logs, dbt tests, and the
monitoring dashboard expose operational status without logging credentials.

## Security and privacy

Credentials come only from `.env`, which is ignored by Git. SQL parameters are bound, dashboard
routes use an allowlist, and the API exposes aggregate/customer-key data rather than names, emails,
addresses, or review text. Use separate read-only database roles and TLS in production.

## Screenshots

Add screenshots after running the real or explicitly labelled synthetic pipeline. Do not publish
customer-level review text or claim synthetic KPI values as real business findings.

## Known limitations

- Olist is a historical 2016–2018 snapshot, not a live feed.
- Source timestamps lack timezone offsets.
- Local ingestion replaces raw source tables; production CDC/history would require object storage
  and immutable load partitions.
- Segment labels are relative to the current dataset and should be validated with domain owners.
- The local stack has no authentication layer; place API/dashboard behind an identity-aware proxy in production.

## Future improvements

Add incremental immutable ingestion, SCD Type 2 dimensions, OpenLineage, row-level security,
central secrets, observability alerts, model drift monitoring, cohort retention marts, forecast
models, and a cloud object-store/warehouse deployment.

## Portfolio wording

**Repository description:** End-to-end PostgreSQL/dbt/Prefect analytics platform for Olist, with
tested ingestion, dimensional marts, RFM K-Means, FastAPI, Streamlit, and Power BI models.

**CV description:** Built a Windows-runnable e-commerce data platform that validates and ingests nine
Olist sources, models a tested star schema in dbt, orchestrates quality/KPI/ML workflows with Prefect,
and serves governed analytics through FastAPI, Streamlit, and Power BI-ready views.

