"""Agent lifecycle manager skeleton."""
from __future__ import annotations

from typing import Dict
import uuid

from workers import AgentInstruction

from .specialist import OperatorContext, OperatorResult, SpecialistOperator


class InMemoryLifecycleManager:
    """Simple manager storing specialist operators in-memory."""

    def __init__(self) -> None:
        self._registry: Dict[str, SpecialistOperator] = {}

    def register(self, operator: SpecialistOperator) -> str:
        agent_id = str(uuid.uuid4())
        self._registry[agent_id] = operator
        return agent_id

    def spawn(self, instruction: AgentInstruction) -> str:
        operator_id = instruction.payload.get("operator_id")
        if not operator_id:
            raise KeyError("Instruction missing operator_id")
        operator = self._registry.get(operator_id)
        if not operator:
            raise KeyError("Operator not registered")
        context = OperatorContext(
            mission_id=instruction.payload.get("mission_id", "unknown"),
            task_id=instruction.payload.get("task_id", "unknown"),
            payload=instruction.payload,
        )
        operator.prepare(context)
        return operator_id

    def retire(self, agent_id: str, *, reason: str) -> None:
        self._registry.pop(agent_id, None)

    def execute(self, agent_id: str, *, mission_id: str, task_id: str, payload: Dict[str, str]) -> OperatorResult:
        operator = self._registry.get(agent_id)
        if not operator:
            raise KeyError("Agent not found")
        context = OperatorContext(mission_id=mission_id, task_id=task_id, payload=payload)
        result = operator.execute(context)
        operator.reflect(result)
        operator.handoff(result)
        return result
