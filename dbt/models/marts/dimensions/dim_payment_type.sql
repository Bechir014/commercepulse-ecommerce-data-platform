select md5(payment_type) as payment_type_key, payment_type,
       initcap(replace(payment_type, '_', ' ')) as payment_type_label
from {{ ref('stg_order_payments') }} group by payment_type

