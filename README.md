# DCT Brain Destination Operations Agent

A real API-ready prototype for a governed tourism operations agent. It detects visitor-experience friction from public signals, treats those signals as unverified, corroborates them with operational evidence, drafts human-approved actions, and writes the resolved lesson back into DCT Brain memory.

## Architecture

```txt
Public + owned signal adapters
Reddit / YouTube / Apify / reviews / future concierge logs
                 ↓
Trust tagging gate
public_unverified | public_experience | operational | governed | authoritative
                 ↓
Governance + corroboration ladder
public only ≤0.40 → public + event ≤0.65 → public + operational evidence can exceed 0.85
                 ↓
Destination Ops Agent case engine
case severity | owner | confidence timeline | evidence trail
                 ↓
Human approval action center
partner alert | concierge FAQ update | executive evidence brief
                 ↓
DCT Brain write-back loop
resolved lesson → future run retrieves lesson → priority/owner changes
```

## 60-second run

```bash
cd /home/azureuser/dct-brain-destination-ops-agent
source .venv/bin/activate
pytest -q
scripts/smoke_test.sh
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000

Click in order:

1. **Scenario A · Yas success** — confidence climbs `0.40 → 0.60 → 0.90`, case opens, actions draft.
2. Approve one action, then **Resolve Case + Write to Brain** — lesson is stored.
3. **Run Yas follow-up after Brain lesson** — prior lesson is retrieved and owner/priority changes.
4. **Scenario B · Refusal path** — public chatter appears but confidence stays `≤0.40`, no case, no actions.
5. **Scenario C · Heat risk** — weather corroborates outdoor-event risk, case opens.

## Test

```bash
source .venv/bin/activate
pytest -q
```

Expected: all tests green.

## Scenarios

| Scenario | Fixture | Expected outcome |
|---|---|---|
| A: Yas success | `data/fixtures/scenario_yas_success.json` | full corroboration → case opens → actions draft |
| B: Refusal path | `data/fixtures/scenario_public_spike_no_corroboration.json` | public spike only → insufficient corroboration → no case/actions |
| C: Heat risk | `data/fixtures/scenario_outdoor_heat_risk.json` | public + event + weather heat risk → case opens |

## Tomorrow API keys

Fill only local `.env` — never commit secrets.

Priority:

1. `GOOGLE_MAPS_API_KEY` — route delay corroboration.
2. `OPENAI_API_KEY` or Azure/OpenRouter keys — better language drafts.
3. `REDDIT_CLIENT_ID` / `REDDIT_CLIENT_SECRET` — live public travel signals.
4. `APIFY_TOKEN` / `APIFY_ACTOR_ID` — broader public extraction.
5. `YOUTUBE_API_KEY` — video/comment signals.
6. `OPENWEATHER_API_KEY` — heat/weather context.

The code is structured so missing keys do not break the demo. Adapters use fallback/cached data until `USE_LIVE_APIS=true` and keys are available.

## Governance model

- Reddit / YouTube / Apify public content = `public_unverified`.
- Google Maps route delays / events / weather = `operational`.
- Public-only confidence is capped at `0.40`.
- Public + event is capped at `0.65`.
- Public + event + Maps/Weather evidence can exceed `0.85`.
- Actions are drafted, never automatically sent.
- Approved/resolved cases write a reusable Brain lesson.

## Key endpoints

```txt
GET  /health
POST /demo/run-scenario/{scenario_id}
POST /demo/run-yas-scenario
GET  /cases
GET  /actions
POST /actions/{id}/approve
POST /actions/{id}/reject
POST /actions/{id}/edit
POST /cases/{id}/resolve
GET  /brain/lessons
```
