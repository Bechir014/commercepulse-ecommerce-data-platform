import pandas as pd
import plotly.express as px
import streamlit as st
from client import load, setup_page
from ui import COLORS, as_numeric, brl, empty_state, integer, kpi_card, panel, polish_figure

setup_page(
    "Executive Overview",
    "A concise view of commercial performance, customer reach, and operational momentum.",
    "Company snapshot",
)

kpi = load("/api/v1/kpis/overview")
monthly = as_numeric(
    pd.DataFrame(load("/api/v1/sales/monthly")),
    ["merchandise_revenue_brl", "freight_revenue_brl", "average_order_value_brl"],
)
state = as_numeric(
    pd.DataFrame(load("/api/v1/analytics/sales-by-state")),
    ["merchandise_revenue_brl", "freight_revenue_brl", "delivered_orders"],
)
status = as_numeric(pd.DataFrame(load("/api/v1/analytics/order-status")), ["order_count"])

cards = st.columns(5, gap="medium")
with cards[0]:
    kpi_card("Merchandise revenue", brl(kpi["merchandise_revenue_brl"], compact=True), "Delivered-order GMV", "R$")
with cards[1]:
    kpi_card("Total orders", integer(kpi["total_orders"]), "Excludes cancellations", "#")
with cards[2]:
    kpi_card("Average order value", brl(kpi["average_order_value_brl"]), "Merchandise per order", "↗")
with cards[3]:
    kpi_card("Active customers", integer(kpi["total_customers"]), "Distinct customer identities", "◎")
with cards[4]:
    review = kpi.get("average_review_score")
    kpi_card("Average review", f"{float(review):.2f} / 5" if review else "—", "Customer satisfaction", "★")

st.write("")
with panel("Revenue momentum", "Delivered merchandise revenue by purchase month", "Trend"):
    if monthly.empty:
        empty_state()
    else:
        figure = px.area(monthly, x="month", y="merchandise_revenue_brl", markers=True)
        figure.update_traces(
            line=dict(color=COLORS["primary"], width=3),
            marker=dict(size=7, color="#FFFFFF", line=dict(color=COLORS["primary"], width=2)),
            fillcolor="rgba(99,91,255,.10)",
            hovertemplate="%{x|%b %Y}<br><b>R$ %{y:,.2f}</b><extra></extra>",
        )
        figure.update_xaxes(title=None)
        figure.update_yaxes(title="Revenue (BRL)", tickprefix="R$ ", tickformat="~s")
        st.plotly_chart(polish_figure(figure, height=360), width="stretch", config={"displayModeBar": False})

st.write("")
left, right = st.columns([1.5, 1], gap="medium")
with left:
    with panel("Geographic performance", "Delivered revenue across customer states", "Market"):
        if state.empty:
            empty_state()
        else:
            shown = state.sort_values("merchandise_revenue_brl", ascending=False)
            figure = px.bar(shown, x="state", y="merchandise_revenue_brl", color_discrete_sequence=[COLORS["secondary"]])
            figure.update_traces(marker_line_width=0, hovertemplate="%{x}<br><b>R$ %{y:,.2f}</b><extra></extra>")
            figure.update_xaxes(title="Customer state")
            figure.update_yaxes(title="Revenue (BRL)", tickprefix="R$ ", tickformat="~s")
            st.plotly_chart(polish_figure(figure, height=330), width="stretch", config={"displayModeBar": False})
with right:
    with panel("Order health", "Current distribution by fulfilment status", "Operations"):
        if status.empty:
            empty_state()
        else:
            figure = px.pie(
                status,
                names="order_status",
                values="order_count",
                hole=.68,
                color_discrete_sequence=[COLORS["secondary"], COLORS["primary"], COLORS["accent"], COLORS["danger"], COLORS["blue"]],
            )
            figure.update_traces(textposition="outside", textinfo="percent", hovertemplate="%{label}<br><b>%{value:,} orders</b><extra></extra>")
            figure.update_layout(annotations=[dict(text=f"{int(status['order_count'].sum()):,}<br><span style='font-size:11px'>orders</span>", x=.5, y=.5, showarrow=False, font=dict(color="#172033", size=18))])
            st.plotly_chart(polish_figure(figure, height=330, legend=True), width="stretch", config={"displayModeBar": False})

