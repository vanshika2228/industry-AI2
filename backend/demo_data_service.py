"""Sample operational datasets and rule-based diagnostics for Phase 1 Demo Mode.

All datasets and heuristic indicators returned by this module are explicitly
labelled as Sample Data or Rule-Based Estimates.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from ai.base import AIResponse
from ai.service import generate_operational_brief
from utils.validation import require_non_empty


@dataclass(frozen=True)
class SampleKpiItem:
    """Typed KPI item for the Phase 1 Overview screen."""

    label: str
    value: str
    delta: str
    delta_tone: str
    badge: str
    is_sample: bool = True


def get_overview_kpis() -> list[SampleKpiItem]:
    """Return explicitly labelled sample KPIs for the Phase 1 foundation overview."""
    return [
        SampleKpiItem(
            label="Sample Facilities Monitored",
            value="14",
            delta="+2 vs prior cycle",
            delta_tone="positive",
            badge="Sample Data",
        ),
        SampleKpiItem(
            label="Sample Fleet Availability",
            value="94.8%",
            delta="+1.3% (30d)",
            delta_tone="positive",
            badge="Sample Data",
        ),
        SampleKpiItem(
            label="Rule-Based Attention Queue",
            value="3",
            delta="Threshold: score >= 70",
            delta_tone="warning",
            badge="Rule-Based Estimate",
        ),
        SampleKpiItem(
            label="Sample Throughput Index",
            value="1,284 u/hr",
            delta="Nominal band",
            delta_tone="neutral",
            badge="Sample Data",
        ),
    ]


def get_sample_telemetry_series(periods: int = 12) -> pd.DataFrame:
    """Generate deterministic sample time-series telemetry for Plotly visualization."""
    rng = np.random.default_rng(seed=42)
    dates = pd.date_range(end="2026-12-01", periods=periods, freq="MS")
    base_throughput = np.linspace(1120, 1295, periods) + rng.normal(0, 18, periods)
    base_uptime = np.clip(93.2 + np.sin(np.arange(periods) * 0.6) * 1.4 + rng.normal(0, 0.35, periods), 88.0, 99.5)

    return pd.DataFrame(
        {
            "Month": dates.strftime("%Y-%m"),
            "Sample Throughput (u/hr)": np.round(base_throughput, 1),
            "Sample Availability (%)": np.round(base_uptime, 2),
            "Target Availability (%)": np.full(periods, 94.0),
        }
    )


def get_sample_asset_table() -> pd.DataFrame:
    """Return a clearly labelled sample asset monitoring table."""
    return pd.DataFrame(
        [
            {
                "Asset ID": "CNC-041",
                "Site (Sample)": "Plant North",
                "Domain": "Machining",
                "Rule-Based Risk": 78,
                "Status": "Review",
                "Data Origin": "Sample Data",
            },
            {
                "Asset ID": "TRB-108",
                "Site (Sample)": "Grid East",
                "Domain": "Power Generation",
                "Rule-Based Risk": 32,
                "Status": "Nominal",
                "Data Origin": "Sample Data",
            },
            {
                "Asset ID": "PMP-219",
                "Site (Sample)": "Plant South",
                "Domain": "Fluid Handling",
                "Rule-Based Risk": 71,
                "Status": "Review",
                "Data Origin": "Sample Data",
            },
            {
                "Asset ID": "CLN-015",
                "Site (Sample)": "Plant North",
                "Domain": "Packaging",
                "Rule-Based Risk": 24,
                "Status": "Nominal",
                "Data Origin": "Sample Data",
            },
            {
                "Asset ID": "HVC-087",
                "Site (Sample)": "Logistics Hub",
                "Domain": "Cold Chain",
                "Rule-Based Risk": 49,
                "Status": "Nominal",
                "Data Origin": "Sample Data",
            },
        ]
    )


def request_operational_brief(topic: str) -> AIResponse:
    """Request an operational brief via the AI service with validated input."""
    clean_topic = require_non_empty(topic, "Operational topic", max_length=300)
    return generate_operational_brief(
        prompt=clean_topic,
        context={"uptime_pct": 94.8, "open_alerts": 3, "dataset": "sample_phase1"},
    )
