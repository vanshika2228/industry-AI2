"""System health and configuration summary service for UI layers."""

from __future__ import annotations

from dataclasses import dataclass

from ai.base import AIStatus
from ai.service import get_ai_status
from config import AppSettings, get_public_settings
from database.client import DatabaseStatus, check_database_health


@dataclass(frozen=True)
class SystemHealthSnapshot:
    """Read-only system health summary safe for rendering in views/."""

    settings: AppSettings
    database: DatabaseStatus
    ai: AIStatus

    @property
    def is_demo_mode(self) -> bool:
        """Return True if either database or AI integration is unconfigured."""
        return not (self.database.configured and self.ai.configured)


def get_system_health() -> SystemHealthSnapshot:
    """Collect safe integration and Demo Mode status from backend boundaries."""
    return SystemHealthSnapshot(
        settings=get_public_settings(),
        database=check_database_health(),
        ai=get_ai_status(),
    )
