select md5(concat_ws('|', r.review_id, r.order_id)) as review_key,
       md5(r.order_id) as order_key, r.order_id, r.review_id, r.review_score,
       r.review_title, r.review_message, r.review_created_at, r.review_answered_at
from {{ ref('stg_order_reviews') }} r

