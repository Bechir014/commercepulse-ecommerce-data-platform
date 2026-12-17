select
  geolocation_zip_code_prefix::integer as zip_code_prefix,
  geolocation_lat::numeric as latitude,
  geolocation_lng::numeric as longitude,
  nullif(trim(geolocation_city::text), '') as city,
  upper(geolocation_state::text) as state
from {{ source('olist', 'geolocation') }}

