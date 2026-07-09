from __future__ import annotations

from app.adapters.base import SignalAdapter
from app.adapters.fixtures import load_fixture
from app.config import settings
from app.workflows.trust import tag_trust


class ApifyAdapter(SignalAdapter):
    name = "apify"

    def available(self) -> bool:
        return bool(settings.apify_token and settings.apify_actor_id and settings.use_live_apis)

    async def fetch(self, query: str, limit: int = 25) -> list[dict]:
        if self.available():
            try:
                from apify_client import ApifyClient
                client = ApifyClient(settings.apify_token)
                run_input = {"searchTerms": [query], "maxItems": limit}
                run = client.actor(settings.apify_actor_id).call(run_input=run_input)
                dataset_id = getattr(run, "default_dataset_id", None) or (run.get("defaultDatasetId") if isinstance(run, dict) else None)
                items = list(client.dataset(dataset_id).iterate_items())[:limit] if dataset_id else []
                normalized = [self.normalize({"source": "apify_live", "source_type": "apify_social", "text": str(item)[:500], "location_hint": "Abu Dhabi / Yas Island", "raw_json": item}) for item in items]
                if normalized:
                    return normalized
            except Exception:
                pass
        items = [x for x in load_fixture("yas_public_signals.json") if x["source"].startswith("apify")]
        return [self.normalize(x) for x in items[:limit]]

    def normalize(self, raw: dict) -> dict:
        return {**raw, "trust_level": tag_trust(raw.get("source_type", "apify_social")).value}
