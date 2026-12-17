select
  product_id::text as product_id,
  product_category_name::text as category_name_portuguese,
  product_name_lenght::integer as product_name_length,
  product_description_lenght::integer as product_description_length,
  product_photos_qty::integer as photos_count,
  product_weight_g::numeric as weight_g,
  product_length_cm::numeric as length_cm,
  product_height_cm::numeric as height_cm,
  product_width_cm::numeric as width_cm
from {{ source('olist', 'products') }}

