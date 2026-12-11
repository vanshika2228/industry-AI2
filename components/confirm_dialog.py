"""Reusable confirmation dialog component built on ``@st.dialog``."""

from __future__ import annotations

from collections.abc import Callable

import streamlit as st


def open_confirm_dialog(
    title: str,
    message: str,
    confirm_label: str = "Confirm",
    cancel_label: str = "Cancel",
    on_confirm: Callable[[], None] | None = None,
    key_prefix: str = "confirm_dialog",
) -> None:
    """Open a modal confirmation dialog that executes ``on_confirm`` when confirmed."""

    @st.dialog(title)
    def _dialog() -> None:
        st.write(message)
        col1, col2 = st.columns(2)
        with col1:
            if st.button(cancel_label, key=f"{key_prefix}_cancel", use_container_width=True):
                st.rerun()
        with col2:
            if st.button(
                confirm_label,
                key=f"{key_prefix}_confirm",
                type="primary",
                use_container_width=True,
            ):
                if on_confirm is not None:
                    on_confirm()
                st.rerun()

    _dialog()
