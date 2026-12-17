# Data dictionary

| Relation | Grain | Primary/business key | Purpose |
|---|---|---|---|
| `dim_customer` | one stable customer | `customer_key` from `customer_unique_id` | Customer location and identity-safe analytics |
| `dim_product` | one product | `product_key` | Product attributes and translated category |
| `dim_seller` | one seller | `seller_key` | Seller location |
| `dim_date` | one calendar date | `date_key` (`YYYYMMDD`) | Calendar slicing |
| `dim_geography` | one ZIP prefix | `geography_key` | Averaged coordinates for duplicate geo observations |
| `dim_payment_type` | one payment method | `payment_type_key` | Payment method labels |
| `fact_orders` | one order | `order_key` | Order status and independently aggregated financial measures |
| `fact_order_items` | one item sequence in an order | `order_item_key` | Item price and freight; product/seller analysis |
| `fact_payments` | one payment sequence in an order | `payment_key` | Payment value and installments |
| `fact_reviews` | one review/order pair | `review_key` | Review score and text |
| `fact_deliveries` | one order lifecycle | `delivery_key` | Delivery time, delay and late flag |
| `customer_segments` | one customer at latest model run | `customer_key` | RFM features, cluster, interpreted label |

All `*_brl` fields are Brazilian Real. Timestamps are source-local timestamps because Olist does not
publish timezone offsets. Surrogate keys are deterministic MD5 hashes of source natural keys; they
are for warehouse joins, not security. Raw `_source_mode` prevents synthetic observations from being
mistaken for real data.

