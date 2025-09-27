from learning import EpsilonGreedyRouter, ThompsonSamplingRouter


def test_thompson_sampling_registers_updates() -> None:
    router = ThompsonSamplingRouter()
    router.update(arm="a", reward=1.0)
    router.update(arm="b", reward=0.0)
    choice = router.select()
    assert choice in {"a", "b"}


def test_epsilon_greedy_updates_values() -> None:
    router = EpsilonGreedyRouter(epsilon=0.0)
    router.update(arm="a", reward=1.0)
    router.update(arm="b", reward=0.2)
    choice = router.select()
    assert choice == "a"
