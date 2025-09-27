"""Base classes for category workers orchestrated by the conductor."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Protocol
from abc import ABC, abstractmethod

from conductor.mission_planner import Mission, MissionDecision


@dataclass
class WorkerContext:
    """Shared signals provided to workers when handling missions."""

    rubric_gaps: Dict[str, float]
    sandbox: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentInstruction:
    """Directive produced by a worker for an operational agent."""

    agent_type: str
    action: str
    payload: Dict[str, Any] = field(default_factory=dict)
    sandbox: bool = True


class AgentSpawner(Protocol):
    """Allows workers to request agent lifecycle operations."""

    def spawn(self, instruction: AgentInstruction) -> str:
        ...

    def retire(self, agent_id: str, *, reason: str) -> None:
        ...


class BaseWorker(ABC):
    """Shared behavior for rubric-driven category workers."""

    name: str
    facet_focus: List[str]

    def __init__(self, *, name: str, facet_focus: Optional[List[str]] = None) -> None:
        self.name = name
        self.facet_focus = facet_focus or []
        self._spawner: Optional[AgentSpawner] = None

    def attach_spawner(self, spawner: AgentSpawner) -> None:
        self._spawner = spawner

    def handle_mission(self, decision: MissionDecision, context: WorkerContext) -> List[AgentInstruction]:
        plan = self.plan(decision.mission, context)
        instructions = self.delegate(plan, context)
        self.evaluate(decision, instructions, context)
        return instructions

    @abstractmethod
    def plan(self, mission: Mission, context: WorkerContext) -> Dict[str, Any]:
        """Produce a worker-specific plan for the mission."""

    @abstractmethod
    def delegate(self, plan: Dict[str, Any], context: WorkerContext) -> List[AgentInstruction]:
        """Convert the plan into agent instructions."""

    @abstractmethod
    def evaluate(
        self,
        decision: MissionDecision,
        instructions: List[AgentInstruction],
        context: WorkerContext,
    ) -> None:
        """Record outcomes, escalate, or request rubric updates."""

    def spawn_agent(self, instruction: AgentInstruction) -> Optional[str]:
        if not self._spawner:
            return None
        return self._spawner.spawn(instruction)

    def retire_agent(self, agent_id: str, *, reason: str) -> None:
        if self._spawner:
            self._spawner.retire(agent_id, reason=reason)
