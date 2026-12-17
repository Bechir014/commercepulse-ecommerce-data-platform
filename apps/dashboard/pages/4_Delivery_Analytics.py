import pandas as pd
import plotly.express as px
import streamlit as st
from client import load, setup_page
from ui import COLORS, as_numeric, dataframe, empty_state, integer, kpi_card, panel, polish_figure

setup_page(
    "Delivery Analytics",
    "Monitor fulfilment speed, late-delivery exposure, and geographic service quality.",
    "Operations intelligence",
)

delivery = as_numeric(
    pd.DataFrame(load("/api/v1/deliveries/performance")),
    ["orders", "delivered_orders", "average_delivery_days", "average_delivery_delay_days", "late_delivery_percentage"],
)

with st.container(border=True):
    filter_col, context_col = st.columns([1.3, 2], gap="large")
    with filter_col:
        states = sorted(delivery["state"].dropna().unique()) if not delivery.empty else []
        selected = st.multiselect("Customer states", states, default=states)
    with context_col:
        st.markdown('<div class="cp-callout" style="margin-top:1.55rem">Performance is measured from purchase to customer delivery and compared with the original estimated date.</div>', unsafe_allow_html=True)

shown = delivery[delivery["state"].isin(selected)] if selected else delivery.iloc[0:0]
orders = shown["orders"].sum() if not shown.empty else 0
delivered = shown["delivered_orders"].sum() if not shown.empty else 0
delivered_rate = 100 * delivered / orders if orders else 0
avg_days = (shown["average_delivery_days"] * shown["delivered_orders"]).sum() / delivered if delivered else 0
late_rate = (shown["late_delivery_percentage"] * shown["delivered_orders"]).sum() / delivered if delivered else 0

cards = st.columns(4, gap="medium")
with cards[0]:
    kpi_card("Orders monitored", integer(orders), "Across selected states", "#")
with cards[1]:
    kpi_card("Delivered successfully", f"{delivered_rate:.1f}%", f"{integer(delivered)} delivered orders", "✓")
with cards[2]:
    kpi_card("Average delivery time", f"{avg_days:.1f} days", "Purchase to customer", "◷")
with cards[3]:
    kpi_card("Late delivery rate", f"{late_rate:.1f}%", "After estimated date", "!")

st.write("")
left, right = st.columns([1.35, 1], gap="medium")
with left:
    with panel("Late delivery exposure", "Percentage of successful deliveries arriving late", "By state"):
        if shown.empty:
            empty_state("Select at least one state")
        else:
            chart = shown.sort_values("late_delivery_percentage", ascending=False)
            figure = px.bar(chart, x="state", y="late_delivery_percentage", color="average_delivery_days", color_continuous_scale=["#DDD9FF", COLORS["primary"]])
            figure.update_traces(marker_line_width=0, hovertemplate="%{x}<br><b>%{y:.1f}% late</b><extra></extra>")
            figure.update_layout(coloraxis_colorbar=dict(title="Avg. days", thickness=10))
            figure.update_xaxes(title="Customer state")
            figure.update_yaxes(title="Late deliveries")
            st.plotly_chart(polish_figure(figure, height=380, percent_axis=True), width="stretch", config={"displayModeBar": False})
with right:
    with panel("Delivery speed", "Average delivery duration by state", "Lead time"):
        if shown.empty:
            empty_state()
        else:
            chart = shown.sort_values("average_delivery_days")
            figure = px.bar(chart, x="average_delivery_days", y="state", orientation="h", color_discrete_sequence=[COLORS["secondary"]])
            figure.update_traces(marker_line_width=0, hovertemplate="%{y}<br><b>%{x:.1f} days</b><extra></extra>")
            figure.update_xaxes(title="Average days")
            figure.update_yaxes(title=None)
            st.plotly_chart(polish_figure(figure, height=380), width="stretch", config={"displayModeBar": False})

st.write("")
with panel("State-level service detail", "Delivery volume, speed, delay, and late-rate metrics", "Data table"):
    if shown.empty:
        empty_state()
    else:
        display = shown.rename(columns={"state": "State", "orders": "Orders", "delivered_orders": "Delivered", "average_delivery_days": "Avg. delivery days", "average_delivery_delay_days": "Avg. delay days", "late_delivery_percentage": "Late delivery %"})
        dataframe(display, height=330)

