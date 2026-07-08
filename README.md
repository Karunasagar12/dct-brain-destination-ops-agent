# DCT Brain Destination Operations Agent

A real API-ready prototype for a governed tourism operations agent. It detects visitor-experience friction from public signals, treats those signals as unverified, corroborates them with operational evidence, drafts human-approved actions, and writes the resolved lesson back into DCT Brain memory.

## Hero demo

**Yas Island post-event transport friction**

```txt
Public visitor comments → trust tagged unverified
+ Etihad Arena late event context
+ Google Maps-shaped route delay evidence
= high-confidence operational case
→ drafts partner alert, FAQ update, executive brief
→ human approval
→ Brain lesson stored for future events
```

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000

## Test

```bash
source .venv/bin/activate
pytest -q
```

Expected: `10 passed`.

## Tomorrow morning API keys

Fill only local `.env` — never commit secrets.

Priority:

1. `GOOGLE_MAPS_API_KEY` — route delay corroboration.
2. `OPENAI_API_KEY` or Azure/OpenRouter keys — better language drafts.
3. `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` — live public travel signals.
4. `APIFY_TOKEN` — broader public web/review/social extraction.
5. `YOUTUBE_API_KEY` — video/comment signals.
6. `OPENWEATHER_API_KEY` — heat/weather context.

The code is structured so missing keys do not break the demo. Adapters use fallback/cached data until `USE_LIVE_APIS=true` and keys are available.

## Governance model

- Reddit / YouTube / Apify public content = `public_unverified`.
- Google Maps route delays / events / weather = `operational`.
- Public-only confidence is capped at `0.40`.
- Public + event is capped at `0.65`.
- Public + event + Maps delay can exceed `0.85` and create a high-confidence case.
- Actions are drafted, never automatically sent.
- Approved/resolved cases write a reusable Brain lesson.

## Key endpoints

```txt
GET  /health
POST /demo/run-yas-scenario
GET  /cases
GET  /actions
POST /actions/{id}/approve
POST /actions/{id}/reject
POST /actions/{id}/edit
POST /cases/{id}/resolve
GET  /brain/lessons
```

## Project structure

```txt
app/adapters/    API-ready adapters for Maps, Reddit, YouTube, Apify, Weather, Events, LLM
app/workflows/   trust tagging, scoring, drafting, scenario orchestration
app/brain/       reusable lesson/write-back logic
app/api/         FastAPI routes
app/static/      one-screen demo UI
data/fixtures/   cached/fallback Yas Island scenario data
tests/           behavior tests
```
