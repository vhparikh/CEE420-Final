// Static (hosted) API shim. When the page is built by scripts/build_static_demo.py it sets
// window.PBO_STATIC = true, and util.api() routes every request here. All numbers come
// from scenarios precomputed by the same Python engine as the live app; requests are
// snapped to the nearest precomputed budget. The chat's page tools also read from here.
import { ApiError } from './util.js';

const cache = {};
const load = (name) => (cache[name] ||= fetch(`./data/${name}.json`).then((r) => {
  if (!r.ok) throw new ApiError(`Demo data missing: ${name}`, r.status);
  return r.json();
}));

const S = { version: 0, scenario: null };
const STRATS = ['path_greedy', 'master_plan', 'shortest_gap', 'random', 'myopic_greedy'];

function nearest(list, v) {
  return list.reduce((best, x) => (Math.abs(x - v) < Math.abs(best - v) ? x : best), list[0]);
}

async function snap(params) {
  const meta = await load('meta');
  const p = { ...meta.defaults, ...Object.fromEntries(Object.entries(params || {}).filter(([, v]) => v != null)) };
  const notes = [];
  if (p.budget_unit !== 'km' && p.budget_unit !== 'usd_medium') {
    notes.push('Static demo: only medium unit costs are precomputed; showing the medium-cost scenario.');
    p.budget_unit = 'usd_medium';
  }
  if (p.strategy === 'milp') {
    notes.push('Static demo: the exact MILP runs only in the live app; showing the optimizer (path greedy), which matched the MILP on the primary metric at every tested budget.');
    p.strategy = 'path_greedy';
  }
  if (Number(p.lts_threshold) !== 2 || Number(p.access_radius_m) !== 150) {
    notes.push('Static demo: only LTS ≤ 2 with the 150 m last-block allowance is precomputed.');
    p.lts_threshold = 2; p.access_radius_m = 150;
  }
  if (!meta.objectives[p.objective]) throw new ApiError(`Unknown objective ${p.objective}`, 400);
  if (!STRATS.includes(p.strategy)) throw new ApiError(`Unknown strategy ${p.strategy}`, 400);
  const b = Number(p.budget);
  if (!isFinite(b) || b < 0) throw new ApiError('budget must be a non-negative number', 400);
  const grid = meta.grid[p.budget_unit];
  const snapped = nearest(grid, b);
  if (Math.abs(snapped - b) > 1e-9) notes.push(`Static demo: budget rounded to the nearest precomputed value (${p.budget_unit === 'km' ? snapped + ' km' : '$' + snapped.toLocaleString('en-US')}).`);
  p.budget = snapped;
  p.dest_weights = null;
  return { p, notes };
}

const keyOf = (p, strategy = p.strategy, budget = p.budget) => `${p.budget_unit}|${p.objective}|${strategy}|${+budget}`;

function warnings(p) {
  const w = [];
  if (p.budget_unit.startsWith('usd')) w.push('Dollar budgets use illustrative national/NJ planning-level unit costs (2025 USD), not Princeton bids; design, right-of-way and utilities are excluded.');
  w.push(`Destinations/homes may connect to a low-stress street within ${p.access_radius_m} m (last-block allowance).`);
  w.push('Intersection crossing stress is not modelled; connectivity may be overstated where low-stress streets meet busy roads.');
  return w;
}

// Precomputed scenarios are split per (budget unit, objective) to keep downloads small.
const normalized = {};
const normKey = (k) => { const a = k.split('|'); a[3] = String(Number(a[3])); return a.join('|'); };
async function scenariosFor(p) {
  const name = `sc_${p.budget_unit}__${p.objective}`;
  normalized[name] ||= Promise.all([load(name), load('base')]).then(([part, base]) => {
    // Python wrote budgets with %g (e.g. "1.5e+06"); re-key with JS number formatting.
    const re = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [normKey(k), v]));
    return { ...base, detail: re(part.detail), summary: re(part.summary) };
  });
  return normalized[name];
}

async function runScenario(params, source = 'dashboard') {
  const [{ p, notes }, meta] = await Promise.all([snap(params), load('meta')]);
  const sc = await scenariosFor(p);
  const d = sc.detail[keyOf(p)];
  if (!d) throw new ApiError('This combination was not precomputed for the static demo.', 400);
  S.version += 1;
  S.scenario = {
    scenario_id: keyOf(p), params: p, objective_label: sc.base[p.objective].objective_label,
    strategy_label: sc.strategy_labels[p.strategy], budget_unit_label: sc.unit_labels[p.budget_unit],
    metrics_before: sc.base[p.objective].metrics_before, ...d,
    disclaimer: meta.disclaimer, warnings: [...notes, ...warnings(p)], runtime_s: 0,
    version: S.version, source,
  };
  return S.scenario;
}

async function ensureState() {
  if (!S.scenario) await runScenario({}, 'default');
  return { version: S.version, scenario: S.scenario };
}

async function compare(params) {
  const { p } = await snap(params);
  const sc = await scenariosFor(p);
  return STRATS.map((s) => {
    const r = sc.summary[keyOf(p, s)];
    return { strategy: s, label: sc.strategy_labels[s], before: r.before, after: r.after,
      gain_pp: 100 * (r.after - r.before), spent: r.spent, length_km: r.length_km, n_selected: r.n_selected,
      runtime_s: 0, solver_info: r.solver_info };
  });
}

async function curve(params) {
  const [{ p }, meta] = await Promise.all([snap(params), load('meta')]);
  const sc = await scenariosFor(p);
  const cap = p.budget_unit === 'km' ? 6 : 2000000;
  const budgets = meta.grid[p.budget_unit].filter((b) => b <= cap);
  const series = {};
  for (const s of ['path_greedy', 'master_plan', 'shortest_gap']) series[s] = budgets.map((b) => sc.summary[keyOf(p, s, b)].after);
  const all = meta.grid[p.budget_unit];
  return { budgets, budget_unit: p.budget_unit, baseline: sc.summary[keyOf(p, 'path_greedy', 0)].before, series,
    max_possible: sc.summary[keyOf(p, 'path_greedy', all[all.length - 1])].after };
}

let segIndex = null;
async function segment(eid) {
  const [layers, cd] = await Promise.all([load('layers_2'), load('corridors')]);
  if (!segIndex) {
    segIndex = new Map();
    for (const f of layers.network.features) segIndex.set(f.properties.eid, f.properties);
  }
  const pr = segIndex.get(Number(eid));
  if (!pr) throw new ApiError(`no segment with id ${eid}`, 404);
  const [speed, lanes, hw, isPath, inP] = cd.segments[String(eid)] || [];
  const out = { segment_id: pr.eid, street: pr.name, osm_highway: hw, length_m: pr.length_m, lts: pr.lts,
    lts_source: pr.lts_source, speed_mph: speed, lanes_per_direction: lanes, bike_facility: pr.facility,
    off_street_path: isPath, in_princeton: inP, candidate_corridor: pr.corridor_id || null };
  if (pr.corridor_id && cd.corridors[pr.corridor_id]) {
    out.corridor = cd.corridors[pr.corridor_id];
    await ensureState();
    if (S.scenario.selected.includes(pr.corridor_id)) {
      out.recommended_in_current_scenario = true;
      out.explanation = (S.scenario.recommendations || []).find((x) => x.corridor_id === pr.corridor_id) || null;
    }
  }
  return out;
}

async function destinations(query) {
  const [layers, cp] = await Promise.all([load('layers_2'), load('comp_pop')]);
  await ensureState();
  const merge = S.scenario.island_merge || {};
  const key = (c) => merge[String(c)] ?? `b${c}`;
  const popByKey = new Map();
  for (const [c, pop] of Object.entries(cp.pop)) popByKey.set(key(c), (popByKey.get(key(c)) || 0) + pop);
  const feats = layers.destinations.features.map((f) => f.properties);
  const cnt = new Map();
  for (const d of feats) cnt.set(key(d.component), (cnt.get(key(d.component)) || 0) + 1);
  const cat = new URLSearchParams(query).get('category');
  return feats.filter((d) => !cat || d.category === cat).map((d) => ({
    dest_id: d.dest_id, name: d.name, category: d.category,
    residents_share: (popByKey.get(key(d.component)) || 0) / cp.total,
    destinations_reachable: cnt.get(key(d.component)) - 1,
  }));
}

// ---------------------------------------------------------------- chat tool lookups
async function street(query) {
  const name = (new URLSearchParams(query).get('name') || '').trim().toLowerCase();
  if (name.length < 2) throw new ApiError('Give at least two letters of a street name.', 400);
  const [layers, cd] = await Promise.all([load('layers_2'), load('corridors')]);
  await ensureState();
  const sel = new Set(S.scenario.selected);
  const recs = new Map((S.scenario.recommendations || []).map((r) => [r.corridor_id, r]));
  const kmBy = { comfortable: 0, busy: 0 };
  const names = new Set();
  const cids = new Set();
  for (const f of layers.network.features) {
    const p = f.properties;
    if (!p.name || !String(p.name).toLowerCase().includes(name)) continue;
    names.add(p.name);
    kmBy[p.lts <= 2 ? 'comfortable' : 'busy'] += p.length_m / 1000;
    if (p.corridor_id) cids.add(p.corridor_id);
  }
  if (!names.size) return { found: false, note: 'No street with that name in the network.' };
  const fixes = [...cids].map((c) => {
    const k = cd.corridors[c] || {};
    const r = recs.get(c);
    return { section: k.label, fix: k.intervention, length_m: k.length_m, cost_usd: k.cost_medium,
      recommended_now: sel.has(c),
      ...(r ? { key_places_in_linked_areas: r.n_destinations_in_joined_islands,
        residents_in_linked_areas: Math.round(r.residents_in_joined_islands),
        connectivity_lost_if_dropped_points: Math.round(100 * r.leave_one_out_gain_pp) / 100,
        connectivity_gain_if_built_alone_points: Math.round(100 * r.standalone_gain_pp) / 100,
        role: r.role } : {}) };
  }).sort((a, b) => Number(b.recommended_now) - Number(a.recommended_now) || (b.length_m - a.length_m));
  return { found: true, matched_names: [...names].slice(0, 6),
    km_comfortable: Math.round(100 * kmBy.comfortable) / 100, km_busy: Math.round(100 * kmBy.busy) / 100,
    plan: { budget_usd: S.scenario.params.budget, priority: S.scenario.params.objective },
    busy_sections_and_fixes: fixes.slice(0, 15), n_busy_sections: fixes.length };
}

async function placeAccess(query) {
  const q = new URLSearchParams(query);
  const name = (q.get('name') || '').toLowerCase();
  const cat = q.get('category') || '';
  const [layers, cp] = await Promise.all([load('layers_2'), load('comp_pop')]);
  await ensureState();
  const share = (merge) => {
    const key = (c) => merge[String(c)] ?? `b${c}`;
    const pop = new Map();
    for (const [c, v] of Object.entries(cp.pop)) pop.set(key(c), (pop.get(key(c)) || 0) + v);
    return (comp) => (pop.get(key(comp)) || 0) / cp.total;
  };
  const today = share({});
  const plan = share(S.scenario.island_merge || {});
  const rows = layers.destinations.features.map((f) => f.properties)
    .filter((d) => (!name || d.name.toLowerCase().includes(name)) && (!cat || d.category === cat))
    .map((d) => ({ place: d.name, type: d.category, residents_pct_today: Math.round(1000 * today(d.component)) / 10,
      residents_pct_with_plan: Math.round(1000 * plan(d.component)) / 10 }))
    .sort((a, b) => a.residents_pct_today - b.residents_pct_today);
  return { n_matching: rows.length, plan: { budget_usd: S.scenario.params.budget, priority: S.scenario.params.objective },
    least_connected_first: rows.slice(0, 15) };
}

async function findings(query) {
  const topic = new URLSearchParams(query).get('topic') || 'summary';
  const f = await load('findings');
  if (!(topic in f)) throw new ApiError(`Unknown topic. Use one of: ${Object.keys(f).join(', ')}`, 400);
  return { topic, ...f[topic] };
}

export async function staticApi(path, { method = 'GET', body } = {}) {
  const [route, query = ''] = path.split('?');
  if (route === '/api/meta') return load('meta');
  if (route === '/api/layers') return load('layers_2');
  if (route === '/api/state') return ensureState();
  if (route === '/api/state/version') return { version: S.version };
  if (route === '/api/scenario' && method === 'POST') return runScenario(body);
  if (route === '/api/compare') return compare(body);
  if (route === '/api/curve') return curve(body);
  if (route.startsWith('/api/segment/')) return segment(route.split('/').pop());
  if (route === '/api/destinations') return destinations(query);
  if (route === '/api/street') return street(query);
  if (route === '/api/place_access') return placeAccess(query);
  if (route === '/api/findings') return findings(query);
  if (route === '/api/chat') throw new ApiError('The AI planning assistant runs in the live app only (it needs the server and an API key). This static demo shows precomputed scenarios.', 503);
  throw new ApiError(`Not available in the static demo: ${route}`, 404);
}
