select md5(order_id) as delivery_key, md5(order_id) as order_key, order_id,
       delivered_to_carrier_at, delivered_to_customer_at, estimated_delivery_at,
       case when delivered_to_customer_at is not null
            then extract(epoch from (delivered_to_customer_at - purchased_at))/86400.0 end
            as delivery_days,
       case when delivered_to_customer_at is not null
            then extract(epoch from (delivered_to_customer_at - estimated_delivery_at))/86400.0 end
            as delivery_delay_days,
       delivered_to_customer_at > estimated_delivery_at as is_late,
       delivered_to_customer_at is not null as delivered_successfully
from {{ ref('stg_orders') }}

