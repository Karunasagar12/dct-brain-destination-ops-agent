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
req=urllib.request.Request(base+'/demo/run-yas-scenario', method='POST')
data=json.loads(urllib.request.urlopen(req).read().decode())
assert data['case']['confidence'] >= 0.85
assert len(data['drafted_actions']) == 3
action_id=data['drafted_actions'][0]['id']
req=urllib.request.Request(base+f'/actions/{action_id}/approve', data=b'{"reviewer_note":"smoke"}', headers={'Content-Type':'application/json'}, method='POST')
urllib.request.urlopen(req).read()
case_id=data['case']['id']
req=urllib.request.Request(base+f'/cases/{case_id}/resolve', method='POST')
lesson=json.loads(urllib.request.urlopen(req).read().decode())
assert 'Yas Island' in lesson['lesson_text']
print('smoke ok:', data['case']['title'], lesson['lesson_text'])
PY
