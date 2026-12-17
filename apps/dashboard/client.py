"""Small resilient client used by all Streamlit pages."""

from typing import Any

import requests
import streamlit as st

from commercepulse.common.config import get_settings


@st.cache_data(ttl=60, show_spinner=False)
def get_data(path: str, params: dict[str, Any] | None = None) -> Any:
    response = requests.get(f"{get_settings().cp_api_url}{path}", params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def load(path: str, params: dict[str, Any] | None = None) -> Any:
    try:
        return get_data(path, params)
    except requests.RequestException as exc:
        st.error(f"Analytics API unavailable: {exc}")
        st.stop()


def setup_page(title: str, subtitle: str, eyebrow: str = "Business intelligence") -> None:
    """Configure a page and render the shared SaaS application shell."""
    from ui import render_shell

    st.set_page_config(
        page_title=f"{title} | CommercePulse",
        page_icon="📈",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    render_shell(title, subtitle, eyebrow)

