"""Adaptive routing algorithms for selecting agents/providers."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional
import math
import random


@dataclass
class ArmStats:
    """Track success/failure counts for a routing option."""

    successes: int = 0
    failures: int = 0

    @property
    def total(self) -> int:
        return self.successes + self.failures


@dataclass
class ThompsonSamplingRouter:
    """Simple Thompson sampling for Bernoulli rewards."""

    arms: Dict[str, ArmStats] = field(default_factory=dict)

    def select(self) -> str:
        if not self.arms:
            raise ValueError("No arms registered")
        samples = {
            name: random.betavariate(stats.successes + 1, stats.failures + 1)
            for name, stats in self.arms.items()
        }
        return max(samples, key=samples.get)

    def update(self, *, arm: str, reward: float) -> None:
        stats = self.arms.setdefault(arm, ArmStats())
        if reward >= 0.5:
            stats.successes += 1
        else:
            stats.failures += 1


@dataclass
class EpsilonGreedyRouter:
    """Epsilon-greedy router balancing exploitation and exploration."""

    epsilon: float
    values: Dict[str, float] = field(default_factory=dict)
    counts: Dict[str, int] = field(default_factory=dict)

    def select(self) -> str:
        if not self.values:
            raise ValueError("No arms registered")
        if random.random() < self.epsilon:
            return random.choice(list(self.values.keys()))
        return max(self.values, key=self.values.get)

    def update(self, *, arm: str, reward: float) -> None:
        count = self.counts.get(arm, 0)
        value = self.values.get(arm, 0.0)
        new_value = value + (reward - value) / (count + 1)
        self.values[arm] = new_value
        self.counts[arm] = count + 1
