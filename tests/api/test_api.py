from fastapi.testclient import TestClient

import apps.api.main as api

client = TestClient(api.app)


def test_health_degraded_without_database(monkeypatch) -> None:
    monkeypatch.setattr(api, "database_is_healthy", lambda engine: False)
    api.app.dependency_overrides[api.db_engine] = lambda: object()
    response = client.get("/health")
    api.app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json()["status"] == "degraded"


def test_overview_contract(monkeypatch) -> None:
    payload = {
        "merchandise_revenue_brl": 100,
        "freight_revenue_brl": 10,
        "total_orders": 2,
        "average_order_value_brl": 50,
        "total_customers": 2,
        "average_review_score": 4.5,
    }
    monkeypatch.setattr(api, "_all", lambda engine, statement, parameters=None: [payload])
    api.app.dependency_overrides[api.db_engine] = lambda: object()
    response = client.get("/api/v1/kpis/overview")
    api.app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json()["total_orders"] == 2


def test_monthly_rejects_inverted_dates() -> None:
    api.app.dependency_overrides[api.db_engine] = lambda: object()
    response = client.get("/api/v1/sales/monthly?start_date=2024-02-01&end_date=2024-01-01")
    api.app.dependency_overrides.clear()
    assert response.status_code == 422


def test_pagination_is_validated() -> None:
    response = client.get("/api/v1/products/top?limit=0")
    assert response.status_code == 422

