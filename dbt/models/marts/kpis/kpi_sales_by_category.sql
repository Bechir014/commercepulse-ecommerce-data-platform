select p.category_name, count(distinct i.order_key) as orders,
       count(*) as items_sold,
       sum(i.item_price_brl)::numeric(16,2) as merchandise_revenue_brl,
       avg(i.item_price_brl)::numeric(16,2) as average_selling_price_brl
from {{ ref('fact_order_items') }} i
join {{ ref('fact_orders') }} o using (order_key)
join {{ ref('dim_product') }} p using (product_key)
where o.order_status = 'delivered'
group by p.category_name

