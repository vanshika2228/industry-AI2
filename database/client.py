"""Supabase database client boundary for INDUSTRIA AI.

This module is strictly restricted to the ``database/`` and ``backend/`` layers.
UI modules (``app.py``, ``views/``, ``components/``) must never import it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from config import get_database_secrets
from utils.errors import IntegrationUnavailableError


@dataclass(frozen=True)
class DatabaseStatus:
    """Safe connection and configuration status summary (contains no secrets)."""

    configured: bool
    connected: bool
    mode_label: str
    detail: str


def create_anon_client() -> Any:
    """Create a Supabase client using the public anon key.

    Raises ``IntegrationUnavailableError`` when Supabase credentials are missing.
    """
    secrets = get_database_secrets()
    if not secrets.supabase_url or not secrets.supabase_anon_key:
        raise IntegrationUnavailableError(
            "Supabase URL or Anon Key is not configured; running in Demo Mode."
        )
    import httpx
    from supabase import ClientOptions, create_client

    options = ClientOptions(
        httpx_client=httpx.Client(timeout=httpx.Timeout(15.0, connect=6.0)),
    )
    return create_client(secrets.supabase_url, secrets.supabase_anon_key, options=options)


def create_service_client() -> Any:
    """Create a privileged Supabase client using the backend-only service role key.

    Raises ``IntegrationUnavailableError`` when the service role key is missing.
    """
    secrets = get_database_secrets()
    if not secrets.supabase_url or not secrets.supabase_service_role_key:
        raise IntegrationUnavailableError(
            "Supabase Service Role Key is not configured."
        )
    from supabase import create_client

    return create_client(secrets.supabase_url, secrets.supabase_service_role_key)


def check_database_health() -> DatabaseStatus:
    """Check whether Supabase credentials are configured without exposing secrets."""
    secrets = get_database_secrets()
    if not secrets.supabase_url or not secrets.supabase_anon_key:
        return DatabaseStatus(
            configured=False,
            connected=False,
            mode_label="Demo Mode (Offline)",
            detail="Supabase URL or Anon Key is missing. Using local sample datasets.",
        )

    try:
        client = create_anon_client()
        # Client instantiation validates URL/key structure without running Phase 2 queries yet.
        if client is not None:
            return DatabaseStatus(
                configured=True,
                connected=True,
                mode_label="Configured (Phase 2 Schema Pending)",
                detail="Supabase client initialized. Database schema & RLS arrive in Phase 2.",
            )
    except Exception as exc:
        return DatabaseStatus(
            configured=True,
            connected=False,
            mode_label="Connection Error",
            detail=f"Supabase client initialization failed: {type(exc).__name__}",
        )

    return DatabaseStatus(
        configured=False,
        connected=False,
        mode_label="Demo Mode (Offline)",
        detail="Supabase client unavailable.",
    )
