"""INDUSTRIA AI — Main Streamlit Application Entrypoint."""

from __future__ import annotations

import streamlit as st

from backend.auth_service import (
    get_current_user_session,
    sign_in_user,
    sign_out_current_user,
)
from components import NavigationItem, render_app_shell
from config import get_public_settings
from utils.theme import init_theme


def main() -> None:
    """Configure Streamlit, register hidden navigation, render custom shell, and run view."""
    settings = get_public_settings()

    st.set_page_config(
        page_title=f"{settings.app_name} — {settings.app_tagline}",
        page_icon="⚙️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    active_theme = init_theme(default_theme=settings.default_theme)

    overview_page = st.Page(
        "views/overview.py",
        title="Overview",
        icon=":material/dashboard:",
        url_path="overview",
        default=True,
    )
    preview_page = st.Page(
        "views/component_preview.py",
        title="Component Preview",
        icon=":material/palette:",
        url_path="components",
    )
    status_page = st.Page(
        "views/system_status.py",
        title="System Status",
        icon=":material/monitor_heart:",
        url_path="status",
    )

    nav_items = [
        NavigationItem(key="overview", label="Overview", icon="📊", page=overview_page),
        NavigationItem(key="components", label="Component Preview", icon="🎨", page=preview_page),
        NavigationItem(key="status", label="System Status", icon="🩺", page=status_page),
    ]

    # position="hidden" guarantees the default Streamlit sidebar page list never renders.
    active_page = st.navigation(
        [overview_page, preview_page, status_page],
        position="hidden",
    )

    active_item = next(
        (item for item in nav_items if item.page == active_page),
        nav_items[0],
    )

    render_app_shell(
        nav_items=nav_items,
        active_key=active_item.key,
        page_title=active_item.label,
        breadcrumb=f"{settings.app_name} / Phase 1",
        settings=settings,
        active_theme=active_theme,
        current_user=get_current_user_session(),
        on_login=sign_in_user,
        on_sign_out=sign_out_current_user,
    )

    active_page.run()


if __name__ == "__main__":
    main()
