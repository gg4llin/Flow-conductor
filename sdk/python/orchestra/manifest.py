"""Manifest dataclasses for workers and plugins."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class WorkerManifest:
    name: str
    version: str
    facets: List[str]
    runtime: str
    capabilities: Dict[str, Any] = field(default_factory=dict)


@dataclass
class PluginManifest:
    name: str
    version: str
    description: str
    entrypoint: str
    permissions: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)

    def serialize(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "entrypoint": self.entrypoint,
            "permissions": self.permissions,
            "metadata": self.metadata,
        }
