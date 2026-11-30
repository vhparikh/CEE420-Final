// Plan tab + map. One flow: budget -> priority -> result -> where to build -> comparison.
import { api, esc, usd, km, mi, len } from './util.js';
import { NetMap } from './map.js';
import { initChat } from './chat.js';

const $ = (id) => document.getElementById(id);
const isStatic = !!window.PBO_STATIC;

const PRIORITY = {
  all_destinations: {
    note: 'of pairs of key places are linked by comfortable streets and paths',
    help: 'All 81 schools, stores, parks, libraries and other key places count equally.',
  },
  schools: {
    note: 'of residents’ trips to schools can use comfortable streets',
    help: 'Weights each census block by its population; destinations are K-12 schools.',
  },
  essential_services: {
    note: 'of residents’ trips to daily needs can use comfortable streets',
    help: 'Schools, groceries, pharmacies and clinics, the library, civic buildings and the train station.',
  },
  underserved_essential: {
    note: 'of trips to daily needs, counting residents who lack access today three times',
    help: 'Favours the 21% of residents whose area has no daily-needs destination reachable on comfortable streets.',
  },
};
const APPROACH = {
  path_greedy: 'Optimizer',
  master_plan: '2017 bike plan',
  shortest_gap: 'Shortest gaps first',
  random: 'Random picks',
};

const S = { budget: 500000, objective: 'all_destinations', scenario: null, showAll: false, seq: 0, activeProject: null };
const map = new NetMap($('map'));

// ---------------------------------------------------------------- controls
const slider = $('budget');
slider.addEventListener('input', () => { S.budget = Number(slider.value); syncControls(); schedule(); });
for (const b of $('presets').querySelectorAll('button')) {
  b.addEventListener('click', () => { S.budget = Number(b.dataset.v); syncControls(); run(); });
}
for (const b of $('priority').querySelectorAll('button')) {
  b.addEventListener('click', () => { S.objective = b.dataset.k; syncControls(); run(); });
}
$('more-btn').addEventListener('click', () => { S.showAll = !S.showAll; renderProjects(); });
$('about-btn').addEventListener('click', () => $('about').showModal());
for (const [id, after] of [['v-today', false], ['v-after', true]]) {
  $(id).addEventListener('click', () => {
    $('v-today').setAttribute('aria-checked', String(!after));
    $('v-after').setAttribute('aria-checked', String(after));
    $('lg-upg').hidden = !after;
    map.setAfter(after);
  });
}
for (const [tab, view] of [['tab-plan', 'view-plan'], ['tab-chat', 'view-chat']]) {
  $(tab).addEventListener('click', () => {
    for (const [t, v] of [['tab-plan', 'view-plan'], ['tab-chat', 'view-chat']]) {
      $(t).setAttribute('aria-selected', String(t === tab));
      $(v).hidden = v !== view;
    }
    if (view === 'view-chat') $('chat-input').focus();
  });
}

function syncControls() {
  slider.value = String(S.budget);
  $('budget-out').textContent = usd(S.budget, { full: true });
  for (const b of $('presets').querySelectorAll('button')) b.classList.toggle('on', Number(b.dataset.v) === S.budget);
  for (const b of $('priority').querySelectorAll('button')) b.setAttribute('aria-checked', String(b.dataset.k === S.objective));
  $('prio-help').textContent = PRIORITY[S.objective].help;
}

let timer;
function schedule() { clearTimeout(timer); timer = setTimeout(run, 250); }

// ---------------------------------------------------------------- run + render
async function run() {
  const seq = ++S.seq;
  document.querySelector('.result').classList.add('loading');
  $('r-err').hidden = true;
  try {
    const sc = await api('/api/scenario', { method: 'POST', body: params() });
    if (seq !== S.seq) return S.scenario;
    show(sc);
    loadCompare(seq);
    return sc;
  } catch (e) {
    if (seq === S.seq) { $('r-err').textContent = e.message; $('r-err').hidden = false; }
    throw e;
  } finally {
    if (seq === S.seq) document.querySelector('.result').classList.remove('loading');
  }
}

function params() {
  return { budget: S.budget, budget_unit: 'usd_medium', objective: S.objective, strategy: 'path_greedy',
    lts_threshold: 2, access_radius_m: 150 };
}

function show(sc) {
  S.scenario = sc;
  S.budget = Number(sc.params.budget);
  const known = sc.params.objective in PRIORITY && sc.params.budget_unit === 'usd_medium';
  if (sc.params.objective in PRIORITY) S.objective = sc.params.objective;
  syncControls();
  if (!known) $('budget-out').textContent = sc.params.budget_unit === 'km' ? `${sc.params.budget} km of upgrades` : usd(sc.params.budget, { full: true });
  const om = sc.objective_metric;
  $('r-before').textContent = `${Math.round(100 * om.before)}%`;
  $('r-after').textContent = `${Math.round(100 * om.after)}%`;
  $('r-note').textContent = known ? `${PRIORITY[S.objective].note} (today → with these upgrades).`
    : `${sc.objective_label} (today → with these upgrades).`;
  $('m-before').style.width = `${100 * om.before}%`;
  $('m-after').style.width = `${100 * om.after}%`;
  const n = (sc.projects || []).length;
  $('r-facts').textContent = n
    ? `${n} project${n === 1 ? '' : 's'} · ${km(sc.length_km, 1)} (${mi(sc.length_km)}) · about ${usd(sc.cost_usd.medium)} (range ${usd(sc.cost_usd.low)}–${usd(sc.cost_usd.high)})`
    : 'No upgrades at this budget.';
  renderProjects();
  map.setSelected(sc.selected);
  map.setProjects(sc.projects, pickProject);
}

function pickProject(p) {
  const key = p.corridor_ids.join();
  S.activeProject = S.activeProject === key ? null : key;
  map.focus(S.activeProject ? p.corridor_ids : []);
  renderProjects();
}

// "mid-block to McComb Road" -> "near McComb Road"; plain "mid-block" -> nothing.
function extentText(x = '') {
  const parts = x.split(' to ').map((t) => t.trim()).filter((t) => t && !/^(mid-block|dead end|town line)$/i.test(t));
  if (!parts.length) return '';
  return parts.length === 1 ? `near ${parts[0]}` : `${parts[0]} to ${parts[1]}`;
}

function renderProjects() {
  const list = $('projects');
  const all = S.scenario?.projects || [];
  const shown = S.showAll ? all : all.slice(0, 6);
  $('p-count').textContent = all.length ? `${all.length} total` : '';
  list.replaceChildren();
  if (!all.length) {
    const li = document.createElement('li');
    li.className = 'empty';
    li.textContent = 'Increase the budget to see recommended projects.';
    list.append(li);
  }
  shown.forEach((p, i) => {
    const li = document.createElement('li');
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'proj' + (S.activeProject === p.corridor_ids.join() ? ' active' : '');
    const fix = (p.interventions || []).map((x) => x.replace(' / short connector', '').replace(' (separated)', '')).join(' + ');
    b.innerHTML = `<span class="n">${i + 1}</span><span><span class="t">${esc(p.street)}</span><br>
      <span class="s">${esc(fix)} · ${len(p.length_m)}${extentText(p.extent) ? ' · ' + esc(extentText(p.extent)) : ''}</span></span>
      <span class="c">${usd(p.cost_medium)}</span>`;
    b.addEventListener('click', () => pickProject(p));
    li.append(b);
    list.append(li);
  });
  $('more-btn').hidden = all.length <= 6;
  $('more-btn').textContent = S.showAll ? 'Show fewer' : `Show all ${all.length}`;
}

let lastCompare = [];
async function loadCompare(seq) {
  const box = $('compare');
  try {
    const rows = await api('/api/compare', { method: 'POST', body: params() });
    if (seq !== S.seq) return;
    lastCompare = rows;
    box.replaceChildren();
    for (const k of Object.keys(APPROACH)) {
      const r = rows.find((x) => x.strategy === k);
      if (!r) continue;
      const li = document.createElement('li');
      li.className = 'cmp' + (k === 'path_greedy' ? ' me' : '');
      li.innerHTML = `<span>${APPROACH[k]}</span><span class="bar"><span style="width:${(100 * r.after).toFixed(1)}%"></span></span><span class="v">${Math.round(100 * r.after)}%</span>`;
      box.append(li);
    }
  } catch { /* comparison is optional */ }
}

async function comparePlain() {
  const rows = lastCompare.length ? lastCompare : await api('/api/compare', { method: 'POST', body: params() });
  return rows.map((r) => ({ approach: APPROACH[r.strategy] || r.strategy, connected_pct: Math.round(1000 * r.after) / 10,
    gain_points: Math.round(10 * r.gain_pp) / 10, spent_usd: Math.round(r.spent), km: Math.round(100 * r.length_km) / 100 }));
}

function toast(msg) {
  const t = $('toast');
  t.textContent = msg;
  t.hidden = false;
  clearTimeout(toast.t);
  toast.t = setTimeout(() => { t.hidden = true; }, 3500);
}

// ---------------------------------------------------------------- start
async function start() {
  syncControls();
  const layersP = api('/api/layers?lts_threshold=2');
  const first = run().catch(() => null);
  await map.ready;
  map.setData(await layersP);
  const sc = await first;
  if (sc) { map.setSelected(sc.selected); map.setProjects(sc.projects, pickProject); }
}

initChat({
  isStatic,
  getPlan: async () => S.scenario || run(),
  setPlan: async ({ budget, objective }) => {
    S.budget = budget; S.objective = objective; syncControls();
    const sc = await run();
    toast('Plan updated by the AI assistant');
    return sc;
  },
  compare: comparePlain,
  onRemoteChange: async () => {
    const st = await api('/api/state');
    if (st.scenario) { show(st.scenario); loadCompare(++S.seq); toast('Plan updated by the AI assistant'); }
  },
});
start();
