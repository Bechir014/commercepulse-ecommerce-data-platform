select
  product_category_name::text as category_name_portuguese,
  product_category_name_english::text as category_name_english
from {{ source('olist', 'category_translation') }}

