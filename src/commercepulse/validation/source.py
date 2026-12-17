"""Source file and frame validation."""

from pathlib import Path

import pandas as pd

from commercepulse.ingestion.specs import DATASETS, DatasetSpec


class SourceValidationError(ValueError):
    """Raised when an input file violates its contract."""


def validate_source_files(directory: Path) -> list[Path]:
    """Require all official Olist filenames and return them in contract order."""
    missing = [spec.filename for spec in DATASETS if not (directory / spec.filename).is_file()]
    if missing:
        raise SourceValidationError(f"Missing required source files: {', '.join(missing)}")
    return [directory / spec.filename for spec in DATASETS]


def validate_columns(frame: pd.DataFrame, spec: DatasetSpec) -> None:
    """Reject a CSV chunk whose header is incomplete."""
    missing = sorted(set(spec.required_columns) - set(frame.columns))
    if missing:
        raise SourceValidationError(f"{spec.filename} is missing columns: {', '.join(missing)}")


def duplicate_mask(frame: pd.DataFrame, spec: DatasetSpec) -> pd.Series:
    """Identify duplicate natural keys within a chunk."""
    if not spec.key_columns:
        return pd.Series(False, index=frame.index, dtype=bool)
    return frame.duplicated(list(spec.key_columns), keep="first")
