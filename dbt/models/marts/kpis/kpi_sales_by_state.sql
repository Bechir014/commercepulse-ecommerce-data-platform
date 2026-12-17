select c.state, count(*) as delivered_orders,
       sum(o.merchandise_revenue_brl)::numeric(16,2) as merchandise_revenue_brl,
       sum(o.freight_revenue_brl)::numeric(16,2) as freight_revenue_brl
from {{ ref('fact_orders') }} o join {{ ref('dim_customer') }} c using (customer_key)
where o.order_status = 'delivered' group by c.state

