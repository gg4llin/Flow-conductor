"""Specialist operator definitions."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Protocol


@dataclass
class OperatorContext:
    mission_id: str
    task_id: str
    payload: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OperatorResult:
    mission_id: str
    task_id: str
    success: bool
    output: Dict[str, Any] = field(default_factory=dict)


class SpecialistOperator(Protocol):
    def prepare(self, context: OperatorContext) -> None:
        ...

    def execute(self, context: OperatorContext) -> OperatorResult:
        ...

    def reflect(self, result: OperatorResult) -> None:
        ...

    def handoff(self, result: OperatorResult) -> None:
        ...
