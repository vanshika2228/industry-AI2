"""Custom sidebar, top bar, Demo Mode banner, and CSS token injector."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import streamlit as st

from config import STYLES_DIR, AppSettings
from utils.errors import format_user_error
from utils.theme import ThemeMode, get_palette, toggle_active_theme
from utils.validation import sanitize_html_text


@dataclass(frozen=True)
class NavigationItem:
    """Descriptor for custom sidebar navigation items backed by ``st.Page``."""

    key: str
    label: str
    icon: str
    page: Any


@lru_cache(maxsize=2)
def _load_css_bundle() -> str:
    """Load base design tokens and theme CSS files once."""
    tokens_path = STYLES_DIR / "tokens.css"
    theme_path = STYLES_DIR / "theme.css"
    parts: list[str] = []
    if tokens_path.exists():
        parts.append(tokens_path.read_text(encoding="utf-8"))
    if theme_path.exists():
        parts.append(theme_path.read_text(encoding="utf-8"))
    return "\n".join(parts)


def _active_root_vars(theme: ThemeMode) -> str:
    """Generate ``:root`` variable overrides for the active theme."""
    p = get_palette(theme)
    if theme == "dark":
        extra = """
        --bg-surface-hover: #1D2940;
        --bg-input: #0F172A;
        --accent-glow: rgba(34, 211, 238, 0.16);
        --status-success-bg: rgba(22, 163, 74, 0.16);
        --status-warning-bg: rgba(245, 158, 11, 0.16);
        --status-info: #22D3EE;
        --status-info-bg: rgba(34, 211, 238, 0.14);
        --status-danger-bg: rgba(239, 68, 68, 0.16);
        --border-strong: rgba(34, 211, 238, 0.36);
        --shadow-card: 0 8px 24px rgba(2, 6, 23, 0.32);
        --shadow-hover: 0 12px 28px rgba(37, 99, 235, 0.18);
        """
    else:
        extra = """
        --bg-surface-hover: #F1F5F9;
        --bg-input: #FFFFFF;
        --accent-glow: rgba(37, 99, 235, 0.12);
        --status-success-bg: rgba(22, 163, 74, 0.12);
        --status-warning-bg: rgba(245, 158, 11, 0.14);
        --status-info: #2563EB;
        --status-info-bg: rgba(37, 99, 235, 0.10);
        --status-danger-bg: rgba(220, 38, 38, 0.10);
        --border-strong: rgba(37, 99, 235, 0.36);
        --shadow-card: 0 6px 18px rgba(16, 24, 39, 0.06);
        --shadow-hover: 0 10px 24px rgba(37, 99, 235, 0.12);
        """

    input_bg = "#0F172A" if theme == "dark" else "#FFFFFF"
    return f"""
    :root {{
      --bg-app: {p.bg_app};
      --bg-sidebar: {p.bg_sidebar};
      --bg-surface: {p.bg_surface};
      --bg-glass: {p.bg_glass};
      --text-primary: {p.text_primary};
      --text-secondary: {p.text_secondary};
      --text-muted: {p.text_muted};
      --accent-primary: {p.accent_primary};
      --accent-secondary: {p.accent_secondary};
      --status-success: {p.status_success};
      --status-warning: {p.status_warning};
      --status-danger: {p.status_danger};
      --border-subtle: {p.border_subtle};
      {extra}
    }}

    input:-webkit-autofill,
    input:-webkit-autofill:hover,
    input:-webkit-autofill:focus,
    input:-webkit-autofill:active {{
      -webkit-box-shadow: 0 0 0 1000px {input_bg} inset !important;
      box-shadow: 0 0 0 1000px {input_bg} inset !important;
      -webkit-text-fill-color: {p.text_primary} !important;
      caret-color: {p.text_primary} !important;
      transition: background-color 50000s ease-in-out 0s !important;
    }}
    """


def inject_theme_styles(theme: ThemeMode) -> None:
    """Inject centralized design tokens, active theme overrides, and widget CSS."""
    css_bundle = _load_css_bundle()
    root_vars = _active_root_vars(theme)
    st.markdown(f"<style>{css_bundle}\n{root_vars}</style>", unsafe_allow_html=True)


def render_demo_banner(missing_integrations: tuple[str, ...]) -> None:
    """Display a clear banner when Supabase or AI keys are absent."""
    if not missing_integrations:
        return
    joined = sanitize_html_text(", ".join(missing_integrations))
    st.markdown(
        f"""
        <div class="ind-demo-banner" role="status">
          <div>
            <strong>Demo Mode Active</strong>
            <div class="ind-demo-banner-sub">
              Missing configuration: {joined}. Showing labelled <strong>Sample Data</strong>
              and deterministic <strong>Rule-Based Estimates</strong> (live persistence and
              cloud AI are disabled).
            </div>
          </div>
          <span class="ind-pill ind-pill--warning">Demo Mode</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _open_login_info_dialog(
    settings: AppSettings,
    status_page: Any | None,
    current_user: Any | None = None,
    on_login: Callable[[str, str], Any] | None = None,
    on_sign_out: Callable[[], Any] | None = None,
) -> None:
    """Display Login and Session Info flows inside a modal dialog."""

    @st.dialog("Account & Login")
    def _dialog() -> None:
        is_signed_in = bool(getattr(current_user, "authenticated", False))
        tab_login, tab_info = st.tabs(["Login", "Session Info"])

        with tab_login:
            if is_signed_in and current_user is not None:
                st.success(f"Logged in as **{current_user.full_name}** ({current_user.email})")
                if on_sign_out is not None and st.button(
                    "🚪 Logout",
                    key="dialog_login_tab_signout_btn",
                    type="primary",
                    use_container_width=True,
                ):
                    on_sign_out()
                    st.rerun()
            else:
                st.caption(
                    "Log in with your email and password via Supabase Auth."
                    if settings.supabase_configured
                    else "Supabase is not configured in .env; credentials will be validated locally only."
                )
                with st.form("dialog_login_form", clear_on_submit=False):
                    li_email = st.text_input("Work Email", placeholder="name@company.com")
                    li_password = st.text_input("Password", type="password", placeholder="Enter password")
                    li_btn_label = "Login" if settings.supabase_configured else "Validate Login"
                    li_submitted = st.form_submit_button(
                        li_btn_label,
                        type="primary",
                        use_container_width=True,
                    )

                if li_submitted:
                    try:
                        if on_login is None:
                            st.warning("Login service is not wired in this view.")
                        else:
                            outcome = on_login(li_email, li_password)
                            if outcome.success and outcome.authenticated_now:
                                st.success(f"**{outcome.title}:** {outcome.message}")
                                st.rerun()
                            elif outcome.success:
                                st.info(f"**{outcome.title}:** {outcome.message}")
                            else:
                                st.error(f"**{outcome.title}:** {outcome.message}")
                    except Exception as exc:
                        st.error(format_user_error(exc))

                st.caption("Forgot password? Phase 2 adds in-app 6-digit emailed OTP verification.")

        with tab_info:
            if is_signed_in and current_user is not None:
                st.success(f"Logged in as **{current_user.full_name}** ({current_user.email})")
                st.markdown(
                    f"""
                    - **Workspace:** `{current_user.organization_name}`
                    - **Industry:** `{current_user.industry}`
                    - **Role Status:** `{current_user.role_label}`
                    - **Supabase Auth:** `Configured`
                    """
                )
                if on_sign_out is not None and st.button(
                    "🚪 Logout",
                    key="dialog_signout_btn",
                    type="primary",
                    use_container_width=True,
                ):
                    on_sign_out()
                    st.rerun()
            else:
                st.markdown(
                    f"""
                    - **Current Session:** Demo Guest (`Unauthenticated`)
                    - **Active Workspace:** `Sample Tenant (Demo)`
                    - **Supabase Auth:** `{"Configured (Live Login Ready)" if settings.supabase_configured else "Not configured (.env missing)"}`
                    - **Password Reset Flow:** Emailed 6-digit OTP code entered directly in-app (Phase 2)
                    """
                )
            st.markdown("**Role Hierarchy (Enforced via Postgres RLS in Phase 2):**")
            st.markdown(
                """
                1. `Super Admin` — Platform-wide administration (cannot be self-assigned)
                2. `Organization Admin` — Tenant settings, member invites, and role management
                3. `Manager` — Operational approvals, scheduling, and team oversight
                4. `Analyst` — Cross-module reporting, exports, and AI analytics
                5. `Operator` — Floor execution, inspections, and stock updates
                """
            )

        col1, col2 = st.columns(2)
        with col1:
            if status_page is not None and st.button(
                "View System Status",
                key="login_dialog_status_btn",
                use_container_width=True,
            ):
                st.switch_page(status_page)
        with col2:
            if st.button(
                "Close",
                key="login_dialog_close_btn",
                use_container_width=True,
            ):
                st.rerun()

    _dialog()


def render_app_shell(
    nav_items: list[NavigationItem],
    active_key: str,
    page_title: str,
    breadcrumb: str,
    settings: AppSettings,
    active_theme: ThemeMode,
    current_user: Any | None = None,
    on_login: Callable[[str, str], Any] | None = None,
    on_sign_out: Callable[[], Any] | None = None,
) -> None:
    """Render the custom sidebar, top bar, and Demo Mode banner."""
    inject_theme_styles(active_theme)

    with st.sidebar:
        st.markdown(
            f"""
            <div class="ind-brand-box">
              <div class="ind-brand-title">
                <span class="ind-brand-dot"></span>
                <span>{sanitize_html_text(settings.app_name)}</span>
              </div>
              <p class="ind-brand-tagline">{sanitize_html_text(settings.app_tagline)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="ind-sidebar-section-label">Workspace</div>',
            unsafe_allow_html=True,
        )
        is_signed_in = bool(getattr(current_user, "authenticated", False))
        tenant_label = (
            str(current_user.organization_name)
            if is_signed_in and current_user is not None
            else ("Sample Tenant (Demo)" if settings.is_demo_mode else "Workspace Ready")
        )
        st.markdown(
            f'<span class="ind-pill ind-pill--info">{sanitize_html_text(tenant_label)}</span>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="ind-sidebar-section-label">Navigation</div>',
            unsafe_allow_html=True,
        )
        for item in nav_items:
            is_current = item.key == active_key
            btn_type = "primary" if is_current else "secondary"
            if st.button(
                f"{item.icon}  {item.label}",
                key=f"nav_btn_{item.key}",
                type=btn_type,
                use_container_width=True,
            ):
                if not is_current:
                    st.switch_page(item.page)

        st.markdown(
            '<div class="ind-sidebar-section-label">Appearance</div>',
            unsafe_allow_html=True,
        )
        next_label = "Switch to Light Mode" if active_theme == "dark" else "Switch to Dark Mode"
        theme_icon = "☀️" if active_theme == "dark" else "🌙"
        if st.button(
            f"{theme_icon}  {next_label}",
            key="sidebar_theme_toggle",
            use_container_width=True,
        ):
            toggle_active_theme()
            st.rerun()

        st.markdown(
            '<div class="ind-sidebar-section-label">Login &amp; Session</div>',
            unsafe_allow_html=True,
        )
        if is_signed_in and current_user is not None:
            auth_label = f"{current_user.full_name} ({current_user.email})"
            role_meta = f"{current_user.role_label} · {current_user.industry}"
        else:
            auth_label = (
                "Demo Guest (Unauthenticated)"
                if not settings.supabase_configured
                else "Not Signed In (Supabase Auth Ready)"
            )
            role_meta = f"Role: Preview · Tenant: {tenant_label}"

        st.markdown(
            f"""
            <div class="ind-account-card">
              <div class="ind-account-name">👤 {sanitize_html_text(auth_label)}</div>
              <div class="ind-account-meta">{sanitize_html_text(role_meta)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        status_item = next((item for item in nav_items if item.key == "status"), None)
        btn_text = "👤  Account & Session" if is_signed_in else "🔑  Login"
        if st.button(
            btn_text,
            key="sidebar_login_info_btn",
            use_container_width=True,
        ):
            _open_login_info_dialog(
                settings,
                status_item.page if status_item else None,
                current_user=current_user,
                on_login=on_login,
                on_sign_out=on_sign_out,
            )
        if is_signed_in and on_sign_out is not None:
            if st.button(
                "🚪  Logout",
                key="sidebar_signout_btn",
                use_container_width=True,
            ):
                on_sign_out()
                st.rerun()

        st.markdown(
            '<div class="ind-sidebar-section-label">Platform Mode</div>',
            unsafe_allow_html=True,
        )
        mode_text = "Demo Mode" if settings.is_demo_mode else "Connected"
        mode_cls = "ind-pill--warning" if settings.is_demo_mode else "ind-pill--success"
        st.markdown(
            f'<span class="ind-pill {mode_cls}">{sanitize_html_text(mode_text)}</span>',
            unsafe_allow_html=True,
        )

    # Custom Top Bar
    mode_badge = (
        '<span class="ind-pill ind-pill--warning">Demo Mode</span>'
        if settings.is_demo_mode
        else '<span class="ind-pill ind-pill--success">Live Integrations</span>'
    )
    theme_badge_label = "Dark · Navy #101827" if active_theme == "dark" else "Light · Soft White #F8FAFC"
    session_badge_label = (
        f"👤 {current_user.email}"
        if is_signed_in and current_user is not None
        else ("👤 Demo Guest" if not settings.supabase_configured else "👤 Login Ready")
    )
    session_badge_cls = "ind-pill--success" if is_signed_in else ""

    top_left, top_right = st.columns([4, 1], vertical_alignment="center")
    with top_left:
        st.markdown(
            f"""
            <div class="ind-topbar">
              <div class="ind-topbar-left">
                <span class="ind-topbar-breadcrumb">{sanitize_html_text(breadcrumb)}</span>
                <h1 class="ind-topbar-title">{sanitize_html_text(page_title)}</h1>
              </div>
              <div class="ind-topbar-meta">
                <span class="ind-pill {session_badge_cls}">{sanitize_html_text(session_badge_label)}</span>
                <span class="ind-pill ind-pill--info">{sanitize_html_text(theme_badge_label)}</span>
                {mode_badge}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with top_right:
        quick_label = "☀️ Light" if active_theme == "dark" else "🌙 Dark"
        if st.button(quick_label, key="topbar_theme_toggle", use_container_width=True):
            toggle_active_theme()
            st.rerun()

    render_demo_banner(settings.missing_integrations)
