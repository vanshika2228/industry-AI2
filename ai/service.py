"""Provider-agnostic AI facade with explicit rule-based Demo Mode fallback."""

from __future__ import annotations

from typing import Any

from ai.base import AIProvider, AIResponse, AIStatus
from ai.gemini_provider import GeminiProvider
from config import get_ai_secrets
from utils.validation import require_non_empty


class RuleBasedDemoProvider:
    """Deterministic fallback when no live AI credentials are configured.

    Outputs are explicitly labelled as rule-based estimates, never ML predictions.
    """

    name = "rule_based_demo"
    model = "heuristic-v1"

    def is_available(self) -> bool:
        return True

    def generate_insight(
        self, prompt: str, context: dict[str, Any] | None = None
    ) -> AIResponse:
        clean_prompt = require_non_empty(prompt, "Prompt", max_length=2000)
        uptime = context.get("uptime_pct", 94.2) if context else 94.2
        alerts = context.get("open_alerts", 3) if context else 3

        if isinstance(uptime, (int, float)) and uptime < 92.0:
            posture = "Elevated maintenance attention recommended (threshold < 92%)."
        else:
            posture = "Sample plant posture is within nominal threshold (>= 92%)."

        summary = (
            f"Rule-Based Summary for '{clean_prompt[:80]}': {posture} "
            f"Current sample queue shows {alerts} open alert(s). "
            "Configure GEMINI_API_KEY in .env to enable live Gemini reasoning."
        )
        return AIResponse(
            content=summary,
            provider=self.name,
            model=self.model,
            is_rule_based_fallback=True,
            disclaimer=(
                "Rule-Based Estimate (Non-ML / Demo Mode) — deterministic threshold logic "
                "using sample metrics because no live AI key is configured."
            ),
        )


def _resolve_provider() -> AIProvider:
    secrets = get_ai_secrets()
    if secrets.ai_provider == "gemini":
        return GeminiProvider(api_key=secrets.gemini_api_key, model=secrets.gemini_model)
    return RuleBasedDemoProvider()


def get_ai_status() -> AIStatus:
    """Return safe AI provider status without exposing API keys."""
    secrets = get_ai_secrets()
    provider = _resolve_provider()
    configured = provider.is_available() and not isinstance(provider, RuleBasedDemoProvider)
    if configured:
        return AIStatus(
            provider=secrets.ai_provider,
            model=secrets.gemini_model,
            configured=True,
            mode_label="Live AI Configured",
            detail=f"Provider '{secrets.ai_provider}' ({secrets.gemini_model}) ready.",
        )
    return AIStatus(
        provider=secrets.ai_provider,
        model=secrets.gemini_model,
        configured=False,
        mode_label="Demo Mode (Rule-Based Fallback)",
        detail="GEMINI_API_KEY is missing. Returning labelled rule-based estimates.",
    )


def generate_operational_brief(
    prompt: str, context: dict[str, Any] | None = None
) -> AIResponse:
    """Generate an operational insight via the active AI provider or rule-based fallback."""
    provider = _resolve_provider()
    if provider.is_available():
        try:
            return provider.generate_insight(prompt=prompt, context=context)
        except Exception:
            # Fall back safely and transparently to rule-based demo output on transient failures.
            fallback = RuleBasedDemoProvider()
            res = fallback.generate_insight(prompt=prompt, context=context)
            return AIResponse(
                content=res.content,
                provider=res.provider,
                model=res.model,
                is_rule_based_fallback=True,
                disclaimer=(
                    "Rule-Based Estimate (Fallback) — live AI call failed; deterministic "
                    "fallback output shown."
                ),
            )
    return RuleBasedDemoProvider().generate_insight(prompt=prompt, context=context)
