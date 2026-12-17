select md5(c.customer_unique_id) as customer_key, c.customer_unique_id,
       min(c.customer_id) as example_customer_id,
       min(c.customer_city) as city, min(c.customer_state) as state,
       min(c.zip_code_prefix) as zip_code_prefix
from {{ ref('stg_customers') }} c
group by c.customer_unique_id

