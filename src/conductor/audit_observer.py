"""Observer that collects mission lifecycle audit entries."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
import logging
import time

from .mission_planner import Mission, MissionDecision, MissionObserver


@dataclass
class AuditLogEntry:
    """Structured record for mission lifecycle events."""

    timestamp: float
    event: str
    mission_id: str
    status: str
    priority: float
    payload: Dict[str, Any] = field(default_factory=dict)


class AuditObserver(MissionObserver):
    """Captures mission events and forwards them to an optional sink."""

    def __init__(self, sink: Optional[Callable[[AuditLogEntry], None]] = None) -> None:
        self.entries: List[AuditLogEntry] = []
        self._sink = sink
        self._errors: List[str] = []

    @property
    def errors(self) -> List[str]:
        return list(self._errors)

    def on_mission_event(
        self,
        event: str,
        mission: Mission,
        *,
        decision: Optional[MissionDecision] = None,
    ) -> None:
        metadata: Dict[str, Any] = {
            "intent": mission.intent,
            "policy": mission.policy_metadata,
        }
        if decision:
            metadata["rationale"] = decision.rationale
            metadata["policy_metadata"] = decision.policy_metadata
        entry = AuditLogEntry(
            timestamp=time.time(),
            event=event,
            mission_id=mission.mission_id,
            status=getattr(mission, "status", "unknown"),
            priority=getattr(mission, "priority", 0.0),
            payload=metadata,
        )
        self.entries.append(entry)
        if self._sink:
            try:
                self._sink(entry)
            except Exception as exc:  # pragma: no cover - sink failure path
                logging.getLogger(__name__).warning("Audit sink failure: %s", exc)
                self._errors.append(str(exc))
