from dataclasses import dataclass

from conductor import Mission, RubricSnapshot
from workers import AgentInstruction, ExperimentDirector, WorkerContext, WorkerRuntime

from conductor import MissionPlanner


@dataclass
class DummyTelemetry:
    reports: list

    def emit(self, report):
        self.reports.append(report)


class DummyLifecycle:
    def __init__(self) -> None:
        self.spawned = []
        self.retired = []

    def spawn(self, instruction: AgentInstruction) -> str:
        self.spawned.append(instruction)
        return "agent-1"

    def retire(self, agent_id: str, *, reason: str) -> None:
        self.retired.append((agent_id, reason))

    def execute(self, agent_id: str, *, mission_id: str, task_id: str, payload):
        return {"status": "ok"}


def test_worker_runtime_emits_reports() -> None:
    telemetry = DummyTelemetry(reports=[])
    lifecycle = DummyLifecycle()
    runtime = WorkerRuntime(ExperimentDirector(), telemetry=telemetry, lifecycle=lifecycle)
    runtime.mark_ready()

    planner = MissionPlanner(default_targets={"Learning Velocity": 5.0, "Reliability": 5.0})
    planner.ingest_rubric_snapshot(
        RubricSnapshot(scores={"Learning Velocity": 1.0, "Reliability": 4.0}, targets={"Learning Velocity": 5.0, "Reliability": 5.0})
    )
    mission = Mission(mission_id="m5", intent="experiment_director", facet_weights={"Learning Velocity": 1.0})
    planner.submit_mission(mission)
    decision = planner.get_next_mission()
    assert decision is not None

    runtime.handle(decision, WorkerContext(rubric_gaps={"Learning Velocity": 4.0}, metadata={}))
    assert telemetry.reports
