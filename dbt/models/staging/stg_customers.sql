select
  customer_id::text as customer_id,
  customer_unique_id::text as customer_unique_id,
  customer_zip_code_prefix::integer as zip_code_prefix,
  nullif(trim(customer_city::text), '') as customer_city,
  upper(customer_state::text) as customer_state,
  _source_mode::text as source_mode
from {{ source('olist', 'customers') }}

