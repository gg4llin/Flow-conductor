"""Agent evolution manager for continuous improvement."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List
import time

from workers import AgentInstruction


@dataclass
class AgentVariant:
    agent_id: str
    policy: Dict[str, float]
    rewards: List[float] = field(default_factory=list)
    cost: float = 0.0
    last_updated: float = field(default_factory=lambda: time.time())

    @property
    def score(self) -> float:
        if not self.rewards:
            return 0.0
        return sum(self.rewards) / len(self.rewards) - self.cost


class AgentEvolutionManager:
    """Tracks agent variants and decides promotions/retirements."""

    def __init__(self, *, promotion_threshold: float = 0.6, retirement_threshold: float = -0.2) -> None:
        self._variants: Dict[str, AgentVariant] = {}
        self._promotion_threshold = promotion_threshold
        self._retirement_threshold = retirement_threshold

    def register_variant(self, agent_id: str, *, policy: Dict[str, float]) -> None:
        self._variants[agent_id] = AgentVariant(agent_id=agent_id, policy=policy)

    def record_result(self, agent_id: str, *, reward: float, cost: float) -> None:
        variant = self._variants.get(agent_id)
        if not variant:
            return
        variant.rewards.append(reward)
        variant.cost = cost
        variant.last_updated = time.time()

    def promotable_agents(self) -> List[str]:
        return [variant.agent_id for variant in self._variants.values() if variant.score >= self._promotion_threshold]

    def retired_agents(self) -> List[str]:
        return [variant.agent_id for variant in self._variants.values() if variant.score <= self._retirement_threshold]

    def spawn_instruction(self, variant_id: str, *, mission_id: str, task_id: str) -> AgentInstruction:
        variant = self._variants[variant_id]
        return AgentInstruction(
            agent_type="specialist_operator",
            action="execute_policy",
            payload={
                "operator_id": variant_id,
                "mission_id": mission_id,
                "task_id": task_id,
                "policy": variant.policy,
            },
        )
