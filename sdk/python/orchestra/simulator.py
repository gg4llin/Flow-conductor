"""Local simulator for testing missions against the conductor."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from conductor import Mission, MissionPlanner, RubricSnapshot
from workers import BaseWorker, WorkerContext


@dataclass
class SimulatorResult:
    mission_id: str
    dispatched_workers: List[str]
    logs: List[str] = field(default_factory=list)


class MissionSimulator:
    """Runs missions locally with stubbed rubric snapshots."""

    def __init__(self, *, planner: MissionPlanner) -> None:
        self._planner = planner
        self._workers: Dict[str, BaseWorker] = {}
        self._rubric = RubricSnapshot(scores={}, targets={})

    def register_worker(self, worker: BaseWorker) -> None:
        self._workers[worker.name] = worker

    def set_rubric_snapshot(self, snapshot: RubricSnapshot) -> None:
        self._rubric = snapshot
        self._planner.ingest_rubric_snapshot(snapshot)

    def run(self, mission: Mission, rubrics: Dict[str, float]) -> SimulatorResult:
        context = WorkerContext(rubric_gaps=rubrics, metadata={})
        self._planner.submit_mission(mission)
        decision = self._planner.get_next_mission()
        dispatched: List[str] = []
        logs: List[str] = []
        if decision:
            worker = self._workers.get(decision.mission.intent)
            if worker:
                worker.handle_mission(decision, context)
                dispatched.append(worker.name)
            else:
                logs.append(f"No worker for intent {decision.mission.intent}")
        else:
            logs.append("No mission dispatched")
        return SimulatorResult(mission_id=mission.mission_id, dispatched_workers=dispatched, logs=logs)
