"""Domain exceptions and safe error formatting for INDUSTRIA AI."""

from __future__ import annotations


class IndustriaError(Exception):
    """Base exception for INDUSTRIA AI domain and service errors."""


class ValidationError(IndustriaError):
    """Raised when user input or configuration values fail validation."""


class ConfigurationError(IndustriaError):
    """Raised when required application configuration is invalid."""


class IntegrationUnavailableError(IndustriaError):
    """Raised when an external integration (Supabase or AI) is unavailable."""


class AuthenticationError(IndustriaError):
    """Raised when authentication, registration, or sign-out fails."""


def format_user_error(exc: Exception) -> str:
    """Return a safe, user-facing error message without leaking internals or secrets."""
    if isinstance(exc, IndustriaError):
        return str(exc)
    return "An unexpected error occurred while processing your request. Please try again."
