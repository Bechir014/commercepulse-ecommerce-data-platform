{{ config(post_hook=[
  "CREATE INDEX IF NOT EXISTS idx_fact_items_order_key ON {{ this }} (order_key)",
  "CREATE INDEX IF NOT EXISTS idx_fact_items_product_key ON {{ this }} (product_key)",
  "CREATE INDEX IF NOT EXISTS idx_fact_items_seller_key ON {{ this }} (seller_key)"
]) }}
select md5(concat_ws('|', i.order_id, i.order_item_id::text)) as order_item_key,
       md5(i.order_id) as order_key, i.order_id, i.order_item_id,
       md5(i.product_id) as product_key, md5(i.seller_id) as seller_key,
       i.shipping_limit_at, i.item_price_brl, i.freight_value_brl
from {{ ref('stg_order_items') }} i

