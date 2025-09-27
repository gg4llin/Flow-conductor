from conductor import PromptEngine, TaskPrompt


def test_prompt_engine_infers_intent_and_workers() -> None:
    engine = PromptEngine(default_facets={"Learning Velocity": 0.5, "Resource Orchestration": 0.5})
    prompt = TaskPrompt(
        user_id="user1",
        goal="Create crypto strategy for MEXC",
        constraints={"risk": "medium"},
        preferred_plugins=["mexc_tracker"],
    )
    compilation = engine.compile(prompt)
    assert compilation.mission.intent == "crypto_strategy"
    assert "experiment_director" in compilation.suggested_workers
    assert compilation.metadata["user"] == "user1"


def test_prompt_engine_normalizes_facets() -> None:
    engine = PromptEngine(default_facets={"Learning Velocity": 1.0, "Resource Orchestration": 1.0})
    prompt = TaskPrompt(user_id="user", goal="Improve SEO content", facet_hints={"User & Stakeholder Impact": 2.0})
    compilation = engine.compile(prompt)
    weights = compilation.mission.facet_weights
    assert abs(sum(weights.values()) - 1.0) < 1e-6
    assert compilation.mission.intent == "seo_trends"
