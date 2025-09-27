"""HTTP client wrapper for Orchestra Engine APIs."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Optional
import json
import urllib.request


@dataclass
class OrchestraClient:
    base_url: str
    api_key: Optional[str] = None

    def _request(self, path: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        url = f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"
        data = json.dumps(payload or {}).encode()
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        if self.api_key:
            req.add_header("Authorization", f"Bearer {self.api_key}")
        with urllib.request.urlopen(req) as resp:  # noqa: S310 (placeholder)
            return json.loads(resp.read().decode())

    def submit_mission(self, mission: Dict[str, Any]) -> Dict[str, Any]:
        return self._request("missions/submit", mission)

    def get_mission(self, mission_id: str) -> Dict[str, Any]:
        return self._request("missions/get", {"mission_id": mission_id})
