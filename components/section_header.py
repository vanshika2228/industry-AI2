"""Reusable section header component."""

from __future__ import annotations

import streamlit as st

from utils.validation import sanitize_html_text


def render_section_header(
    title: str,
    subtitle: str = "",
    eyebrow: str = "",
    badge: str = "",
) -> None:
    """Render a structured section header with optional eyebrow, subtitle, and badge."""
    safe_title = sanitize_html_text(title)
    safe_subtitle = sanitize_html_text(subtitle)
    safe_eyebrow = sanitize_html_text(eyebrow)
    safe_badge = sanitize_html_text(badge)

    eyebrow_html = f'<div class="ind-section-eyebrow">{safe_eyebrow}</div>' if safe_eyebrow else ""
    subtitle_html = f'<p class="ind-section-subtitle">{safe_subtitle}</p>' if safe_subtitle else ""
    badge_html = f'<span class="ind-pill ind-pill--info">{safe_badge}</span>' if safe_badge else ""

    st.markdown(
        f"""
        <div class="ind-section-header">
          <div>
            {eyebrow_html}
            <h3 class="ind-section-title">{safe_title}</h3>
            {subtitle_html}
          </div>
          <div>{badge_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
