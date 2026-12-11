"""Provider-agnostic AI abstractions and typed response contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


@dataclass(frozen=True)
class AIResponse:
    """Standardized response returned by any AI provider or rule-based fallback."""

    content: str
    provider: str
    model: str
    is_rule_based_fallback: bool
    disclaimer: str


@dataclass(frozen=True)
class AIStatus:
    """Safe AI provider availability status (contains no API keys)."""

    provider: str
    model: str
    configured: bool
    mode_label: str
    detail: str


class AIProvider(Protocol):
    """Protocol implemented by all LLM provider adapters."""

    name: str
    model: str

    def is_available(self) -> bool:
        """Return True if the provider is configured and ready."""
        ...

    def generate_insight(
        self, prompt: str, context: dict[str, Any] | None = None
    ) -> AIResponse:
        """Generate an industrial intelligence response for the given prompt."""
        ...
