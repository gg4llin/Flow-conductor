# Conductor Engine Deep Design

## 1. Mission Lifecycle
1. **Intake:** Missions created via SDK/API/CLI with metadata (rubric facets, intent, priority hints).
2. **Normalization:** Mission manifests validated, enriched with rubric context, policy tags, dependency hints.
3. **Planning:**
   - Mission Graph Builder splits mission into `MissionTask` nodes.
   - Dependency Analyzer ensures DAG validity and attaches worker affinity labels.
   - Guardrail Annotator encodes policy requirements (approvals, cost caps).
4. **Scheduling:**
   - Priority queue (existing) extended to operate on mission root nodes.
   - Scheduler selects eligible tasks, respects dependencies and policy holds.
5. **Execution:**
   - Tasks dispatched to worker controllers via orchestration bus (NATS subjects).
   - Execution Coordinator monitors ack/heartbeat, handles retries with exponential backoff.
6. **Completion:**
   - Task success/failure events update mission graph state.
   - Rubric Impact Estimator updates scores and triggers feedback missions if necessary.

## 2. Core Data Structures
```python
@dataclass
class MissionTask:
    task_id: str
    mission_id: str
    description: str
    worker_hint: str
    facet_weights: dict[str, float]
    dependencies: list[str]
    required_approvals: list[str]
    policy_tags: dict[str, str]
    status: TaskStatus
    context: dict[str, Any]

@dataclass
class MissionPlan:
    mission: Mission
    tasks: dict[str, MissionTask]
    entrypoints: list[str]
    metadata: dict[str, Any]
```

## 3. Services
### 3.1 Mission Planner Service
- Exposes gRPC/REST endpoints for mission intake.
- Persists mission plans to PostgreSQL with event log (event sourcing table).
- Runs scheduling loop (async worker) pulling ready tasks.

### 3.2 Orchestration Bus
- NATS subjects per worker category.
- Messages include mission/task context, policy manifests, telemetry hooks.

### 3.3 State Store & Cache
- PostgreSQL for durable state.
- Redis for hot mission states (recent tasks, resource locks).
- Policy cache invalidated via pub/sub when DSL updates occur.

## 4. Policy Engine Integration
- Policy packs loaded at startup; hot-reload via file watch or API call.
- Execution path:
  1. During mission intake → `PolicyEngine.enforce()` ensures mission allowed.
  2. During scheduling → policy ensures worker-specific constraints (workload caps).
  3. During completion → policy updates (e.g., freeze worker on repeated failures).
- Policy DSL YAML example:
```yaml
rules:
  - id: cost_cap
    applies_to: mission
    conditions:
      - facet == "Resource Orchestration"
      - expected_cost > budgets.monthly_remaining
    effect: block
    metadata:
      severity: high
      required_roles: ["operator"]
```

## 5. Observability & Audit
- AuditObserver persists to `mission_audit` table with JSON payloads.
- Tracing via OpenTelemetry (span per mission/task, attributes for worker selection, policy decisions).
- Metrics:
  - `mission_queue_latency_seconds`
  - `policy_blocks_total`
  - `worker_dispatch_failures_total`

## 6. Deployment Considerations
- Mission planner microservice (FastAPI + async scheduling worker).
- Horizontal scaling with leader election (e.g., Redis Redlock or Postgres advisory locks).
- Outbox pattern for event emission to telemetry bus.

## 7. Future Extensions
- Support mission templates/blueprints for recurring workflows.
- Integrate RL-based scheduler (learned policies) once telemetry volumes available.
- Provide mission simulation mode for forecasted resource usage.
