# Governance Model

## Trust labels

| Label | Reliability | Examples |
|---|---:|---|
| `public_unverified` | 0.25 | Reddit, YouTube comments, Apify social scrape |
| `public_experience` | 0.45 | Public reviews |
| `operational` | 0.85 | Route delay, event timing, weather |
| `owned_governed` | 0.95 | Future DCT concierge logs / CRM / surveys |
| `authoritative` | 1.00 | Approved DCT content and policies |

## Confidence ladder

- Public only: max `0.40`.
- Public + event context: max `0.65`.
- Public + operational evidence: can exceed `0.85`.

## Action safety

- No case means no actions.
- No approved action means no Brain lesson or playbook.
- Rejected actions do not create positive playbooks.
- Effectiveness tracking is manual until real post-action outcome data exists.
