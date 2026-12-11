"""Reusable KPI metric card component."""

from __future__ import annotations

from typing import Literal

import streamlit as st

from utils.validation import sanitize_html_text

DeltaTone = Literal["positive", "warning", "neutral", "negative"]

_ALLOWED_TONES: set[str] = {"positive", "warning", "neutral", "negative"}


def render_kpi_card(
    label: str,
    value: str,
    delta: str = "",
    delta_tone: DeltaTone = "neutral",
    badge: str = "",
    badge_tone: Literal["info", "success", "warning", "danger"] = "info",
) -> None:
    """Render a styled enterprise KPI card using active theme CSS variables."""
    tone = delta_tone if delta_tone in _ALLOWED_TONES else "neutral"
    safe_label = sanitize_html_text(label)
    safe_value = sanitize_html_text(value)
    safe_delta = sanitize_html_text(delta)
    safe_badge = sanitize_html_text(badge)

    badge_html = (
        f'<span class="ind-pill ind-pill--{badge_tone}">{safe_badge}</span>'
        if safe_badge
        else ""
    )
    delta_html = (
        f'<div class="ind-kpi-footer"><span class="ind-kpi-delta--{tone}">{safe_delta}</span></div>'
        if safe_delta
        else ""
    )

    st.markdown(
        f"""
        <div class="ind-kpi-card">
          <div class="ind-kpi-top">
            <span class="ind-kpi-label">{safe_label}</span>
            {badge_html}
          </div>
          <div class="ind-kpi-value">{safe_value}</div>
          {delta_html}
        </div>
        """,
        unsafe_allow_html=True,
    )
