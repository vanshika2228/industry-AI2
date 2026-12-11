"""Application configuration and integration status loader for INDUSTRIA AI.

Secrets are read strictly from environment variables (.env) or Streamlit secrets.
UI layers must only consume ``get_public_settings()``, which never exposes
``SUPABASE_SERVICE_ROLE_KEY`` or raw AI API keys.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv

BASE_DIR: Path = Path(__file__).resolve().parent
ASSETS_DIR: Path = BASE_DIR / "assets"
STYLES_DIR: Path = ASSETS_DIR / "styles"

ThemeMode = Literal["dark", "light"]

# Load local .env if present without overriding explicit process environment variables.
load_dotenv(dotenv_path=BASE_DIR / ".env", override=False)


def _read_secret(key: str, default: str = "") -> str:
    """Read a configuration key from process env first, then ``st.secrets`` if available."""
    env_val = os.getenv(key)
    if env_val is not None and env_val.strip() != "":
        return env_val.strip()

    try:
        import streamlit as st  # Local import keeps non-UI scripts decoupled.

        if key in st.secrets:
            secret_val = st.secrets[key]
            if isinstance(secret_val, str) and secret_val.strip():
                return secret_val.strip()
    except Exception:
        # st.secrets is unavailable or unconfigured in headless CLI / test contexts.
        pass

    return default


@dataclass(frozen=True)
class AppSettings:
    """UI-safe application settings. Never contains service-role or private AI keys."""

    app_name: str
    app_tagline: str
    app_env: str
    default_theme: ThemeMode
    supabase_url: str
    supabase_anon_key_configured: bool
    ai_provider: str
    gemini_model: str
    gemini_configured: bool

    @property
    def supabase_configured(self) -> bool:
        """Return True when both Supabase URL and anon key are configured."""
        return bool(self.supabase_url) and self.supabase_anon_key_configured

    @property
    def ai_configured(self) -> bool:
        """Return True when the configured AI provider has credentials."""
        if self.ai_provider.lower() == "gemini":
            return self.gemini_configured
        return False

    @property
    def is_demo_mode(self) -> bool:
        """Return True whenever Supabase or AI credentials are absent."""
        return not (self.supabase_configured and self.ai_configured)

    @property
    def missing_integrations(self) -> tuple[str, ...]:
        """List unconfigured external integrations for honest Demo Mode messaging."""
        missing: list[str] = []
        if not self.supabase_configured:
            missing.append("Supabase (URL / Anon Key)")
        if not self.ai_configured:
            missing.append("AI Provider (Gemini API Key)")
        return tuple(missing)


@dataclass(frozen=True)
class BackendDatabaseSecrets:
    """Backend-only database credentials. Never import or access in UI modules."""

    supabase_url: str
    supabase_anon_key: str
    supabase_service_role_key: str


@dataclass(frozen=True)
class BackendAISecrets:
    """Backend-only AI provider credentials. Never import or access in UI modules."""

    ai_provider: str
    gemini_api_key: str
    gemini_model: str


def get_public_settings() -> AppSettings:
    """Return UI-safe application settings and integration status."""
    raw_theme = _read_secret("APP_DEFAULT_THEME", "dark").lower()
    default_theme: ThemeMode = "light" if raw_theme == "light" else "dark"

    supabase_url = _read_secret("SUPABASE_URL", "")
    supabase_anon_key = _read_secret("SUPABASE_ANON_KEY", "")
    ai_provider = _read_secret("AI_PROVIDER", "gemini").lower()
    gemini_api_key = _read_secret("GEMINI_API_KEY", "")
    gemini_model = _read_secret("GEMINI_MODEL", "gemini-2.5-flash")
    app_env = _read_secret("APP_ENV", "development")

    return AppSettings(
        app_name="INDUSTRIA AI",
        app_tagline="Intelligence for Every Industry",
        app_env=app_env,
        default_theme=default_theme,
        supabase_url=supabase_url,
        supabase_anon_key_configured=bool(supabase_anon_key),
        ai_provider=ai_provider,
        gemini_model=gemini_model,
        gemini_configured=bool(gemini_api_key),
    )


def get_database_secrets() -> BackendDatabaseSecrets:
    """Return Supabase credentials for ``database/`` and ``backend/`` layers only."""
    return BackendDatabaseSecrets(
        supabase_url=_read_secret("SUPABASE_URL", ""),
        supabase_anon_key=_read_secret("SUPABASE_ANON_KEY", ""),
        supabase_service_role_key=_read_secret("SUPABASE_SERVICE_ROLE_KEY", ""),
    )


def get_ai_secrets() -> BackendAISecrets:
    """Return AI credentials for ``ai/`` and ``backend/`` layers only."""
    return BackendAISecrets(
        ai_provider=_read_secret("AI_PROVIDER", "gemini").lower(),
        gemini_api_key=_read_secret("GEMINI_API_KEY", ""),
        gemini_model=_read_secret("GEMINI_MODEL", "gemini-2.5-flash"),
    )
