# Architecture

## Core workflow

```txt
Signal adapters
  ↓
Trust tagging
  ↓
Evidence corroboration
  ↓
Case scoring
  ↓
Action drafting
  ↓
Human approval
  ↓
Brain write-back
```

## Design decisions

### Deterministic control, LLM for language only

The code decides whether a case is allowed, how confidence is scored, and whether actions can be drafted. The LLM adapter is optional and used only for wording drafts.

### Public signals are weak evidence

Public sources such as Reddit, YouTube, X, TikTok, Instagram, and Apify-scraped posts are labelled `public_unverified`. They can trigger investigation, but not direct action.

### Operational corroboration

Google Maps route delay and event context are `operational` evidence. They let the agent move from “public noise” to “operational case.”

### Human approval

Actions are drafted in the Action Center. No external write/send is automatic.

### Brain write-back

Resolved approved cases create a BrainLesson with trigger conditions and future-use text. This makes the system compound.

## Live API adapter plan

Each adapter has three behaviors:

1. `available()` checks keys and `USE_LIVE_APIS`.
2. `fetch()` returns live data when available.
3. fallback fixtures/cached data preserve demo stability.

## Data model

- `signals`: raw public or owned inputs.
- `evidence`: corroborating facts.
- `cases`: operational issues.
- `actions`: drafted artifacts.
- `approvals`: human decisions.
- `brain_lessons`: reusable institutional memory.
