"""Structures representing feedback briefs and signals."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List
import uuid


@dataclass
class FeedbackBrief:
    """Actionable recommendation derived from telemetry signals."""

    facet: str
    signal_strength: float
    hypothesis: str
    recommended_actions: List[str]
    supporting_evidence: Dict[str, Any] = field(default_factory=dict)
    brief_id: str = field(default_factory=lambda: str(uuid.uuid4()))


@dataclass
class TelemetrySnapshot:
    """Aggregated telemetry for a rubric facet or agent."""

    facet: str
    metrics: Dict[str, float]
    metadata: Dict[str, Any] = field(default_factory=dict)
