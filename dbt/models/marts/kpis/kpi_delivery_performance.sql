select c.state, count(*) as orders,
       count(*) filter (where d.delivered_successfully) as delivered_orders,
       avg(d.delivery_days)::numeric(10,2) as average_delivery_days,
       avg(d.delivery_delay_days)::numeric(10,2) as average_delivery_delay_days,
       (100.0 * count(*) filter (where d.is_late) /
        nullif(count(*) filter (where d.delivered_successfully), 0))::numeric(6,2)
        as late_delivery_percentage
from {{ ref('fact_deliveries') }} d
join {{ ref('fact_orders') }} o using (order_key)
join {{ ref('dim_customer') }} c using (customer_key)
group by c.state

