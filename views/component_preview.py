"""Component Preview view showcasing every reusable component in both Dark and Light themes."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from components import (
    open_confirm_dialog,
    render_data_table,
    render_empty_state,
    render_inline_alert,
    render_kpi_card,
    render_loading_skeleton,
    render_plotly_chart,
    render_section_header,
    show_toast,
)
from utils.theme import ThemeMode, get_active_theme, get_palette, toggle_active_theme
from utils.validation import sanitize_html_text


def _build_preview_chart() -> go.Figure:
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=["Q1", "Q2", "Q3", "Q4"],
            y=[88, 91, 94, 96],
            name="Sample Efficiency (%)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=["Q1", "Q2", "Q3", "Q4"],
            y=[90, 90, 92, 95],
            mode="lines+markers",
            name="Target (%)",
        )
    )
    fig.update_layout(
        title="Sample Quarterly Comparison",
        height=270,
        yaxis_title="Index (%)",
    )
    return fig


def _render_theme_specimen(theme_mode: ThemeMode) -> None:
    """Render an isolated Dark or Light specimen container using CSS token scoping."""
    p = get_palette(theme_mode)
    title = "Dark Mode · Navy #101827" if theme_mode == "dark" else "Light Mode · Soft White #F8FAFC"

    st.markdown(
        f"""
        <div class="ind-theme-specimen" data-theme="{theme_mode}">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:0.5rem;margin-bottom:0.85rem;">
            <strong style="font-size:0.98rem;">{sanitize_html_text(title)}</strong>
            <span class="ind-pill ind-pill--info">{theme_mode.upper()}</span>
          </div>

          <div style="display:flex;flex-wrap:wrap;gap:0.4rem;margin-bottom:0.9rem;">
            <span class="ind-pill" style="border-color:{p.accent_primary};color:{p.accent_primary};">Blue #2563EB</span>
            <span class="ind-pill" style="border-color:{p.accent_secondary};color:{p.accent_secondary};">Cyan #22D3EE</span>
            <span class="ind-pill ind-pill--success">Green #16A34A</span>
            <span class="ind-pill ind-pill--warning">Amber #F59E0B</span>
            <span class="ind-pill">Slate #64748B</span>
          </div>

          <div class="ind-section-header" style="margin-top:0.25rem;">
            <div>
              <div class="ind-section-eyebrow">Section Header</div>
              <div class="ind-section-title" style="font-size:1rem;">Sample Telemetry Card</div>
              <div class="ind-section-subtitle">Scoped token preview</div>
            </div>
            <span class="ind-pill ind-pill--warning">Sample Data</span>
          </div>

          <div class="ind-kpi-card" style="margin-bottom:0.75rem;">
            <div class="ind-kpi-top">
              <span class="ind-kpi-label">Sample Yield Index</span>
              <span class="ind-pill ind-pill--success">Nominal</span>
            </div>
            <div class="ind-kpi-value">96.4%</div>
            <div class="ind-kpi-footer"><span class="ind-kpi-delta--positive">+1.8% vs baseline</span></div>
          </div>

          <div class="ind-alert ind-alert--info" style="margin-bottom:0.75rem;">
            <strong>Inline Toast / Alert:</strong> Theme tokens synchronized.
          </div>

          <div class="ind-skeleton-card" style="margin-bottom:0.75rem;">
            <div class="ind-skeleton-line ind-skeleton-line--sm"></div>
            <div class="ind-skeleton-line ind-skeleton-line--lg"></div>
            <div class="ind-skeleton-line ind-skeleton-line--md"></div>
          </div>

          <div class="ind-empty-state" style="padding:1rem;">
            <div class="ind-empty-icon">📭</div>
            <div class="ind-empty-title" style="font-size:0.92rem;">Empty State Specimen</div>
            <div class="ind-empty-desc" style="font-size:0.78rem;">Consistent spacing and dashed boundary in {theme_mode} mode.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_plotly_chart(
        _build_preview_chart(),
        theme=theme_mode,
        key=f"specimen_chart_{theme_mode}",
    )


def _restore_preview_table() -> None:
    st.session_state["preview_simulate_empty"] = False
    show_toast("Sample preview rows restored.", level="success")


def _on_empty_cta_click() -> None:
    st.session_state["preview_empty_cta_clicks"] = (
        int(st.session_state.get("preview_empty_cta_clicks", 0)) + 1
    )
    show_toast("Empty state action executed.", level="info")


def _on_confirm_action() -> None:
    st.session_state["preview_confirm_count"] = (
        int(st.session_state.get("preview_confirm_count", 0)) + 1
    )
    show_toast("Confirmed action recorded.", level="success")


def render() -> None:
    """Render the interactive Component & Dual-Theme Preview page."""
    active_theme = get_active_theme()

    render_section_header(
        eyebrow="Design System · Component Library",
        title="Component & Dual-Theme Preview",
        subtitle=(
            "Inspect every reusable primitive and Plotly chart simultaneously in Dark and Light "
            "specimens, or toggle the live application theme."
        ),
        badge=f"Active: {active_theme.title()}",
    )

    bar_left, bar_right = st.columns([3, 1], vertical_alignment="center")
    with bar_left:
        st.caption(
            "Design Tokens: Navy `#101827` · Blue `#2563EB` · Cyan `#22D3EE` · "
            "Soft White `#F8FAFC` · Slate `#64748B` · Green `#16A34A` · Amber `#F59E0B`"
        )
    with bar_right:
        toggle_label = "Toggle App to Light" if active_theme == "dark" else "Toggle App to Dark"
        if st.button(toggle_label, key="preview_theme_toggle_btn", type="primary", use_container_width=True):
            toggle_active_theme()
            st.rerun()

    render_section_header(
        eyebrow="Side-by-Side Comparison",
        title="Dark vs. Light Theme Specimens",
        subtitle="Both themes rendered concurrently using isolated CSS variable scopes and matching Plotly layouts.",
    )
    dark_col, light_col = st.columns(2, gap="large")
    with dark_col:
        _render_theme_specimen("dark")
    with light_col:
        _render_theme_specimen("light")

    render_section_header(
        eyebrow="Interactive Gallery",
        title="Live Reusable Components (Responds to App Theme Toggle)",
        subtitle="Every control below executes a real state transition, toast, or dialog callback.",
    )

    # 1. KPI Cards
    kpi_cols = st.columns(3)
    with kpi_cols[0]:
        render_kpi_card(
            label="Sample Active Nodes",
            value="128",
            delta="+6 this week",
            delta_tone="positive",
            badge="Sample Data",
            badge_tone="info",
        )
    with kpi_cols[1]:
        render_kpi_card(
            label="Rule-Based Threshold Alerts",
            value="4",
            delta="2 elevated",
            delta_tone="warning",
            badge="Rule-Based Estimate",
            badge_tone="warning",
        )
    with kpi_cols[2]:
        render_kpi_card(
            label="Sample Sync Latency",
            value="42 ms",
            delta="Within SLA",
            delta_tone="neutral",
            badge="Sample Data",
            badge_tone="success",
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # 2. Data Table + Empty State Toggle
    if "preview_simulate_empty" not in st.session_state:
        st.session_state["preview_simulate_empty"] = False

    st.checkbox(
        "Simulate empty table state (to preview Data Table fallback)",
        key="preview_simulate_empty",
    )

    sample_df = pd.DataFrame(
        [
            {"Component": "KPI Card", "Theme Support": "Dark & Light", "Status": "Ready"},
            {"Component": "Data Table", "Theme Support": "Dark & Light", "Status": "Ready"},
            {"Component": "Confirm Dialog", "Theme Support": "Dark & Light", "Status": "Ready"},
        ]
    )
    if st.session_state["preview_simulate_empty"]:
        sample_df = sample_df.iloc[0:0]

    render_data_table(
        sample_df,
        caption="Component matrix specimen (Sample Data)",
        is_sample_data=True,
        empty_title="Simulated Empty Table",
        empty_description="Click below to restore the sample component rows.",
        empty_action_label="Restore Sample Rows",
        on_empty_action=_restore_preview_table,
        key_prefix="preview_table",
    )

    # 3. Standalone Empty State + Loading Skeleton
    col_empty, col_skel = st.columns(2, gap="large")
    with col_empty:
        render_section_header(
            eyebrow="Component",
            title="Empty State",
            subtitle=f"CTA executions: {st.session_state.get('preview_empty_cta_clicks', 0)}",
        )
        render_empty_state(
            title="No Custom Views Pinned",
            description="Pin a workspace view or trigger an action callback directly from an empty state.",
            action_label="Trigger Sample Action",
            on_action=_on_empty_cta_click,
            key="preview_standalone_empty_btn",
        )
    with col_skel:
        render_section_header(
            eyebrow="Component",
            title="Loading Skeleton (Static Specimen)",
            subtitle="CSS shimmer placeholders only — zero artificial sleep timers.",
        )
        render_loading_skeleton(cards=2)

    # 4. Toasts, Inline Alerts, and Confirm Dialog
    col_toast, col_dialog = st.columns(2, gap="large")
    with col_toast:
        render_section_header(
            eyebrow="Notifications",
            title="Toast & Inline Alerts",
            subtitle="Fire live toasts and inspect status-token banners.",
        )
        t_cols = st.columns(4)
        if t_cols[0].button("Info", key="toast_btn_info", use_container_width=True):
            show_toast("Informational notice from INDUSTRIA AI.", level="info")
        if t_cols[1].button("Success", key="toast_btn_success", use_container_width=True):
            show_toast("Operation completed cleanly.", level="success")
        if t_cols[2].button("Warning", key="toast_btn_warning", use_container_width=True):
            show_toast("Demo Mode: sample data active.", level="warning")
        if t_cols[3].button("Error", key="toast_btn_error", use_container_width=True):
            show_toast("Simulated error notification.", level="error")

        render_inline_alert("Info", "System telemetry nominal (Sample Data).", level="info")
        render_inline_alert("Warning", "Rule-based estimates are non-ML indicators.", level="warning")

    with col_dialog:
        render_section_header(
            eyebrow="Modal Interaction",
            title="Confirm Dialog",
            subtitle=f"Confirmed actions this session: {st.session_state.get('preview_confirm_count', 0)}",
        )
        st.write("Click below to open an accessible `@st.dialog` confirmation modal.")
        if st.button("Open Confirm Dialog", type="primary", key="open_preview_confirm_btn"):
            open_confirm_dialog(
                title="Confirm Sample Configuration",
                message="Proceeding will increment the verified confirmation counter for this session.",
                confirm_label="Confirm Action",
                cancel_label="Cancel",
                on_confirm=_on_confirm_action,
                key_prefix="preview_modal",
            )

    # 5. Native Streamlit Widgets
    render_section_header(
        eyebrow="Native Widgets",
        title="Restyled Streamlit Controls",
        subtitle="Verify inputs, tabs, and expanders inherit the active Dark or Light palette.",
    )
    tab_inputs, tab_expander = st.tabs(["Form Controls", "Expander & Summary"])
    with tab_inputs:
        w1, w2, w3 = st.columns(3)
        with w1:
            st.text_input("Sample Facility Name", value="North Assembly Hub", key="preview_widget_input")
        with w2:
            st.selectbox(
                "Sample Sector",
                options=["Industrial Manufacturing", "Healthcare", "Retail"],
                key="preview_widget_select",
            )
        with w3:
            st.slider("Alert Sensitivity", min_value=1, max_value=100, value=70, key="preview_widget_slider")
    with tab_expander:
        with st.expander("Inspect Active Palette Tokens", expanded=True):
            p = get_palette(active_theme)
            st.json(
                {
                    "mode": p.mode,
                    "bg_app": p.bg_app,
                    "bg_surface": p.bg_surface,
                    "accent_primary": p.accent_primary,
                    "accent_secondary": p.accent_secondary,
                    "status_success": p.status_success,
                    "status_warning": p.status_warning,
                }
            )


render()
