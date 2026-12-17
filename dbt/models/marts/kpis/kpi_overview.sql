with orders as (
  select * from {{ ref('fact_orders') }} where order_status <> 'canceled'
), delivered as (
  select * from orders where order_status = 'delivered'
), customers as (
  select count(distinct customer_key) as total_customers from orders
)
select
  coalesce(sum(d.merchandise_revenue_brl), 0)::numeric(16,2) as merchandise_revenue_brl,
  coalesce(sum(d.freight_revenue_brl), 0)::numeric(16,2) as freight_revenue_brl,
  (select count(*) from orders)::bigint as total_orders,
  case when count(d.order_key) = 0 then 0
       else sum(d.merchandise_revenue_brl) / count(d.order_key) end::numeric(16,2)
       as average_order_value_brl,
  (select total_customers from customers)::bigint as total_customers,
  avg(d.average_review_score)::numeric(4,2) as average_review_score
from delivered d

