from conductor import Mission, MissionPlanner, RubricSnapshot
from workers import ExperimentDirector

from orchestra.simulator import MissionSimulator


def test_mission_simulator_runs_worker() -> None:
    planner = MissionPlanner(default_targets={"Learning Velocity": 5.0})
    simulator = MissionSimulator(planner=planner)
    simulator.register_worker(ExperimentDirector())
    simulator.set_rubric_snapshot(
        RubricSnapshot(scores={"Learning Velocity": 2.0}, targets={"Learning Velocity": 5.0})
    )
    mission = Mission(mission_id="m-sim", intent="experiment_director", facet_weights={"Learning Velocity": 1.0})
    result = simulator.run(mission, {"Learning Velocity": 3.0})
    assert result.dispatched_workers == ["experiment_director"]
