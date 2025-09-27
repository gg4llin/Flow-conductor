"""Time-series smoothing utilities for rubric adaptation."""
from __future__ import annotations

from typing import Iterable, List


def exponential_smoothing(values: Iterable[float], alpha: float) -> List[float]:
    smoothed: List[float] = []
    last = 0.0
    for idx, value in enumerate(values):
        if idx == 0:
            last = value
        else:
            last = alpha * value + (1 - alpha) * last
        smoothed.append(last)
    return smoothed
