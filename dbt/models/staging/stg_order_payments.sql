select
  order_id::text as order_id,
  payment_sequential::integer as payment_sequence,
  lower(payment_type::text) as payment_type,
  payment_installments::integer as installments,
  payment_value::numeric(14,2) as payment_value_brl
from {{ source('olist', 'order_payments') }}

