from typing import Any, Dict, List

from providers import ProviderRegistry
from providers.base import ProviderMetadata, ProviderRequest, ProviderResponse

from plugins.examples.mexc_tracker.strategy import CryptoStrategyBuilder, StrategyConfig
from plugins.examples.seo_trends.trends import SEOConfig, SEOTrendsGenerator


class DummyProvider:
    def __init__(self, name: str) -> None:
        self._name = name

    def invoke(self, request: ProviderRequest) -> ProviderResponse:
        return ProviderResponse(provider=request.provider, model=request.model, output=f"summary:{request.prompt}")

    def stream(self, request: ProviderRequest):
        return iter([])

    @property
    def metadata(self) -> ProviderMetadata:
        return ProviderMetadata(name=self._name, capabilities={}, cost={})


class DummyExchange:
    def __init__(self) -> None:
        self.calls: List[str] = []

    def fetch_klines(self, symbol: str, interval: str, limit: int = 500) -> List[Dict[str, Any]]:
        self.calls.append(f"fetch:{symbol}:{interval}")
        return [{"close": "100"}, {"close": "110"}]

    def account_balance(self) -> Dict[str, Any]:
        return {"USDT": 1000}


class DummyTrendClient:
    def top_queries(self, topic: str, region: str, timeframe: str) -> List[Dict[str, Any]]:
        return [{"query": topic, "score": 80}]

    def related_topics(self, topic: str, region: str, timeframe: str) -> List[Dict[str, Any]]:
        return [{"topic": f"{topic} ideas", "score": 60}]


class DummyCreativeClient:
    def generate_image(self, prompt: str, style: str) -> str:
        return f"image://{style}"

    def generate_video(self, prompt: str, duration: int) -> str:
        return f"video://{duration}s"


def test_mexc_strategy_builder_generates_plan() -> None:
    registry = ProviderRegistry()
    registry.register("openai", DummyProvider(name="OpenAI"))
    builder = CryptoStrategyBuilder(exchange=DummyExchange(), providers=registry)
    config = StrategyConfig(symbols=["BTCUSDT"], interval="1h", risk_tolerance="medium", budget=1000)
    result = builder.build(config)
    assert "signals" in result and result["narrative"].startswith("summary:")


def test_seo_trends_generator_creates_assets() -> None:
    registry = ProviderRegistry()
    registry.register("anthropic", DummyProvider(name="Anthropic"))
    generator = SEOTrendsGenerator(
        trends=DummyTrendClient(),
        creatives=DummyCreativeClient(),
        providers=registry,
    )
    config = SEOConfig(topic="AI Art", region="US", timeframe="7d", creative_style="digital", enable_video=True)
    outcome = generator.generate(config)
    assert "image" in outcome["assets"] and "video" in outcome["assets"]
