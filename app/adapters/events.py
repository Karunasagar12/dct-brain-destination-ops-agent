from __future__ import annotations

from app.adapters.fixtures import load_fixture
from app.config import settings


class EventsAdapter:
    name = "events"

    def available(self) -> bool:
        return True

    async def fetch_event_context(self) -> dict:
        raw = load_fixture("yas_event_context.json")
        return {**raw, "trust_level": "operational"}
