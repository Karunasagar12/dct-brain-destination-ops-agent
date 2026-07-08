from __future__ import annotations

import json
import urllib.parse
import urllib.request

from app.adapters.base import SignalAdapter
from app.adapters.fixtures import load_fixture
from app.config import settings
from app.workflows.trust import tag_trust


class YouTubeAdapter(SignalAdapter):
    name = "youtube"

    def available(self) -> bool:
        return bool(settings.youtube_api_key and settings.use_live_apis)

    async def fetch(self, query: str, limit: int = 25) -> list[dict]:
        if self.available():
            try:
                return self._fetch_live(query, limit)
            except Exception:
                pass
        items = [x for x in load_fixture("yas_public_signals.json") if x["source"] == "youtube"]
        return [self.normalize(x) for x in items[:limit]]

    def _fetch_live(self, query: str, limit: int) -> list[dict]:
        params = urllib.parse.urlencode(
            {"part": "snippet", "q": query, "type": "video", "maxResults": min(5, limit), "key": settings.youtube_api_key}
        )
        url = f"https://www.googleapis.com/youtube/v3/search?{params}"
        with urllib.request.urlopen(url, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        items = []
        for item in payload.get("items", []):
            snippet = item.get("snippet", {})
            items.append(
                self.normalize(
                    {
                        "source": "youtube",
                        "source_type": "youtube",
                        "text": f"{snippet.get('title', '')} {snippet.get('description', '')[:250]}",
                        "location_hint": "Abu Dhabi / Yas Island",
                        "raw_json": item,
                    }
                )
            )
        return items

    def normalize(self, raw: dict) -> dict:
        return {**raw, "trust_level": tag_trust(raw.get("source_type", "youtube")).value}
