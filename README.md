# DCT Brain Destination Operations Agent

A real API-ready prototype for a governed tourism operations agent. V2 upgrades the system from reactive detection into proactive event readiness: resolved incidents become structured playbooks that future agents can reuse before the same issue repeats.

## Architecture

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

## 60-second run

```bash
cd /home/azureuser/dct-brain-destination-ops-agent
source .venv/bin/activate
pytest -q
scripts/smoke_test.sh
uvicorn app.main:app --reload
```

Open: http://127.0.0.1:8000

Click:

1. **Scenario A · Yas success** — confidence climbs `0.40 → 0.60 → 0.90`, case opens, actions draft.
2. Approve one action, then **Resolve Case + Write to Brain** — Brain lesson and structured playbook are stored.
3. **Run Future Etihad Arena Event** — Event Readiness Agent retrieves the playbook and drafts proactive readiness actions.
4. **Show Replay Timeline** — audit events show signal, trust, evidence, case, approval, Brain write-back, playbook, readiness.
5. **Scenario B · Refusal path** — no operational corroboration, no case/actions.
6. **Scenario C · Heat risk** — weather corroborates outdoor-event risk, case opens.

## Scenarios

| Scenario | Fixture | Expected outcome |
|---|---|---|
| A: Yas success | `data/fixtures/scenario_yas_success.json` | full corroboration → case opens → actions draft |
| B: Refusal path | `data/fixtures/scenario_public_spike_no_corroboration.json` | public spike only → insufficient corroboration → no case/actions |
| C: Heat risk | `data/fixtures/scenario_outdoor_heat_risk.json` | public + event + weather heat risk → case opens |
| V2: Future event readiness | `data/fixtures/scenario_upcoming_yas_event.json` | retrieves playbook after Yas case resolution |

## Key endpoints

```txt
GET  /health
POST /demo/run-scenario/{scenario_id}
POST /demo/run-yas-scenario
GET  /cases
GET  /actions
POST /actions/{id}/approve
POST /actions/{id}/reject
POST /cases/{id}/resolve
GET  /brain/lessons
GET  /playbooks
POST /event-readiness/run
GET  /replay/events
GET  /replay/cases/{case_id}
POST /playbooks/{id}/effectiveness
```

## What is real vs cached

The product logic is real: trust tagging, deterministic confidence, refusal path, approval gating, playbook creation, readiness matching, and audit replay all execute against SQLite state.

External APIs remain adapter-ready and safe: they use cached fixtures until `USE_LIVE_APIS=true` and keys are added to `.env`.
