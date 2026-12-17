from datetime import date

import pandas as pd

from commercepulse.machine_learning.rfm import calculate_rfm, segment_customers


def test_calculate_rfm_respects_snapshot_and_counts_distinct_orders() -> None:
    transactions = pd.DataFrame(
        {
            "customer_key": ["a", "a", "b", "a"],
            "order_key": ["o1", "o2", "o3", "future"],
            "purchased_at": ["2024-01-01", "2024-01-08", "2024-01-09", "2024-02-01"],
            "monetary_value_brl": [10, 30, 20, 999],
        }
    )
    result = calculate_rfm(transactions, date(2024, 1, 11)).set_index("customer_key")
    assert result.loc["a", "frequency"] == 2
    assert result.loc["a", "monetary_value_brl"] == 40
    assert result.loc["a", "recency_days"] == 3


def test_segmentation_handles_small_dataset() -> None:
    rfm = pd.DataFrame({"customer_key": ["a"], "recency_days": [1], "frequency": [2], "monetary_value_brl": [100]})
    result, model = segment_customers(rfm)
    assert result.loc[0, "segment_label"] == "Insufficient Data"
    assert model.model is None


def test_segmentation_is_deterministic_and_labelled() -> None:
    rfm = pd.DataFrame(
        {
            "customer_key": [f"c{i}" for i in range(12)],
            "recency_days": [1, 2, 3, 10, 12, 15, 40, 50, 60, 100, 120, 150],
            "frequency": [12, 11, 10, 7, 6, 5, 3, 3, 2, 1, 1, 1],
            "monetary_value_brl": [1200, 1100, 1000, 700, 600, 500, 250, 220, 180, 80, 60, 40],
        }
    )
    first, first_model = segment_customers(rfm)
    second, _ = segment_customers(rfm)
    assert first["segment_label"].tolist() == second["segment_label"].tolist()
    assert "Champions" in set(first["segment_label"])
    assert first_model.silhouette_score is not None

