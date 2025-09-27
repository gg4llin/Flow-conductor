"""Mission scheduling loop for task execution."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional
import time

from .mission_graph import ExecutionCoordinator, MissionPlan, MissionTask, TaskStatus
from .mission_planner import MissionDecision


@dataclass
class ScheduledTask:
    """Represents a task ready for worker dispatch."""

    mission_id: str
    task_id: str
    worker_hint: str
    payload: Dict[str, str] = field(default_factory=dict)
    facet_weights: Dict[str, float] = field(default_factory=dict)


class TaskScheduler:
    """Evaluates mission plans and dispatches ready tasks to workers."""

    def __init__(
        self,
        *,
        coordinator: Optional[ExecutionCoordinator] = None,
        dispatcher: Optional[Callable[[ScheduledTask], None]] = None,
    ) -> None:
        self._coordinator = coordinator or ExecutionCoordinator()
        self._dispatcher = dispatcher
        self._plans: Dict[str, MissionPlan] = {}

    def submit_plan(self, plan: MissionPlan) -> None:
        self._plans[plan.mission_id] = plan

    def run(self) -> None:
        """Single scheduling cycle; iterate ready tasks across plans."""
        for plan in list(self._plans.values()):
            self._schedule_plan(plan)

    def attach_dispatcher(self, dispatcher: Callable[[ScheduledTask], None]) -> None:
        self._dispatcher = dispatcher

    def handle_mission_decision(
        self,
        decision: MissionDecision,
        plan: MissionPlan,
    ) -> None:
        self.submit_plan(plan)
        self._schedule_plan(plan)

    def _schedule_plan(self, plan: MissionPlan) -> None:
        ready_tasks = list(plan.ready_tasks()) + self._coordinator.next_ready_tasks(plan)
        for task in ready_tasks:
            self._dispatch(plan, task)

    def _dispatch(self, plan: MissionPlan, task: MissionTask) -> None:
        self._coordinator.mark_running(task)
        scheduled = ScheduledTask(
            mission_id=plan.mission_id,
            task_id=task.task_id,
            worker_hint=task.worker_hint,
            payload={"intent": plan.intent, **task.context},
            facet_weights=task.facet_weights,
        )
        if self._dispatcher:
            self._dispatcher(scheduled)
        else:
            # In absence of dispatcher, mark task completed immediately (no-op dispatch).
            time.sleep(0)
            self._coordinator.mark_complete(task.task_id, success=True)
