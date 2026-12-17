select md5(seller_id) as seller_key, seller_id, seller_city as city,
       seller_state as state, zip_code_prefix
from {{ ref('stg_sellers') }}

