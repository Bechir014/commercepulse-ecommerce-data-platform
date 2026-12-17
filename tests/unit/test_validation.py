from pathlib import Path

import pandas as pd
import pytest

from commercepulse.ingestion.sample_data import generate_sample_dataset
from commercepulse.ingestion.specs import DATASETS
from commercepulse.validation.source import (
    SourceValidationError,
    duplicate_mask,
    validate_columns,
    validate_source_files,
)


def test_generated_sample_satisfies_all_file_contracts(tmp_path: Path) -> None:
    counts = generate_sample_dataset(tmp_path)
    assert len(validate_source_files(tmp_path)) == 9
    assert all(count > 0 for count in counts.values())
    assert (tmp_path / "SYNTHETIC_DATA.txt").is_file()


def test_validate_source_files_reports_missing(tmp_path: Path) -> None:
    with pytest.raises(SourceValidationError, match="Missing required source files"):
        validate_source_files(tmp_path)


def test_column_and_duplicate_validation() -> None:
    spec = DATASETS[0]
    frame = pd.DataFrame(
        {
            "customer_id": ["a", "a"],
            "customer_unique_id": ["u", "u"],
            "customer_zip_code_prefix": [1, 1],
            "customer_city": ["x", "x"],
            "customer_state": ["SP", "SP"],
        }
    )
    validate_columns(frame, spec)
    assert duplicate_mask(frame, spec).tolist() == [False, True]

