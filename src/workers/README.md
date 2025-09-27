# Category Workers

Templates and implementations for category-specific controllers (Experiment Director, Agent Foundry, etc.).

Each worker should expose:
- Capability manifest (tasks owned, metrics tracked).
- Lifecycle hooks (`plan`, `delegate`, `evaluate`, `archive`).
- Policy set for spawning or retiring operational agents.
