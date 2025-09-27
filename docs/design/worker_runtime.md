# Worker Runtime & Specialist Operators

## 1. Worker Runtime Architecture
- **Controller Process:** Each category worker runs inside its own service (Python FastAPI or Node.js) with gRPC/WebSocket interface to receive missions.
- **Core Modules:**
  - Mission Ingress Handler (validates context, logs request).
  - Planner & Delegator (extends `BaseWorker` logic).
  - Agent Lifecycle Manager (spawn/retire specialist operators).
  - Telemetry Reporter (emit metrics, events back to conductor).

## 2. Worker Manifest
```yaml
worker:
  name: experiment_director
  version: 0.1.0
  maintains_facets:
    - Learning Velocity
    - Reliability
  required_inputs:
    - mission
    - rubric_gaps
    - knowledge_refs
  outputs:
    - agent_instructions
  sandbox_requirements:
    cpu: 1
    memory: 2Gi
    network: ["ai-provider"]
```
- Manifest validated by conductor before deployment.

## 3. Specialist Operator Lifecycle
```python
class SpecialistOperator(Protocol):
    def prepare(self, context: OperatorContext) -> None: ...
    def execute(self, context: OperatorContext) -> OperatorResult: ...
    def reflect(self, result: OperatorResult) -> None: ...
    def handoff(self, result: OperatorResult) -> None: ...
```
- Operators run inside isolated sandboxes (containerized or serverless).
- TTL enforced; heartbeat check to detect runaway processes.

## 4. Feedback Channels
- Workers push status updates to Conductor via `WorkerReport` messages:
```json
{
  "worker": "experiment_director",
  "mission_id": "m-123",
  "status": "in_progress",
  "facet_scores": {
    "Learning Velocity": {"baseline": 2.0, "expected_delta": 0.5}
  },
  "agents": [
    {"id": "agent-abc", "type": "experiment_runner", "state": "running"}
  ]
}
```
- Reports consumed by Feedback Agent to adjust rubric expectations.

## 5. Health Monitoring
- Liveness probes via HTTP `/healthz`.
- Metrics: `worker_mission_duration`, `worker_spawn_failures`, `operator_ttl_expired`.
- Auto-suspension triggered if failure rate exceeds threshold.

## 6. Implementation Sprint Plan
1. Build worker service template (FastAPI) with Mission ingress endpoint.
2. Implement `AgentLifecycleManager` with pluggable spawner backends (local process, K8s job, serverless).
3. Integrate telemetry reporter (OpenTelemetry metrics/events).
4. Provide CLI command `orchestra worker init` to scaffold worker project with manifest + tests.
