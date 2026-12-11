"""Authentication orchestration service for INDUSTRIA AI.

Mediates between UI layers and ``database.auth_gateway`` while maintaining
per-session state and strict honesty in Demo Mode.
"""

from __future__ import annotations

from dataclasses import dataclass

import streamlit as st

from config import get_public_settings
from database.auth_gateway import (
    sign_in_with_password,
    sign_out_session,
    sign_up_with_email,
)
from utils.errors import AuthenticationError, ValidationError, format_user_error
from utils.validation import (
    require_non_empty,
    validate_email,
    validate_password_strength,
)

AUTH_SESSION_KEY = "industria_auth_session"


@dataclass(frozen=True)
class UserSessionState:
    """UI-safe authenticated user summary stored per Streamlit session."""

    authenticated: bool
    user_id: str
    email: str
    full_name: str
    organization_name: str
    industry: str
    role_label: str
    access_token: str = ""
    refresh_token: str = ""


@dataclass(frozen=True)
class AuthActionOutcome:
    """Structured result returned to UI dialogs after Sign In / Sign Up / Sign Out."""

    success: bool
    authenticated_now: bool
    title: str
    message: str


def get_current_user_session() -> UserSessionState:
    """Return the active user session from ``st.session_state`` or Demo Guest."""
    existing = st.session_state.get(AUTH_SESSION_KEY)
    if isinstance(existing, UserSessionState) and existing.authenticated:
        return existing
    return UserSessionState(
        authenticated=False,
        user_id="",
        email="",
        full_name="Demo Guest",
        organization_name="Sample Tenant (Demo)",
        industry="Preview",
        role_label="Preview",
    )


def sign_in_user(email: str, password: str) -> AuthActionOutcome:
    """Validate credentials and authenticate against Supabase Auth when configured."""
    clean_email = validate_email(email)
    require_non_empty(password, "Password", max_length=256)
    settings = get_public_settings()

    if not settings.supabase_configured:
        return AuthActionOutcome(
            success=False,
            authenticated_now=False,
            title="Live Sign In Unavailable (Demo Mode)",
            message=(
                f"Input for '{clean_email}' passed validation, but Supabase URL/Anon Key "
                "are not configured in .env."
            ),
        )

    try:
        record = sign_in_with_password(clean_email, password)
    except AuthenticationError as exc:
        return AuthActionOutcome(
            success=False,
            authenticated_now=False,
            title="Sign In Failed",
            message=format_user_error(exc),
        )

    st.session_state[AUTH_SESSION_KEY] = UserSessionState(
        authenticated=True,
        user_id=record.user_id,
        email=record.email,
        full_name=record.full_name,
        organization_name=record.organization_name,
        industry=record.industry,
        role_label="Authenticated (Phase 2 RBAC Pending)",
        access_token=record.access_token,
        refresh_token=record.refresh_token,
    )
    return AuthActionOutcome(
        success=True,
        authenticated_now=True,
        title="Signed In",
        message=f"Signed in as {record.email} ({record.organization_name}).",
    )


def sign_up_user(
    full_name: str,
    email: str,
    organization_name: str,
    industry: str,
    password: str,
    confirm_password: str,
) -> AuthActionOutcome:
    """Validate registration details and create a Supabase Auth user when configured."""
    clean_name = require_non_empty(full_name, "Full Name", max_length=120)
    clean_email = validate_email(email)
    clean_org = require_non_empty(organization_name, "Organization Name", max_length=140)
    clean_industry = require_non_empty(industry, "Industry", max_length=100)
    validate_password_strength(password, min_length=8)
    if password != confirm_password:
        raise ValidationError("Password and Confirm Password do not match.")

    settings = get_public_settings()
    if not settings.supabase_configured:
        return AuthActionOutcome(
            success=False,
            authenticated_now=False,
            title="Live Sign Up Unavailable (Demo Mode)",
            message=(
                f"Details for {clean_name} ({clean_email}) passed validation, but "
                "Supabase URL/Anon Key are not configured in .env."
            ),
        )

    try:
        record, needs_confirmation = sign_up_with_email(
            full_name=clean_name,
            email=clean_email,
            organization_name=clean_org,
            industry=clean_industry,
            password=password,
        )
    except AuthenticationError as exc:
        return AuthActionOutcome(
            success=False,
            authenticated_now=False,
            title="Sign Up Failed",
            message=format_user_error(exc),
        )

    if needs_confirmation or record is None:
        return AuthActionOutcome(
            success=True,
            authenticated_now=False,
            title="Account Created — Confirm Email",
            message=(
                f"Account created for {clean_email}. Check your email inbox to confirm "
                "your address, then sign in."
            ),
        )

    st.session_state[AUTH_SESSION_KEY] = UserSessionState(
        authenticated=True,
        user_id=record.user_id,
        email=record.email,
        full_name=record.full_name,
        organization_name=record.organization_name,
        industry=record.industry,
        role_label="Authenticated (Phase 2 RBAC Pending)",
        access_token=record.access_token,
        refresh_token=record.refresh_token,
    )
    return AuthActionOutcome(
        success=True,
        authenticated_now=True,
        title="Account Created & Signed In",
        message=f"Welcome, {record.full_name}! Signed in to {record.organization_name}.",
    )


def sign_out_current_user() -> AuthActionOutcome:
    """Sign out the current user session cleanly."""
    current = get_current_user_session()
    if current.authenticated:
        try:
            sign_out_session(current.access_token, current.refresh_token)
        except AuthenticationError:
            # Clear local session even if remote revocation already expired.
            pass
    st.session_state.pop(AUTH_SESSION_KEY, None)
    return AuthActionOutcome(
        success=True,
        authenticated_now=False,
        title="Signed Out",
        message="Your session has been signed out.",
    )
