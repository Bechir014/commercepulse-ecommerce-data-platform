{{ config(post_hook=[
  "CREATE INDEX IF NOT EXISTS idx_fact_orders_purchased_at ON {{ this }} (purchased_at)",
  "CREATE INDEX IF NOT EXISTS idx_fact_orders_customer_key ON {{ this }} (customer_key)",
  "CREATE INDEX IF NOT EXISTS idx_fact_orders_status ON {{ this }} (order_status)"
]) }}
select md5(o.order_id) as order_key, o.order_id,
       md5(c.customer_unique_id) as customer_key,
       to_char(o.purchased_at::date, 'YYYYMMDD')::integer as purchase_date_key,
       o.order_status, o.purchased_at, o.approved_at, o.item_count,
       o.merchandise_revenue_brl, o.freight_revenue_brl,
       o.payment_value_brl, o.average_review_score, o.source_mode
from {{ ref('int_order_financials') }} o
join {{ ref('stg_customers') }} c using (customer_id)

