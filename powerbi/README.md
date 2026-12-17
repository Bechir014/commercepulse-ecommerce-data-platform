# Power BI integration

Use the PostgreSQL connector with server `localhost:15432` and database `commercepulse`.
Choose Import mode for a portfolio-sized dataset, select the `analytics` schema, and load the
`dim_*`, `fact_*`, and `kpi_*` relations. Apply `views.sql` after the first successful pipeline if
friendly aliases are preferred.

Recommended relationships are one-to-many from dimensions to facts, with single-direction filters:

- `dim_customer[customer_key]` → `fact_orders[customer_key]`
- `dim_date[date_key]` → `fact_orders[purchase_date_key]`
- `fact_orders[order_key]` → each order-grained child fact
- `dim_product[product_key]` → `fact_order_items[product_key]`
- `dim_seller[seller_key]` → `fact_order_items[seller_key]`
- `dim_payment_type[payment_type_key]` → `fact_payments[payment_type_key]`

Never join payment and item facts directly. Use dimensions or pre-aggregated KPI views to avoid
fan-out. Suggested report pages: Executive Overview, Sales, Customers, Products, Delivery,
Satisfaction, and Platform Monitoring.

## Measures

```DAX
GMV (BRL) = CALCULATE(SUM(fact_orders[merchandise_revenue_brl]), fact_orders[order_status] = "delivered")
Freight (BRL) = CALCULATE(SUM(fact_orders[freight_revenue_brl]), fact_orders[order_status] = "delivered")
Orders = DISTINCTCOUNT(fact_orders[order_key])
Delivered Orders = CALCULATE([Orders], fact_orders[order_status] = "delivered")
Average Order Value (BRL) = DIVIDE([GMV (BRL)], [Delivered Orders])
Customers = DISTINCTCOUNT(fact_orders[customer_key])
Average Review Score = AVERAGE(fact_orders[average_review_score])
Late Delivery % = DIVIDE(CALCULATE(COUNTROWS(fact_deliveries), fact_deliveries[is_late] = TRUE()), CALCULATE(COUNTROWS(fact_deliveries), fact_deliveries[delivered_successfully] = TRUE()))
```

