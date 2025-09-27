"""Mission graph structures and builders."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, Iterable, List, Optional


class TaskStatus(str, Enum):
    PENDING = "pending"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    BLOCKED = "blocked"


@dataclass
class MissionTask:
    """Represents a single task node within a mission graph."""

    task_id: str
    mission_id: str
    description: str
    worker_hint: str
    facet_weights: Dict[str, float] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    required_approvals: List[str] = field(default_factory=list)
    policy_tags: Dict[str, str] = field(default_factory=dict)
    status: TaskStatus = TaskStatus.PENDING
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MissionPlan:
    """Full mission plan containing tasks and metadata."""

    mission_id: str
    intent: str
    tasks: Dict[str, MissionTask]
    entrypoints: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def ready_tasks(self) -> Iterable[MissionTask]:
        for task_id in self.entrypoints:
            task = self.tasks.get(task_id)
            if not task:
                continue
            if task.status == TaskStatus.PENDING:
                task.status = TaskStatus.READY
            if task.status == TaskStatus.READY:
                yield task


class MissionGraphBuilder:
    """Constructs mission plans from intents and templates."""

    def build(self, *, mission_id: str, intent: str, blueprint: Dict[str, Any]) -> MissionPlan:
        tasks: Dict[str, MissionTask] = {}
        entrypoints: List[str] = []
        for spec in blueprint.get("tasks", []):
            task = MissionTask(
                task_id=spec["task_id"],
                mission_id=mission_id,
                description=spec.get("description", ""),
                worker_hint=spec.get("worker_hint", ""),
                facet_weights=spec.get("facet_weights", {}),
                dependencies=spec.get("dependencies", []),
                required_approvals=spec.get("required_approvals", []),
                policy_tags=spec.get("policy_tags", {}),
                context=spec.get("context", {}),
            )
            tasks[task.task_id] = task
            if not task.dependencies:
                entrypoints.append(task.task_id)
        return MissionPlan(
            mission_id=mission_id,
            intent=intent,
            tasks=tasks,
            entrypoints=entrypoints,
            metadata={"blueprint": blueprint.get("name", "ad-hoc")},
        )

    def validate(self, plan: MissionPlan) -> None:
        for task_id, task in plan.tasks.items():
            for dep in task.dependencies:
                if dep not in plan.tasks:
                    raise ValueError(f"Task {task_id} dependency {dep} missing")
        if not plan.entrypoints:
            raise ValueError("Mission plan must have at least one entrypoint")


class ExecutionCoordinator:
    """Coordinates mission task execution and handles task lifecycle updates."""

    def __init__(self) -> None:
        self._active_tasks: Dict[str, MissionTask] = {}

    def mark_running(self, task: MissionTask) -> None:
        task.status = TaskStatus.RUNNING
        self._active_tasks[task.task_id] = task

    def mark_complete(self, task_id: str, *, success: bool) -> Optional[MissionTask]:
        task = self._active_tasks.pop(task_id, None)
        if not task:
            return None
        task.status = TaskStatus.COMPLETED if success else TaskStatus.FAILED
        return task

    def next_ready_tasks(self, plan: MissionPlan) -> List[MissionTask]:
        ready: List[MissionTask] = []
        for task in plan.tasks.values():
            if task.status != TaskStatus.PENDING:
                continue
            if all(
                plan.tasks[dep].status == TaskStatus.COMPLETED
                for dep in task.dependencies
            ):
                task.status = TaskStatus.READY
                ready.append(task)
        return ready
