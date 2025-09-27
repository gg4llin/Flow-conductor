"""Policy engine contracts for mission planning."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Protocol, TYPE_CHECKING

if TYPE_CHECKING:  # pragma: no cover
    from .mission_planner import Mission, RubricSnapshot


@dataclass
class PolicyDecision:
    """Result of evaluating a mission against policy guardrails."""

    allowed: bool
    priority_modifier: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class PolicyEngine(Protocol):
    """Provides mission-level policy enforcement hooks."""

    def enforce(self, mission: "Mission", snapshot: "RubricSnapshot") -> PolicyDecision:
        ...


class AllowAllPolicy:
    """Default policy that permits all missions without modification."""

    def enforce(self, mission: "Mission", snapshot: "RubricSnapshot") -> PolicyDecision:
        return PolicyDecision(allowed=True)
