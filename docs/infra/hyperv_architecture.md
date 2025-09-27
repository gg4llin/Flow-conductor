# Hyper-V Deployment Architecture

## Objectives
- Utilize local Hyper-V resources to simulate production topology for the Orchestra Engine startup environment.
- Provide isolated environments for conductor core, worker fleet, feedback services, and provider adapters.
- Enable rapid snapshot/rollback for experimentation while keeping data and secrets secure.

## Recommended Topology
| VM Role | Specs | Purpose |
| --- | --- | --- |
| `orchestra-control` | 4 vCPU / 8GB RAM | Runs mission planner, scheduler, policy engine, prompt engine. Hosts PostgreSQL + Redis. |
| `worker-cluster` | 4 vCPU / 8GB RAM | Docker/k3s node hosting category workers and specialist operator sandboxes. |
| `feedback-ml` | 4 vCPU / 8GB RAM | Feedback agent, evolution manager, telemetry processors, Kafka/NATS. |
| `dev-gateway` | 2 vCPU / 4GB RAM | Reverse proxy, dashboard, SDK sandbox endpoints. |

## Networking
- Create Hyper-V virtual switch `orchestra-net` (Internal) with subnet `10.50.0.0/24`.
- Assign static IPs:
  - `10.50.0.10` – control plane
  - `10.50.0.20` – worker cluster
  - `10.50.0.30` – feedback services
  - `10.50.0.40` – gateway
- Configure DNS entries or hosts file for `control.local`, `workers.local`, etc.
- Use WireGuard container/VM for secure remote access if collaborating externally.

## Tooling
- Install Ubuntu 22.04 LTS on each VM.
- Provision Docker + docker-compose (or k3s) for container orchestration.
- Use Ansible or Terraform + Packer for repeatable VM provisioning.
- Store state in local Git repo; mirror to GitHub once ready.

## Deployment Steps
1. Provision VMs via Hyper-V Manager or PowerShell scripts.
2. Configure base images with cloud-init style scripts (user accounts, SSH keys, packages).
3. Deploy infrastructure stack:
   - `control`: PostgreSQL, Redis, mission planner services (containerized via docker-compose).
   - `worker-cluster`: Worker runtime containers, provider adapters, plugin sandbox.
   - `feedback-ml`: Kafka/NATS, feedback agent service, ML pipelines.
   - `dev-gateway`: Nginx/Traefik, dashboard (Next.js), API gateway.
4. Connect telemetry (Prometheus + Grafana) to all VMs, centralize on `control` VM.
5. Setup CI runner (GitHub Actions self-hosted or Jenkins) on `dev-gateway` for automated builds/tests.

## Snapshot Strategy
- Create clean snapshot after base OS + dependencies installed.
- Additional snapshot states: `baseline-services`, `post-plugin-deploy`.
- Before major experiments (new agent evolution policy) take a snapshot for rollback.

## Security Considerations
- Disable Hyper-V default switch internet bridging unless necessary; use explicit NAT settings.
- Enforce SSH key auth, disable password logins.
- Leverage Windows host for secure secret storage (Windows Credential Manager or offline Vault server).
- Monitor resource utilization; configure alerts for CPU/RAM saturation in Hyper-V Manager.

## Path to Cloud
- Mirror topology in IaC templates (Terraform) for eventual Azure/AWS deployment.
- Export Hyper-V VMs to VHDX images for disaster recovery or cloud migration tests.
- Evaluate Azure Arc or Azure Stack for unified management if staying within Microsoft ecosystem.
