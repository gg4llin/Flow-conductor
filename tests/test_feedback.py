from feedback import FeedbackAgent, TelemetrySnapshot, threshold_analyzer


def test_feedback_agent_emits_brief_on_threshold() -> None:
    agent = FeedbackAgent(analyzers=[lambda snapshot: threshold_analyzer(snapshot, threshold=0.0)])
    snapshot = TelemetrySnapshot(facet="Reliability", metrics={"delta": -0.1})
    briefs = agent.process(snapshot)
    assert briefs
    assert briefs[0].facet == "Reliability"


def test_feedback_agent_ignores_healthy_signals() -> None:
    agent = FeedbackAgent(analyzers=[lambda snapshot: threshold_analyzer(snapshot, threshold=0.0)])
    snapshot = TelemetrySnapshot(facet="Reliability", metrics={"delta": 0.2})
    briefs = agent.process(snapshot)
    assert briefs == []
