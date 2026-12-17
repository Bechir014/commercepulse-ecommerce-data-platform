select d.payment_type, count(*) as payment_count,
       sum(p.payment_value_brl)::numeric(16,2) as payment_value_brl,
       avg(p.payment_value_brl)::numeric(16,2) as average_payment_value_brl,
       avg(p.installments)::numeric(8,2) as average_installments
from {{ ref('fact_payments') }} p
join {{ ref('dim_payment_type') }} d using (payment_type_key)
group by d.payment_type

