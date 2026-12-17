"""Reusable visual system for the CommercePulse Streamlit application."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from html import escape
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

COLORS = {
    "primary": "#635BFF",
    "secondary": "#16B8A6",
    "accent": "#F59E63",
    "danger": "#EF6570",
    "blue": "#4B8BFF",
    "purple": "#9B72F2",
    "muted": "#94A3B8",
}
SERIES = [
    COLORS["primary"],
    COLORS["secondary"],
    COLORS["accent"],
    COLORS["blue"],
    COLORS["purple"],
    COLORS["danger"],
]

APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');

:root {
  --cp-ink: #172033;
  --cp-muted: #667085;
  --cp-primary: #635BFF;
  --cp-border: rgba(148, 163, 184, .22);
  --cp-surface: rgba(255, 255, 255, .88);
  --cp-bg: #F5F7FB;
}

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(circle at 88% 2%, rgba(99, 91, 255, .08), transparent 26rem),
    radial-gradient(circle at 6% 88%, rgba(22, 184, 166, .06), transparent 24rem),
    var(--cp-bg);
  color: var(--cp-ink);
}
[data-testid="stHeader"] { background: transparent; }
[data-testid="stMainBlockContainer"] {
  max-width: 1480px;
  padding: 2.1rem 2.4rem 4rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #12182B 0%, #171D35 58%, #11172A 100%);
  border-right: 1px solid rgba(255,255,255,.06);
  box-shadow: 12px 0 36px rgba(16, 24, 40, .08);
}
[data-testid="stSidebar"] > div { padding-top: .65rem; }
[data-testid="stSidebar"] * { color: #DDE3F0; }
[data-testid="stSidebarNav"] { padding: .4rem .7rem 0; }
[data-testid="stSidebarNav"]::before {
  content: "WORKSPACE";
  display: block;
  margin: .55rem .8rem .7rem;
  color: #78839D;
  font-size: .66rem;
  font-weight: 700;
  letter-spacing: .14em;
}
[data-testid="stSidebarNav"] a {
  border-radius: 10px;
  margin-bottom: .22rem;
  padding: .58rem .72rem;
  transition: background .18s ease, transform .18s ease;
}
[data-testid="stSidebarNav"] a:hover {
  background: rgba(255,255,255,.07);
  transform: translateX(2px);
}
[data-testid="stSidebarNav"] a[aria-current="page"] {
  background: linear-gradient(90deg, rgba(99,91,255,.28), rgba(99,91,255,.10));
  box-shadow: inset 3px 0 0 #8B85FF;
}
[data-testid="stSidebarNav"] a[aria-current="page"] span { color: #FFFFFF; font-weight: 600; }
.cp-brand { padding: .95rem .85rem .55rem; }
.cp-brand-row { display: flex; align-items: center; gap: .72rem; }
.cp-brand-mark {
  width: 38px; height: 38px; border-radius: 11px;
  display: grid; place-items: center;
  background: linear-gradient(145deg, #7A73FF, #5148E8);
  color: white; font-family: 'Manrope', sans-serif; font-weight: 800;
  box-shadow: 0 8px 22px rgba(99,91,255,.36);
}
.cp-brand-name { color: #FFF; font-family: 'Manrope', sans-serif; font-size: 1.02rem; font-weight: 800; }
.cp-brand-sub { color: #8994AE; font-size: .69rem; letter-spacing: .08em; text-transform: uppercase; }
.cp-sidebar-card {
  margin: 1.2rem .7rem .2rem; padding: .85rem;
  border: 1px solid rgba(255,255,255,.08); border-radius: 12px;
  background: rgba(255,255,255,.035);
}
.cp-sidebar-status { display: flex; align-items: center; gap: .5rem; font-size: .78rem; color: #B8C1D4; }
.cp-status-dot { width: 7px; height: 7px; border-radius: 50%; background: #36D6A3; box-shadow: 0 0 0 4px rgba(54,214,163,.10); }
.cp-sidebar-meta { margin-top: .62rem; color: #7F8AA3; font-size: .7rem; line-height: 1.65; }

/* Header */
.cp-page-header { margin-bottom: 1.55rem; }
.cp-header-top { display: flex; justify-content: space-between; gap: 1rem; align-items: flex-start; }
.cp-eyebrow { color: var(--cp-primary); font-size: .7rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase; margin-bottom: .4rem; }
.cp-title { margin: 0; color: var(--cp-ink); font-family: 'Manrope', sans-serif; font-size: clamp(1.65rem, 3vw, 2.25rem); line-height: 1.16; letter-spacing: -.035em; font-weight: 800; }
.cp-subtitle { margin-top: .48rem; max-width: 720px; color: var(--cp-muted); font-size: .92rem; line-height: 1.55; }
.cp-live-badge {
  display: inline-flex; align-items: center; gap: .48rem; white-space: nowrap;
  padding: .48rem .72rem; border: 1px solid rgba(22,184,166,.18); border-radius: 999px;
  background: rgba(22,184,166,.07); color: #087D72; font-size: .72rem; font-weight: 700;
}
.cp-live-badge::before { content: ''; width: 7px; height: 7px; border-radius: 50%; background: #16B8A6; box-shadow: 0 0 0 4px rgba(22,184,166,.10); }

/* KPI cards */
.cp-kpi {
  min-height: 132px; padding: 1.05rem 1.08rem;
  border: 1px solid var(--cp-border); border-radius: 16px;
  background: var(--cp-surface);
  box-shadow: 0 1px 2px rgba(16,24,40,.025), 0 10px 28px rgba(16,24,40,.045);
  backdrop-filter: blur(10px); transition: transform .18s ease, box-shadow .18s ease;
}
.cp-kpi:hover { transform: translateY(-2px); box-shadow: 0 14px 34px rgba(16,24,40,.075); }
.cp-kpi-head { display: flex; justify-content: space-between; gap: .5rem; align-items: center; }
.cp-kpi-label { color: #697386; font-size: .72rem; font-weight: 600; letter-spacing: .01em; }
.cp-kpi-icon {
  width: 30px; height: 30px; border-radius: 9px; display: grid; place-items: center;
  background: rgba(99,91,255,.09); color: var(--cp-primary); font-size: .9rem; font-weight: 700;
}
.cp-kpi-value { margin-top: .72rem; color: var(--cp-ink); font-family: 'Manrope', sans-serif; font-size: 1.48rem; line-height: 1.1; font-weight: 800; letter-spacing: -.035em; white-space: nowrap; }
.cp-kpi-note { margin-top: .48rem; color: #8A94A6; font-size: .69rem; }
.cp-kpi-note strong { color: #087D72; font-weight: 700; }

/* Section cards and native widgets */
[data-testid="stVerticalBlockBorderWrapper"] {
  border: 1px solid var(--cp-border) !important;
  border-radius: 16px !important;
  background: rgba(255,255,255,.82) !important;
  box-shadow: 0 1px 2px rgba(16,24,40,.02), 0 10px 30px rgba(16,24,40,.035) !important;
  padding: .25rem .5rem .5rem !important;
}
.cp-section-head { display: flex; justify-content: space-between; gap: .8rem; align-items: flex-start; padding: .4rem .15rem .05rem; }
.cp-section-title { color: var(--cp-ink); font-family: 'Manrope', sans-serif; font-size: .98rem; font-weight: 800; letter-spacing: -.015em; }
.cp-section-subtitle { margin-top: .2rem; color: #8A94A6; font-size: .72rem; }
.cp-section-kicker { color: #9AA4B5; font-size: .67rem; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; white-space: nowrap; }
div[data-testid="stPlotlyChart"] { border-radius: 12px; overflow: hidden; }
[data-testid="stDataFrame"] { border: 1px solid rgba(148,163,184,.16); border-radius: 12px; overflow: hidden; }
[data-testid="stSelectbox"] label, [data-testid="stMultiSelect"] label { color: #526071; font-size: .76rem; font-weight: 600; }
[data-baseweb="select"] > div { border-color: rgba(148,163,184,.30) !important; border-radius: 10px !important; background: #FFF !important; }
.stButton > button { border-radius: 10px; font-weight: 600; }
hr { border: none; border-top: 1px solid rgba(148,163,184,.18); margin: 1.2rem 0; }
.cp-empty { padding: 2.4rem 1rem; text-align: center; color: #8A94A6; }
.cp-empty-icon { font-size: 1.4rem; margin-bottom: .4rem; }
.cp-empty-title { color: #475467; font-weight: 700; }
.cp-empty-copy { margin-top: .25rem; font-size: .76rem; }
.cp-callout { padding: .8rem 1rem; border-radius: 12px; background: linear-gradient(90deg, rgba(99,91,255,.07), rgba(22,184,166,.05)); border: 1px solid rgba(99,91,255,.12); color: #536079; font-size: .78rem; }

@media (max-width: 900px) {
  [data-testid="stMainBlockContainer"] { padding: 1.4rem 1.1rem 3rem; }
  .cp-header-top { flex-direction: column; }
  .cp-kpi { min-height: 118px; }
}
@media (max-width: 640px) {
  [data-testid="stMainBlockContainer"] { padding: 1.1rem .75rem 2.5rem; }
  .cp-title { font-size: 1.55rem; }
  .cp-kpi-value { font-size: 1.25rem; }
}
</style>
"""


def render_shell(title: str, subtitle: str, eyebrow: str) -> None:
    """Apply the global visual system and render app chrome."""
    st.markdown(APP_CSS, unsafe_allow_html=True)
    st.sidebar.markdown(
        """
        <div class="cp-brand">
          <div class="cp-brand-row">
            <div class="cp-brand-mark">C</div>
            <div><div class="cp-brand-name">CommercePulse</div>
            <div class="cp-brand-sub">Analytics Cloud</div></div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.sidebar.markdown(
        """
        <div class="cp-sidebar-card">
          <div class="cp-sidebar-status"><span class="cp-status-dot"></span>Warehouse connected</div>
          <div class="cp-sidebar-meta">PostgreSQL · Analytics schema<br>Currency · Brazilian Real</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="cp-page-header">
          <div class="cp-header-top">
            <div><div class="cp-eyebrow">{escape(eyebrow)}</div>
            <h1 class="cp-title">{escape(title)}</h1>
            <div class="cp-subtitle">{escape(subtitle)}</div></div>
            <div class="cp-live-badge">Live warehouse</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value: str, note: str, icon: str = "↗") -> None:
    """Render a compact premium KPI card."""
    st.markdown(
        f"""
        <div class="cp-kpi">
          <div class="cp-kpi-head"><div class="cp-kpi-label">{escape(label)}</div>
          <div class="cp-kpi-icon">{escape(icon)}</div></div>
          <div class="cp-kpi-value">{escape(value)}</div>
          <div class="cp-kpi-note">{escape(note)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, subtitle: str, kicker: str | None = None) -> None:
    kicker_html = f'<div class="cp-section-kicker">{escape(kicker)}</div>' if kicker else ""
    st.markdown(
        f"""
        <div class="cp-section-head"><div>
          <div class="cp-section-title">{escape(title)}</div>
          <div class="cp-section-subtitle">{escape(subtitle)}</div>
        </div>{kicker_html}</div>
        """,
        unsafe_allow_html=True,
    )


@contextmanager
def panel(title: str, subtitle: str, kicker: str | None = None) -> Iterator[Any]:
    """Group one analytical visualization in a consistent surface."""
    with st.container(border=True) as container:
        section_header(title, subtitle, kicker)
        yield container


def empty_state(title: str = "No data available", copy: str = "Try a broader filter selection.") -> None:
    st.markdown(
        f'<div class="cp-empty"><div class="cp-empty-icon">◇</div><div class="cp-empty-title">{escape(title)}</div><div class="cp-empty-copy">{escape(copy)}</div></div>',
        unsafe_allow_html=True,
    )


def as_numeric(frame: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    """Convert API decimal strings into chart-friendly numeric values."""
    result = frame.copy()
    for column in columns:
        if column in result:
            result[column] = pd.to_numeric(result[column], errors="coerce")
    return result


def brl(value: float | int | str | None, compact: bool = False) -> str:
    if value is None or pd.isna(value):
        return "—"
    amount = float(value)
    if compact and abs(amount) >= 1_000_000:
        return f"R$ {amount / 1_000_000:.1f}M"
    if compact and abs(amount) >= 1_000:
        return f"R$ {amount / 1_000:.1f}K"
    return f"R$ {amount:,.2f}"


def integer(value: float | int | str | None) -> str:
    if value is None or pd.isna(value):
        return "—"
    return f"{int(float(value)):,}"


def polish_figure(
    figure: go.Figure,
    *,
    height: int = 350,
    legend: bool = False,
    percent_axis: bool = False,
) -> go.Figure:
    """Apply one Plotly language across every page."""
    figure.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=22, b=12),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans, sans-serif", color="#667085", size=12),
        colorway=SERIES,
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor="#172033", bordercolor="#172033", font_color="#FFFFFF"),
        hovermode="x unified" if any(trace.type == "scatter" for trace in figure.data) else "closest",
    )
    figure.update_xaxes(showgrid=False, zeroline=False, linecolor="rgba(148,163,184,.22)", tickfont=dict(color="#8490A3"), title_font=dict(color="#667085"))
    figure.update_yaxes(showgrid=True, gridcolor="rgba(148,163,184,.15)", zeroline=False, tickfont=dict(color="#8490A3"), title_font=dict(color="#667085"))
    if percent_axis:
        figure.update_yaxes(ticksuffix="%")
    return figure


def dataframe(frame: pd.DataFrame, *, height: int = 360) -> None:
    st.dataframe(frame, width="stretch", hide_index=True, height=height)

