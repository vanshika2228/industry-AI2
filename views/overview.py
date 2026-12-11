"""Phase 1 Overview view for INDUSTRIA AI."""

from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from backend.demo_data_service import (
    get_overview_kpis,
    get_sample_asset_table,
    get_sample_telemetry_series,
    request_operational_brief,
)
from components import (
    render_data_table,
    render_inline_alert,
    render_kpi_card,
    render_plotly_chart,
    render_section_header,
    show_toast,
)
from utils.errors import format_user_error
from utils.theme import get_active_theme


def _reset_site_filter() -> None:
    st.session_state["overview_site_filter"] = "All"
    st.session_state["overview_min_risk"] = 0
    show_toast("Filters reset to show all sample sites.", level="info")


def render() -> None:
    """Render the Phase 1 Workspace Overview page."""
    theme = get_active_theme()

    render_section_header(
        eyebrow="Phase 1 Foundation · Sample Operations",
        title="Industrial Intelligence Overview",
        subtitle=(
            "Baseline multi-tenant workspace shell demonstrating themed KPIs, "
            "Plotly telemetry, validated table filtering, and provider-agnostic AI fallback."
        ),
        badge="Sample Data",
    )

    kpis = get_overview_kpis()
    cols = st.columns(len(kpis))
    for col, item in zip(cols, kpis):
        with col:
            badge_tone = "warning" if "Rule-Based" in item.badge else "info"
            render_kpi_card(
                label=item.label,
                value=item.value,
                delta=item.delta,
                delta_tone=item.delta_tone,  # type: ignore[arg-type]
                badge=item.badge,
                badge_tone=badge_tone,  # type: ignore[arg-type]
            )

    st.markdown("<div style='height:0.75rem;'></div>", unsafe_allow_html=True)

    chart_col, brief_col = st.columns([3, 2], gap="large")

    with chart_col:
        render_section_header(
            eyebrow="Telemetry Trend",
            title="12-Month Sample Availability vs. Target",
            subtitle="Restyles automatically when switching between Dark and Light mode.",
            badge="Sample Data",
        )
        telemetry_df = get_sample_telemetry_series(periods=12)
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=telemetry_df["Month"],
                y=telemetry_df["Sample Availability (%)"],
                mode="lines+markers",
                name="Sample Availability (%)",
                line=dict(width=3),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=telemetry_df["Month"],
                y=telemetry_df["Target Availability (%)"],
                mode="lines",
                name="Target (94.0%)",
                line=dict(dash="dash", width=2),
            )
        )
        fig.update_layout(
            title="Fleet Availability Trend (Sample Data)",
            yaxis_title="Availability (%)",
            xaxis_title="Period",
            height=340,
        )
        render_plotly_chart(fig, theme=theme, key="overview_availability_chart")

    with brief_col:
        render_section_header(
            eyebrow="AI Service Layer",
            title="Operational Brief",
            subtitle="Uses Gemini when configured; falls back to labelled rule-based logic in Demo Mode.",
            badge="Provider-Agnostic",
        )
        topic = st.text_input(
            "Operational Topic",
            value="Summarize current sample plant availability and review queue",
            key="overview_ai_topic",
        )
        if st.button("Generate Brief", type="primary", key="overview_generate_brief"):
            try:
                response = request_operational_brief(topic)
                st.session_state["overview_last_brief"] = response
                show_toast(
                    f"Generated via {response.provider} ({response.model}).",
                    level="info" if response.is_rule_based_fallback else "success",
                )
            except Exception as exc:
                render_inline_alert("Validation Error", format_user_error(exc), level="error")

        last_brief = st.session_state.get("overview_last_brief")
        if last_brief is not None:
            alert_level = "warning" if last_brief.is_rule_based_fallback else "success"
            render_inline_alert(
                "Output Notice" if last_brief.is_rule_based_fallback else "AI Output",
                last_brief.disclaimer,
                level=alert_level,
            )
            st.write(last_brief.content)
        else:
            render_inline_alert(
                "Ready",
                "Enter a topic and click Generate Brief to test the AI service layer.",
                level="info",
            )

    render_section_header(
        eyebrow="Asset Watchlist",
        title="Sample Asset Risk Register",
        subtitle="Rule-based risk scores are deterministic heuristics on sample data, not ML predictions.",
        badge="Rule-Based Estimate",
    )

    asset_df = get_sample_asset_table()
    f_col1, f_col2 = st.columns([2, 2])
    with f_col1:
        sites = ["All"] + sorted(asset_df["Site (Sample)"].unique().tolist())
        selected_site = st.selectbox(
            "Filter by Sample Site",
            options=sites,
            key="overview_site_filter",
        )
    with f_col2:
        min_risk = st.slider(
            "Minimum Rule-Based Risk Score",
            min_value=0,
            max_value=100,
            value=0,
            key="overview_min_risk",
        )

    filtered_df = asset_df.copy()
    if selected_site != "All":
        filtered_df = filtered_df[filtered_df["Site (Sample)"] == selected_site]
    filtered_df = filtered_df[filtered_df["Rule-Based Risk"] >= min_risk]

    render_data_table(
        filtered_df,
        caption=f"Showing {len(filtered_df)} of {len(asset_df)} sample asset records.",
        is_sample_data=True,
        empty_title="No sample assets match your filter",
        empty_description="Lower the risk threshold or reset site filters to inspect sample rows.",
        empty_action_label="Reset Asset Filters",
        on_empty_action=_reset_site_filter,
        key_prefix="overview_assets",
    )


render()
