select
  order_id::text as order_id,
  customer_id::text as customer_id,
  lower(order_status::text) as order_status,
  order_purchase_timestamp::timestamp as purchased_at,
  order_approved_at::timestamp as approved_at,
  order_delivered_carrier_date::timestamp as delivered_to_carrier_at,
  order_delivered_customer_date::timestamp as delivered_to_customer_at,
  order_estimated_delivery_date::timestamp as estimated_delivery_at,
  _source_mode::text as source_mode
from {{ source('olist', 'orders') }}

