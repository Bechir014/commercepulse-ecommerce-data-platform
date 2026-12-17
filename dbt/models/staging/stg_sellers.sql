select
  seller_id::text as seller_id,
  seller_zip_code_prefix::integer as zip_code_prefix,
  nullif(trim(seller_city::text), '') as seller_city,
  upper(seller_state::text) as seller_state
from {{ source('olist', 'sellers') }}

