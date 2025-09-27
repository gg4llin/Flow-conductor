# Homelab Deployment Guide

The homelab environment is the proving ground for new agents, plugins, and orchestration policies before cloud rollout.

## Hardware Assumptions
- 1–2 Linux hosts (32GB RAM, GPU optional) running Ubuntu Server 22.04.
- Local network access with static IPs; internet egress routed through a firewall.
- Network-attached storage or RAID for telemetry persistence.

## Software Stack
- **Container Runtime:** Docker CE + docker-compose or k3s for lightweight Kubernetes.
- **Secrets:** 1Password CLI or HashiCorp Vault dev mode for storing API keys.
- **Observability:** Prometheus, Loki, Grafana all-in-one stack.
- **Message Bus:** NATS JetStream (lightweight, supports streaming telemetry).
- **Database:** PostgreSQL (agent registry + policy metadata).
- **Model Serving:** Optional local LLM (Ollama) and embedding service (text-embedding models).

## Deployment Steps
1. Clone repo onto homelab controller node.
2. Create `.env.local` with secrets referenced by compose manifests.
3. Run `docker compose -f infra/homelab/docker-compose.yml up -d` (to be authored) to start core services.
4. Access Grafana at `https://homelab.local:3000` for observability dashboards.
5. Deploy sample category workers and plugins using SDK CLI in sandbox mode.
6. Run validation suite `scripts/run_homelab_checks.sh` before promoting changes.

## Security Practices
- Enforce SSH keys, disable password login, rotate keys quarterly.
- Restrict outbound internet to approved AI APIs via firewall rules.
- Use WireGuard or Tailscale for secure remote operator access.
- Snapshot volumes regularly; retain encrypted backups offsite.

## Testing & Promotion
- All new agents run in sandbox namespaces; production namespace remains locked.
- Telemetry reviewed daily; anomalies trigger manual rubric review.
- Approved builds tagged `homelab-prod-*` and pushed to container registry for staging use.

## Future Enhancements
- Introduce GitOps (Flux/ArgoCD) for declarative homelab state.
- Automate GPU node scheduling for on-prem model serving.
- Integrate energy and cost monitoring to inform monetization strategy.
