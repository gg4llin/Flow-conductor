from conductor import (
    AuditObserver,
    Mission,
    MissionPlanner,
    PolicyDecision,
    RubricSnapshot,
)
from workers import ExperimentDirector, WorkerContext


def test_mission_planner_prioritizes_rubric_gaps() -> None:
    planner = MissionPlanner(default_targets={"Reliability": 5.0, "Learning Velocity": 5.0})
    snapshot = RubricSnapshot(
        scores={"Reliability": 2.5, "Learning Velocity": 3.0},
        targets={"Reliability": 5.0, "Learning Velocity": 5.0},
    )
    planner.ingest_rubric_snapshot(snapshot)
    mission = Mission(
        mission_id="m1",
        intent="Improve reliability",
        facet_weights={"Reliability": 1.0},
    )
    planner.submit_mission(mission)

    decision = planner.get_next_mission()
    assert decision is not None
    assert decision.mission.mission_id == "m1"
    assert decision.rationale["Reliability"] > 0
    assert decision.policy_metadata == {}


def test_experiment_director_creates_trials() -> None:
    planner = MissionPlanner(default_targets={"Reliability": 5.0, "Learning Velocity": 5.0})
    snapshot = RubricSnapshot(
        scores={"Reliability": 4.5, "Learning Velocity": 2.0},
        targets={"Reliability": 5.0, "Learning Velocity": 5.0},
    )
    planner.ingest_rubric_snapshot(snapshot)
    mission = Mission(
        mission_id="m2",
        intent="Boost learning velocity",
        facet_weights={"Learning Velocity": 1.0},
    )
    planner.submit_mission(mission)
    decision = planner.get_next_mission()
    assert decision is not None

    director = ExperimentDirector()
    context = WorkerContext(rubric_gaps={"Learning Velocity": 3.0, "Reliability": 0.5}, metadata={})
    instructions = director.handle_mission(decision, context)

    assert instructions
    assert all(instruction.agent_type == "experiment_runner" for instruction in instructions)
    assert "emitted_trials" in context.metadata


class DenyReliabilityPolicy:
    def enforce(self, mission: Mission, snapshot: RubricSnapshot) -> PolicyDecision:
        if mission.facet_weights.get("Reliability"):
            return PolicyDecision(allowed=False, metadata={"reason": "maintenance_window"})
        return PolicyDecision(allowed=True)


def test_policy_engine_blocks_and_releases_mission() -> None:
    audit_records = []
    audit = AuditObserver(sink=audit_records.append)
    planner = MissionPlanner(
        default_targets={"Reliability": 5.0, "Learning Velocity": 5.0},
        policy_engine=DenyReliabilityPolicy(),
    )
    planner.register_observer(audit)

    snapshot = RubricSnapshot(
        scores={"Reliability": 1.0, "Learning Velocity": 4.0},
        targets={"Reliability": 5.0, "Learning Velocity": 5.0},
    )
    planner.ingest_rubric_snapshot(snapshot)
    mission = Mission(
        mission_id="m3",
        intent="Stabilize reliability",
        facet_weights={"Reliability": 1.0},
    )

    planner.submit_mission(mission)
    assert planner.get_next_mission() is None  # mission blocked by policy
    pending = list(planner.pending_missions())
    assert pending[0].status == "blocked"
    assert pending[0].policy_metadata == {"reason": "maintenance_window"}
    assert {entry.event for entry in audit.entries} >= {"policy_blocked", "submitted"}
    assert len(audit_records) == len(audit.entries)

    class AllowPolicy:
        def enforce(self, mission: Mission, snapshot: RubricSnapshot) -> PolicyDecision:
            return PolicyDecision(allowed=True)

    planner.set_policy_engine(AllowPolicy())  # simulate policy update
    planner.ingest_rubric_snapshot(snapshot)
    decision = planner.get_next_mission()
    assert decision is not None
    assert decision.mission.mission_id == "m3"
    assert decision.policy_metadata == {}
