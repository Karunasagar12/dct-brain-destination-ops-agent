from __future__ import annotations

import json
import urllib.parse
import urllib.request

from app.adapters.fixtures import load_fixture
from app.config import settings
from app.workflows.scoring import classify_delay


class GoogleMapsAdapter:
    name = "google_maps"

    def available(self) -> bool:
        return bool(settings.google_maps_api_key and settings.use_live_apis)

    async def fetch_route(self, origin: str, destination: str) -> dict:
        if self.available():
            try:
                return self.normalize(self._fetch_live_distance_matrix(origin, destination))
            except Exception:
                # Demo stability: failed auth/quota/network falls back to cached response.
                return self.normalize(load_fixture("yas_maps_response.json"))
        return self.normalize(load_fixture("yas_maps_response.json"))

    def _fetch_live_distance_matrix(self, origin: str, destination: str) -> dict:
        params = urllib.parse.urlencode(
            {
                "origins": origin,
                "destinations": destination,
                "departure_time": "now",
                "key": settings.google_maps_api_key,
            }
        )
        url = f"https://maps.googleapis.com/maps/api/distancematrix/json?{params}"
        with urllib.request.urlopen(url, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        element = payload["rows"][0]["elements"][0]
        normal_sec = element.get("duration", {}).get("value", 0)
        traffic_sec = element.get("duration_in_traffic", element.get("duration", {})).get("value", normal_sec)
        normal_min = max(1, round(normal_sec / 60))
        traffic_min = max(1, round(traffic_sec / 60))
        return {
            "route_name": f"{origin} → {destination}",
            "origin": origin,
            "destination": destination,
            "normal_duration_minutes": normal_min,
            "traffic_duration_minutes": traffic_min,
            "source": "live Google Distance Matrix API",
            "raw_status": payload.get("status"),
        }

    def normalize(self, raw: dict) -> dict:
        delay = int(raw["traffic_duration_minutes"]) - int(raw["normal_duration_minutes"])
        ratio = round(float(raw["traffic_duration_minutes"]) / float(raw["normal_duration_minutes"]), 2)
        return {
            **raw,
            "delay_minutes": delay,
            "delay_ratio": ratio,
            "risk": classify_delay(delay, ratio),
            "trust_level": "operational",
        }
