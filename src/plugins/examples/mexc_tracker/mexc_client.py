"""Minimal MEXC exchange client wrapper."""
from __future__ import annotations

from typing import Any, Dict, List, Optional

try:  # Lazy import to avoid hard dependency during tests.
    import requests
except Exception:  # pragma: no cover - handled at runtime
    requests = None  # type: ignore


class MEXCClient:
    """Fetches market data and account balance from MEXC REST API."""

    def __init__(self, *, api_key: Optional[str] = None, api_secret: Optional[str] = None, base_url: str = "https://api.mexc.com") -> None:
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")

    def fetch_klines(self, symbol: str, interval: str, limit: int = 500) -> List[Dict[str, Any]]:
        self._require_requests()
        url = f"{self.base_url}/api/v3/klines"
        params = {"symbol": symbol, "interval": interval, "limit": limit}
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        raw = response.json()
        return [
            {
                "open_time": item[0],
                "open": item[1],
                "high": item[2],
                "low": item[3],
                "close": item[4],
                "close_time": item[6],
            }
            for item in raw
        ]

    def account_balance(self) -> Dict[str, Any]:
        self._require_requests()
        if not self.api_key or not self.api_secret:
            raise RuntimeError("API credentials required for balance lookup")
        # Simplified example: real implementation must sign requests per MEXC docs.
        headers = {"X-MEXC-APIKEY": self.api_key}
        url = f"{self.base_url}/api/v3/account"
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        return response.json()

    def _require_requests(self) -> None:
        if requests is None:
            raise RuntimeError("requests package required for MEXC client")
