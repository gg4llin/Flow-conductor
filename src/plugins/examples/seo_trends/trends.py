"""SEO trend and creative generation plugin template."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Protocol

from providers import ProviderRegistry
from providers.base import ProviderRequest


class TrendClient(Protocol):
    def top_queries(self, topic: str, region: str, timeframe: str) -> List[Dict[str, Any]]:
        ...

    def related_topics(self, topic: str, region: str, timeframe: str) -> List[Dict[str, Any]]:
        ...


class CreativeClient(Protocol):
    def generate_image(self, prompt: str, style: str) -> str:
        ...

    def generate_video(self, prompt: str, duration: int) -> str:
        ...


@dataclass
class SEOConfig:
    topic: str
    region: str
    timeframe: str
    creative_style: str
    enable_video: bool = False


class SEOTrendsGenerator:
    """Combines SEO trends with creative asset generation."""

    def __init__(
        self,
        *,
        trends: TrendClient,
        creatives: CreativeClient,
        providers: ProviderRegistry,
    ) -> None:
        self._trends = trends
        self._creatives = creatives
        self._providers = providers

    def generate(self, config: SEOConfig) -> Dict[str, Any]:
        queries = self._trends.top_queries(config.topic, config.region, config.timeframe)
        topics = self._trends.related_topics(config.topic, config.region, config.timeframe)
        insights = self._summarize_trends(config, queries, topics)
        assets = self._generate_assets(config, insights)
        return {
            "insights": insights,
            "assets": assets,
            "queries": queries,
            "topics": topics,
        }

    def _summarize_trends(self, config: SEOConfig, queries: List[Dict[str, Any]], topics: List[Dict[str, Any]]) -> str:
        try:
            provider = self._providers.get("anthropic")
        except KeyError:
            return "LLM provider not configured."
        prompt = (
            "Summarize SEO opportunities for topic '{topic}' in region '{region}' using queries {queries} "
            "and related topics {topics}. Recommend content themes."
        ).format(topic=config.topic, region=config.region, queries=queries[:10], topics=topics[:10])
        request = ProviderRequest(provider="anthropic", model="claude-3-haiku", prompt=prompt)
        response = provider.invoke(request)
        return response.output or "Unable to summarize trends."

    def _generate_assets(self, config: SEOConfig, insights: str) -> Dict[str, Any]:
        prompt = f"Create visual content for: {config.topic}. Insights: {insights}. Style: {config.creative_style}."
        image_url = self._creatives.generate_image(prompt, style=config.creative_style)
        assets = {"image": image_url}
        if config.enable_video:
            video_url = self._creatives.generate_video(prompt, duration=30)
            assets["video"] = video_url
        return assets
