"""Ollama provider adapter (local models)."""
from __future__ import annotations

from typing import Iterable

from ..base import AIProvider, ProviderChunk, ProviderMetadata, ProviderRequest, ProviderResponse


class OllamaProvider(AIProvider):
    def __init__(self, *, client) -> None:
        self._client = client

    def invoke(self, request: ProviderRequest) -> ProviderResponse:
        completion = self._client.generate(model=request.model, prompt=request.prompt, options=request.params)
        output = completion.get("response", "")
        usage = completion.get("info", {})
        return ProviderResponse(provider="ollama", model=request.model, output=output, usage=usage)

    def stream(self, request: ProviderRequest) -> Iterable[ProviderChunk]:
        for chunk in self._client.generate(model=request.model, prompt=request.prompt, options=request.params, stream=True):
            yield ProviderChunk(provider="ollama", model=request.model, delta=chunk.get("response", ""))

    @property
    def metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            name="Ollama",
            capabilities={"modalities": ["text"], "streaming": True, "deployment": "local"},
            cost={"pricing": "hardware"},
        )
