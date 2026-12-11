"""Google Gemini adapter implementing the provider-agnostic ``AIProvider`` protocol."""

from __future__ import annotations

from typing import Any

from ai.base import AIResponse
from utils.errors import IntegrationUnavailableError
from utils.validation import require_non_empty


class GeminiProvider:
    """Gemini provider adapter using the ``google-genai`` SDK."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash") -> None:
        self.name = "gemini"
        self.model = model
        self._api_key = api_key.strip()

    def is_available(self) -> bool:
        """Return True when a Gemini API key has been provided."""
        return bool(self._api_key)

    def generate_insight(
        self, prompt: str, context: dict[str, Any] | None = None
    ) -> AIResponse:
        """Call Gemini to produce an operational response."""
        clean_prompt = require_non_empty(prompt, "Prompt", max_length=2000)
        if not self.is_available():
            raise IntegrationUnavailableError("Gemini API key is not configured.")

        from google import genai

        client = genai.Client(api_key=self._api_key)
        full_prompt = clean_prompt
        if context:
            full_prompt = f"Context: {context}\n\nTask: {clean_prompt}"

        response = client.models.generate_content(
            model=self.model,
            contents=full_prompt,
        )
        text = getattr(response, "text", None) or ""
        if not text.strip():
            raise IntegrationUnavailableError("Gemini returned an empty response.")

        return AIResponse(
            content=text.strip(),
            provider=self.name,
            model=self.model,
            is_rule_based_fallback=False,
            disclaimer="Live AI response via Gemini. Verify against plant operational thresholds.",
        )
