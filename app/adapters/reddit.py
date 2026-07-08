from __future__ import annotations

from app.adapters.base import SignalAdapter
from app.adapters.fixtures import load_fixture
from app.config import settings
from app.workflows.trust import tag_trust


class RedditAdapter(SignalAdapter):
    name = "reddit"

    def available(self) -> bool:
        return bool(settings.reddit_client_id and settings.reddit_client_secret and settings.use_live_apis)

    async def fetch(self, query: str, limit: int = 25) -> list[dict]:
        if self.available():
            try:
                import praw
                reddit = praw.Reddit(
                    client_id=settings.reddit_client_id,
                    client_secret=settings.reddit_client_secret,
                    user_agent="dct-brain-destination-ops-agent/0.1",
                )
                items = []
                for submission in reddit.subreddit("travel+abudhabi+dubai").search(query, limit=limit):
                    items.append(
                        self.normalize(
                            {
                                "source": "reddit",
                                "source_type": "reddit",
                                "text": f"{submission.title} {getattr(submission, 'selftext', '')[:300]}",
                                "location_hint": "Abu Dhabi / Yas Island",
                                "raw_json": {"id": submission.id, "url": submission.url},
                            }
                        )
                    )
                if items:
                    return items
            except Exception:
                pass
        items = [x for x in load_fixture("yas_public_signals.json") if x["source"] == "reddit"]
        return [self.normalize(x) for x in items[:limit]]

    def normalize(self, raw: dict) -> dict:
        return {**raw, "trust_level": tag_trust(raw.get("source_type", "reddit")).value}
