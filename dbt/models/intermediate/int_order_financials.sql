-- One row per order. Aggregating each fact independently prevents fan-out.
with items as (
  select order_id, sum(item_price_brl) as merchandise_revenue_brl,
         sum(freight_value_brl) as freight_revenue_brl, count(*) as item_count
  from {{ ref('stg_order_items') }} group by order_id
), payments as (
  select order_id, sum(payment_value_brl) as payment_value_brl
  from {{ ref('stg_order_payments') }} group by order_id
), reviews as (
  select order_id, avg(review_score)::numeric(4,2) as average_review_score
  from {{ ref('stg_order_reviews') }} group by order_id
)
select o.*, coalesce(i.merchandise_revenue_brl, 0) as merchandise_revenue_brl,
       coalesce(i.freight_revenue_brl, 0) as freight_revenue_brl,
       coalesce(i.item_count, 0) as item_count,
       coalesce(p.payment_value_brl, 0) as payment_value_brl,
       r.average_review_score
from {{ ref('stg_orders') }} o
left join items i using (order_id)
left join payments p using (order_id)
left join reviews r using (order_id)

