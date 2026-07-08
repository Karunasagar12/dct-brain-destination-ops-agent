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

def post(path):
    req=urllib.request.Request(base+path, method='POST')
    return json.loads(urllib.request.urlopen(req).read().decode())

# A: success
success = post('/demo/run-scenario/yas_success')
assert success['case'] is not None
assert success['score']['confidence'] > 0.85
assert len(success['drafted_actions']) == 3
# approve + write lesson
action_id = success['drafted_actions'][0]['id']
req=urllib.request.Request(base+f'/actions/{action_id}/approve', data=b'{"reviewer_note":"smoke"}', headers={'Content-Type':'application/json'}, method='POST')
urllib.request.urlopen(req).read()
lesson = post(f"/cases/{success['case']['id']}/resolve")
assert 'Yas Island' in lesson['lesson_text']
# second related run retrieves lesson
warm = post('/demo/run-scenario/yas_success')
assert warm['brain_references']
assert 'pre-assigned from DCT Brain lesson' in warm['case']['recommended_owner']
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
print('smoke ok: success, warm learning, refusal, heat risk')
PY
