"""Provider abstraction for external AI APIs."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, Protocol


@dataclass
class ProviderRequest:
    provider: str
    model: str
    prompt: str
    params: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProviderResponse:
    provider: str
    model: str
    output: str
    usage: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ProviderChunk:
    provider: str
    model: str
    delta: str


@dataclass
class ProviderMetadata:
    name: str
    capabilities: Dict[str, Any] = field(default_factory=dict)
    cost: Dict[str, Any] = field(default_factory=dict)


class AIProvider(Protocol):
    """Interface all provider adapters must implement."""

    def invoke(self, request: ProviderRequest) -> ProviderResponse:
        ...

    def stream(self, request: ProviderRequest) -> Iterable[ProviderChunk]:
        ...

    @property
    def metadata(self) -> ProviderMetadata:
        ...
