#!/usr/bin/env bash
set -euo pipefail
pytest -q
uvicorn app.main:app --host 127.0.0.1 --port 8000 >/tmp/dct-brain-smoke.log 2>&1 &
PID=$!
trap 'kill $PID >/dev/null 2>&1 || true' EXIT
sleep 2
curl -f http://127.0.0.1:8000/health
python - <<'PY'
import json, urllib.request
base='http://127.0.0.1:8000'

def post(path, data=None):
    body = json.dumps(data or {}).encode() if data is not None else None
    req=urllib.request.Request(base+path, data=body, headers={'Content-Type':'application/json'} if body else {}, method='POST')
    return json.loads(urllib.request.urlopen(req).read().decode())

def get(path):
    return json.loads(urllib.request.urlopen(base+path).read().decode())

# A: success
success = post('/demo/run-scenario/yas_success')
assert success['case'] is not None
assert success['score']['confidence'] > 0.85
assert len(success['drafted_actions']) == 3
# approve + write lesson/playbook
action_id = success['drafted_actions'][0]['id']
post(f'/actions/{action_id}/approve', {'reviewer_note':'smoke'})
resolved = post(f"/cases/{success['case']['id']}/resolve")
assert 'Yas Island' in resolved['lesson_text']
assert resolved['playbook']['name'] == 'Yas Island post-event mobility playbook'
assert get('/playbooks')
# V2 readiness retrieves playbook
readiness = post('/event-readiness/run')
assert readiness['status'] == 'playbook_matched'
assert 'Prepare pickup-zone FAQ' in readiness['readiness_actions']
# replay exists
replay = get('/replay/events')
event_types = [e['event_type'] for e in replay]
assert 'playbook_created' in event_types
assert 'playbook_matched' in event_types
# B: refusal
refusal = post('/demo/run-scenario/public_spike_no_corroboration')
assert refusal['case'] is None
assert refusal['drafted_actions'] == []
assert refusal['outcome']['status'] == 'insufficient_corroboration'
# C: weather
heat = post('/demo/run-scenario/outdoor_heat_risk')
assert heat['case'] is not None
assert heat['score']['confidence'] > 0.85
assert len(heat['drafted_actions']) == 3
print('smoke ok: incident, playbook, readiness, refusal, heat, replay')
PY
