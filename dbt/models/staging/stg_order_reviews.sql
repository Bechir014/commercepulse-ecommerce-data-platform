select
  review_id::text as review_id,
  order_id::text as order_id,
  review_score::integer as review_score,
  nullif(trim(review_comment_title::text), '') as review_title,
  nullif(trim(review_comment_message::text), '') as review_message,
  review_creation_date::timestamp as review_created_at,
  review_answer_timestamp::timestamp as review_answered_at
from {{ source('olist', 'order_reviews') }}

