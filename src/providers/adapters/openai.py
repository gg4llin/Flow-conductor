"""OpenAI provider adapter (skeleton)."""
from __future__ import annotations

from typing import Iterable

from ..base import AIProvider, ProviderChunk, ProviderMetadata, ProviderRequest, ProviderResponse


class OpenAIProvider(AIProvider):
    """Skeleton adapter for OpenAI API."""

    def __init__(self, *, client) -> None:  # client will be injected (e.g., openai.OpenAI)
        self._client = client

    def invoke(self, request: ProviderRequest) -> ProviderResponse:
        # Placeholder invocation; replace with actual API call.
        completion = self._client.responses.create(
            model=request.model,
            input=request.prompt,
            **request.params,
        )
        output = completion.output_text if hasattr(completion, "output_text") else str(completion)
        usage = getattr(completion, "usage", {})
        return ProviderResponse(provider="openai", model=request.model, output=output, usage=usage)

    def stream(self, request: ProviderRequest) -> Iterable[ProviderChunk]:
        stream = self._client.responses.stream(
            model=request.model,
            input=request.prompt,
            **request.params,
        )
        for chunk in stream:
            text = getattr(chunk, "delta", "") or getattr(chunk, "text", "")
            yield ProviderChunk(provider="openai", model=request.model, delta=text)

    @property
    def metadata(self) -> ProviderMetadata:
        return ProviderMetadata(
            name="OpenAI",
            capabilities={"modalities": ["text", "tool-calls"], "streaming": True},
            cost={},
        )
