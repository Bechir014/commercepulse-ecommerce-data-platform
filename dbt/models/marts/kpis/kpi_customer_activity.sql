with ranked as (
  select customer_key, order_key, purchased_at, merchandise_revenue_brl,
         row_number() over (partition by customer_key order by purchased_at) as purchase_number
  from {{ ref('fact_orders') }} where order_status = 'delivered'
)
select date_trunc('month', purchased_at)::date as month,
       count(distinct customer_key) filter (where purchase_number = 1) as new_customers,
       count(distinct customer_key) filter (where purchase_number > 1) as returning_customers,
       count(distinct customer_key) as active_customers,
       avg(purchase_number)::numeric(10,2) as average_orders_to_date
from ranked group by 1

