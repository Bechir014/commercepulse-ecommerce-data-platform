import pandas as pd
import plotly.express as px
import streamlit as st
from client import load, setup_page
from ui import COLORS, as_numeric, dataframe, empty_state, integer, kpi_card, panel, polish_figure

setup_page(
    "Customer Satisfaction",
    "Track review quality, negative-feedback exposure, and the shape of customer sentiment.",
    "Experience intelligence",
)

reviews = as_numeric(pd.DataFrame(load("/api/v1/reviews/summary")), ["review_score", "review_count", "review_percentage"])

total_reviews = reviews["review_count"].sum() if not reviews.empty else 0
negative = reviews.loc[reviews["is_negative"], "review_count"].sum() if not reviews.empty else 0
negative_rate = 100 * negative / total_reviews if total_reviews else 0
average_score = (reviews["review_score"] * reviews["review_count"]).sum() / total_reviews if total_reviews else 0
five_star = reviews.loc[reviews["review_score"] == 5, "review_count"].sum() if not reviews.empty else 0
five_star_rate = 100 * five_star / total_reviews if total_reviews else 0

cards = st.columns(4, gap="medium")
with cards[0]:
    kpi_card("Reviews received", integer(total_reviews), "All submitted scores", "#")
with cards[1]:
    kpi_card("Average score", f"{average_score:.2f} / 5", "Weighted by review volume", "★")
with cards[2]:
    kpi_card("Negative review rate", f"{negative_rate:.1f}%", "Scores one and two", "!")
with cards[3]:
    kpi_card("Five-star share", f"{five_star_rate:.1f}%", "Highest satisfaction tier", "✓")

st.write("")
left, right = st.columns([1.55, 1], gap="medium")
with left:
    with panel("Review score distribution", "Volume and share of customer scores", "Sentiment"):
        if reviews.empty:
            empty_state()
        else:
            colors = [COLORS["danger"] if bool(value) else COLORS["primary"] for value in reviews["is_negative"]]
            figure = px.bar(reviews, x="review_score", y="review_count")
            figure.update_traces(marker_color=colors, marker_line_width=0, text=reviews["review_percentage"].map(lambda value: f"{value:.1f}%"), textposition="outside", hovertemplate="Score %{x}<br><b>%{y:,} reviews</b><extra></extra>")
            figure.update_xaxes(title="Review score", tickmode="linear", dtick=1)
            figure.update_yaxes(title="Reviews")
            st.plotly_chart(polish_figure(figure, height=390), width="stretch", config={"displayModeBar": False})
with right:
    with panel("Experience mix", "Positive, neutral, and negative review share", "Composition"):
        if reviews.empty:
            empty_state()
        else:
            mix = pd.DataFrame({
                "sentiment": ["Positive", "Neutral", "Negative"],
                "reviews": [reviews.loc[reviews["review_score"] >= 4, "review_count"].sum(), reviews.loc[reviews["review_score"] == 3, "review_count"].sum(), negative],
            })
            figure = px.pie(mix, names="sentiment", values="reviews", hole=.67, color="sentiment", color_discrete_map={"Positive": COLORS["secondary"], "Neutral": COLORS["accent"], "Negative": COLORS["danger"]})
            figure.update_traces(textinfo="percent", textposition="outside", hovertemplate="%{label}<br><b>%{value:,} reviews</b><extra></extra>")
            figure.update_layout(annotations=[dict(text=f"{average_score:.1f}<br><span style='font-size:11px'>avg. score</span>", x=.5, y=.5, showarrow=False, font=dict(color="#172033", size=18))])
            st.plotly_chart(polish_figure(figure, height=390, legend=True), width="stretch", config={"displayModeBar": False})

st.write("")
with panel("Review quality detail", "Exact review counts and percentages by score", "Data table"):
    if reviews.empty:
        empty_state()
    else:
        display = reviews.rename(columns={"review_score": "Score", "review_count": "Reviews", "review_percentage": "Share (%)", "is_negative": "Negative"})
        dataframe(display, height=280)

