"""System status and architectural diagnostics view."""

from __future__ import annotations

import streamlit as st

from backend.health_service import get_system_health
from components import render_inline_alert, render_kpi_card, render_section_header


def render() -> None:
    """Render safe configuration, integration health, and Phase 1 boundary checks."""
    snapshot = get_system_health()
    settings = snapshot.settings

    render_section_header(
        eyebrow="Diagnostics · Safe Status",
        title="System Status & Integration Readiness",
        subtitle="Displays integration readiness without exposing raw secrets or service-role keys.",
        badge="Demo Mode" if snapshot.is_demo_mode else "Connected",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        render_kpi_card(
            label="Runtime Mode",
            value="Demo Mode" if snapshot.is_demo_mode else "Live Ready",
            delta=f"Environment: {settings.app_env}",
            delta_tone="warning" if snapshot.is_demo_mode else "positive",
            badge="Config",
            badge_tone="warning" if snapshot.is_demo_mode else "success",
        )
    with c2:
        render_kpi_card(
            label="Supabase Gateway",
            value=snapshot.database.mode_label,
            delta="Configured" if snapshot.database.configured else "Credentials Missing",
            delta_tone="positive" if snapshot.database.configured else "warning",
            badge="Database Layer",
            badge_tone="info",
        )
    with c3:
        render_kpi_card(
            label="AI Service Layer",
            value=snapshot.ai.mode_label,
            delta=f"{snapshot.ai.provider} ({snapshot.ai.model})",
            delta_tone="positive" if snapshot.ai.configured else "warning",
            badge="AI Layer",
            badge_tone="info",
        )

    render_section_header(
        eyebrow="Integration Details",
        title="Backend & AI Layer Diagnostics",
    )
    render_inline_alert(
        "Database Boundary",
        snapshot.database.detail,
        level="success" if snapshot.database.configured else "warning",
    )
    render_inline_alert(
        "AI Provider Boundary",
        snapshot.ai.detail,
        level="success" if snapshot.ai.configured else "warning",
    )

    render_section_header(
        eyebrow="Access & Session",
        title="Login & Session Info",
        subtitle="Use the Login button in the sidebar to authenticate via Supabase Auth.",
    )
    render_inline_alert(
        "Current Session",
        "Demo Guest (Unauthenticated) · Active Workspace: Sample Tenant (Demo). "
        "Click 'Login' in the sidebar to open the Login modal.",
        level="info",
    )

    with st.container(border=True):
        st.markdown("#### Login & Password Reset")
        st.markdown(
            """
            - **Credentials:** Work Email + Password (validated before submission)
            - **Password Reset:** Emailed 6-digit OTP code entered directly inside the app (Phase 2)
            - **Session Isolation:** One Supabase client per user session (never cached globally)
            - **RBAC Tiers (Phase 2):** `Super Admin`, `Organization Admin`, `Manager`, `Analyst`, `Operator`
            """
        )

    with st.expander("Phase 1 Architecture Guarantees", expanded=True):
        st.markdown(
            """
            - **Layer isolation:** `views/` communicates only with `backend/` and `components/`.
            - **No `pages/` directory:** Navigation is driven exclusively by `st.navigation(..., position="hidden")` and `st.Page`.
            - **Service role protection:** Privileged service-role credentials are never loaded into `AppSettings` or `st.session_state`.
            - **Honest Demo Mode:** Missing external keys automatically fall back to labelled Sample Data and deterministic Rule-Based Estimates.
            """
        )


render()
