"""Anthropic provider adapter (skeleton)."""
from __future__ import annotations

from typing import Iterable

from ..base import AIProvider, ProviderChunk, ProviderMetadata, ProviderRequest, ProviderResponse


class AnthropicProvider(AIProvider):
    def __init__(self, *, client) -> None:
        self._client = client

    def invoke(self, request: ProviderRequest) -> ProviderResponse:
        completion = self._client.messages.create(
            model=request.model,
            messages=[{"role": "user", "content": request.prompt}],
            **request.params,
        )
        output = completion.content[0].get("text", "") if getattr(completion, "content", None) else str(completion)
        usage = getattr(completion, "usage", {})
        return ProviderResponse(provider="anthropic", model=request.model, output=output, usage=usage)

    def stream(self, request: ProviderRequest) -> Iterable[ProviderChunk]:
        stream = self._client.messages.stream(
            model=request.model,
            messages=[{"role": "user", "content": request.prompt}],
            **request.params,
        )
        for chunk in stream:
            text = getattr(chunk, "delta", {}).get("text", "") if getattr(chunk, "delta", None) else ""
            yield ProviderChunk(provider="anthropic", model=request.model, delta=text)

    @property
    def metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            name="Anthropic Claude",
            capabilities={"modalities": ["text", "tool-calls"], "streaming": True},
            cost={},
        )
