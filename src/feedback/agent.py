"""Feedback agent skeleton for processing telemetry and creating briefs."""
from __future__ import annotations

from typing import Callable, Iterable, List

from .briefs import FeedbackBrief, TelemetrySnapshot


class FeedbackAgent:
    """Consumes telemetry snapshots and produces feedback briefs."""

    def __init__(self, *, analyzers: Iterable[Callable[[TelemetrySnapshot], List[FeedbackBrief]]]):
        self._analyzers = list(analyzers)

    def process(self, snapshot: TelemetrySnapshot) -> List[FeedbackBrief]:
        briefs: List[FeedbackBrief] = []
        for analyzer in self._analyzers:
            briefs.extend(analyzer(snapshot))
        return briefs
