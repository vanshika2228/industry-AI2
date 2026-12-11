"""CSS shimmer loading skeleton component (no fake delays or sleeps)."""

from __future__ import annotations

import streamlit as st

from utils.validation import validate_positive_int


def render_loading_skeleton(cards: int = 3) -> None:
    """Render shimmer placeholder skeleton cards during genuine loading or preview."""
    count = validate_positive_int(cards, "Skeleton cards", minimum=1, maximum=6)
    cols = st.columns(count)
    for col in cols:
        with col:
            st.markdown(
                """
                <div class="ind-skeleton-card" aria-busy="true" aria-label="Loading placeholder">
                  <div class="ind-skeleton-line ind-skeleton-line--sm"></div>
                  <div class="ind-skeleton-line ind-skeleton-line--lg"></div>
                  <div class="ind-skeleton-line ind-skeleton-line--md"></div>
                </div>
                """,
                unsafe_allow_html=True,
            )
