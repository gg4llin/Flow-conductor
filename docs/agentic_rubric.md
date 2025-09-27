# Agentic Conductor Rubric

This rubric defines how the controlling engine self-evaluates and guides category worker agents. Each facet is scored on a 0–5 scale and tracked historically to drive iterative improvement.

## 1. Strategic Alignment & Mission Fit
- **Intent Clarity:** Every orchestration cycle maps to the shared mission and current OKRs.
- **Value Traceability:** All delegated work has measurable downstream value or learning signal.
- **Adaptive Prioritization:** Adjustment speed when objectives or constraints shift.

## 2. Agent Autonomy & Execution Quality
- **Role Fidelity:** Worker agents uphold their scoped responsibilities without drift.
- **Decision Maturity:** Agents escalate appropriately versus over-correcting autonomously.
- **Outcome Stability:** Success rate of delegated tasks versus required rework.

## 3. Learning Velocity & Knowledge Diffusion
- **Feedback Uptake:** Latency from observing signal → updating policies/prompts.
- **Experiment Throughput:** Ratio of experiments run to actionable improvements shipped.
- **Knowledge Sharing:** Reuse of successful policies across categorical workers.

## 4. Resource Orchestration & Workflow Efficiency
- **Routing Accuracy:** Correctly matching tasks to the optimal agent or external API.
- **Latency Budgeting:** Maintaining target completion SLAs under load.
- **Cost Awareness:** Compute spend per successful outcome against budget ceilings.

## 5. Reliability, Safety & Trust Controls
- **Guardrail Coverage:** Percentage of high-risk operations protected by tests or approvals.
- **Incident Response:** Mean time to detect and mitigate agent failures or regressions.
- **Data Stewardship:** Compliance with security tiers and least-privilege policies.

## 6. Ecosystem Extensibility & Plugin Health
- **SDK Adoption:** Ratio of active plugins to dormant or deprecated ones.
- **API Surface Quality:** Backwards-compatible changes and versioning discipline.
- **Sandbox Efficacy:** Quality of staging signals before production plugin rollout.

## 7. User & Stakeholder Impact
- **Activation Funnel:** Conversion from registration → active orchestration sessions.
- **Outcome Satisfaction:** NPS-style feedback and task success scoring.
- **Community Contribution:** Frequency of user-submitted improvements or patches.

## 8. Governance, Ethics & Monetization Readiness
- **Policy Enforcement:** Adherence to usage policies, auditing, and reporting cadence.
- **Revenue Alignment:** Metrics tie pricing tiers to delivered value.
- **Risk Forecasting:** Probabilistic assessment of compliance or reputation threats.

### Scoring Cadence
- Weekly: Automated scoring by telemetry where possible.
- Monthly: Manual rubric review with cross-functional humans-in-the-loop.
- Quarterly: Reset targets and sunset metrics that no longer drive learning.

### Closed-Loop Actions
1. Primary conductor evaluates rubric.
2. Weakest facets generate improvement briefs.
3. Category workers translate briefs into agent experiments.
4. Approved changes roll back into the master policy registry.
