# Adaptive Improvement Loop & User Prompt Interface

## Goals
- Maintain rubric-driven governance while enabling continuous self-improvement of spawned agents.
- Provide a flexible prompt interface that converts user goals into mission templates.
- Ensure feedback agents close the loop by iterating on hypotheses until rubric targets are satisfied.

## Flow Overview
1. **User Prompt Intake**
   - User submits natural language goal via dashboard/CLI.
   - Prompt Engine normalizes input, extracts desired outcomes, constraints, and plugin references.
2. **Mission Synthesis**
   - Prompt Engine maps intents to mission blueprints using plugin manifests and rubric priorities.
   - Mission Graph Builder assembles tasks (analysis, experiment, validation).
3. **Execution & Learning**
   - Workers spawn specialist operators (analysis, simulation, validation).
   - Telemetry + Feedback Agent evaluate outcomes, produce Feedback Briefs.
   - Learning module (evolution manager) updates agent variants and routing preferences.
4. **Iteration Control**
   - Rubric ensures experiments align to top gap facets.
   - Evolution manager maintains population of agent variants, pruning low performers, promoting high performers.
5. **User Review & Promotion**
   - Results reported via dashboard; user can approve deployment or request further iteration.

## Prompt Engine Responsibilities
- Extract facets from language (e.g., "reliability", "cost") and align to rubric IDs.
- Suggest plugins/templates based on domain keywords.
- Provide structured mission requests to conductor:
```json
{
  "intent": "crypto_strategy",
  "facet_weights": {"Resource Orchestration": 0.5, "Learning Velocity": 0.5},
  "payload": {
    "goal": "Develop mid-term BTC/ETH strategy using MEXC data",
    "constraints": {"risk_tolerance": "medium"},
    "plugins": ["mexc_tracker"]
  }
}
```

## Evolution Manager
- Maintains registry of agent variants with metrics (reward, cost, stability).
- Uses Thompson Sampling / Epsilon-Greedy to route missions to variants.
- Applies survival criteria:
  - Promote agents exceeding rubric thresholds.
  - Sandbox or retire agents with repeated failures.
- Stores lineage metadata for auditability.

## Continuous Improvement Patterns
- **Trial & Error Loops:** Each mission cycle yields data feeding back into feedback agent and evolution manager.
- **Auto-Tuning:** Operators adjust hyperparameters (e.g., strategy risk weights) based on reward signals.
- **Knowledge Base Updates:** Successful strategies recorded in knowledge graph, reused by prompt engine suggestions.

## Hyper-V Considerations
- Run improvement services (Prompt Engine, Evolution Manager, Feedback Agent) as containers/VMs for isolation.
- Use snapshots/checkpoints to roll back experimental changes while maintaining audit trails.

This design keeps rubric as a control plane while enabling adaptive learning and user-driven tasking through templates and plugins.
