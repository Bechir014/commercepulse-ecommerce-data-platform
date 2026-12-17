"""Read-only FastAPI application backed by analytical views."""

from datetime import date
from typing import Annotated, Any

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError

from commercepulse.analytics import queries
from commercepulse.database.connection import database_is_healthy, get_engine

from .models import (
    CategorySale,
    DeliveryPerformance,
    HealthResponse,
    MonthlySale,
    OverviewResponse,
    ProductPerformance,
    ReviewSummary,
    SegmentSummary,
)

app = FastAPI(
    title="CommercePulse Analytics API",
    version="1.0.0",
    description="Read-only business metrics. Monetary fields are in Brazilian Real (BRL).",
)

Limit = Annotated[int, Query(ge=1, le=500)]
Offset = Annotated[int, Query(ge=0)]


def db_engine() -> Engine:
    return get_engine()


def _all(engine: Engine, statement: str, parameters: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    try:
        return queries.fetch_all(engine, statement, parameters)
    except SQLAlchemyError as exc:
        raise HTTPException(status_code=503, detail="Analytical database is unavailable") from exc


@app.get("/health", response_model=HealthResponse, tags=["Operations"])
def health(engine: Engine = Depends(db_engine)) -> HealthResponse:
    healthy = database_is_healthy(engine)
    return HealthResponse(status="ok" if healthy else "degraded", database="connected" if healthy else "unavailable")


@app.get("/api/v1/kpis/overview", response_model=OverviewResponse, tags=["KPIs"])
def overview(engine: Engine = Depends(db_engine)) -> dict[str, Any]:
    rows = _all(engine, queries.OVERVIEW_SQL)
    if not rows:
        raise HTTPException(status_code=404, detail="No KPI data found")
    return rows[0]


@app.get("/api/v1/sales/monthly", response_model=list[MonthlySale], tags=["Sales"])
def monthly_sales(
    limit: Limit = 100,
    offset: Offset = 0,
    start_date: date | None = None,
    end_date: date | None = None,
    engine: Engine = Depends(db_engine),
) -> list[dict[str, Any]]:
    if start_date and end_date and start_date > end_date:
        raise HTTPException(status_code=422, detail="start_date must not be after end_date")
    return _all(engine, queries.MONTHLY_SALES_SQL, {"limit": limit, "offset": offset, "start_date": start_date, "end_date": end_date})


@app.get("/api/v1/sales/by-category", response_model=list[CategorySale], tags=["Sales"])
def sales_by_category(limit: Limit = 100, offset: Offset = 0, engine: Engine = Depends(db_engine)) -> list[dict[str, Any]]:
    return _all(engine, queries.CATEGORY_SALES_SQL, {"limit": limit, "offset": offset})


@app.get("/api/v1/customers/segments", response_model=list[SegmentSummary], tags=["Customers"])
def customer_segments(limit: Limit = 100, offset: Offset = 0, engine: Engine = Depends(db_engine)) -> list[dict[str, Any]]:
    return _all(engine, queries.SEGMENTS_SQL, {"limit": limit, "offset": offset})


@app.get("/api/v1/products/top", response_model=list[ProductPerformance], tags=["Products"])
def top_products(limit: Limit = 20, offset: Offset = 0, engine: Engine = Depends(db_engine)) -> list[dict[str, Any]]:
    return _all(engine, queries.TOP_PRODUCTS_SQL, {"limit": limit, "offset": offset})


@app.get("/api/v1/deliveries/performance", response_model=list[DeliveryPerformance], tags=["Deliveries"])
def delivery_performance(state: Annotated[str | None, Query(pattern="^[A-Z]{2}$")] = None, limit: Limit = 100, offset: Offset = 0, engine: Engine = Depends(db_engine)) -> list[dict[str, Any]]:
    return _all(engine, queries.DELIVERIES_SQL, {"state": state, "limit": limit, "offset": offset})


@app.get("/api/v1/reviews/summary", response_model=list[ReviewSummary], tags=["Reviews"])
def review_summary(engine: Engine = Depends(db_engine)) -> list[dict[str, Any]]:
    return _all(engine, queries.REVIEWS_SQL)


@app.get("/api/v1/analytics/{view_name}", tags=["Analytics"])
def analytical_view(
    view_name: str,
    limit: Limit = 100,
    offset: Offset = 0,
    engine: Engine = Depends(db_engine),
) -> list[dict[str, Any]]:
    allowed = {
        "payments": "kpi_payment_distribution",
        "customer-activity": "kpi_customer_activity",
        "sales-by-state": "kpi_sales_by_state",
        "order-status": "kpi_order_status",
    }
    relation = allowed.get(view_name)
    if relation is None:
        raise HTTPException(status_code=404, detail="Unknown analytical view")
    return _all(engine, f"SELECT * FROM analytics.{relation} LIMIT :limit OFFSET :offset", {"limit": limit, "offset": offset})


@app.get("/api/v1/monitoring/pipeline", tags=["Operations"])
def pipeline_monitor(limit: Limit = 20, engine: Engine = Depends(db_engine)) -> list[dict[str, Any]]:
    return _all(engine, "SELECT execution_id, flow_name, run_mode, status, started_at, completed_at, details FROM monitoring.pipeline_runs ORDER BY started_at DESC LIMIT :limit", {"limit": limit})


@app.get("/api/v1/monitoring/ingestion", tags=["Operations"])
def ingestion_monitor(limit: Limit = 50, engine: Engine = Depends(db_engine)) -> list[dict[str, Any]]:
    return _all(engine, "SELECT * FROM raw.ingestion_logs ORDER BY started_at DESC LIMIT :limit", {"limit": limit})

