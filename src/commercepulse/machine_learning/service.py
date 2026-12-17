"""Warehouse extraction and persistence for RFM segmentation."""

from pathlib import Path

import joblib
import pandas as pd
from sqlalchemy import Engine, text

from commercepulse.machine_learning.rfm import calculate_rfm, segment_customers

TRANSACTION_SQL = """
SELECT customer_key, order_key, purchased_at,
       merchandise_revenue_brl AS monetary_value_brl
FROM analytics.fact_orders WHERE order_status = 'delivered'
"""


def execute_segmentation(engine: Engine, artifact_path: Path) -> dict[str, object]:
    transactions = pd.read_sql(text(TRANSACTION_SQL), engine)
    rfm = calculate_rfm(transactions)
    segments, bundle = segment_customers(rfm)
    artifact_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, artifact_path)
    with engine.begin() as connection:
        segments.to_sql("customer_segments", connection, schema="analytics", if_exists="replace", index=False)
        connection.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS idx_customer_segments_key ON analytics.customer_segments (customer_key)"))
    return {
        "customers": len(segments),
        "clusters": len(bundle.cluster_labels),
        "silhouette_score": bundle.silhouette_score,
    }

