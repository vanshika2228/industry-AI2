"""Reusable UI component library for INDUSTRIA AI."""

from __future__ import annotations

from components.charts import apply_plotly_theme, render_plotly_chart
from components.confirm_dialog import open_confirm_dialog
from components.data_table import render_data_table
from components.empty_state import render_empty_state
from components.kpi_card import render_kpi_card
from components.layout import (
    NavigationItem,
    inject_theme_styles,
    render_app_shell,
    render_demo_banner,
)
from components.section_header import render_section_header
from components.skeleton import render_loading_skeleton
from components.toast import render_inline_alert, show_toast

__all__ = [
    "NavigationItem",
    "apply_plotly_theme",
    "inject_theme_styles",
    "open_confirm_dialog",
    "render_app_shell",
    "render_data_table",
    "render_demo_banner",
    "render_empty_state",
    "render_inline_alert",
    "render_kpi_card",
    "render_loading_skeleton",
    "render_plotly_chart",
    "render_section_header",
    "show_toast",
]
