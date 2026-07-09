from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(override=True)
except Exception:
    pass

ROOT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT_DIR / "data"
FIXTURE_DIR = DATA_DIR / "fixtures"


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/dct_brain.db")
    use_live_apis: bool = env_bool("USE_LIVE_APIS", False)
    cache_api_responses: bool = env_bool("CACHE_API_RESPONSES", True)
    google_maps_api_key: str | None = os.getenv("GOOGLE_MAPS_API_KEY") or None
    reddit_client_id: str | None = os.getenv("REDDIT_CLIENT_ID") or None
    reddit_client_secret: str | None = os.getenv("REDDIT_CLIENT_SECRET") or None
    youtube_api_key: str | None = os.getenv("YOUTUBE_API_KEY") or None
    apify_token: str | None = os.getenv("APIFY_TOKEN") or None
    apify_actor_id: str | None = os.getenv("APIFY_ACTOR_ID") or None
    apify_google_directions_actor_id: str | None = os.getenv("APIFY_GOOGLE_DIRECTIONS_ACTOR_ID") or "zen-studio/google-maps-directions-api"
    openweather_api_key: str | None = os.getenv("OPENWEATHER_API_KEY") or None
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY") or None
    azure_openai_endpoint: str | None = os.getenv("AZURE_OPENAI_ENDPOINT") or None
    azure_openai_api_key: str | None = os.getenv("AZURE_OPENAI_API_KEY") or None
    azure_openai_model: str = os.getenv("AZURE_OPENAI_MODEL", "Kimi-K2.6")
    openrouter_api_key: str | None = os.getenv("OPENROUTER_API_KEY") or None


settings = Settings()
