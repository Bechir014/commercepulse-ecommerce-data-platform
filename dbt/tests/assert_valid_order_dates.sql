select * from {{ ref('stg_orders') }}
where approved_at < purchased_at
   or delivered_to_carrier_at < purchased_at
   or delivered_to_customer_at < purchased_at

