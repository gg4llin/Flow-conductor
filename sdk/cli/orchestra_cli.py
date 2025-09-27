"""Simple CLI to compile user prompts into missions and run local simulations."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Dict

from conductor import MissionPlanner, PromptEngine, RubricSnapshot, TaskPrompt
from sdk.python.orchestra.simulator import MissionSimulator
from workers import ExperimentDirector


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Orchestra prompt + simulation CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    prompt_parser = subparsers.add_parser("prompt", help="Compile a user prompt into a mission")
    prompt_parser.add_argument("user_id")
    prompt_parser.add_argument("goal")
    prompt_parser.add_argument("--constraints", default="{}", help="JSON constraints for the mission")
    prompt_parser.add_argument(
        "--plugins",
        default="[]",
        help="JSON array of preferred plugin IDs",
    )

    simulate_parser = subparsers.add_parser("simulate", help="Compile and simulate a mission locally")
    simulate_parser.add_argument("user_id")
    simulate_parser.add_argument("goal")
    simulate_parser.add_argument("--constraints", default="{}")
    simulate_parser.add_argument("--plugins", default="[]")
    simulate_parser.add_argument(
        "--rubric",
        default="{}",
        help="JSON map of facet gaps to simulate",
    )

    return parser


def parse_json(value: str) -> Dict[str, object]:
    try:
        return json.loads(value)
    except json.JSONDecodeError as exc:  # pragma: no cover - CLI guard path
        raise SystemExit(f"Invalid JSON provided: {exc}") from exc


def default_prompt_engine() -> PromptEngine:
    # Weight rubric facets equally unless provided otherwise.
    default_facets = {
        "Learning Velocity": 1.0,
        "Resource Orchestration": 1.0,
        "User & Stakeholder Impact": 0.5,
    }
    return PromptEngine(default_facets=default_facets)


def handle_prompt(args: argparse.Namespace) -> None:
    engine = default_prompt_engine()
    prompt = TaskPrompt(
        user_id=args.user_id,
        goal=args.goal,
        constraints=parse_json(args.constraints),
        preferred_plugins=parse_json(args.plugins),
    )
    compilation = engine.compile(prompt)
    output = {
        "mission": {
            "mission_id": compilation.mission.mission_id,
            "intent": compilation.mission.intent,
            "facet_weights": compilation.mission.facet_weights,
            "payload": compilation.mission.payload,
        },
        "suggested_workers": compilation.suggested_workers,
        "metadata": compilation.metadata,
    }
    print(json.dumps(output, indent=2))


def handle_simulate(args: argparse.Namespace) -> None:
    engine = default_prompt_engine()
    prompt = TaskPrompt(
        user_id=args.user_id,
        goal=args.goal,
        constraints=parse_json(args.constraints),
        preferred_plugins=parse_json(args.plugins),
    )
    compilation = engine.compile(prompt)
    planner = MissionPlanner(default_targets={})
    simulator = MissionSimulator(planner=planner)
    simulator.register_worker(ExperimentDirector())
    rubric_snapshot = RubricSnapshot(scores={}, targets={})
    simulator.set_rubric_snapshot(rubric_snapshot)
    rubrics = parse_json(args.rubric)
    result = simulator.run(compilation.mission, rubrics)
    payload = {
        "mission_id": result.mission_id,
        "suggested_workers": compilation.suggested_workers,
        "dispatched_workers": result.dispatched_workers,
        "logs": result.logs,
    }
    print(json.dumps(payload, indent=2))


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "prompt":
        handle_prompt(args)
    elif args.command == "simulate":
        handle_simulate(args)
    else:  # pragma: no cover - defensive
        parser.print_help()


if __name__ == "__main__":  # pragma: no cover
    main()
