select review_score, count(*) as review_count,
       (100.0 * count(*) / sum(count(*)) over ())::numeric(6,2) as review_percentage,
       (review_score <= 2) as is_negative
from {{ ref('fact_reviews') }}
group by review_score

