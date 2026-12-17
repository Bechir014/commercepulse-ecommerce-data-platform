"""Parameterized analytical queries shared by API and reporting."""

from __future__ import annotations

from typing import Any

from sqlalchemy import Engine, text


def fetch_all(engine: Engine, statement: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Execute a trusted static statement and return JSON-ready mappings."""
    with engine.connect() as connection:
        return [dict(row) for row in connection.execute(text(statement), parameters or {}).mappings()]


def fetch_one(engine: Engine, statement: str, parameters: dict[str, Any] | None = None) -> dict[str, Any]:
    rows = fetch_all(engine, statement, parameters)
    return rows[0] if rows else {}


OVERVIEW_SQL = "SELECT * FROM analytics.kpi_overview"
MONTHLY_SALES_SQL = """
SELECT * FROM analytics.kpi_monthly_sales
WHERE (CAST(:start_date AS date) IS NULL OR month >= CAST(:start_date AS date))
  AND (CAST(:end_date AS date) IS NULL OR month <= CAST(:end_date AS date))
ORDER BY month LIMIT :limit OFFSET :offset
"""
CATEGORY_SALES_SQL = """
SELECT * FROM analytics.kpi_sales_by_category
ORDER BY merchandise_revenue_brl DESC LIMIT :limit OFFSET :offset
"""
TOP_PRODUCTS_SQL = """
SELECT * FROM analytics.kpi_top_products
ORDER BY merchandise_revenue_brl DESC LIMIT :limit OFFSET :offset
"""
DELIVERIES_SQL = """
SELECT * FROM analytics.kpi_delivery_performance
WHERE (CAST(:state AS text) IS NULL OR state = CAST(:state AS text))
ORDER BY orders DESC LIMIT :limit OFFSET :offset
"""
REVIEWS_SQL = "SELECT * FROM analytics.kpi_reviews_summary ORDER BY review_score"
SEGMENTS_SQL = """
SELECT segment_label, count(*) AS customers,
       avg(recency_days)::numeric(10,2) AS average_recency_days,
       avg(frequency)::numeric(10,2) AS average_frequency,
       avg(monetary_value_brl)::numeric(16,2) AS average_monetary_value_brl,
       sum(monetary_value_brl)::numeric(16,2) AS revenue_contribution_brl
FROM analytics.customer_segments GROUP BY segment_label
ORDER BY revenue_contribution_brl DESC LIMIT :limit OFFSET :offset
"""

