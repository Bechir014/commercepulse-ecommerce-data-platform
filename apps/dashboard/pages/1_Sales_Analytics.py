import pandas as pd
import plotly.express as px
import streamlit as st
from client import load, setup_page
from ui import COLORS, SERIES, as_numeric, brl, empty_state, integer, kpi_card, panel, polish_figure

setup_page(
    "Sales Analytics",
    "Explore revenue composition, category performance, and how customers choose to pay.",
    "Commercial intelligence",
)

monthly = as_numeric(pd.DataFrame(load("/api/v1/sales/monthly")), ["merchandise_revenue_brl", "freight_revenue_brl", "delivered_orders", "average_order_value_brl"])
categories = as_numeric(pd.DataFrame(load("/api/v1/sales/by-category")), ["merchandise_revenue_brl", "orders", "items_sold", "average_selling_price_brl"])
payments = as_numeric(pd.DataFrame(load("/api/v1/analytics/payments")), ["payment_value_brl", "payment_count", "average_payment_value_brl"])

total_revenue = monthly["merchandise_revenue_brl"].sum() if not monthly.empty else 0
total_freight = monthly["freight_revenue_brl"].sum() if not monthly.empty else 0
total_orders = monthly["delivered_orders"].sum() if not monthly.empty else 0
top_category = categories.iloc[0]["category_name"] if not categories.empty else "—"

cards = st.columns(4, gap="medium")
with cards[0]:
    kpi_card("Delivered GMV", brl(total_revenue, compact=True), "Merchandise revenue", "R$")
with cards[1]:
    kpi_card("Freight revenue", brl(total_freight, compact=True), "Reported separately", "⇢")
with cards[2]:
    kpi_card("Delivered orders", integer(total_orders), "Distinct order count", "#")
with cards[3]:
    kpi_card("Leading category", str(top_category).replace("_", " ").title(), "Ranked by GMV", "↗")

st.write("")
with panel("Revenue composition", "Monthly merchandise and freight revenue", "Trend"):
    if monthly.empty:
        empty_state()
    else:
        long = monthly.melt(id_vars="month", value_vars=["merchandise_revenue_brl", "freight_revenue_brl"], var_name="metric", value_name="value")
        long["metric"] = long["metric"].map({"merchandise_revenue_brl": "Merchandise", "freight_revenue_brl": "Freight"})
        figure = px.line(long, x="month", y="value", color="metric", markers=True, color_discrete_sequence=[COLORS["primary"], COLORS["secondary"]])
        figure.update_traces(line_width=3, marker_size=6, hovertemplate="%{x|%b %Y}<br><b>R$ %{y:,.2f}</b><extra></extra>")
        figure.update_xaxes(title=None)
        figure.update_yaxes(title="Revenue (BRL)", tickprefix="R$ ", tickformat="~s")
        st.plotly_chart(polish_figure(figure, height=370, legend=True), width="stretch", config={"displayModeBar": False})

st.write("")
left, right = st.columns([1.45, 1], gap="medium")
with left:
    with panel("Category leaders", "Top product categories ranked by merchandise revenue", "Portfolio"):
        if categories.empty:
            empty_state()
        else:
            shown = categories.nlargest(12, "merchandise_revenue_brl").sort_values("merchandise_revenue_brl")
            figure = px.bar(shown, x="merchandise_revenue_brl", y="category_name", orientation="h", color_discrete_sequence=[COLORS["primary"]])
            figure.update_traces(marker_line_width=0, hovertemplate="<b>%{y}</b><br>R$ %{x:,.2f}<extra></extra>")
            figure.update_xaxes(title="Revenue (BRL)", tickprefix="R$ ", tickformat="~s")
            figure.update_yaxes(title=None, tickfont=dict(size=11))
            st.plotly_chart(polish_figure(figure, height=410), width="stretch", config={"displayModeBar": False})
with right:
    with panel("Payment mix", "Share of processed payment value", "Finance"):
        if payments.empty:
            empty_state()
        else:
            figure = px.pie(payments, names="payment_type", values="payment_value_brl", hole=.62, color_discrete_sequence=SERIES)
            figure.update_traces(textinfo="percent", textposition="outside", hovertemplate="%{label}<br><b>R$ %{value:,.2f}</b><extra></extra>")
            st.plotly_chart(polish_figure(figure, height=410, legend=True), width="stretch", config={"displayModeBar": False})

