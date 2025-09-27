# Refinement Backlog & Subtasks

## Conductor & Mission Control
- [ ] Persist mission plans and audit logs in PostgreSQL using event-sourcing pattern.
- [ ] Implement orchestration bus (NATS/Kafka) for dispatcher integration with worker services.
- [ ] Extend mission planner API with mission templates and approval gates.

## Worker Runtime & Operators
- [ ] Build HTTP/gRPC worker service scaffold exposing `plan/delegate/evaluate` endpoints.
- [ ] Add health monitoring loop (heartbeats, auto-suspend) integrated with evolution manager.
- [ ] Provide operator registry UI and add TTL enforcement to lifecycle manager.

## Feedback & Learning
- [ ] Deploy feedback agent service consuming telemetry stream (Kafka, NATS).
- [ ] Implement contextual bandit for provider routing using mission metadata.
- [ ] Automate rubric weight adaptation with Bayesian updating pipeline.

## SDK & CLI
- [ ] Publish Python/TypeScript packages with versioned APIs and docs.
- [ ] Expand CLI commands (`init`, `sandbox:test`, `promote`, `observe`).
- [ ] Add end-to-end samples demonstrating mission submission and plugin promotion.

## Plugins & Marketplace
- [ ] Implement real MEXC and SEO API clients with credential management.
- [ ] Add sandbox validation suites and telemetry instrumentation to plugins.
- [ ] Package plugins via CI pipeline and publish to marketplace registry.

## Infrastructure & Hyper-V
- [ ] Automate Hyper-V provisioning with PowerShell + cloud-init templates.
- [ ] Configure GitHub Actions runner on `dev-gateway` VM for continuous deployment.
- [ ] Mirror infrastructure definitions to Terraform for cloud portability.

## Security & Compliance
- [ ] Complete security baseline checklist (secrets, RBAC, incident handling).
- [ ] Integrate SAST/DAST scans into CI/CD (Bandit, Trivy).
- [ ] Draft data processing agreements and policy documentation for marketplace contributors.
