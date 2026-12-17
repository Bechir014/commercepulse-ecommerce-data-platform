select
  order_id::text as order_id,
  order_item_id::integer as order_item_id,
  product_id::text as product_id,
  seller_id::text as seller_id,
  shipping_limit_date::timestamp as shipping_limit_at,
  price::numeric(14,2) as item_price_brl,
  freight_value::numeric(14,2) as freight_value_brl
from {{ source('olist', 'order_items') }}

