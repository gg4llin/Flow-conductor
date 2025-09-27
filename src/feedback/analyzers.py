"""Reusable feedback analyzers for rubric adjustments."""
from __future__ import annotations

from typing import List

from .briefs import FeedbackBrief, TelemetrySnapshot


def threshold_analyzer(snapshot: TelemetrySnapshot, *, threshold: float = -0.5) -> List[FeedbackBrief]:
    """Emit a feedback brief when KPI drops below threshold."""
    breaches = [metric for metric, value in snapshot.metrics.items() if value <= threshold]
    if not breaches:
        return []
    actions = [f"launch_experiment:{snapshot.facet}"]
    hypothesis = "Performance degradation detected"
    evidence = {metric: snapshot.metrics[metric] for metric in breaches}
    return [
        FeedbackBrief(
            facet=snapshot.facet,
            signal_strength=min(snapshot.metrics.values()),
            hypothesis=hypothesis,
            recommended_actions=actions,
            supporting_evidence=evidence,
        )
    ]
