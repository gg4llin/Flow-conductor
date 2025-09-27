from providers import AnthropicProvider, OpenAIProvider, OllamaProvider, ProviderRegistry
from providers.base import ProviderRequest


class DummyOpenAIClient:
    class responses:
        @staticmethod
        def create(model, input, **params):  # noqa: D401
            class Result:
                output_text = f"response:{input}"
                usage = {"tokens": 10}

            return Result()

        @staticmethod
        def stream(model, input, **params):
            class Chunk:
                delta = "chunk"

            yield Chunk()


class DummyAnthropicClient:
    class messages:
        @staticmethod
        def create(model, messages, **params):
            class Result:
                content = [{"text": "anthropic"}]
                usage = {"tokens": 5}

            return Result()

        @staticmethod
        def stream(model, messages, **params):
            class Chunk:
                def __init__(self) -> None:
                    self.delta = {"text": "chunk"}

            yield Chunk()


class DummyOllamaClient:
    def generate(self, model, prompt, options=None, stream=False):
        if stream:
            return iter([{"response": "chunk"}])
        return {"response": "ok", "info": {"time": 1}}


def test_provider_registry_metadata() -> None:
    registry = ProviderRegistry()
    registry.register("openai", OpenAIProvider(client=DummyOpenAIClient()))
    metadata = registry.metadata()
    assert "openai" in metadata


def test_openai_provider_invoke() -> None:
    provider = OpenAIProvider(client=DummyOpenAIClient())
    response = provider.invoke(ProviderRequest(provider="openai", model="gpt-4", prompt="hi"))
    assert response.output.startswith("response:")


def test_anthropic_provider_stream() -> None:
    provider = AnthropicProvider(client=DummyAnthropicClient())
    chunks = list(provider.stream(ProviderRequest(provider="anthropic", model="claude", prompt="hi")))
    assert chunks and chunks[0].delta


def test_ollama_provider_invoke() -> None:
    provider = OllamaProvider(client=DummyOllamaClient())
    response = provider.invoke(ProviderRequest(provider="ollama", model="llama", prompt="hi"))
    assert response.output == "ok"
