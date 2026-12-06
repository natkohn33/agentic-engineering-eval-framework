'use strict';
const buttons = Array.from(document.querySelectorAll('[data-scenario]'));
const title = document.getElementById('current-scenario');
const log = document.getElementById('device-log');
const run = document.getElementById('run-diagnostic');
const result = document.getElementById('diagnosis');
const base = document.body.dataset.base || '';
const saved = document.body.dataset.static === 'true';
const action = saved ? 'View diagnosis' : 'Run diagnostic';
const instruction = saved ? 'Choose a scenario and view its saved diagnostic result.' : 'Choose a scenario and run the deterministic diagnostic.';
function endpoint(kind, id) {
  return saved ? `${base}/data/${kind}/${encodeURIComponent(id)}.json` : `${base}/api/${kind}/${encodeURIComponent(id)}`;
}
let selected = 'boot';
let version = 0;
async function getJSON(url) {
  const response = await fetch(url, {headers: {'Accept': 'application/json'}});
  if (!response.ok) throw new Error('The diagnostic service could not complete this request. Please try again.');
  return response.json();
}
function paragraph(text, className = '') {
  const p = document.createElement('p');
  p.textContent = text;
  p.className = className;
  return p;
}
async function choose(id) {
  const currentVersion = ++version;
  selected = id;
  run.disabled = true;
  run.textContent = action;
  buttons.forEach(button => {
    const active = button.dataset.scenario === id;
    button.classList.toggle('selected', active);
    button.setAttribute('aria-pressed', String(active));
    if (active) title.textContent = button.textContent;
  });
  result.replaceChildren(paragraph(instruction, 'muted'));
  log.textContent = 'Loading synthetic evidence…';
  try {
    const data = await getJSON(endpoint('scenarios', id));
    if (currentVersion !== version) return;
    log.textContent = data.observation.events.map(event => `${event.id} ${event.level} ${event.code}${event.active ? '' : ' [historical]'}\n${event.message}`).join('\n\n') || 'No device evidence supplied.';
    run.disabled = false;
  } catch (error) {
    if (currentVersion === version) log.textContent = error.message;
  }
}
buttons.forEach(button => button.addEventListener('click', () => choose(button.dataset.scenario)));
run.addEventListener('click', async () => {
  const currentVersion = version;
  run.disabled = true;
  run.textContent = saved ? 'Loading…' : 'Running…';
  try {
    const output = await getJSON(endpoint('diagnose', selected));
    if (currentVersion !== version) return;
    const diagnosis = output.diagnosis;
    const summary = document.createElement('div');
    summary.className = 'diagnosis-summary';
    const category = document.createElement('strong');
    category.textContent = diagnosis.abstained ? 'unknown · abstained' : diagnosis.category;
    const evidence = document.createElement('span');
    evidence.textContent = diagnosis.hypotheses.flatMap(h => h.evidence_ids).join(', ') || 'No supporting evidence';
    summary.append(category, evidence);
    result.replaceChildren(summary,
      paragraph(diagnosis.hypotheses[0]?.rationale || diagnosis.missing_information.join(' ')),
      paragraph(diagnosis.next_steps.join(' ')));
  } catch (error) {
    if (currentVersion === version) result.replaceChildren(paragraph(error.message, 'error'));
  } finally {
    if (currentVersion === version) {run.disabled = false; run.textContent = action;}
  }
});
choose(selected);
