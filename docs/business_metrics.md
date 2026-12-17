# Business metric definitions

- **Merchandise revenue / GMV (BRL):** sum of item price for delivered orders. It does not include
  freight and never uses payments as a substitute for item revenue.
- **Freight revenue (BRL):** sum of item freight for delivered orders, reported separately.
- **Total orders:** distinct non-cancelled orders. This is not an item count.
- **Average order value:** delivered-order merchandise revenue divided by delivered orders.
- **Monthly revenue:** delivered GMV grouped by purchase month. YoY is the value 12 populated months
  earlier and is null when history is insufficient.
- **Total customers:** distinct stable customer keys among non-cancelled orders.
- **New/returning customer:** first delivered purchase versus a subsequent delivered purchase.
- **Repeat purchase rate:** customers with more than one delivered order divided by customers with a
  delivered order. The underlying order/customer grain is exposed for BI calculation.
- **Retention rate:** cohort customers active again in a later defined period divided by the cohort;
  the reporting period must be stated. It is not fabricated when the sample lacks enough periods.
- **Customer lifetime value proxy:** cumulative delivered GMV per customer; it is historical revenue,
  not a predictive lifetime estimate.
- **Late delivery percentage:** successfully delivered orders arriving after the estimated date,
  divided by successfully delivered orders.
- **Delivery time:** days between purchase and delivery to customer.
- **Delivery delay:** actual delivery timestamp minus estimated timestamp; negative means early.
- **Negative review rate:** reviews scored 1 or 2 divided by all reviews.
- **Payment distribution:** payment facts only; it must not be joined directly to item facts.

