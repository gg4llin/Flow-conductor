# Decision Record 001: Initial Agentic Architecture

- **Status:** Accepted
- **Context:** Need a scalable structure for orchestrating agents, plugins, and improvement loops while starting in a homelab.
- **Decision:** Adopt a rubric-driven conductor core with category worker layer, sandboxed agent runtime, plugin SDK, and telemetry plane as described in `docs/architecture.md`.
- **Consequences:**
  - Enables modular growth and fine-grained evaluation of agents.
  - Requires investment in observability and policy management early.
  - Introduces overhead for manifesting capabilities but unlocks marketplace control.
- **Alternatives:**
  - Monolithic agent orchestrator (rejected: lacks modularity, harder to scale plugin ecosystem).
  - Direct user-to-agent interactions without conductor (rejected: no central improvement loop).
- **Related Rubric Facets:** Strategic Alignment, Resource Orchestration, Ecosystem Extensibility, Reliability & Safety.
- **Review Date:** 6 months post-MVP or upon production scale-up.
