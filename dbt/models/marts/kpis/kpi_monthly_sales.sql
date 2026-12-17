with monthly as (
  select date_trunc('month', purchased_at)::date as month,
         count(*) as delivered_orders,
         sum(merchandise_revenue_brl)::numeric(16,2) as merchandise_revenue_brl,
         sum(freight_revenue_brl)::numeric(16,2) as freight_revenue_brl,
         avg(merchandise_revenue_brl)::numeric(16,2) as average_order_value_brl
  from {{ ref('fact_orders') }} where order_status = 'delivered'
  group by 1
)
select *, lag(merchandise_revenue_brl, 12) over (order by month) as prior_year_revenue_brl
from monthly

