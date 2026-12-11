"""Reusable empty state component with optional real callback action."""

from __future__ import annotations

from collections.abc import Callable

import streamlit as st

from utils.validation import sanitize_html_text


def render_empty_state(
    title: str,
    description: str,
    icon: str = "📭",
    action_label: str | None = None,
    on_action: Callable[[], None] | None = None,
    key: str = "empty_state_action",
) -> bool:
    """Render an empty-state panel.

    A button is shown only when both ``action_label`` and ``on_action`` are supplied,
    preventing dead buttons.
    """
    safe_title = sanitize_html_text(title)
    safe_desc = sanitize_html_text(description)
    safe_icon = sanitize_html_text(icon)

    st.markdown(
        f"""
        <div class="ind-empty-state">
          <div class="ind-empty-icon">{safe_icon}</div>
          <h4 class="ind-empty-title">{safe_title}</h4>
          <p class="ind-empty-desc">{safe_desc}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if action_label and on_action is not None:
        col_left, col_center, col_right = st.columns([1, 2, 1])
        with col_center:
            if st.button(action_label, key=key, use_container_width=True):
                on_action()
                return True
    return False
