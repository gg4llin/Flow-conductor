"""MEXC strategy builder plugin template."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Protocol

from providers import ProviderRegistry
from providers.base import ProviderRequest


class ExchangeClient(Protocol):
    def fetch_klines(self, symbol: str, interval: str, limit: int = 500) -> List[Dict[str, Any]]:
        ...

    def account_balance(self) -> Dict[str, Any]:
        ...


@dataclass
class StrategyConfig:
    symbols: List[str]
    interval: str
    risk_tolerance: str
    budget: float


class CryptoStrategyBuilder:
    """Generates investment strategy recommendations using MEXC data."""

    def __init__(self, *, exchange: ExchangeClient, providers: ProviderRegistry) -> None:
        self._exchange = exchange
        self._providers = providers

    def build(self, config: StrategyConfig) -> Dict[str, Any]:
        market_data = {symbol: self._exchange.fetch_klines(symbol, config.interval) for symbol in config.symbols}
        balance = self._exchange.account_balance()
        signals = self._derive_signals(market_data)
        narrative = self._summarize(signals, config, balance)
        return {
            "signals": signals,
            "balance": balance,
            "allocation_plan": self._allocation_plan(signals, config),
            "narrative": narrative,
        }

    def _derive_signals(self, market_data: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Dict[str, float]]:
        signals: Dict[str, Dict[str, float]] = {}
        for symbol, candles in market_data.items():
            closes = [float(candle["close"]) for candle in candles[-50:]] if candles else []
            if len(closes) < 2:
                continue
            momentum = (closes[-1] - closes[0]) / closes[0]
            volatility = max(closes) - min(closes)
            signals[symbol] = {"momentum": momentum, "volatility": volatility}
        return signals

    def _allocation_plan(self, signals: Dict[str, Dict[str, float]], config: StrategyConfig) -> Dict[str, float]:
        if not signals:
            return {}
        weights = {symbol: max(0.0, data["momentum"]) for symbol, data in signals.items()}
        total = sum(weights.values()) or 1.0
        budget = config.budget
        return {symbol: (weight / total) * budget for symbol, weight in weights.items()}

    def _summarize(self, signals: Dict[str, Dict[str, float]], config: StrategyConfig, balance: Dict[str, Any]) -> str:
        try:
            provider = self._providers.get("openai")
        except KeyError:
            return "LLM provider not configured."
        prompt = (
            "Generate a concise strategy summary using the following signals: "
            f"{signals}. Risk tolerance: {config.risk_tolerance}. Balance: {balance}."
        )
        request = ProviderRequest(provider="openai", model="gpt-4o-mini", prompt=prompt)
        response = provider.invoke(request)
        return response.output or "Unable to generate summary."
