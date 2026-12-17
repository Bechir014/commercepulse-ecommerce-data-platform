select order_status, count(*) as order_count
from {{ ref('fact_orders') }} group by order_status

