"""Toast notification and inline alert helper components."""

from __future__ import annotations

from typing import Literal

import streamlit as st

from utils.validation import require_non_empty, sanitize_html_text

AlertLevel = Literal["info", "success", "warning", "error"]

_TOAST_ICONS: dict[AlertLevel, str] = {
    "info": "ℹ️",
    "success": "✅",
    "warning": "⚠️",
    "error": "⛔",
}


def show_toast(message: str, level: AlertLevel = "info") -> None:
    """Trigger a Streamlit toast with a level-matched icon."""
    clean = require_non_empty(message, "Toast message", max_length=240)
    icon = _TOAST_ICONS.get(level, "ℹ️")
    st.toast(clean, icon=icon)


def render_inline_alert(title: str, message: str, level: AlertLevel = "info") -> None:
    """Render a styled inline alert banner mapped to design-system status tokens."""
    safe_title = sanitize_html_text(title)
    safe_message = sanitize_html_text(message)
    css_level = level if level in _TOAST_ICONS else "info"
    st.markdown(
        f"""
        <div class="ind-alert ind-alert--{css_level}">
          <strong>{safe_title}:</strong> {safe_message}
        </div>
        """,
        unsafe_allow_html=True,
    )
