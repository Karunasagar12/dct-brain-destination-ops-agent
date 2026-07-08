let currentCaseId = null;
let approvedAny = false;

const $ = (id) => document.getElementById(id);

function chip(text, cls='') { return `<span class="chip ${cls}">${text}</span>`; }
function escapeHtml(s){return String(s ?? '').replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

async function runScenario(scenarioId){
  document.querySelectorAll('button[data-scenario]').forEach(b => b.disabled = true);
  const res = await fetch(`/demo/run-scenario/${scenarioId}`, {method:'POST'});
  const data = await res.json();
  currentCaseId = data.case ? data.case.id : null;
  approvedAny = false;
  renderOutcome(data);
  renderTimeline(data.confidence_timeline || []);
  renderSignals(data.signals || []);
  renderEvidence(data);
  renderCase(data.case, data.outcome);
  renderActions(data.drafted_actions || []);
  renderBrainRefs(data.brain_references || []);
  $('lesson').className = 'lesson empty';
  $('lesson').textContent = data.case ? 'Approve an action, then resolve the case to write the lesson back.' : 'No case was opened, so there is no lesson to write back.';
  $('resolveBtn').disabled = true;
  document.querySelectorAll('button[data-scenario]').forEach(b => b.disabled = false);
}

function renderOutcome(data){
  $('outcomeText').textContent = `${data.scenario.title}: ${data.outcome.status}`;
}

function renderTimeline(items){
  $('timeline').className = 'timeline';
  $('timeline').innerHTML = items.map((t, idx) => `
    <div class="step">
      <div class="dot">${idx+1}</div>
      <div><b>${escapeHtml(t.stage)}</b><div class="bar"><span style="width:${Math.round(t.confidence*100)}%"></span></div><div class="chips">${chip('confidence '+t.confidence, t.status === 'corroborated' ? 'operational' : 'unverified')}${chip(t.status)}</div></div>
    </div>`).join('');
}

function renderSignals(signals){
  $('signals').className = 'list';
  $('signals').innerHTML = signals.map(s => `
    <div class="item">
      <p>${escapeHtml(s.text)}</p>
      <div class="chips">${chip(s.source)}${chip(s.trust_level,'unverified')}${chip('reliability '+s.reliability)}${chip(s.location_hint)}</div>
    </div>`).join('');
}

function renderEvidence(data){
  const evidence = data.evidence || [];
  if(!evidence.length){
    $('evidence').className = 'list empty';
    $('evidence').innerHTML = 'No sufficient operational corroboration found.';
    return;
  }
  $('evidence').className = 'list';
  $('evidence').innerHTML = evidence.map(e => `
    <div class="item"><p><b>${escapeHtml(e.type)}:</b> ${escapeHtml(e.summary)}</p><div class="chips">${chip(e.strength,'operational')}${chip('operational','operational')}${chip('reliability '+(e.raw_json?.reliability || 0.85),'operational')}</div></div>`).join('');
}

function renderCase(c, outcome){
  if(!c){
    $('caseCard').className = 'empty';
    $('caseCard').innerHTML = `<b>No governed case opened.</b><br>${escapeHtml(outcome.message)}`;
    return;
  }
  $('caseCard').className = '';
  $('caseCard').innerHTML = `
    <div class="case-title">${escapeHtml(c.title)}</div>
    <div class="chips">${chip(c.status,'case')}${chip(c.severity,'case')}${chip('confidence '+c.confidence,'case')}${chip(c.priority_note || 'normal')}</div>
    <div class="metric-row">
      <div class="metric"><span class="label">Owner</span><b>${escapeHtml(c.recommended_owner)}</b></div>
      <div class="metric"><span class="label">Area</span><b>${escapeHtml(c.affected_area)}</b></div>
      <div class="metric"><span class="label">Governance</span><b>corroborated</b></div>
    </div>`;
}

function renderActions(actions){
  if(!actions.length){
    $('actions').className = 'list empty';
    $('actions').textContent = 'No actions drafted because the governance threshold was not met.';
    return;
  }
  $('actions').className = 'list';
  $('actions').innerHTML = actions.map(a => `
    <div class="item" id="action-${a.id}">
      <p><b>${escapeHtml(a.title)}</b></p>
      <p>${escapeHtml(a.body)}</p>
      <details><summary>Evidence trail</summary><ul>${(a.evidence_trail||[]).map(x=>`<li>${escapeHtml(x)}</li>`).join('')}</ul></details>
      <div class="chips"><span id="status-${a.id}">${chip(a.status,'drafted')}</span>${(a.trust_badges||[]).map(x=>chip(x, x==='public_unverified'?'unverified':x==='corroborated'?'operational':'')).join('')}${chip(a.action_type)}</div>
      <div class="action-footer"><button onclick="approveAction(${a.id})">Approve</button><button class="secondary" onclick="rejectAction(${a.id})">Reject</button></div>
    </div>`).join('');
}

function renderBrainRefs(refs){
  if(!refs.length){
    $('brainRefs').className = 'list empty';
    $('brainRefs').textContent = 'No prior Brain lesson retrieved.';
    return;
  }
  $('brainRefs').className = 'list';
  $('brainRefs').innerHTML = refs.map(r => `<div class="item"><p><b>${escapeHtml(r.reference)}</b></p><p>${escapeHtml(r.lesson_text)}</p>${chip('retrieved_from_brain','approved')}</div>`).join('');
}

async function approveAction(id){
  await fetch(`/actions/${id}/approve`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({reviewer_note:'Approved in demo review'})});
  approvedAny = true;
  $('status-'+id).innerHTML = chip('approved','approved');
  $('resolveBtn').disabled = false;
}

async function rejectAction(id){
  await fetch(`/actions/${id}/reject`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({reviewer_note:'Rejected in demo review'})});
  $('status-'+id).innerHTML = chip('rejected','unverified');
}

async function resolveCase(){
  if(!currentCaseId || !approvedAny) return;
  const res = await fetch(`/cases/${currentCaseId}/resolve`, {method:'POST'});
  const resolved = await res.json();
  $('lesson').className = 'lesson';
  $('lesson').innerHTML = `<b>Lesson stored in DCT Brain</b><br>${escapeHtml(resolved.lesson_text)}<br><br><b>Playbook created</b><br>${escapeHtml(resolved.playbook?.name || 'Structured playbook created')}<br><span class="muted">${escapeHtml(resolved.future_use)}</span>`;
  $('resolveBtn').disabled = true;
}

async function runEventReadiness(){
  const res = await fetch('/event-readiness/run', {method:'POST'});
  const data = await res.json();
  if(data.status !== 'playbook_matched'){
    $('readiness').className = 'list empty';
    $('readiness').textContent = data.explanation;
    return;
  }
  $('readiness').className = 'list';
  $('readiness').innerHTML = `
    <div class="item"><p><b>${escapeHtml(data.explanation)}</b></p>${chip('playbook_matched','approved')}</div>
    ${data.matched_playbooks.map(p=>`<div class="item"><p><b>${escapeHtml(p.name)}</b></p><p>Reuse count: ${escapeHtml(p.reuse_count)}</p>${chip('retrieved_from_dct_brain','approved')}</div>`).join('')}
    <div class="item"><p><b>Proactive readiness actions</b></p><ul>${data.readiness_actions.map(a=>`<li>${escapeHtml(a)}</li>`).join('')}</ul></div>`;
}

async function showReplay(){
  const res = await fetch('/replay/events');
  const events = await res.json();
  if(!events.length){
    $('replay').className = 'list empty';
    $('replay').textContent = 'No audit events recorded yet.';
    return;
  }
  $('replay').className = 'list';
  $('replay').innerHTML = events.map(e=>`<div class="item"><p><b>${escapeHtml(e.event_type)}</b></p><p>${escapeHtml(e.summary)}</p><div class="chips">${chip(e.scenario_id || 'case '+e.case_id)}${chip('audit')}</div></div>`).join('');
}

document.querySelectorAll('button[data-scenario]').forEach(btn => {
  btn.addEventListener('click', () => runScenario(btn.dataset.scenario));
});
$('resolveBtn').addEventListener('click', resolveCase);
$('readinessBtn').addEventListener('click', runEventReadiness);
$('replayBtn').addEventListener('click', showReplay);
