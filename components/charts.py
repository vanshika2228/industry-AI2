"""Plotly chart restyling helper synchronized with Dark and Light themes."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from utils.theme import ThemeMode, get_active_theme, get_palette


def apply_plotly_theme(fig: go.Figure, theme: ThemeMode | None = None) -> go.Figure:
    """Style a Plotly figure using the active or specified INDUSTRIA AI theme palette."""
    resolved_theme = theme if theme is not None else get_active_theme()
    palette = get_palette(resolved_theme)

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=palette.bg_surface,
        font=dict(
            family="Inter, Segoe UI, sans-serif",
            color=palette.text_primary,
            size=12,
        ),
        title_font=dict(color=palette.text_primary, size=15),
        colorway=[
            palette.accent_primary,
            palette.accent_secondary,
            palette.status_success,
            palette.status_warning,
            palette.text_muted,
        ],
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=palette.text_secondary),
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
        ),
        margin=dict(l=32, r=20, t=48, b=32),
        hoverlabel=dict(
            bgcolor=palette.bg_app,
            bordercolor=palette.accent_secondary,
            font=dict(color=palette.text_primary),
        ),
    )
    fig.update_xaxes(
        gridcolor=palette.grid_color,
        zerolinecolor=palette.grid_color,
        linecolor=palette.border_subtle,
        tickfont=dict(color=palette.text_muted),
        title_font=dict(color=palette.text_secondary),
    )
    fig.update_yaxes(
        gridcolor=palette.grid_color,
        zerolinecolor=palette.grid_color,
        linecolor=palette.border_subtle,
        tickfont=dict(color=palette.text_muted),
        title_font=dict(color=palette.text_secondary),
    )
    return fig


def render_plotly_chart(
    fig: go.Figure,
    theme: ThemeMode | None = None,
    key: str | None = None,
) -> None:
    """Apply theme styling and render a responsive Plotly chart."""
    styled = apply_plotly_theme(fig, theme=theme)
    st.plotly_chart(styled, use_container_width=True, key=key)
