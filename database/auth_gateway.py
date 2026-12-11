"""Per-session Supabase Auth gateway (database boundary layer).

Creates a fresh Supabase anon client per authentication request—never shared
via ``st.cache_resource`` and never using ``SUPABASE_SERVICE_ROLE_KEY``.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from database.client import create_anon_client
from utils.errors import AuthenticationError


@dataclass(frozen=True)
class AuthUserRecord:
    """Authenticated user metadata and session tokens from Supabase Auth."""

    user_id: str
    email: str
    full_name: str
    organization_name: str
    industry: str
    access_token: str
    refresh_token: str
    email_confirmed: bool


def _extract_user_record(user: Any, session: Any) -> AuthUserRecord:
    metadata = getattr(user, "user_metadata", None) or {}
    email = str(getattr(user, "email", "") or "")
    full_name = str(metadata.get("full_name") or email.split("@")[0] or "User")
    org_name = str(metadata.get("organization_name") or "Workspace Pending Onboarding")
    industry = str(metadata.get("industry") or "General")
    confirmed_at = getattr(user, "email_confirmed_at", None) or getattr(user, "confirmed_at", None)

    return AuthUserRecord(
        user_id=str(getattr(user, "id", "")),
        email=email,
        full_name=full_name,
        organization_name=org_name,
        industry=industry,
        access_token=str(getattr(session, "access_token", "") or ""),
        refresh_token=str(getattr(session, "refresh_token", "") or ""),
        email_confirmed=bool(confirmed_at),
    )


def _format_auth_exception(action: str, exc: Exception) -> str:
    msg = str(exc) or f"{action} failed."
    lowered = msg.lower()
    if any(
        marker in lowered
        for marker in ("timed out", "timeout", "connecterror", "10065", "getaddrinfo", "unreachable")
    ):
        return (
            f"{action} failed: unable to reach Supabase Auth over the network "
            "(connection timed out / no IPv4 route). Check your Wi-Fi/internet connection and retry."
        )
    return f"{action} failed: {msg}"


def sign_in_with_password(email: str, password: str) -> AuthUserRecord:
    """Authenticate an existing Supabase Auth user with email and password."""
    client = create_anon_client()
    try:
        res = client.auth.sign_in_with_password({"email": email, "password": password})
    except Exception as exc:
        raise AuthenticationError(_format_auth_exception("Sign in", exc)) from exc

    user = getattr(res, "user", None)
    session = getattr(res, "session", None)
    if user is None or session is None:
        raise AuthenticationError("Sign in did not return an active session.")
    return _extract_user_record(user, session)


def sign_up_with_email(
    full_name: str,
    email: str,
    organization_name: str,
    industry: str,
    password: str,
) -> tuple[AuthUserRecord | None, bool]:
    """Register a new Supabase Auth user with organization metadata.

    Returns ``(user_record_if_session_issued, needs_email_confirmation)``.
    """
    client = create_anon_client()
    try:
        res = client.auth.sign_up(
            {
                "email": email,
                "password": password,
                "options": {
                    "data": {
                        "full_name": full_name,
                        "organization_name": organization_name,
                        "industry": industry,
                    }
                },
            }
        )
    except Exception as exc:
        raise AuthenticationError(_format_auth_exception("Sign up", exc)) from exc

    user = getattr(res, "user", None)
    session = getattr(res, "session", None)
    if user is None:
        raise AuthenticationError("Sign up did not return a user record.")

    if session is not None:
        return _extract_user_record(user, session), False
    return None, True


def sign_out_session(access_token: str, refresh_token: str) -> None:
    """Sign out an active Supabase Auth session cleanly."""
    if not access_token or not refresh_token:
        return
    client = create_anon_client()
    try:
        client.auth.set_session(access_token, refresh_token)
        client.auth.sign_out()
    except Exception as exc:
        raise AuthenticationError(f"Sign out failed: {exc}") from exc
