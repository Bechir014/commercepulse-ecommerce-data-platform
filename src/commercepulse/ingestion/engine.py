"""Transactional, repeatable and chunked CSV ingestion."""

from __future__ import annotations

import logging
import uuid
from collections.abc import Iterator
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd
from sqlalchemy import Engine, text

from commercepulse.ingestion.specs import DATASETS, DatasetSpec
from commercepulse.validation.source import duplicate_mask, validate_columns, validate_source_files

LOGGER = logging.getLogger(__name__)


@dataclass
class IngestionResult:
    source_file: str
    rows_read: int = 0
    rows_inserted: int = 0
    rows_rejected: int = 0
    execution_status: str = "running"
    error_message: str | None = None


def _encoding(path: Path) -> str:
    for encoding in ("utf-8", "latin-1"):
        try:
            with path.open("r", encoding=encoding) as handle:
                handle.read(64_000)
            return encoding
        except UnicodeDecodeError:
            continue
    raise UnicodeError(f"Could not decode {path.name} as UTF-8 or Latin-1")


def _chunks(path: Path, chunk_size: int) -> Iterator[pd.DataFrame]:
    return pd.read_csv(path, chunksize=chunk_size, encoding=_encoding(path), low_memory=False)


def _prepare_chunk(
    frame: pd.DataFrame,
    spec: DatasetSpec,
    execution_id: uuid.UUID,
    source_mode: str,
    seen_keys: set[tuple[object, ...]],
) -> tuple[pd.DataFrame, int]:
    validate_columns(frame, spec)
    rejected = duplicate_mask(frame, spec)
    if spec.key_columns:
        rejected |= frame[list(spec.key_columns)].isna().any(axis=1)
        keys = list(frame[list(spec.key_columns)].itertuples(index=False, name=None))
        repeated = pd.Series((key in seen_keys for key in keys), index=frame.index)
        rejected |= repeated
        seen_keys.update(key for key, bad in zip(keys, rejected, strict=True) if not bad)
    for column in spec.date_columns:
        original_not_null = frame[column].notna()
        frame[column] = pd.to_datetime(frame[column], errors="coerce")
        rejected |= original_not_null & frame[column].isna()
    clean = frame.loc[~rejected].copy()
    clean["_ingested_at"] = datetime.now(UTC)
    clean["_execution_id"] = str(execution_id)
    clean["_source_mode"] = source_mode
    return clean, int(rejected.sum())


def ensure_metadata(engine: Engine) -> None:
    """Create schemas and operational tables even on a pre-existing volume."""
    statements = [
        "CREATE SCHEMA IF NOT EXISTS raw",
        "CREATE SCHEMA IF NOT EXISTS staging",
        "CREATE SCHEMA IF NOT EXISTS intermediate",
        "CREATE SCHEMA IF NOT EXISTS analytics",
        "CREATE SCHEMA IF NOT EXISTS monitoring",
        """CREATE TABLE IF NOT EXISTS raw.ingestion_logs (
            execution_id UUID NOT NULL, source_file TEXT NOT NULL,
            rows_read BIGINT NOT NULL DEFAULT 0, rows_inserted BIGINT NOT NULL DEFAULT 0,
            rows_rejected BIGINT NOT NULL DEFAULT 0, execution_status VARCHAR(20) NOT NULL,
            started_at TIMESTAMPTZ NOT NULL, completed_at TIMESTAMPTZ,
            error_message TEXT, PRIMARY KEY (execution_id, source_file))""",
    ]
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def ingest_dataset(
    engine: Engine,
    directory: Path,
    spec: DatasetSpec,
    execution_id: uuid.UUID,
    source_mode: str,
    chunk_size: int = 25_000,
) -> IngestionResult:
    """Atomically replace one raw table, preventing duplicate natural keys."""
    started = datetime.now(UTC)
    result = IngestionResult(spec.filename)
    path = directory / spec.filename
    seen_keys: set[tuple[object, ...]] = set()
    try:
        with engine.begin() as connection:
            relation_exists = connection.execute(
                text("SELECT to_regclass(:relation) IS NOT NULL"),
                {"relation": f"raw.{spec.table}"},
            ).scalar_one()
            if relation_exists:
                connection.execute(text(f'TRUNCATE TABLE raw."{spec.table}"'))
            first = True
            for frame in _chunks(path, chunk_size):
                result.rows_read += len(frame)
                clean, rejected = _prepare_chunk(
                    frame, spec, execution_id, source_mode, seen_keys
                )
                result.rows_rejected += rejected
                clean.to_sql(
                    spec.table,
                    connection,
                    schema="raw",
                    if_exists="append",
                    index=False,
                    method="multi",
                    chunksize=min(2_000, chunk_size),
                )
                first = False
                result.rows_inserted += len(clean)
            if first:
                raise ValueError(f"{spec.filename} contains no data rows")
        result.execution_status = "success"
    except Exception as exc:
        result.execution_status = "failed"
        result.error_message = str(exc)[:2_000]
        LOGGER.exception("Ingestion failed for %s", spec.filename)
    with engine.begin() as connection:
        connection.execute(
            text("""
                INSERT INTO raw.ingestion_logs
                (execution_id, source_file, rows_read, rows_inserted, rows_rejected,
                 execution_status, started_at, completed_at, error_message)
                VALUES (:execution_id, :source_file, :rows_read, :rows_inserted, :rows_rejected,
                        :execution_status, :started_at, :completed_at, :error_message)
            """),
            {
                **asdict(result),
                "execution_id": execution_id,
                "started_at": started,
                "completed_at": datetime.now(UTC),
            },
        )
    if result.execution_status == "failed":
        raise RuntimeError(f"Failed to ingest {spec.filename}: {result.error_message}")
    LOGGER.info(
        "%s: read=%d inserted=%d rejected=%d",
        spec.filename,
        result.rows_read,
        result.rows_inserted,
        result.rows_rejected,
    )
    return result


def ingest_all(
    engine: Engine,
    directory: Path,
    source_mode: str,
    chunk_size: int = 25_000,
) -> tuple[uuid.UUID, list[IngestionResult]]:
    """Validate and ingest all contracted datasets."""
    validate_source_files(directory)
    ensure_metadata(engine)
    execution_id = uuid.uuid4()
    results = [
        ingest_dataset(engine, directory, spec, execution_id, source_mode, chunk_size)
        for spec in DATASETS
    ]
    return execution_id, results

