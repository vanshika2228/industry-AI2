"""Reusable data table wrapper with empty-state handling and sample-data labelling."""

from __future__ import annotations

from collections.abc import Callable

import pandas as pd
import streamlit as st

from components.empty_state import render_empty_state
from utils.validation import sanitize_html_text


def render_data_table(
    df: pd.DataFrame,
    caption: str = "",
    is_sample_data: bool = False,
    empty_title: str = "No records match the current view",
    empty_description: str = "Adjust filters or reset your selection to view available records.",
    empty_action_label: str | None = None,
    on_empty_action: Callable[[], None] | None = None,
    key_prefix: str = "table",
) -> None:
    """Render a themed dataframe with automatic empty-state fallback."""
    if df is None or df.empty:
        render_empty_state(
            title=empty_title,
            description=empty_description,
            action_label=empty_action_label,
            on_action=on_empty_action,
            key=f"{key_prefix}_empty_action",
        )
        return

    if is_sample_data or caption:
        parts: list[str] = []
        if is_sample_data:
            parts.append('<span class="ind-pill ind-pill--warning">Sample Data</span>')
        if caption:
            parts.append(f'<span style="color: var(--text-muted); font-size: 0.82rem;">{sanitize_html_text(caption)}</span>')
        st.markdown(
            f'<div style="display:flex;align-items:center;gap:0.6rem;flex-wrap:wrap;margin-bottom:0.5rem;">{" ".join(parts)}</div>',
            unsafe_allow_html=True,
        )

    st.dataframe(df, use_container_width=True, hide_index=True)
