"""Deterministic, clearly labelled synthetic Olist-compatible data."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


def _orders() -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    statuses = ["delivered", "delivered", "delivered", "shipped", "canceled"]
    for i in range(1, 25):
        purchased = pd.Timestamp("2023-01-05") + pd.Timedelta(days=i * 14)
        status = statuses[(i - 1) % len(statuses)]
        delivered = purchased + pd.Timedelta(days=5 + i % 8) if status == "delivered" else pd.NaT
        rows.append(
            {
                "order_id": f"order_{i:03d}",
                "customer_id": f"customer_{((i - 1) % 15) + 1:03d}",
                "order_status": status,
                "order_purchase_timestamp": purchased,
                "order_approved_at": purchased + pd.Timedelta(hours=4),
                "order_delivered_carrier_date": purchased + pd.Timedelta(days=2),
                "order_delivered_customer_date": delivered,
                "order_estimated_delivery_date": purchased + pd.Timedelta(days=10),
            }
        )
    return pd.DataFrame(rows)


def generate_sample_dataset(output_dir: Path) -> dict[str, int]:
    """Write small synthetic files with official Olist column names.

    Synthetic identifiers are intentionally obvious and must not be presented as
    real business observations.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    states = ["SP", "RJ", "MG", "PR", "BA"]
    customers = pd.DataFrame(
        [
            {
                "customer_id": f"customer_{i:03d}",
                "customer_unique_id": f"synthetic_person_{((i - 1) % 12) + 1:03d}",
                "customer_zip_code_prefix": 10000 + i,
                "customer_city": f"sample_city_{states[(i - 1) % 5].lower()}",
                "customer_state": states[(i - 1) % 5],
            }
            for i in range(1, 16)
        ]
    )
    orders = _orders()
    categories = ["beleza_saude", "informatica_acessorios", "livros_interesse_geral"]
    products = pd.DataFrame(
        [
            {
                "product_id": f"product_{i:03d}",
                "product_category_name": categories[(i - 1) % 3],
                "product_name_lenght": 20 + i,
                "product_description_lenght": 100 + i * 5,
                "product_photos_qty": 1 + i % 4,
                "product_weight_g": 200 + i * 75,
                "product_length_cm": 10 + i,
                "product_height_cm": 5 + i,
                "product_width_cm": 8 + i,
            }
            for i in range(1, 10)
        ]
    )
    sellers = pd.DataFrame(
        [
            {
                "seller_id": f"seller_{i:03d}",
                "seller_zip_code_prefix": 20000 + i,
                "seller_city": f"sample_seller_city_{i}",
                "seller_state": states[(i - 1) % 5],
            }
            for i in range(1, 6)
        ]
    )
    items: list[dict[str, object]] = []
    for i in range(1, 25):
        for item_number in range(1, 2 + (i % 4 == 0)):
            items.append(
                {
                    "order_id": f"order_{i:03d}",
                    "order_item_id": item_number,
                    "product_id": f"product_{((i + item_number - 2) % 9) + 1:03d}",
                    "seller_id": f"seller_{((i - 1) % 5) + 1:03d}",
                    "shipping_limit_date": pd.Timestamp("2023-01-05")
                    + pd.Timedelta(days=i * 14 + 3),
                    "price": float(35 + i * 4 + item_number * 2),
                    "freight_value": float(8 + i % 7),
                }
            )
    order_items = pd.DataFrame(items)
    payments = pd.DataFrame(
        [
            {
                "order_id": f"order_{i:03d}",
                "payment_sequential": 1,
                "payment_type": ["credit_card", "boleto", "debit_card", "voucher"][i % 4],
                "payment_installments": 1 + i % 6,
                "payment_value": float(50 + i * 6),
            }
            for i in range(1, 25)
        ]
    )
    reviews = pd.DataFrame(
        [
            {
                "review_id": f"review_{i:03d}",
                "order_id": f"order_{i:03d}",
                "review_score": 1 + i % 5,
                "review_comment_title": "Synthetic review",
                "review_comment_message": "Generated for local development only",
                "review_creation_date": pd.Timestamp("2023-01-10") + pd.Timedelta(days=i * 14),
                "review_answer_timestamp": pd.Timestamp("2023-01-11") + pd.Timedelta(days=i * 14),
            }
            for i in range(1, 25)
        ]
    )
    geolocation = pd.DataFrame(
        [
            {
                "geolocation_zip_code_prefix": 10000 + i,
                "geolocation_lat": -23.5 + i / 100,
                "geolocation_lng": -46.6 + i / 100,
                "geolocation_city": f"sample_city_{states[(i - 1) % 5].lower()}",
                "geolocation_state": states[(i - 1) % 5],
            }
            for i in range(1, 16)
        ]
    )
    translations = pd.DataFrame(
        {
            "product_category_name": categories,
            "product_category_name_english": [
                "health_beauty",
                "computers_accessories",
                "books_general_interest",
            ],
        }
    )
    frames = {
        "olist_customers_dataset.csv": customers,
        "olist_orders_dataset.csv": orders,
        "olist_order_items_dataset.csv": order_items,
        "olist_order_payments_dataset.csv": payments,
        "olist_order_reviews_dataset.csv": reviews,
        "olist_products_dataset.csv": products,
        "olist_sellers_dataset.csv": sellers,
        "olist_geolocation_dataset.csv": geolocation,
        "product_category_name_translation.csv": translations,
    }
    for filename, frame in frames.items():
        frame.to_csv(output_dir / filename, index=False, encoding="utf-8")
    (output_dir / "SYNTHETIC_DATA.txt").write_text(
        "SYNTHETIC DEVELOPMENT DATA - NOT REAL OLIST BUSINESS DATA\n", encoding="utf-8"
    )
    return {name: len(frame) for name, frame in frames.items()}

