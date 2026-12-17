import pandas as pd
import streamlit as st
from client import load, setup_page
from ui import as_numeric, dataframe, empty_state, integer, kpi_card, panel

setup_page(
    "Data Platform Monitoring",
    "Operational visibility across warehouse health, pipeline execution, and source ingestion.",
    "Platform operations",
)

health = load("/health")
runs = pd.DataFrame(load("/api/v1/monitoring/pipeline"))
ingestion = as_numeric(pd.DataFrame(load("/api/v1/monitoring/ingestion")), ["rows_read", "rows_inserted", "rows_rejected"])

latest_status = str(runs.iloc[0]["status"]).title() if not runs.empty else "No runs"
latest_mode = str(runs.iloc[0]["run_mode"]).title() if not runs.empty else "—"
rows_processed = ingestion["rows_inserted"].sum() if not ingestion.empty else 0
failed_loads = int((ingestion["execution_status"] == "failed").sum()) if not ingestion.empty else 0

cards = st.columns(4, gap="medium")
with cards[0]:
    connected = health.get("database") == "connected"
    kpi_card("Database status", "Connected" if connected else "Unavailable", "PostgreSQL analytical store", "●")
with cards[1]:
    kpi_card("Latest pipeline", latest_status, f"Execution mode · {latest_mode}", "✓")
with cards[2]:
    kpi_card("Rows ingested", integer(rows_processed), "Across recent source loads", "⇣")
with cards[3]:
    kpi_card("Failed loads", integer(failed_loads), "Recent ingestion records", "!")

st.write("")
with panel("Pipeline executions", "Recent orchestration runs and completion state", "Prefect"):
    if runs.empty:
        empty_state("No pipeline executions recorded")
    else:
        display = runs.drop(columns=["details"], errors="ignore").rename(columns={"execution_id": "Execution ID", "flow_name": "Flow", "run_mode": "Mode", "status": "Status", "started_at": "Started", "completed_at": "Completed"})
        dataframe(display, height=300)

st.write("")
with panel("Ingestion activity", "Per-file load volume, rejection count, and execution status", "Raw layer"):
    if ingestion.empty:
        empty_state("No ingestion events recorded")
    else:
        display = ingestion.rename(columns={"execution_id": "Execution ID", "source_file": "Source file", "rows_read": "Rows read", "rows_inserted": "Inserted", "rows_rejected": "Rejected", "execution_status": "Status", "started_at": "Started", "completed_at": "Completed", "error_message": "Error"})
        dataframe(display, height=410)

