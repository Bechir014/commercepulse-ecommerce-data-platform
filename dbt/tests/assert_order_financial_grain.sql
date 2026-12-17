select order_id, count(*)
from {{ ref('int_order_financials') }}
group by order_id having count(*) > 1

