"""Worker runtime scaffolding for mission handling services."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Iterable, List, Optional, Protocol

from .base_worker import AgentInstruction, BaseWorker, WorkerContext


class WorkerStatus(str, Enum):
    INITIALISING = "initialising"
    READY = "ready"
    BUSY = "busy"
    DEGRADED = "degraded"
    SUSPENDED = "suspended"


@dataclass
class WorkerReport:
    """Periodic status report emitted by a worker runtime."""

    worker_name: str
    mission_id: Optional[str]
    status: WorkerStatus
    facet_scores: Dict[str, Dict[str, float]] = field(default_factory=dict)
    agents: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class TelemetryEmitter(Protocol):
    def emit(self, report: WorkerReport) -> None:
        ...


class AgentLifecycleManager(Protocol):
    def spawn(self, instruction: AgentInstruction) -> str:
        ...

    def retire(self, agent_id: str, *, reason: str) -> None:
        ...

    def execute(self, agent_id: str, *, mission_id: str, task_id: str, payload: Dict[str, Any]) -> Any:
        ...


class WorkerRuntime:
    """Encapsulates worker execution and telemetry emission."""

    def __init__(
        self,
        worker: BaseWorker,
        *,
        telemetry: Optional[TelemetryEmitter] = None,
        lifecycle: Optional[AgentLifecycleManager] = None,
    ) -> None:
        self.worker = worker
        self._telemetry = telemetry
        self._lifecycle = lifecycle
        if lifecycle:
            worker.attach_spawner(lifecycle)
        self.status = WorkerStatus.INITIALISING

    def mark_ready(self) -> None:
        self.status = WorkerStatus.READY
        self._emit(WorkerReport(worker_name=self.worker.name, mission_id=None, status=self.status))

    def handle(self, decision, context: WorkerContext) -> List[AgentInstruction]:
        self.status = WorkerStatus.BUSY
        instructions = self.worker.handle_mission(decision, context)
        if self._telemetry:
            report = WorkerReport(
                worker_name=self.worker.name,
                mission_id=decision.mission.mission_id,
                status=self.status,
                facet_scores={facet: {"gap": gap} for facet, gap in context.rubric_gaps.items()},
                agents=[instruction.payload for instruction in instructions],
                metadata={"instructions": len(instructions)},
            )
            self._telemetry.emit(report)
        self.status = WorkerStatus.READY
        return instructions

    def suspend(self, *, reason: str) -> None:
        self.status = WorkerStatus.SUSPENDED
        self._emit(WorkerReport(worker_name=self.worker.name, mission_id=None, status=self.status, metadata={"reason": reason}))

    def _emit(self, report: WorkerReport) -> None:
        if self._telemetry:
            self._telemetry.emit(report)
