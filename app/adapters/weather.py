from __future__ import annotations

import json
import urllib.parse
import urllib.request

from app.config import settings


class WeatherAdapter:
    name = "weather"

    def available(self) -> bool:
        return bool(settings.openweather_api_key and settings.use_live_apis)

    async def fetch(self, location: str) -> dict:
        if self.available():
            try:
                params = urllib.parse.urlencode({"q": location, "appid": settings.openweather_api_key, "units": "metric"})
                with urllib.request.urlopen(f"https://api.openweathermap.org/data/2.5/weather?{params}", timeout=20) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))
                temp = payload.get("main", {}).get("temp", 0)
                return {"location": location, "temperature_c": temp, "heat_risk": "high" if temp >= 38 else "normal", "trust_level": "operational", "source": "live OpenWeather", "raw_json": payload}
            except Exception:
                pass
        return {"location": location, "heat_risk": "normal", "trust_level": "operational", "source": "fallback weather status"}
