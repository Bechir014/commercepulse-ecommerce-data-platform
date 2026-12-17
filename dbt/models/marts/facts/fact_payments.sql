select md5(concat_ws('|', p.order_id, p.payment_sequence::text)) as payment_key,
       md5(p.order_id) as order_key, p.order_id, md5(p.payment_type) as payment_type_key,
       p.payment_sequence, p.installments, p.payment_value_brl
from {{ ref('stg_order_payments') }} p

