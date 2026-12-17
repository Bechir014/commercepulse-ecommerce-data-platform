select * from {{ ref('stg_order_items') }}
where item_price_brl < 0 or freight_value_brl < 0

