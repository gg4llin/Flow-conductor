# Testing & Validation Strategy

## Testing Pyramid
- **Unit Tests:**
  - Conductor mission planner logic (priority queues, rubric scoring functions).
  - Worker policies, guardrails, and lifecycle hooks.
  - SDK utilities (manifest parsers, CLI commands).
- **Integration Tests:**
  - End-to-end sandbox missions exercising conductor ↔ worker ↔ plugin flows.
  - External AI routing adapters with mocked provider responses and error conditions.
  - Security boundary checks (permission enforcement, sandbox escapes).
- **System Tests:**
  - Load scenarios simulating concurrent missions and plugin deployments.
  - Chaos experiments (kill agents, inject latency) to validate resilience.

## MLOps & Data Validation
- Contract tests for model/tool outputs with schema validation and drift alerts.
- Offline evaluation harness comparing agent revisions prior to promotion.
- Telemetry anomaly detection (Z-score, STL) feeding into reliability rubric facet.

## CI/CD Pipeline
- GitHub Actions workflow covering linting, unit/integration tests, security scans (SAST), and container builds.
- Required status checks for PR merges; promotion to staging gated on sandbox success metrics.

## Human-in-the-Loop Reviews
- Weekly rubric review meeting to audit automated scores and incident reports.
- Manual approval required for marketplace plugin promotion and high-risk policy changes.

## Tooling
- Pytest + Hypothesis for conductor and worker logic.
- Playwright/Cypress for dashboard acceptance tests.
- K6 or Locust for load testing mission processing.
- Trivy/Grype for container vulnerability scanning.
