from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import timedelta
from decimal import Decimal

from app.adapters.fixtures import load_fixture
from app.config import settings
from app.workflows.scoring import classify_delay


class GoogleMapsAdapter:
    name = "google_maps"

    def available(self) -> bool:
        return bool((settings.google_maps_api_key or settings.apify_token) and settings.use_live_apis)

    async def fetch_route(self, origin: str, destination: str) -> dict:
        if self.available() and settings.google_maps_api_key:
            try:
                return self.normalize(self._fetch_live_distance_matrix(origin, destination))
            except Exception:
                pass
        if self.available() and settings.apify_token and settings.apify_google_directions_actor_id:
            try:
                return self.normalize(self._fetch_apify_directions(origin, destination))
            except Exception:
                pass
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
        if payload.get("status") != "OK":
            raise RuntimeError(payload.get("error_message") or payload.get("status"))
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

    def _fetch_apify_directions(self, origin: str, destination: str) -> dict:
        from apify_client import ApifyClient

        actor_id = settings.apify_google_directions_actor_id
        if not actor_id:
            raise RuntimeError("APIFY_GOOGLE_DIRECTIONS_ACTOR_ID is not configured")
        client = ApifyClient(settings.apify_token)
        run = client.actor(actor_id).call(
            run_input={
                "stops": [origin, destination],
                "travelMode": "driving",
                "detailLevel": "overview",
            },
            wait_duration=timedelta(seconds=90),
            max_total_charge_usd=Decimal("0.25"),
            logger=None,
        )
        dataset_id = getattr(run, "default_dataset_id", None) or (run.get("defaultDatasetId") if isinstance(run, dict) else None)
        items = list(client.dataset(dataset_id).iterate_items()) if dataset_id else []
        if not items:
            raise RuntimeError("Apify directions actor returned no route items")
        route = items[0]["routes"][0]
        duration_sec = route.get("duration", {}).get("seconds", 0)
        traffic = (route.get("legs") or [{}])[0].get("traffic", {})
        normal_sec = (
            traffic.get("no_traffic", {}).get("seconds")
            or traffic.get("typical", {}).get("seconds")
            or duration_sec
        )
        return {
            "route_name": f"{origin} → {destination}",
            "origin": origin,
            "destination": destination,
            "normal_duration_minutes": max(1, round(normal_sec / 60)),
            "traffic_duration_minutes": max(1, round(duration_sec / 60)),
            "source": "live Apify Google Maps Directions actor",
            "raw_status": getattr(run, "status", None),
            "raw_usage_usd": float(getattr(run, "usage_total_usd", 0) or 0),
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
