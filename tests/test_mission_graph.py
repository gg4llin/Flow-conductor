from conductor import Mission, MissionPlanner, RubricSnapshot
from conductor.mission_graph import ExecutionCoordinator, MissionGraphBuilder, TaskStatus
from conductor.scheduler import TaskScheduler


def test_mission_graph_builder_creates_entrypoints() -> None:
    builder = MissionGraphBuilder()
    blueprint = {
        "name": "reliability_improvement",
        "tasks": [
            {"task_id": "t1", "description": "analyze incidents", "worker_hint": "experiment_director"},
            {"task_id": "t2", "description": "run experiment", "worker_hint": "experiment_director", "dependencies": ["t1"]},
        ],
    }
    plan = builder.build(mission_id="mA", intent="experiment_director", blueprint=blueprint)
    builder.validate(plan)

    assert plan.entrypoints == ["t1"]
    assert plan.tasks["t2"].dependencies == ["t1"]


def test_task_scheduler_marks_tasks_ready() -> None:
    builder = MissionGraphBuilder()
    blueprint = {
        "name": "learning_loop",
        "tasks": [
            {"task_id": "t1", "worker_hint": "experiment_director"},
            {"task_id": "t2", "worker_hint": "experiment_director", "dependencies": ["t1"]},
        ],
    }
    plan = builder.build(mission_id="mB", intent="experiment_director", blueprint=blueprint)
    planner = MissionPlanner(default_targets={})
    planner.ingest_rubric_snapshot(RubricSnapshot(scores={}, targets={}))
    planner.submit_mission(Mission(mission_id="mB", intent="experiment_director"))
    decision = planner.get_next_mission()
    assert decision is not None

    dispatched = []

    def dispatcher(task):
        dispatched.append(task.task_id)

    scheduler = TaskScheduler(coordinator=ExecutionCoordinator(), dispatcher=dispatcher)
    scheduler.handle_mission_decision(decision, plan)

    assert dispatched == ["t1"]
    plan.tasks["t1"].status = TaskStatus.COMPLETED
    scheduler.run()
    assert dispatched == ["t1", "t2"]
