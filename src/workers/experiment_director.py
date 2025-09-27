"""Experiment Director worker responsible for sandbox evaluation loops."""
from __future__ import annotations

from typing import Dict, List

from conductor.mission_planner import Mission, MissionDecision

from .base_worker import AgentInstruction, BaseWorker, WorkerContext


class ExperimentDirector(BaseWorker):
    """Translates rubric gaps into sandbox experiments."""

    def __init__(self) -> None:
        super().__init__(name="experiment_director", facet_focus=["Learning Velocity", "Reliability"])

    def plan(self, mission: Mission, context: WorkerContext) -> Dict[str, List[str]]:
        top_facets = sorted(context.rubric_gaps.items(), key=lambda item: item[1], reverse=True)
        focus = [facet for facet, gap in top_facets[:3] if gap > 0]
        return {"focus_facets": focus, "mission_id": mission.mission_id, "sandbox": context.sandbox}

    def delegate(self, plan: Dict[str, List[str]], context: WorkerContext) -> List[AgentInstruction]:
        instructions: List[AgentInstruction] = []
        for facet in plan.get("focus_facets", []):
            instructions.append(
                AgentInstruction(
                    agent_type="experiment_runner",
                    action="design_trial",
                    payload={
                        "mission_id": plan.get("mission_id"),
                        "facet": facet,
                        "hypothesis": context.metadata.get("hypothesis", "improve_facet"),
                        "success_metric": context.metadata.get("success_metric", "rubric_delta"),
                    },
                    sandbox=plan.get("sandbox", True),
                )
            )
        return instructions

    def evaluate(
        self,
        decision: MissionDecision,
        instructions: List[AgentInstruction],
        context: WorkerContext,
    ) -> None:
        context.metadata.setdefault("emitted_trials", []).extend(instructions)
