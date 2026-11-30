// Princeton Bike Network Optimizer: dashboard controller.
import { $, $$, esc, debounce, pct, pp, usd, km, len, mi, budgetLabel, api, renderMarkdown } from './util.js';
import { NetMap, CAT_COLORS, roleShort, UPGRADE, PLAN } from './map.js';
import { CurveChart } from './chart.js';

const OBJ_UI = {
  all_destinations: ['All destinations', 'Connect every pair of destinations'],
  schools: ['Schools', 'Residents reaching K-12 schools'],
  essential_services: ['Essential services', 'Schools, groceries, health, library, civic, rail'],
  residential_access: ['Residential access', 'Residents reaching any destination'],
  essential_pairs: ['Essential trips (weighted)', 'Destination pairs, essential services weighted 4×'],
};
const STRAT_SHORT = {
  path_greedy: 'Optimizer', milp: 'Optimizer (exact MILP)', master_plan: '2017 Plan corridors',
  shortest_gap: 'Shortest gaps first', random: 'Random corridors (median)', myopic_greedy: 'Single-corridor greedy',
};
const STRAT_HINT = {
  path_greedy: 'Recommended. Adds whole connecting routes; validated against the exact solver.',
  milp: 'Exact integer program. Can take up to ~60 s, so it runs only when you press Run.',
  master_plan: 'Builds 2017 Bicycle Mobility Plan corridors in plan order until the budget is spent.',
  shortest_gap: 'Rule of thumb: fix the shortest high-stress gaps first.',
  random: 'Baseline: random gap corridors, median of 100 trials.',
  myopic_greedy: 'Ablation: adds one corridor at a time by immediate gain.',
};
const RANGE = { km: [0, 10, 0.1], usd_low: [0, 1500000, 10000], usd_medium: [0, 3000000, 25000], usd_high: [0, 10000000, 50000] };
const EXAMPLES = [
  'If Princeton had $500,000, which streets should it prioritize?',
  'What happens if we prioritize access to schools?',
  'Why was Bunn Drive recommended?',
  'How does this compare with the 2017 Bicycle Mobility Plan?',
];

const S = {
  meta: null, scenario: null, version: -1, busy: false, runCtl: null,
  ctl: { budget: 2, unit: 'km', cost: 'medium', objective: 'all_destinations', strategy: 'path_greedy', lts: 2, radius: 150 },
  layers: {}, layersLts: null, curveKey: null, cmpKey: null, curve: null,
  chat: [], chatBusy: false, showAllProjects: false, activeProject: null,
};
let map, chart;

const unitOf = (c = S.ctl) => (c.unit === 'km' ? 'km' : `usd_${c.cost}`);
const params = () => ({ budget: S.ctl.budget, budget_unit: unitOf(), objective: S.ctl.objective, strategy: S.ctl.strategy, lts_threshold: S.ctl.lts, access_radius_m: S.ctl.radius });

// ---------------- controls ----------------
function buildControls() {
  const m = S.meta;
  $('#objective-options').innerHTML = Object.keys(m.objectives).map((k) => {
    const [label, sub] = OBJ_UI[k] || [m.objectives[k].label, ''];
    return `<label class="radio"><input type="radio" name="objective" value="${esc(k)}"><span><span class="radio-title">${esc(label)}</span><span class="radio-sub">${esc(sub)}</span></span></label>`;
  }).join('');
  $('#strategy').innerHTML = Object.entries(m.strategies).map(([k, v]) => `<option value="${esc(k)}">${esc(k === 'path_greedy' ? 'Optimizer (default)' : k === 'milp' ? 'Optimizer — exact MILP (slow)' : v)}</option>`).join('');
  if (m.disclaimer) $('#disclaimer').innerHTML = `<strong>Disclaimer:</strong> ${esc(m.disclaimer)}`;

  const runLater = debounce(() => { if (S.ctl.strategy !== 'milp') runScenario(); }, 450);
  const autoRun = () => { S.dirty = true; runLater(); };
  const changed = () => { syncControls(); autoRun(); };

  $('#budget-slider').addEventListener('input', (e) => { S.ctl.budget = Number(e.target.value); renderBudget(); autoRun(); });
  $$('[data-unit]').forEach((b) => b.addEventListener('click', () => {
    if (S.ctl.unit === b.dataset.unit) return;
    S.ctl.budget = convertBudget(S.ctl.unit, b.dataset.unit);
    S.ctl.unit = b.dataset.unit; changed();
  }));
  $('#cost-level').addEventListener('change', (e) => { S.ctl.cost = e.target.value; clampBudget(); changed(); });
  $('#objective-options').addEventListener('change', (e) => { S.ctl.objective = e.target.value; changed(); });
  $('#strategy').addEventListener('change', (e) => { S.ctl.strategy = e.target.value; changed(); });
  $$('[data-lts]').forEach((b) => b.addEventListener('click', () => { S.ctl.lts = Number(b.dataset.lts); changed(); ensureLayers(S.ctl.lts); }));
  $('#radius').addEventListener('change', (e) => { S.ctl.radius = Number(e.target.value); changed(); });
  $('#cfg-form').addEventListener('submit', (e) => { e.preventDefault(); runScenario(); });

  $$('#legend input[data-layer]').forEach((cb) => cb.addEventListener('change', () => map.setVisible(cb.dataset.layer, cb.checked)));
  $('#after-toggle').addEventListener('change', (e) => { e.target.setAttribute('aria-checked', e.target.checked); map.setAfter(e.target.checked); });
}

function convertBudget(from, to) {
  const sc = S.scenario;
  const rate = sc && sc.length_km > 0.05 ? sc.cost_usd[S.ctl.cost] / sc.length_km : 300000;
  if (from === 'km' && to === 'usd') return roundTo(S.ctl.budget * rate, RANGE[`usd_${S.ctl.cost}`][2]) || 500000;
  if (from === 'usd' && to === 'km') return Math.max(0.1, Math.round((S.ctl.budget / rate) * 10) / 10) || 2;
  return S.ctl.budget;
}
const roundTo = (x, step) => Math.round(x / step) * step;
function clampBudget() { const [, max] = RANGE[unitOf()]; if (S.ctl.budget > max) S.ctl.budget = max; }

function renderBudget() {
  const c = S.ctl, u = unitOf();
  const [min, maxDefault, step] = RANGE[u];
  const max = Math.max(maxDefault, c.budget);
  const sl = $('#budget-slider');
  Object.assign(sl, { min, max, step });
  sl.value = c.budget;
  sl.style.setProperty('--fill', `${((c.budget - min) / (max - min)) * 100}%`);
  const label = budgetLabel(c.budget, u);
  $('#budget-display').textContent = label;
  sl.setAttribute('aria-valuetext', label);
  $('#budget-sub').textContent = u === 'km' ? `of street upgrades (${mi(c.budget)})` : `${c.cost} unit-cost scenario`;
  $('#budget-min').textContent = budgetLabel(min, u, false);
  $('#budget-max').textContent = budgetLabel(max, u, false);
}

function syncControls() {
  const c = S.ctl;
  renderBudget();
  $$('[data-unit]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.unit === c.unit));
  $('#cost-level-field').hidden = c.unit !== 'usd';
  $('#cost-level').value = c.cost;
  const r = $(`#objective-options input[value="${c.objective}"]`); if (r) r.checked = true;
  $('#strategy').value = c.strategy;
  $('#strategy-hint').textContent = STRAT_HINT[c.strategy] || '';
  $('#strategy-hint').classList.toggle('warn', c.strategy === 'milp');
  $('#auto-hint').textContent = c.strategy === 'milp' ? 'Exact solver selected: press Run optimization (may take up to ~60 s).' : 'Results refresh automatically as you change settings.';
  $$('[data-lts]').forEach((b) => b.setAttribute('aria-pressed', Number(b.dataset.lts) === c.lts));
  const rad = $('#radius');
  if (![...rad.options].some((o) => Number(o.value) === c.radius)) rad.add(new Option(`${c.radius} m`, c.radius));
  rad.value = String(c.radius);
  $('#lg-low-lts').textContent = c.lts === 1 ? '(LTS 1)' : `(LTS 1–${c.lts})`;
  $('#lg-high-lts').textContent = c.lts === 3 ? '(LTS 4)' : `(LTS ${c.lts + 1}–4)`;
}

function ctlFromParams(p) {
  const u = p.budget_unit || 'km';
  Object.assign(S.ctl, {
    budget: Number(p.budget), unit: u === 'km' ? 'km' : 'usd', cost: u === 'km' ? S.ctl.cost : u.replace('usd_', ''),
    objective: p.objective, strategy: p.strategy, lts: Number(p.lts_threshold), radius: Number(p.access_radius_m),
  });
}

// ---------------- scenario ----------------
function setBusy(on, label = 'Optimizing…') {
  S.busy = on;
  const btn = $('#run-btn');
  btn.classList.toggle('loading', on);
  btn.setAttribute('aria-busy', on);
  $('.btn-label', btn).textContent = on ? label : 'Run optimization';
  $('#headline-card').classList.toggle('busy', on);
}

function showError(id, msg) { const el = $(id); el.hidden = !msg; el.textContent = msg || ''; }

async function runScenario() {
  S.runCtl?.abort();
  const ctl = (S.runCtl = new AbortController());
  showError('#run-error', '');
  S.dirty = false;
  const isMilp = S.ctl.strategy === 'milp';
  setBusy(true, isMilp ? 'Solving exactly (up to ~60 s)…' : 'Optimizing…');
  try {
    const sc = await api('/api/scenario', { method: 'POST', body: params(), signal: ctl.signal });
    if (ctl.signal.aborted) return;
    S.version = sc.version ?? S.version;
    applyScenario(sc, { keepControls: S.dirty });
  } catch (e) {
    if (e.name !== 'AbortError') showError('#run-error', e.message);
  } finally {
    if (S.runCtl === ctl) setBusy(false);
  }
}

function applyScenario(sc, { remote = false, keepControls = false } = {}) {
  S.scenario = sc;
  if (S.activeProject && !sc.projects.some((p) => p.corridor_ids.join(',') === S.activeProject)) { S.activeProject = null; map.highlight([]); }
  if (!keepControls) { ctlFromParams(sc.params); syncControls(); }
  renderResults(sc, remote);
  ensureLayers(S.ctl.lts).then(() => map.setScenario(sc.selected, sc.island_merge, sc.corridor_island));
  refreshAnalytics();
}

function objectiveText(sc) {
  const o = S.meta.objectives[sc.params.objective];
  if (!o) return 'Selected objective';
  const name = (OBJ_UI[sc.params.objective] || [o.label])[0].toLowerCase();
  return o.kind === 'dd' ? `of destination pairs connected by low-stress routes (${name})` : `resident-to-destination access on low-stress routes (${name})`;
}

function renderResults(sc, remote) {
  const om = sc.objective_metric, mb = sc.metrics_before, ma = sc.metrics_after;
  $('#hl-label').textContent = 'Low-stress connectivity';
  $('#hl-before').textContent = pct(om.before);
  $('#hl-after').textContent = pct(om.after);
  $('#hl-gain').textContent = `${om.gain_pp >= 0 ? '+' : '−'}${Math.abs(om.gain_pp).toFixed(1)} percentage points`;
  $('#hl-metric').textContent = objectiveText(sc);
  const tag = $('#source-tag');
  tag.textContent = sc.source === 'assistant' ? 'Set by AI assistant' : remote && sc.source !== 'default' ? 'Updated remotely' : sc.strategy_label || '';
  tag.className = 'source-tag' + (sc.source === 'assistant' ? ' ai' : '');

  const budgetSpent = sc.params.budget_unit === 'km' ? `${km(sc.spent)} of ${km(sc.params.budget, 1)}` : `${usd(sc.spent)} of ${usd(sc.params.budget)}`;
  const stats = [
    ['Budget spent', budgetSpent],
    ['Length upgraded', `${km(sc.length_km)} <span class="muted">(${mi(sc.length_km)})</span>`],
    ['Illustrative cost', `${usd(sc.cost_usd.low)}–${usd(sc.cost_usd.high)}`],
    ['Projects', `${sc.projects.length} <span class="muted">(${sc.n_selected} segments)</span>`],
    ['Islands with destinations', `${mb.n_destination_components} → ${ma.n_destination_components}`],
    ['All low-stress islands', `${mb.n_low_stress_components} → ${ma.n_low_stress_components}`],
  ];
  $('#stats').innerHTML = stats.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join('');
  $('#warnings').innerHTML = (sc.warnings || []).map((w) => `<li>${esc(w)}</li>`).join('');
  renderProjects(sc);
  renderCoverage(sc);
}

function projectRoles(sc, p) {
  const byId = Object.fromEntries((sc.recommendations || []).map((r) => [r.corridor_id, r]));
  const recs = p.corridor_ids.map((c) => byId[c]).filter(Boolean);
  const uniq = [...new Set(recs.map((r) => roleShort(r.role)))];
  const roles = uniq.length > 1 ? ['partly complementary'] : uniq; // mixed corridors -> one summary badge
  const conf = recs.some((r) => /^medium|^low/i.test(r.data_confidence || '')) ? 'LTS partly inferred' : null;
  const dests = Math.max(0, ...recs.map((r) => r.n_destinations_in_joined_islands || 0));
  return { roles, conf, dests };
}

function renderProjects(sc) {
  const list = sc.projects || [];
  const n = S.showAllProjects ? list.length : Math.min(list.length, 6);
  $('#proj-count').textContent = list.length ? `${list.length} streets` : '';
  const more = $('#proj-more');
  more.hidden = list.length <= 6;
  more.textContent = S.showAllProjects ? 'Show fewer' : `Show all ${list.length} projects`;
  if (!list.length) { $('#projects').innerHTML = '<li class="empty">No upgrades selected for this budget.</li>'; return; }
  $('#projects').innerHTML = list.slice(0, n).map((p, i) => {
    const { roles, conf, dests } = projectRoles(sc, p);
    const badges = roles.map((r) => `<span class="tag ${r.includes('complementary') ? 'tag-amber' : r.includes('stand-alone') ? 'tag-green' : ''}">${esc(r)}</span>`).join('') + (conf ? `<span class="tag">${conf}</span>` : '');
    const active = S.activeProject === p.corridor_ids.join(',');
    return `<li><button type="button" class="proj ${active ? 'active' : ''}" data-i="${i}" aria-pressed="${active}">
      <span class="proj-rank">${i + 1}</span>
      <span class="proj-body">
        <span class="proj-title">${esc(p.street || 'Unnamed street')}</span>
        <span class="proj-extent">${esc(p.extent || '')}</span>
        <span class="proj-int">${esc(p.interventions.join(' + '))}</span>
        <span class="proj-meta"><span>${len(p.length_m)}</span><span title="Illustrative cost, medium scenario (low–high)">~${usd(p.cost_medium)} <span class="muted">(${usd(p.cost_low)}–${usd(p.cost_high)})</span></span>${dests ? `<span>${dests} dest. linked</span>` : ''}</span>
        <span class="proj-badges">${badges}</span>
      </span>
      <span class="proj-gain" title="Connectivity lost if this project were removed from the portfolio"><strong>${pp(p.leave_one_out_gain_pp)}</strong><span>contribution</span></span>
    </button></li>`;
  }).join('');
}

function renderCoverage(sc) {
  const b = sc.metrics_before.category_coverage || {}, a = sc.metrics_after.category_coverage || {};
  const cats = S.meta.categories;
  $('#coverage').innerHTML = Object.keys(cats).filter((k) => k in b).map((k) => {
    const gain = ((a[k] ?? b[k]) - b[k]) * 100;
    return `<li><span class="cov-label"><span class="cat-dot" style="background:${CAT_COLORS[k] || '#555'}"></span>${esc(cats[k])}</span>
      <span class="cov-bar" role="img" aria-label="${esc(cats[k])}: ${pct(b[k])} today, ${pct(a[k])} after upgrades"><span class="cov-after" style="width:${(a[k] ?? 0) * 100}%"></span><span class="cov-before" style="width:${b[k] * 100}%"></span></span>
      <span class="cov-val">${pct(b[k])} → <strong>${pct(a[k])}</strong>${gain >= 0.5 ? ` <span class="gain">+${gain.toFixed(0)}</span>` : ''}</span></li>`;
  }).join('');
}

// ---------------- compare & curve ----------------
async function refreshAnalytics() {
  const p = params();
  const base = { objective: p.objective, lts_threshold: p.lts_threshold, access_radius_m: p.access_radius_m };
  const curveKey = JSON.stringify({ ...base, budget_unit: p.budget_unit });
  const cmpKey = JSON.stringify({ ...base, budget_unit: p.budget_unit, budget: p.budget });
  if (cmpKey !== S.cmpKey) { S.cmpKey = cmpKey; loadCompare({ ...base, budget: p.budget, budget_unit: p.budget_unit }, cmpKey); } else markCompare();
  if (curveKey !== S.curveKey) { S.curveKey = curveKey; loadCurve({ ...base, budget_unit: p.budget_unit }, curveKey); } else updateMarker();
}

async function loadCompare(body, key) {
  const st = $('#cmp-status'); st.className = 'status-dot loading'; st.textContent = 'Updating';
  showError('#cmp-error', '');
  try {
    const rows = await api('/api/compare', { method: 'POST', body });
    if (key !== S.cmpKey) return;
    S.compare = rows; renderCompare();
  } catch (e) { if (key === S.cmpKey) showError('#cmp-error', `Comparison unavailable: ${e.message}`); }
  finally { if (key === S.cmpKey) { st.className = 'status-dot'; st.textContent = ''; } }
}

function renderCompare() {
  const rows = S.compare || [];
  const max = Math.max(1, ...rows.map((r) => r.gain_pp));
  const unit = S.scenario?.params.budget_unit;
  $('#compare').innerHTML = rows.map((r) => {
    const spent = unit === 'km' ? km(r.spent, 1) : usd(r.spent);
    return `<li class="bar-row" data-s="${esc(r.strategy)}">
      <span class="bar-label">${esc(STRAT_SHORT[r.strategy] || r.label)}<span class="muted"> · ${spent}, ${r.n_selected} seg.</span></span>
      <span class="bar-track"><span class="bar-fill" style="width:${Math.max(1.5, (r.gain_pp / max) * 100)}%"></span></span>
      <span class="bar-val">${pp(r.gain_pp)}</span></li>`;
  }).join('');
  markCompare();
}
function markCompare() {
  const s = S.ctl.strategy === 'milp' ? 'path_greedy' : S.ctl.strategy;
  $$('#compare .bar-row').forEach((li) => li.classList.toggle('current', li.dataset.s === s));
}

async function loadCurve(body, key) {
  const st = $('#curve-status'); st.className = 'status-dot loading'; st.textContent = 'Updating';
  $('.chart-box').classList.add('loading');
  showError('#curve-error', '');
  try {
    const c = await api('/api/curve', { method: 'POST', body });
    if (key !== S.curveKey) return;
    S.curve = c;
    chart.setData(c, S.meta.objectives[body.objective]);
    updateMarker();
    $('#curve-sub').textContent = `${(OBJ_UI[body.objective] || [body.objective])[0]} objective · budget in ${c.budget_unit === 'km' ? 'km upgraded' : `dollars (${c.budget_unit.replace('usd_', '')} unit costs)`}`;
  } catch (e) { if (key === S.curveKey) showError('#curve-error', `Curve unavailable: ${e.message}`); }
  finally { if (key === S.curveKey) { st.className = 'status-dot'; st.textContent = ''; $('.chart-box').classList.remove('loading'); } }
}
function updateMarker() {
  const sc = S.scenario;
  if (!sc || !S.curve || S.curve.budget_unit !== sc.params.budget_unit) return;
  chart.setMarker(sc.params.budget, sc.objective_metric.after, STRAT_SHORT[sc.params.strategy] || sc.strategy_label);
}

// ---------------- layers ----------------
async function ensureLayers(lts) {
  if (S.layersLts === lts) return;
  const loading = $('#map-loading');
  loading.hidden = false;
  $('#map-loading-text').textContent = S.layersLts == null ? 'Loading street network (≈4 MB)…' : `Recomputing low-stress islands for LTS ≤ ${lts}…`;
  try {
    S.layers[lts] ||= api(`/api/layers?lts_threshold=${lts}`);
    const data = await S.layers[lts];
    await map.loaded;
    if (S.ctl.lts !== lts && S.layersLts != null) return;
    const first = S.layersLts == null;
    map.setData(data, lts);
    S.layersLts = lts;
    if (first) map.fitBoundary();
    if (S.scenario) map.setScenario(S.scenario.selected, S.scenario.island_merge, S.scenario.corridor_island);
    loading.hidden = true;
  } catch (e) {
    delete S.layers[lts];
    loading.hidden = false;
    loading.classList.add('error');
    $('#map-loading-text').textContent = `Could not load the street network: ${e.message}`;
  }
}

// ---------------- polling for assistant-driven changes ----------------
async function poll() {
  if (S.busy || document.hidden) return;
  try {
    const { version } = await api('/api/state/version');
    if (version === S.version || S.busy) return;
    const st = await api('/api/state');
    if (S.busy) return;
    const changed = S.version !== -1;
    S.version = st.version;
    if (!st.scenario || (S.scenario && st.scenario.scenario_id === S.scenario.scenario_id && st.scenario.version === S.scenario.version)) return;
    applyScenario(st.scenario, { remote: true });
    if (changed) toast(st.scenario.source === 'assistant' ? 'Scenario updated by AI assistant' : 'Scenario updated from another session');
  } catch { /* transient; next poll retries */ }
}

let toastTimer;
function toast(msg) {
  const t = $('#toast');
  t.textContent = msg; t.hidden = false;
  requestAnimationFrame(() => t.classList.add('show'));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { t.classList.remove('show'); setTimeout(() => { t.hidden = true; }, 250); }, 3800);
}

// ---------------- assistant ----------------
function initChat() {
  const avail = S.meta.assistant_available;
  const badge = $('#chat-badge');
  badge.textContent = avail ? 'Claude' : 'Unavailable';
  badge.className = 'badge' + (avail ? '' : ' off');
  $('#chat-chips').innerHTML = EXAMPLES.map((q) => `<button type="button" class="chip" ${avail ? '' : 'disabled'}>${esc(q)}</button>`).join('');
  $('#chat-chips').addEventListener('click', (e) => { const b = e.target.closest('.chip'); if (b && !b.disabled) sendChat(b.textContent); });
  const input = $('#chat-input');
  if (!avail) {
    chatUnavailable();
  } else {
    addMsg('assistant', 'Hi! I can run scenarios, explain why a street was recommended, and compare strategies. Ask me anything about the plan. Changes I make appear on the map automatically.');
  }
  input.addEventListener('input', () => { input.style.height = 'auto'; input.style.height = `${Math.min(input.scrollHeight, 120)}px`; });
  input.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('#chat-form').requestSubmit(); } });
  $('#chat-form').addEventListener('submit', (e) => { e.preventDefault(); const q = input.value.trim(); if (q) { input.value = ''; input.style.height = 'auto'; sendChat(q); } });
}

function chatUnavailable(detail) {
  $('#chat-input').disabled = true;
  $('#chat-send').disabled = true;
  $$('#chat-chips .chip').forEach((c) => { c.disabled = true; });
  $('#chat-badge').textContent = 'Unavailable'; $('#chat-badge').className = 'badge off';
  $('#chat-input').placeholder = 'Assistant unavailable';
  addMsg('system', `The AI assistant is unavailable${detail ? ` (${detail})` : ' (no API key configured)'}; the rest of the dashboard works.`);
}

function addMsg(role, text, tools) {
  const el = document.createElement('div');
  el.className = `msg msg-${role}`;
  el.innerHTML = (role === 'assistant' ? renderMarkdown(text) : `<p>${esc(text)}</p>`) +
    (tools?.length ? `<div class="tool-chips" aria-label="Tools used">${tools.map((t) => `<span class="tool-chip ${t.ok === false ? 'bad' : ''}" title="${esc(JSON.stringify(t.input || {}))}">${esc(t.name)}</span>`).join('')}</div>` : '');
  $('#chat-log').append(el);
  $('#chat-log').scrollTop = $('#chat-log').scrollHeight;
  return el;
}

async function sendChat(q) {
  if (S.chatBusy) return;
  S.chatBusy = true;
  $('#chat-send').disabled = true;
  addMsg('user', q);
  S.chat.push({ role: 'user', content: q });
  const typing = addMsg('typing', '');
  typing.innerHTML = '<span class="dots" aria-label="Assistant is thinking"><i></i><i></i><i></i></span>';
  try {
    const r = await api('/api/chat', { method: 'POST', body: { messages: S.chat } });
    typing.remove();
    S.chat.push({ role: 'assistant', content: r.reply || '' });
    addMsg('assistant', r.reply || '(no reply)', r.tool_calls);
    if (r.scenario_changed) poll();
  } catch (e) {
    typing.remove();
    S.chat.pop();
    if (e.status === 503) { chatUnavailable(e.message); return; }
    addMsg('system', e.status >= 500 ? `The assistant hit a server error (${e.status}). Please try again; the rest of the dashboard works.` : e.message);
  } finally {
    S.chatBusy = false;
    if (!$('#chat-input').disabled) $('#chat-send').disabled = false;
  }
}

// ---------------- boot ----------------
async function init() {
  if (!window.maplibregl || !window.Chart) {
    document.body.insertAdjacentHTML('afterbegin', '<div class="fatal" role="alert">Map or chart library failed to load from the CDN. Check your network connection and reload.</div>');
  }
  try {
    S.meta = await api('/api/meta');
  } catch (e) {
    showError('#run-error', `Cannot load dashboard settings: ${e.message}`);
    return;
  }
  map = new NetMap('map');
  chart = new CurveChart($('#curve-chart'), { optimizer: UPGRADE, plan: PLAN });
  buildControls();
  initChat();
  syncControls();

  $('#projects').addEventListener('click', (e) => {
    const b = e.target.closest('.proj'); if (!b) return;
    const p = S.scenario.projects[Number(b.dataset.i)];
    const key = p.corridor_ids.join(',');
    S.activeProject = S.activeProject === key ? null : key;
    map.highlight(S.activeProject ? p.corridor_ids : []);
    renderProjects(S.scenario);
    if (S.activeProject && window.matchMedia('(max-width: 1100px)').matches) $('#map').scrollIntoView({ behavior: 'smooth', block: 'center' });
  });
  $('#proj-more').addEventListener('click', () => { S.showAllProjects = !S.showAllProjects; renderProjects(S.scenario); });

  const dlg = $('#method-dialog');
  $('#open-method').addEventListener('click', () => dlg.showModal());
  $('#close-method').addEventListener('click', () => dlg.close());
  dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });

  ensureLayers(S.ctl.lts);
  try {
    const st = await api('/api/state');
    S.version = st.version;
    if (st.scenario?.source === 'default') {
      // Nobody has configured a scenario yet: open on the poster's headline question ($500K, medium costs).
      Object.assign(S.ctl, { budget: 500000, unit: 'usd', cost: 'medium' });
      if (st.scenario.params) Object.assign(S.ctl, { objective: st.scenario.params.objective, strategy: st.scenario.params.strategy, lts: st.scenario.params.lts_threshold, radius: st.scenario.params.access_radius_m });
      syncControls();
      await runScenario();
    } else if (st.scenario) applyScenario(st.scenario);
  } catch (e) {
    showError('#run-error', e.message);
  }
  setInterval(poll, 2000);
}

init();
