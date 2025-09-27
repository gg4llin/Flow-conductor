# Orchestra Engine

A rubric-driven agentic conductor that orchestrates category worker agents, manages plugin ecosystems, and adapts continuously through experimentation.

## Vision
- Central conductor applying an internal rubric to prioritize improvements and direct worker agents.
- Category controllers that spawn, evaluate, and retire operational agents based on live signals.
- Extensible plugin SDK enabling users to add tools, API routes, and workflows with sandbox safety.
- Homelab-first deployment pipeline that evolves toward multi-cloud, monetized operations.

## Repository Layout
```
README.md
src/
  conductor/        # Core planner, policy engine, registry scaffolding
  workers/          # Category worker templates and lifecycle handlers
  plugins/          # Built-in reference plugins and marketplace adapters
  feedback/         # Feedback agents turning telemetry into improvement briefs
  learning/         # Routing and smoothing algorithms for adaptive behavior
  providers/        # External AI provider adapters and registry
  agents/           # Specialist operator protocols and lifecycle helpers
  ...
sdk/
  python/           # Python SDK package (stubs, manifests, local simulator)
  typescript/       # TypeScript SDK and dashboard client
  cli/              # Developer CLI for scaffolding and lifecycle commands
infra/
  homelab/          # Compose/k3s manifests, secrets templates, observability stack
scripts/            # Automation scripts for testing, linting, and deployment
docs/
  agentic_conductor.md
  agentic_rubric.md
  architecture.md
  development_timeline.md
  homelab_deployment.md
  monetization_strategy.md
  roadmap.md
  todo.md
  decisions/
```

## Getting Started
1. Review the rubric (`docs/agentic_rubric.md`) and architecture (`docs/architecture.md`).
2. Dive into subsystem designs in `docs/system_breakdown.md` and `docs/design/` for engine, workers, feedback, SDK, and UX details.
3. Stand up the homelab stack following `docs/homelab_deployment.md`.
4. Use the CLI scaffold (once implemented) to create a new category worker or plugin.
5. Run the CLI prompt/simulation helper: `python -m sdk.cli.orchestra_cli prompt <user> "goal"` to translate tasks into missions.
6. Iterate on agents in sandbox mode and promote after passing rubric checks and tests.
7. Run `PYTHONPATH=src:sdk/python .venv/bin/pytest` to execute the growing unit test suite.

## Status
- ✅ Strategic rubric, architecture blueprint, and documentation scaffolding.
- ⏳ Implementation of conductor runtime, SDKs, and dashboard.
- 🧪 Homelab deployment scripts to be prototyped with docker-compose + local models.
- 🧪 Core code scaffolds added for mission graphs, scheduling, worker runtimes, feedback agents, learning algorithms, and provider adapters.
- 🧪 Reference plugins (MEXC strategy, SEO trends creatives) available under `plugins/examples/` for experimentation.

## Contributing
- Follow the rubric-first development process; link PRs to targeted rubric facets.
- Keep security and data handling best practices front-of-mind.
- Document decisions under `docs/decisions/` using lightweight ADR templates.

## License
TBD
