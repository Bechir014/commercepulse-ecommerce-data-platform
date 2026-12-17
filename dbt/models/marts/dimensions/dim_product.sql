select md5(p.product_id) as product_key, p.product_id,
       coalesce(t.category_name_english, p.category_name_portuguese, 'unknown') as category_name,
       p.category_name_portuguese, p.product_name_length, p.product_description_length,
       p.photos_count, p.weight_g, p.length_cm, p.height_cm, p.width_cm
from {{ ref('stg_products') }} p
left join {{ ref('stg_category_translation') }} t using (category_name_portuguese)

