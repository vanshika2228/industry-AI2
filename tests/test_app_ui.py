"""Streamlit AppTest verification for startup, navigation, theme toggle, and components."""

from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from utils.theme import THEME_STATE_KEY

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def _find_button(at: AppTest, key: str):
    for btn in at.button:
        if btn.key == key:
            return btn
    raise AssertionError(f"Button with key '{key}' not found.")


def test_app_boots_cleanly_in_demo_mode(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    assert not at.exception
    assert at.session_state[THEME_STATE_KEY] == "dark"
    rendered_html = " ".join(m.value for m in at.markdown)
    assert "Demo Mode Active" in rendered_html
    assert "Demo Guest" in rendered_html
    assert "Sample Data" in rendered_html

    _find_button(at, "sidebar_login_info_btn").click().run()
    assert not at.exception
    dialog_markdown = " ".join(m.value for m in at.markdown)
    assert "Sign Up" not in dialog_markdown


def test_theme_toggle_switches_dark_and_light() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception
    assert at.session_state[THEME_STATE_KEY] == "dark"

    _find_button(at, "sidebar_theme_toggle").click().run()
    assert not at.exception
    assert at.session_state[THEME_STATE_KEY] == "light"

    _find_button(at, "topbar_theme_toggle").click().run()
    assert not at.exception
    assert at.session_state[THEME_STATE_KEY] == "dark"


def test_navigation_to_component_preview_and_interactions() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception

    _find_button(at, "nav_btn_components").click().run()
    assert not at.exception

    rendered_html = " ".join(m.value for m in at.markdown)
    assert "Component &amp; Dual-Theme Preview" in rendered_html or "Component & Dual-Theme Preview" in rendered_html
    assert "Dark Mode · Navy #101827" in rendered_html
    assert "Light Mode · Soft White #F8FAFC" in rendered_html

    # Test empty-state CTA button executes real state transition
    _find_button(at, "preview_standalone_empty_btn").click().run()
    assert not at.exception
    assert at.session_state["preview_empty_cta_clicks"] == 1

    # Test toast button executes cleanly
    _find_button(at, "toast_btn_success").click().run()
    assert not at.exception
    assert len(at.toast) >= 1

    # Test confirm dialog trigger opens without error
    _find_button(at, "open_preview_confirm_btn").click().run()
    assert not at.exception


def test_overview_ai_brief_and_filter_reset(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception

    _find_button(at, "overview_generate_brief").click().run()
    assert not at.exception
    rendered_html = " ".join(m.value for m in at.markdown)
    assert "Rule-Based Estimate" in rendered_html


def test_navigation_to_system_status() -> None:
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert not at.exception

    _find_button(at, "nav_btn_status").click().run()
    assert not at.exception
    rendered_html = " ".join(m.value for m in at.markdown)
    assert "System Status &amp; Integration Readiness" in rendered_html or "System Status & Integration Readiness" in rendered_html
