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
    "Customer Analytics",
    "Understand customer value, lifecycle activity, and the RFM segments driving revenue.",
    "Audience intelligence",
)

segments = as_numeric(pd.DataFrame(load("/api/v1/customers/segments")), ["customers", "average_recency_days", "average_frequency", "average_monetary_value_brl", "revenue_contribution_brl"])
activity = as_numeric(pd.DataFrame(load("/api/v1/analytics/customer-activity")), ["new_customers", "returning_customers", "active_customers", "average_orders_to_date"])

total_customers = segments["customers"].sum() if not segments.empty else 0
segment_revenue = segments["revenue_contribution_brl"].sum() if not segments.empty else 0
avg_frequency = (segments["average_frequency"] * segments["customers"]).sum() / total_customers if total_customers else 0
largest_segment = segments.loc[segments["customers"].idxmax(), "segment_label"] if not segments.empty else "—"

cards = st.columns(4, gap="medium")
with cards[0]:
    kpi_card("Segmented customers", integer(total_customers), "Customers with delivered orders", "◎")
with cards[1]:
    kpi_card("Revenue contribution", brl(segment_revenue, compact=True), "Across all RFM segments", "R$")
with cards[2]:
    kpi_card("Average frequency", f"{avg_frequency:.2f}", "Delivered orders per customer", "↻")
with cards[3]:
    kpi_card("Largest segment", str(largest_segment), "By customer count", "◇")

st.write("")
left, right = st.columns([1.3, 1], gap="medium")
with left:
    with panel("Customer value map", "Segment size and revenue contribution", "RFM model"):
        if segments.empty:
            empty_state()
        else:
            figure = px.treemap(segments, path=["segment_label"], values="customers", color="revenue_contribution_brl", color_continuous_scale=["#E9E7FF", COLORS["primary"]])
            figure.update_traces(textinfo="label+value", hovertemplate="<b>%{label}</b><br>%{value:,} customers<extra></extra>", marker_line_width=3, marker_line_color="#FFFFFF")
            figure.update_layout(coloraxis_showscale=False)
            st.plotly_chart(polish_figure(figure, height=390), width="stretch", config={"displayModeBar": False})
with right:
    with panel("Customer lifecycle", "New versus returning customers by month", "Cohorts"):
        if activity.empty:
            empty_state()
        else:
            long = activity.melt(id_vars="month", value_vars=["new_customers", "returning_customers"], var_name="type", value_name="customers")
            long["type"] = long["type"].map({"new_customers": "New", "returning_customers": "Returning"})
            figure = px.bar(long, x="month", y="customers", color="type", barmode="group", color_discrete_sequence=[COLORS["primary"], COLORS["secondary"]])
            figure.update_traces(marker_line_width=0, hovertemplate="%{x|%b %Y}<br><b>%{y:,} customers</b><extra></extra>")
            figure.update_xaxes(title=None)
            figure.update_yaxes(title="Customers")
            st.plotly_chart(polish_figure(figure, height=390, legend=True), width="stretch", config={"displayModeBar": False})

st.write("")
with panel("Segment performance", "Operational profile and value contribution for every segment", "Detail"):
    if segments.empty:
        empty_state()
    else:
        display = segments.rename(columns={"segment_label": "Segment", "customers": "Customers", "average_recency_days": "Avg. recency (days)", "average_frequency": "Avg. frequency", "average_monetary_value_brl": "Avg. value (BRL)", "revenue_contribution_brl": "Revenue (BRL)"})
        dataframe(display, height=310)

