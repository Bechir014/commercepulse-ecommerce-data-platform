"""Leakage-safe RFM feature engineering and K-Means segmentation."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler


@dataclass
class SegmentationModel:
    scaler: StandardScaler | None
    model: KMeans | None
    silhouette_score: float | None
    cluster_labels: dict[int, str]


def calculate_rfm(transactions: pd.DataFrame, as_of_date: date | None = None) -> pd.DataFrame:
    """Calculate RFM using only transactions strictly before the snapshot date."""
    required = {"customer_key", "order_key", "purchased_at", "monetary_value_brl"}
    missing = required - set(transactions.columns)
    if missing:
        raise ValueError(f"Missing transaction columns: {', '.join(sorted(missing))}")
    data = transactions.copy()
    data["purchased_at"] = pd.to_datetime(data["purchased_at"], errors="coerce")
    data["monetary_value_brl"] = pd.to_numeric(data["monetary_value_brl"], errors="coerce")
    data = data.dropna(subset=["customer_key", "order_key", "purchased_at", "monetary_value_brl"])
    if data.empty:
        return pd.DataFrame(columns=["customer_key", "recency_days", "frequency", "monetary_value_brl"])
    snapshot = pd.Timestamp(as_of_date) if as_of_date else data["purchased_at"].max().normalize() + pd.Timedelta(days=1)
    data = data[data["purchased_at"] < snapshot]
    rfm = data.groupby("customer_key", as_index=False).agg(
        last_purchase=("purchased_at", "max"),
        frequency=("order_key", "nunique"),
        monetary_value_brl=("monetary_value_brl", "sum"),
    )
    rfm["recency_days"] = (snapshot - rfm["last_purchase"]).dt.days.clip(lower=0)
    return rfm[["customer_key", "recency_days", "frequency", "monetary_value_brl"]]


def _label_clusters(rfm: pd.DataFrame) -> dict[int, str]:
    centers = rfm.groupby("cluster", as_index=False).agg(
        recency=("recency_days", "mean"),
        frequency=("frequency", "mean"),
        monetary=("monetary_value_brl", "mean"),
    )
    centers["value_score"] = (
        centers["frequency"].rank(pct=True)
        + centers["monetary"].rank(pct=True)
        + centers["recency"].rank(pct=True, ascending=False)
    )
    ordered = centers.sort_values("value_score", ascending=False)["cluster"].tolist()
    names = ["Champions", "Loyal Customers", "Potential Loyalists", "New Customers", "At Risk", "Hibernating Customers"]
    return {int(cluster): names[min(rank, len(names) - 1)] for rank, cluster in enumerate(ordered)}


def segment_customers(rfm: pd.DataFrame, random_state: int = 42) -> tuple[pd.DataFrame, SegmentationModel]:
    """Select K by silhouette score, then label clusters by observed RFM value."""
    if rfm.empty:
        return rfm.assign(cluster=pd.Series(dtype=int), segment_label=pd.Series(dtype=str)), SegmentationModel(None, None, None, {})
    result = rfm.copy()
    if len(result) < 3:
        result["cluster"] = 0
        result["segment_label"] = "Insufficient Data"
        return result, SegmentationModel(None, None, None, {0: "Insufficient Data"})
    features = np.log1p(result[["recency_days", "frequency", "monetary_value_brl"]])
    scaler = StandardScaler()
    scaled = scaler.fit_transform(features)
    best_model: KMeans | None = None
    best_score = -1.0
    for clusters in range(2, min(6, len(result) - 1) + 1):
        candidate = KMeans(n_clusters=clusters, random_state=random_state, n_init=20)
        labels = candidate.fit_predict(scaled)
        if len(set(labels)) < 2:
            continue
        score = float(silhouette_score(scaled, labels))
        if score > best_score:
            best_model, best_score = candidate, score
    if best_model is None:
        result["cluster"] = 0
        labels = {0: "Insufficient Variation"}
        result["segment_label"] = labels[0]
        return result, SegmentationModel(scaler, None, None, labels)
    result["cluster"] = best_model.labels_
    labels = _label_clusters(result)
    result["segment_label"] = result["cluster"].map(labels)
    return result, SegmentationModel(scaler, best_model, best_score, labels)

