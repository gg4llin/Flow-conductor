"""Registry for AI provider adapters."""
from __future__ import annotations

from typing import Dict

from .base import AIProvider


class ProviderRegistry:
    """Keeps track of registered provider adapters."""

    def __init__(self) -> None:
        self._providers: Dict[str, AIProvider] = {}

    def register(self, name: str, provider: AIProvider) -> None:
        self._providers[name] = provider

    def get(self, name: str) -> AIProvider:
        if name not in self._providers:
            raise KeyError(f"Provider {name} not found")
        return self._providers[name]

    def metadata(self) -> Dict[str, dict]:
        return {name: provider.metadata.capabilities for name, provider in self._providers.items()}
