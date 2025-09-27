from learning import AgentEvolutionManager


def test_evolution_manager_promotes_and_retires() -> None:
    manager = AgentEvolutionManager(promotion_threshold=0.4, retirement_threshold=-0.1)
    manager.register_variant("agentA", policy={"risk": 0.5})
    manager.register_variant("agentB", policy={"risk": 0.2})

    manager.record_result("agentA", reward=0.8, cost=0.1)
    manager.record_result("agentB", reward=0.0, cost=0.3)

    assert "agentA" in manager.promotable_agents()
    assert "agentB" in manager.retired_agents()
