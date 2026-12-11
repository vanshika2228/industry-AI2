"""Theme state management and palette lookup for Dark and Light modes."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import streamlit as st

from utils.validation import validate_theme

ThemeMode = Literal["dark", "light"]

THEME_STATE_KEY = "industria_theme"


@dataclass(frozen=True)
class ThemePalette:
    """Color token values mirrored between CSS variables and Python/Plotly renderers."""

    mode: ThemeMode
    bg_app: str
    bg_sidebar: str
    bg_surface: str
    bg_glass: str
    text_primary: str
    text_secondary: str
    text_muted: str
    accent_primary: str
    accent_secondary: str
    status_success: str
    status_warning: str
    status_danger: str
    grid_color: str
    border_subtle: str


THEME_PALETTES: dict[ThemeMode, ThemePalette] = {
    "dark": ThemePalette(
        mode="dark",
        bg_app="#101827",
        bg_sidebar="#0B1120",
        bg_surface="#162033",
        bg_glass="rgba(22, 32, 51, 0.72)",
        text_primary="#F8FAFC",
        text_secondary="#CBD5E1",
        text_muted="#94A3B8",
        accent_primary="#2563EB",
        accent_secondary="#22D3EE",
        status_success="#16A34A",
        status_warning="#F59E0B",
        status_danger="#EF4444",
        grid_color="rgba(148, 163, 184, 0.16)",
        border_subtle="rgba(148, 163, 184, 0.18)",
    ),
    "light": ThemePalette(
        mode="light",
        bg_app="#F8FAFC",
        bg_sidebar="#EEF3FA",
        bg_surface="#FFFFFF",
        bg_glass="rgba(255, 255, 255, 0.84)",
        text_primary="#101827",
        text_secondary="#334155",
        text_muted="#64748B",
        accent_primary="#2563EB",
        accent_secondary="#22D3EE",
        status_success="#16A34A",
        status_warning="#F59E0B",
        status_danger="#DC2626",
        grid_color="rgba(100, 116, 139, 0.18)",
        border_subtle="rgba(100, 116, 139, 0.22)",
    ),
}


def get_palette(theme: ThemeMode) -> ThemePalette:
    """Return the ``ThemePalette`` for a validated theme mode."""
    validated = validate_theme(theme)
    return THEME_PALETTES[validated]


def init_theme(default_theme: ThemeMode = "dark") -> ThemeMode:
    """Initialize theme in ``st.session_state`` if unset and return active theme."""
    if THEME_STATE_KEY not in st.session_state:
        st.session_state[THEME_STATE_KEY] = validate_theme(default_theme)
    return validate_theme(str(st.session_state[THEME_STATE_KEY]))


def get_active_theme(default_theme: ThemeMode = "dark") -> ThemeMode:
    """Return the active theme from ``st.session_state``."""
    return init_theme(default_theme=default_theme)


def set_active_theme(theme: ThemeMode) -> ThemeMode:
    """Set the active theme in ``st.session_state`` after validation."""
    validated = validate_theme(theme)
    st.session_state[THEME_STATE_KEY] = validated
    return validated


def toggle_active_theme() -> ThemeMode:
    """Toggle between ``'dark'`` and ``'light'`` in ``st.session_state``."""
    current = get_active_theme()
    next_theme: ThemeMode = "light" if current == "dark" else "dark"
    return set_active_theme(next_theme)
