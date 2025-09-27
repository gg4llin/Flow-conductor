"""Mission planning and prioritization engine for the agentic conductor."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Protocol, Tuple
import heapq
import itertools
import time

from .policy import AllowAllPolicy, PolicyDecision, PolicyEngine


class RubricProvider(Protocol):
    """Contract for objects that can supply rubric snapshots."""

    def latest_snapshot(self) -> "RubricSnapshot":
        ...


@dataclass
class RubricSnapshot:
    """Represents rubric scores and targets at a point in time."""

    scores: Dict[str, float]
    targets: Dict[str, float]
    timestamp: float = field(default_factory=lambda: time.time())

    def gap(self, facet: str) -> float:
        target = self.targets.get(facet, 0.0)
        score = self.scores.get(facet, 0.0)
        return max(target - score, 0.0)

    def weighted_gap(self, weights: Dict[str, float]) -> float:
        return sum(weights.get(facet, 0.0) * self.gap(facet) for facet in weights)


@dataclass
class Mission:
    """High-level directive issued to category workers."""

    mission_id: str
    intent: str
    payload: Dict[str, Any] = field(default_factory=dict)
    facet_weights: Dict[str, float] = field(default_factory=dict)
    submitted_at: float = field(default_factory=lambda: time.time())
    priority: float = 0.0
    status: str = "draft"
    policy_metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MissionDecision:
    """Mission chosen for execution along with rationale."""

    mission: Mission
    priority: float
    rubric_snapshot: RubricSnapshot
    rationale: Dict[str, float]
    policy_metadata: Dict[str, Any]


class MissionPlanner:
    """Rubric-aware mission queue used by the conductor core."""

    def __init__(
        self,
        *,
        default_targets: Optional[Dict[str, float]] = None,
        policy_engine: Optional[PolicyEngine] = None,
    ) -> None:
        self._rubric_snapshot = RubricSnapshot(scores={}, targets=default_targets or {})
        self._policy_engine: PolicyEngine = policy_engine or AllowAllPolicy()
        self._queue: List[Tuple[float, int, Mission]] = []
        self._counter = itertools.count()
        self._observers: List[MissionObserver] = []
        self._registry: Dict[str, Mission] = {}
        self._ordering: Dict[str, int] = {}

    def register_observer(self, observer: "MissionObserver") -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def set_policy_engine(self, policy_engine: PolicyEngine) -> None:
        self._policy_engine = policy_engine
        self._sync_registry()

    def ingest_rubric_snapshot(self, snapshot: RubricSnapshot) -> None:
        self._rubric_snapshot = snapshot
        self._sync_registry()

    def submit_mission(self, mission: Mission) -> None:
        if mission.mission_id in self._registry:
            raise ValueError(f"Mission {mission.mission_id} already exists")
        mission.status = "submitted"
        mission.priority = 0.0
        self._registry[mission.mission_id] = mission
        self._ordering[mission.mission_id] = next(self._counter)
        self._sync_registry()
        self._notify("submitted", mission)

    def get_next_mission(self) -> Optional[MissionDecision]:
        if not self._queue:
            return None
        priority, _, mission = heapq.heappop(self._queue)
        mission.priority = -priority
        mission.priority, decision = self._evaluate_mission(mission)
        mission.status = "dispatched"
        self._registry.pop(mission.mission_id, None)
        self._ordering.pop(mission.mission_id, None)
        decision = MissionDecision(
            mission=mission,
            priority=mission.priority,
            rubric_snapshot=self._rubric_snapshot,
            rationale=self._facet_rationale(mission),
            policy_metadata=mission.policy_metadata,
        )
        self._notify("selected", mission, decision=decision)
        return decision

    def update_mission(self, mission_id: str, **updates: Any) -> None:
        mission = self._registry.get(mission_id)
        if not mission:
            raise KeyError(f"Mission {mission_id} not found")
        for key, value in updates.items():
            if hasattr(mission, key):
                setattr(mission, key, value)
        mission.priority, _ = self._evaluate_mission(mission)
        self._sync_registry()
        self._notify("updated", mission)

    def cancel_mission(self, mission_id: str) -> None:
        mission = self._registry.pop(mission_id, None)
        if not mission:
            return
        self._ordering.pop(mission_id, None)
        self._sync_registry()
        self._notify("cancelled", mission)

    def pending_missions(self) -> Iterable[Mission]:
        return list(self._registry.values())

    def _evaluate_mission(self, mission: Mission) -> Tuple[float, PolicyDecision]:
        base_score = self._rubric_snapshot.weighted_gap(mission.facet_weights)
        time_bonus = max(self._time_decay(mission.submitted_at), 0.0)
        decision = self._policy_engine.enforce(mission, self._rubric_snapshot)
        priority = max(base_score + time_bonus + decision.priority_modifier, 0.0)
        mission.policy_metadata = decision.metadata
        return priority, decision

    def _facet_rationale(self, mission: Mission) -> Dict[str, float]:
        return {
            facet: self._rubric_snapshot.gap(facet) * weight
            for facet, weight in mission.facet_weights.items()
        }

    def _sync_registry(self) -> None:
        new_queue: List[Tuple[float, int, Mission]] = []
        for mission_id, mission in self._registry.items():
            prev_status = mission.status
            mission.priority, decision = self._evaluate_mission(mission)
            if not decision.allowed:
                mission.status = "blocked"
                if prev_status != "blocked":
                    self._notify("policy_blocked", mission)
                continue
            mission.status = "queued"
            if prev_status == "blocked":
                self._notify("policy_released", mission)
            order = self._ordering.get(mission_id)
            if order is None:
                order = next(self._counter)
                self._ordering[mission_id] = order
            new_queue.append((-mission.priority, order, mission))
        heapq.heapify(new_queue)
        self._queue = new_queue

    def _time_decay(self, submitted_at: float) -> float:
        elapsed = time.time() - submitted_at
        return min(elapsed / 3600.0, 5.0)

    def _notify(self, event: str, mission: Mission, *, decision: Optional[MissionDecision] = None) -> None:
        for observer in self._observers:
            observer.on_mission_event(event, mission, decision=decision)


class MissionObserver(Protocol):
    """Observer to react to mission lifecycle events."""

    def on_mission_event(
        self,
        event: str,
        mission: Mission,
        *,
        decision: Optional[MissionDecision] = None,
    ) -> None:
        ...
