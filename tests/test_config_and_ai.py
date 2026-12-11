"""Unit tests for configuration, validation, AI fallback, and Plotly theming."""

from __future__ import annotations

import plotly.graph_objects as go
import pytest

from ai.service import generate_operational_brief
from backend.auth_service import sign_in_user, sign_up_user
from components.charts import apply_plotly_theme
from config import AppSettings, get_public_settings
from utils.errors import ValidationError
from utils.validation import (
    require_non_empty,
    validate_email,
    validate_password_strength,
    validate_positive_int,
    validate_theme,
)


def test_public_settings_demo_mode_without_keys(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_ROLE_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)

    settings = get_public_settings()
    assert isinstance(settings, AppSettings)
    assert settings.is_demo_mode is True
    assert not hasattr(settings, "supabase_service_role_key")
    assert not hasattr(settings, "gemini_api_key")
    assert "Supabase (URL / Anon Key)" in settings.missing_integrations
    assert "AI Provider (Gemini API Key)" in settings.missing_integrations


def test_ai_service_returns_labelled_rule_based_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setenv("AI_PROVIDER", "gemini")

    res = generate_operational_brief("Check plant posture", context={"uptime_pct": 94.8})
    assert res.is_rule_based_fallback is True
    assert "Rule-Based Estimate" in res.disclaimer
    assert res.provider == "rule_based_demo"


def test_validation_helpers() -> None:
    assert require_non_empty("  Plant A  ", "Facility") == "Plant A"
    assert validate_theme("LIGHT") == "light"
    assert validate_positive_int(3, "Cards", minimum=1, maximum=6) == 3

    with pytest.raises(ValidationError):
        require_non_empty("   ", "Facility")

    with pytest.raises(ValidationError):
        validate_theme("sepia")

    with pytest.raises(ValidationError):
        validate_positive_int(0, "Cards", minimum=1, maximum=6)


def test_plotly_theme_restyling_differs_between_dark_and_light() -> None:
    dark_fig = apply_plotly_theme(go.Figure(), theme="dark")
    light_fig = apply_plotly_theme(go.Figure(), theme="light")

    assert dark_fig.layout.plot_bgcolor == "#162033"
    assert light_fig.layout.plot_bgcolor == "#FFFFFF"
    assert dark_fig.layout.font.color == "#F8FAFC"
    assert light_fig.layout.font.color == "#101827"


def test_auth_preview_validation_and_honesty(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_ANON_KEY", raising=False)

    assert validate_email("  Ops@Example.COM ") == "ops@example.com"
    assert validate_password_strength("StrongPass123") == "StrongPass123"

    with pytest.raises(ValidationError):
        validate_email("not-an-email")

    with pytest.raises(ValidationError):
        validate_password_strength("short")

    sign_in_res = sign_in_user("ops@example.com", "StrongPass123")
    assert sign_in_res.success is False
    assert sign_in_res.authenticated_now is False
    assert "Demo Mode" in sign_in_res.title

    with pytest.raises(ValidationError):
        sign_up_user(
            full_name="Alex Rivera",
            email="alex@example.com",
            organization_name="Northwind Mfg",
            industry="Industrial Manufacturing",
            password="StrongPass123",
            confirm_password="DifferentPassword",
        )

    sign_up_res = sign_up_user(
        full_name="Alex Rivera",
        email="alex@example.com",
        organization_name="Northwind Mfg",
        industry="Industrial Manufacturing",
        password="StrongPass123",
        confirm_password="StrongPass123",
    )
    assert sign_up_res.success is False
    assert sign_up_res.authenticated_now is False
    assert "Demo Mode" in sign_up_res.title
