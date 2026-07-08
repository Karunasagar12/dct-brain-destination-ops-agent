let currentCaseId = null;
let approvedAny = false;

const $ = (id) => document.getElementById(id);

function chip(text, cls='') { return `<span class="chip ${cls}">${text}</span>`; }
function escapeHtml(s){return String(s).replace(/[&<>"]/g, c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));}

async function runScenario(){
  $('runBtn').disabled = true;
  $('runBtn').textContent = 'Running agent workflow…';
  const res = await fetch('/demo/run-yas-scenario', {method:'POST'});
  const data = await res.json();
  currentCaseId = data.case.id;
  approvedAny = false;
  renderSignals(data.signals);
  renderEvidence(data.evidence, data.route, data.event);
  renderCase(data.case);
  renderActions(data.drafted_actions);
  $('lesson').className = 'lesson empty';
  $('lesson').textContent = 'Approve an action, then resolve the case to write the lesson back.';
  $('resolveBtn').disabled = true;
  $('runBtn').disabled = false;
  $('runBtn').textContent = 'Run Yas Island Ops Scenario';
}

function renderSignals(signals){
  $('signals').className = 'list';
  $('signals').innerHTML = signals.map(s => `
    <div class="item">
      <p>${escapeHtml(s.text)}</p>
      <div class="chips">${chip(s.source)}${chip(s.trust_level,'unverified')}${chip(s.location_hint)}</div>
    </div>`).join('');
}

function renderEvidence(evidence, route, event){
  $('evidence').className = 'list';
  $('evidence').innerHTML = `
    <div class="item"><p><b>Event context:</b> ${escapeHtml(event.summary)}</p><div class="chips">${chip(event.venue)}${chip(event.trust_level,'operational')}</div></div>
    <div class="item"><p><b>Route delay:</b> ${escapeHtml(route.route_name)} is ${route.traffic_duration_minutes} min vs ${route.normal_duration_minutes} min baseline (+${route.delay_minutes} min).</p><div class="chips">${chip(route.risk,'operational')}${chip(route.trust_level,'operational')}</div></div>`;
}

function renderCase(c){
  $('caseCard').className = '';
  $('caseCard').innerHTML = `
    <div class="case-title">${escapeHtml(c.title)}</div>
    <div class="chips">${chip(c.status,'case')}${chip(c.severity,'case')}${chip('confidence '+c.confidence,'case')}</div>
    <div class="metric-row">
      <div class="metric"><span class="label">Owner</span><b>${escapeHtml(c.recommended_owner)}</b></div>
      <div class="metric"><span class="label">Area</span><b>${escapeHtml(c.affected_area)}</b></div>
      <div class="metric"><span class="label">Governance</span><b>corroborated</b></div>
    </div>`;
}

function renderActions(actions){
  $('actions').className = 'list';
  $('actions').innerHTML = actions.map(a => `
    <div class="item" id="action-${a.id}">
      <p><b>${escapeHtml(a.title)}</b></p>
      <p>${escapeHtml(a.body)}</p>
      <div class="chips"><span id="status-${a.id}">${chip(a.status,'drafted')}</span>${chip(a.action_type)}</div>
      <div class="action-footer"><button onclick="approveAction(${a.id})">Approve</button><button class="secondary" onclick="rejectAction(${a.id})">Reject</button></div>
    </div>`).join('');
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
  const lesson = await res.json();
  $('lesson').className = 'lesson';
  $('lesson').innerHTML = `<b>Lesson stored in DCT Brain</b><br>${escapeHtml(lesson.lesson_text)}<br><br><span class="muted">${escapeHtml(lesson.future_use)}</span>`;
  $('resolveBtn').disabled = true;
}

$('runBtn').addEventListener('click', runScenario);
$('resolveBtn').addEventListener('click', resolveCase);
