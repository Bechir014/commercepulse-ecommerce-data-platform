select md5(zip_code_prefix::text) as geography_key, zip_code_prefix, city, state,
       latitude, longitude
from {{ ref('int_geography') }}

