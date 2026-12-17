"""Prefect 3 orchestration for the complete local data platform."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import uuid
from datetime import UTC, datetime
from pathlib import Path

os.environ.setdefault("PREFECT_HOME", str(Path(__file__).resolve().parents[3] / ".prefect"))

from prefect import flow, get_run_logger, task
from sqlalchemy import text

from commercepulse.analytics.metrics import generate_metrics_snapshot
from commercepulse.common.config import get_settings
from commercepulse.database.connection import get_engine
from commercepulse.ingestion.engine import ingest_all
from commercepulse.ingestion.sample_data import generate_sample_dataset
from commercepulse.machine_learning.service import execute_segmentation
from commercepulse.validation.source import validate_source_files as validate_files


@task(retries=1, retry_delay_seconds=5, timeout_seconds=60)
def validate_source_files(mode: str) -> str:
    settings = get_settings()
    directory = settings.sample_data_dir if mode == "synthetic" else settings.raw_data_dir
    if mode == "synthetic":
        generate_sample_dataset(directory)
    validate_files(directory)
    return str(directory)


@task(retries=2, retry_delay_seconds=10, timeout_seconds=900)
def ingest_raw_data(directory: str, mode: str) -> str:
    execution_id, _ = ingest_all(get_engine(), Path(directory), mode)
    return str(execution_id)


@task(timeout_seconds=120)
def validate_raw_data() -> dict[str, int]:
    with get_engine().connect() as connection:
        rows = connection.execute(text("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema='raw' AND table_name <> 'ingestion_logs'
        """)).scalars()
        counts = {name: connection.execute(text(f'SELECT count(*) FROM raw."{name}"')).scalar_one() for name in rows}
    if len(counts) < 9 or any(value == 0 for value in counts.values()):
        raise ValueError(f"Raw validation failed: {counts}")
    return counts


def _dbt(select: str | None, full_refresh: bool = False, command: str = "run") -> None:
    settings = get_settings()
    executable = Path(sys.executable).parent / ("dbt.exe" if os.name == "nt" else "dbt")
    arguments = [str(executable), command, "--project-dir", str(settings.dbt_dir), "--profiles-dir", str(settings.dbt_dir)]
    if select:
        arguments.extend(["--select", select])
    if full_refresh and command == "run":
        arguments.append("--full-refresh")
    subprocess.run(arguments, check=True, cwd=settings.project_root)  # noqa: S603


@task(retries=1, retry_delay_seconds=5, timeout_seconds=600)
def run_dbt_staging(full_refresh: bool) -> None:
    _dbt("path:models/staging", full_refresh)


@task(retries=1, retry_delay_seconds=5, timeout_seconds=600)
def run_dbt_intermediate(full_refresh: bool) -> None:
    _dbt("path:models/intermediate", full_refresh)


@task(retries=1, retry_delay_seconds=5, timeout_seconds=900)
def run_dbt_marts(full_refresh: bool) -> None:
    _dbt("path:models/marts", full_refresh)


@task(timeout_seconds=600)
def run_dbt_tests() -> None:
    _dbt(None, command="test")


@task(timeout_seconds=120)
def generate_business_metrics() -> dict[str, object]:
    return generate_metrics_snapshot(get_engine(), get_settings().project_root / "artifacts" / "latest_metrics.json")


@task(timeout_seconds=600)
def execute_customer_segmentation() -> dict[str, object]:
    return execute_segmentation(get_engine(), get_settings().project_root / "artifacts" / "rfm_kmeans.joblib")


@task(timeout_seconds=60)
def generate_pipeline_report(execution_id: str, mode: str, details: dict[str, object]) -> None:
    with get_engine().begin() as connection:
        connection.execute(text("""
            INSERT INTO monitoring.pipeline_runs
            (execution_id, flow_name, run_mode, status, started_at, completed_at, details)
            VALUES (:id, 'commercepulse_pipeline', :mode, 'success', :now, :now, CAST(:details AS jsonb))
            ON CONFLICT (execution_id) DO UPDATE SET status='success', completed_at=:now, details=CAST(:details AS jsonb)
        """), {"id": uuid.UUID(execution_id), "mode": mode, "now": datetime.now(UTC), "details": json.dumps(details, default=str)})


@flow(name="commercepulse_pipeline", log_prints=True)
def commercepulse_pipeline(mode: str = "synthetic", full_refresh: bool = False) -> dict[str, object]:
    """Run ingestion, warehouse builds, tests, metrics and ML locally."""
    if mode not in {"synthetic", "real"}:
        raise ValueError("mode must be 'synthetic' or 'real'")
    logger = get_run_logger()
    directory = validate_source_files(mode)
    execution_id = ingest_raw_data(directory, mode)
    raw_counts = validate_raw_data()
    run_dbt_staging(full_refresh)
    run_dbt_intermediate(full_refresh)
    run_dbt_marts(full_refresh)
    run_dbt_tests()
    metrics = generate_business_metrics()
    segmentation = execute_customer_segmentation()
    details = {"raw_counts": raw_counts, "metrics": metrics, "segmentation": segmentation}
    generate_pipeline_report(execution_id, mode, details)
    logger.info("CommercePulse pipeline completed: %s", execution_id)
    return details


if __name__ == "__main__":
    commercepulse_pipeline()

