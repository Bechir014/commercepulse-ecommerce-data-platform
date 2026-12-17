select order_id, order_item_id, count(*)
from {{ ref('stg_order_items') }}
group by order_id, order_item_id having count(*) > 1

