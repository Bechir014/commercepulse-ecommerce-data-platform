import pandas as pd
import plotly.express as px
import streamlit as st
from client import load, setup_page
from ui import (
    COLORS,
    as_numeric,
    brl,
    dataframe,
    empty_state,
    integer,
    kpi_card,
    panel,
    polish_figure,
)

setup_page(
    "Product Analytics",
    "Discover the products and categories contributing most to commercial performance.",
    "Merchandising intelligence",
)

products = as_numeric(pd.DataFrame(load("/api/v1/products/top", {"limit": 50})), ["units_sold", "orders", "merchandise_revenue_brl", "average_selling_price_brl"])

with st.container(border=True):
    filter_col, context_col = st.columns([1, 2.3], gap="large")
    with filter_col:
        categories = ["All", *sorted(products["category_name"].dropna().unique())] if not products.empty else ["All"]
        category = st.selectbox("Product category", categories)
    with context_col:
        st.markdown('<div class="cp-callout" style="margin-top:1.55rem">Use the category filter to focus both the ranking and the detailed product table.</div>', unsafe_allow_html=True)

shown = products if category == "All" else products[products["category_name"] == category]
cards = st.columns(4, gap="medium")
with cards[0]:
    kpi_card("Products in view", integer(len(shown)), "Ranked product records", "◇")
with cards[1]:
    kpi_card("Revenue in view", brl(shown["merchandise_revenue_brl"].sum() if not shown.empty else 0, compact=True), "Delivered merchandise value", "R$")
with cards[2]:
    kpi_card("Units sold", integer(shown["units_sold"].sum() if not shown.empty else 0), "Order-item count", "#")
with cards[3]:
    avg_price = shown["average_selling_price_brl"].mean() if not shown.empty else 0
    kpi_card("Average selling price", brl(avg_price), "Across products in view", "↗")

st.write("")
with panel("Product revenue ranking", "Top products ordered by delivered merchandise revenue", "Top 20"):
    if shown.empty:
        empty_state("No products match this category")
    else:
        chart = shown.nlargest(20, "merchandise_revenue_brl").sort_values("merchandise_revenue_brl")
        figure = px.bar(chart, x="merchandise_revenue_brl", y="product_id", orientation="h", color="category_name", color_discrete_sequence=[COLORS["primary"], COLORS["secondary"], COLORS["accent"], COLORS["blue"]])
        figure.update_traces(marker_line_width=0, hovertemplate="<b>%{y}</b><br>R$ %{x:,.2f}<extra></extra>")
        figure.update_xaxes(title="Revenue (BRL)", tickprefix="R$ ", tickformat="~s")
        figure.update_yaxes(title=None)
        st.plotly_chart(polish_figure(figure, height=470, legend=shown["category_name"].nunique() > 1), width="stretch", config={"displayModeBar": False})

st.write("")
with panel("Product catalogue performance", "Order, unit, revenue, and pricing detail", "Data table"):
    if shown.empty:
        empty_state()
    else:
        display = shown.rename(columns={"product_id": "Product", "category_name": "Category", "units_sold": "Units sold", "orders": "Orders", "merchandise_revenue_brl": "Revenue (BRL)", "average_selling_price_brl": "Avg. price (BRL)"})
        dataframe(display, height=390)

