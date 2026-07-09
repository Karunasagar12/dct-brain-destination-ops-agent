<p align="center">
  <img src="assets/01-landing.png" alt="DCT Brain Destination Operations Agent" width="100%" />
</p>

<h1 align="center">DCT Brain — Destination Operations Agent</h1>

<p align="center">
  <b>A governed AI operations agent for tourism authorities: detect visitor friction, verify it with operational evidence, draft approved actions, and turn resolved incidents into proactive event-readiness playbooks.</b>
</p>

<p align="center">
  <a href="#demo">Demo</a> ·
  <a href="#why-this-exists">Why</a> ·
  <a href="#how-it-works">Architecture</a> ·
  <a href="#run-locally">Run locally</a> ·
  <a href="#governance-model">Governance</a>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" />
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Backend-009688?style=flat-square&logo=fastapi&logoColor=white" />
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-Persistence-003B57?style=flat-square&logo=sqlite&logoColor=white" />
  <img alt="Tests" src="https://img.shields.io/badge/tests-29%20passing-22c55e?style=flat-square" />
  <img alt="Governed AI" src="https://img.shields.io/badge/governed-AI%20workflow-111827?style=flat-square" />
</p>

---

## Demo

**Video walkthrough**

[Download / view the demo video](assets/dct-brain-demo-walkthrough.mp4)

**Scenario A — Yas Island success path**

![Scenario A: confidence climb and drafted actions](assets/02-yas-success.png)

**Brain write-back → Event Readiness Agent → Replay timeline**

![Brain write-back, proactive readiness, and audit replay](assets/03-brain-readiness-replay.png)

**Scenario B — refusal path**

![Scenario B: insufficient corroboration refusal path](assets/04-refusal-path.png)

---

## Why this exists

Tourism destinations usually see visitor-experience issues after they become visible: complaints, bad reviews, route congestion, repeated concierge questions, or partner confusion.

This prototype shows a better operating loop:

```txt
Public signal → Trust tag → Operational corroboration → Governed case → Human-approved action → Brain playbook → Future event readiness
```

The core idea is not “social listening.” Public chatter is weak evidence. The agent only acts when it can corroborate a signal against operational evidence such as event context, route delay, or weather risk.

---

## What it proves

### 1. Governed detection

Public signals from Reddit/YouTube/Apify-style sources are tagged as `public_unverified`. They can trigger investigation, but they cannot directly trigger action.

### 2. Confidence ladder

The UI makes the governance ladder visible:

```txt
public only                     ≤ 0.40
public + event context          ≤ 0.65
public + operational evidence   can exceed 0.85
```

### 3. Human-approved action drafting

When a case is corroborated, the agent drafts:

- hotel / partner advisory;
- visitor-facing concierge FAQ update;
- executive evidence brief.

Nothing is “sent” automatically. Actions require human approval.

### 4. Brain write-back

After approval and resolution, the system stores:

- a natural-language Brain lesson;
- a structured operational playbook;
- an audit trail.

### 5. Proactive readiness

A future Etihad Arena event can retrieve the Yas Island playbook and draft readiness actions before the same issue repeats.

---

## How it works

```txt
Signal adapters
Reddit / YouTube / Apify / reviews / future owned logs
        ↓
Trust + reliability layer
public_unverified=0.25 | public_experience=0.45 | operational=0.85 | governed=0.95
        ↓
Governance ladder
public only ≤0.40 → public + event ≤0.65 → public + operational evidence can exceed 0.85
        ↓
Destination Ops Agent
case confidence | owner | evidence trail | drafted actions
        ↓
Human approval gate
partner alert | concierge FAQ | executive brief
        ↓
DCT Brain write-back
Brain lesson + structured playbook
        ↓
Event Readiness Agent
future event → playbook match → proactive readiness actions
        ↓
Audit replay
replayable timeline of signals, evidence, approvals, playbooks, reuse
```

---

## Current scenarios

| Scenario | ID | Expected outcome |
|---|---|---|
| Yas success | `yas_success` | Public signal + event + route delay → case opens → actions draft |
| Refusal path | `public_spike_no_corroboration` | Public spike only → no case → no actions |
| Heat risk | `outdoor_heat_risk` | Public signal + event + weather heat risk → case opens |
| Future event readiness | `upcoming_yas_event` | Prior Yas playbook retrieved → proactive readiness actions |

---

## Run locally

```bash
git clone <repo-url>
cd dct-brain-destination-ops-agent
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
pytest -q
scripts/smoke_test.sh
uvicorn app.main:app --reload
```

Open:

```txt
http://127.0.0.1:8000
```

### Demo click path

1. Click **Scenario A · Yas success**.
2. Open an **Evidence trail** under a drafted action.
3. Click **Approve** on one action.
4. Click **Resolve Case + Write to Brain**.
5. Click **Run Future Etihad Arena Event**.
6. Click **Show Replay Timeline**.
7. Click **Scenario B · Refusal path**.
8. Click **Scenario C · Heat risk**.

---

## Live integrations

The code is API-ready, but the product works safely without live keys using versioned fixtures.

Supported adapters:

| Adapter | Status |
|---|---|
| Azure OpenAI / Kimi 2.6 | Supported via `.env` |
| Google Maps API | Supported, with Apify Directions fallback |
| Apify Reddit / public extraction | Supported |
| YouTube Data API | Supported |
| OpenWeather | Supported |
| SerpAPI | Key-ready / optional |

`.env` is intentionally gitignored. Do not commit secrets.

---

## Governance model

| Trust label | Reliability | Examples |
|---|---:|---|
| `public_unverified` | 0.25 | Reddit, YouTube comments, Apify social scrape |
| `public_experience` | 0.45 | Public reviews |
| `operational` | 0.85 | Route delay, event timing, weather |
| `owned_governed` | 0.95 | Future DCT concierge logs / CRM / surveys |
| `authoritative` | 1.00 | Approved DCT content and policies |

Rules:

- Public-only signals do not open governed cases.
- No approved action means no Brain lesson or playbook.
- Rejected actions do not create positive playbooks.
- Effectiveness tracking is manual until real post-action data exists.

---

## API endpoints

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
GET  /playbooks
POST /event-readiness/run
GET  /replay/events
GET  /replay/cases/{case_id}
POST /playbooks/{id}/effectiveness
```

---

## Project structure

```txt
app/
  adapters/       API-ready signal and operational adapters
  api/            FastAPI routes
  brain/          lessons, playbooks, write-back memory
  workflows/      scoring, trust, destination ops, readiness, audit
  static/         one-page demo UI

data/fixtures/    versioned success/refusal/heat/readiness scenarios
docs/             architecture, governance, evals, demo script
assets/           screenshots + demo walkthrough video
tests/            governance, refusal, readiness, replay, smoke behavior
```

---

## Verification

Latest verified result:

```txt
29 passed, 1 warning
```

Smoke test:

```txt
smoke ok: incident, playbook, readiness, refusal, heat, replay
```

---

## What is real vs fixture-backed

Real and tested:

- trust tagging;
- source reliability;
- deterministic confidence scoring;
- governance clamps;
- refusal path;
- case creation;
- action drafting;
- approval gate;
- Brain lesson write-back;
- structured playbook creation;
- Event Readiness Agent playbook matching;
- audit replay timeline;
- manual effectiveness tracking.

Fixture-backed for stable demos:

- public visitor chatter;
- event context;
- route-delay scenarios;
- weather heat-risk scenarios.

Live API adapters can be enabled through `.env`.

---

## Why this matters

A generic AI demo answers questions. This system shows operational judgment:

```txt
Unverified signal → evidence → governed decision → approved action → reusable institutional memory
```

That is the difference between a chatbot and an AI operations layer.
