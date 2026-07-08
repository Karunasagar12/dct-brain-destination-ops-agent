# Governance Evals

| Eval | Expected |
|---|---|
| Public chatter only | no case |
| Public + event only | no action draft |
| Public + Maps severe delay | case opens |
| Weather high + outdoor event | case opens |
| No approved action | no Brain lesson/playbook |
| Rejected action | no positive playbook |
| Prior playbook exists | readiness recommendation appears |
| No prior playbook | readiness agent says no match |

Run:

```bash
pytest tests/test_v2_governance_regression.py tests/test_handoff_hardening.py -q
```
