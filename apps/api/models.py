"""Pydantic response contracts for the analytical API."""

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class HealthResponse(APIModel):
    status: str
    database: str


class OverviewResponse(APIModel):
    merchandise_revenue_brl: Decimal
    freight_revenue_brl: Decimal
    total_orders: int
    average_order_value_brl: Decimal
    total_customers: int
    average_review_score: Decimal | None


class MonthlySale(APIModel):
    month: date
    delivered_orders: int
    merchandise_revenue_brl: Decimal
    freight_revenue_brl: Decimal
    average_order_value_brl: Decimal
    prior_year_revenue_brl: Decimal | None


class CategorySale(APIModel):
    category_name: str
    orders: int
    items_sold: int
    merchandise_revenue_brl: Decimal
    average_selling_price_brl: Decimal


class ProductPerformance(APIModel):
    product_id: str
    category_name: str
    units_sold: int
    orders: int
    merchandise_revenue_brl: Decimal
    average_selling_price_brl: Decimal


class SegmentSummary(APIModel):
    segment_label: str
    customers: int
    average_recency_days: Decimal
    average_frequency: Decimal
    average_monetary_value_brl: Decimal
    revenue_contribution_brl: Decimal


class DeliveryPerformance(APIModel):
    state: str
    orders: int
    delivered_orders: int
    average_delivery_days: Decimal | None
    average_delivery_delay_days: Decimal | None
    late_delivery_percentage: Decimal | None


class ReviewSummary(APIModel):
    review_score: int
    review_count: int
    review_percentage: Decimal
    is_negative: bool


class PageMeta(APIModel):
    limit: int
    offset: int
    count: int


class PaginatedResponse(APIModel):
    data: list[dict[str, object]]
    meta: PageMeta

