"""Prompt engine to convert user tasks into mission requests."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List

from .mission_planner import Mission


@dataclass
class TaskPrompt:
    """Raw user prompt describing a desired goal."""

    user_id: str
    goal: str
    constraints: Dict[str, Any] = field(default_factory=dict)
    preferred_plugins: List[str] = field(default_factory=list)
    facet_hints: Dict[str, float] = field(default_factory=dict)


@dataclass
class PromptCompilation:
    """Structured output ready for mission submission."""

    mission: Mission
    metadata: Dict[str, Any] = field(default_factory=dict)
    suggested_workers: List[str] = field(default_factory=list)


class PromptEngine:
    """Maps user prompts to mission objects and plugin suggestions."""

    def __init__(self, *, default_facets: Dict[str, float]) -> None:
        self._default_facets = default_facets

    def compile(self, prompt: TaskPrompt) -> PromptCompilation:
        facet_weights = self._merge_facets(prompt.facet_hints)
        mission = Mission(
            mission_id=self._generate_mission_id(prompt),
            intent=self._infer_intent(prompt),
            facet_weights=facet_weights,
            payload={
                "goal": prompt.goal,
                "constraints": prompt.constraints,
                "plugins": prompt.preferred_plugins,
            },
        )
        metadata = {
            "user": prompt.user_id,
            "goal": prompt.goal,
            "constraints": prompt.constraints,
        }
        suggested_workers = self._suggest_workers(facet_weights)
        return PromptCompilation(mission=mission, metadata=metadata, suggested_workers=suggested_workers)

    def _merge_facets(self, facet_hints: Dict[str, float]) -> Dict[str, float]:
        facets = dict(self._default_facets)
        facets.update(facet_hints)
        total = sum(facets.values()) or 1.0
        return {facet: weight / total for facet, weight in facets.items()}

    def _generate_mission_id(self, prompt: TaskPrompt) -> str:
        base = prompt.goal.lower().replace(" ", "-")[:32]
        return f"mission-{prompt.user_id}-{base}"

    def _infer_intent(self, prompt: TaskPrompt) -> str:
        goal = prompt.goal.lower()
        if "crypto" in goal or "mexc" in goal:
            return "crypto_strategy"
        if "seo" in goal or "trend" in goal or "content" in goal:
            return "seo_trends"
        return "generic_improvement"

    def _suggest_workers(self, facet_weights: Dict[str, float]) -> List[str]:
        workers: List[str] = []
        if facet_weights.get("Learning Velocity", 0) >= 0.3:
            workers.append("experiment_director")
        if facet_weights.get("Resource Orchestration", 0) >= 0.3:
            workers.append("integration_steward")
        if facet_weights.get("User & Stakeholder Impact", 0) >= 0.3:
            workers.append("user_success_liaison")
        return workers
