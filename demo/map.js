// MapLibre map: network by LTS, islands, upgrades, plan alignments, destinations, popups.
import { esc, len, pct, pp, usd, api } from './util.js';

export const LTS_COLORS = { 1: '#1a9850', 2: '#91cf60', 3: '#fc8d59', 4: '#d73027' };
export const UPGRADE = '#2563eb';
export const PLAN = '#8e44ad';
// Island colours avoid the upgrade blue and the high-stress orange/red.
const ISLAND_PALETTE = ['#17a2b8', '#b07aa1', '#d4a106', '#9c755f', '#ff9da7', '#59a14f', '#6b7cff', '#e377c2'];
export const CAT_COLORS = {
  school: '#e15759', grocery: '#f28e2b', health: '#b07aa1', library: '#4e79a7', civic: '#76b7b2',
  park: '#59a14f', transit: '#1f2937', commercial: '#edc948', university: '#ff7f0e',
};
const FACILITY = { none: 'No bike facility', trail: 'Off-street trail / path', bike_lane: 'Painted bike lane', sharrows: 'Shared-lane markings', protected: 'Protected bike lane' };
const SOURCE = { dvrpc: 'DVRPC LTS dataset', osm_inferred: 'Inferred from OpenStreetMap tags', osm_path_trail_rule: 'Off-street path (OpenStreetMap)' };

const NET_LAYERS = ['net-high', 'net-low', 'net-islands', 'upg', 'upg-after'];
const NONE = ['==', ['get', 'eid'], -1];
const CID = ['coalesce', ['get', 'corridor_id'], ''];

export function ltsBadge(l) {
  return `<span class="lts-badge lts${l}">LTS ${l}</span>`;
}

export class NetMap {
  constructor(el, { onReady } = {}) {
    this.state = { lts: 2, selected: [], plan: [], after: false, highlight: [], visible: { low: true, high: true, upgrades: true, islands: false, destinations: true, plan: false } };
    this.data = null;
    this.ready = false;
    this.categories = {};
    this.loaded = this.init(el).then(() => { this.addLayers(); this.ready = true; onReady?.(); });
  }

  async init(el) {
    const style = await loadBasemapStyle();
    this.map = new maplibregl.Map({
      container: el, style,
      center: [-74.66, 40.355], zoom: 12.3, minZoom: 10, maxZoom: 18,
      attributionControl: false, cooperativeGestures: window.matchMedia('(max-width: 700px)').matches,
    });
    this.map.addControl(new maplibregl.AttributionControl({ compact: true, customAttribution: 'LTS: DVRPC; network: OpenStreetMap; census 2020' }), 'bottom-right');
    this.map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
    this.map.addControl(new maplibregl.ScaleControl({ unit: 'imperial' }), 'bottom-left');
    this.popup = new maplibregl.Popup({ maxWidth: '320px', closeButton: true, focusAfterOpen: false });
    new ResizeObserver(() => this.map.resize()).observe(this.map.getContainer());
    await new Promise((r) => this.map.on('load', r));
    // start with the attribution collapsed to the (i) button so it does not cover the map
    this.map.getContainer().querySelector('.maplibregl-ctrl-attrib')?.classList.remove('maplibregl-compact-show');
  }

  addLayers() {
    const m = this.map;
    const empty = { type: 'FeatureCollection', features: [] };
    m.addSource('net', { type: 'geojson', data: empty, attribution: '' });
    m.addSource('dest', { type: 'geojson', data: empty });
    m.addSource('boundary', { type: 'geojson', data: empty });
    // keep basemap labels above our network lines (destinations still drawn on top)
    const label = m.getStyle().layers.find((l) => l.type === 'symbol')?.id;
    const add = (layer) => m.addLayer(layer, layer.id === 'dest' ? undefined : label);
    const w = (base) => ['interpolate', ['linear'], ['zoom'], 11, base * 0.6, 14, base * 1.4, 17, base * 3];

    add({ id: 'boundary-fill', type: 'fill', source: 'boundary', paint: { 'fill-color': '#0f3d2e', 'fill-opacity': 0.03 } });
    add({ id: 'boundary-line', type: 'line', source: 'boundary', paint: { 'line-color': '#0f3d2e', 'line-width': 1.6, 'line-dasharray': [3, 2], 'line-opacity': 0.7 } });
    add({ id: 'plan', type: 'line', source: 'net', layout: { 'line-cap': 'round', visibility: 'none' }, paint: { 'line-color': PLAN, 'line-width': w(5), 'line-opacity': 0.45 } });
    add({ id: 'net-low', type: 'line', source: 'net', layout: { 'line-cap': 'round', 'line-join': 'round' },
      paint: { 'line-color': ['match', ['get', 'lts'], 1, LTS_COLORS[1], 2, LTS_COLORS[2], 3, LTS_COLORS[3], LTS_COLORS[4]], 'line-width': w(1.1), 'line-opacity': 0.85 } });
    add({ id: 'net-islands', type: 'line', source: 'net', layout: { 'line-cap': 'round', 'line-join': 'round', visibility: 'none' },
      paint: { 'line-color': '#b8b8b8', 'line-width': w(1.5) } });
    add({ id: 'net-high', type: 'line', source: 'net', layout: { 'line-cap': 'round', 'line-join': 'round' },
      paint: { 'line-color': ['match', ['get', 'lts'], 3, LTS_COLORS[3], 4, LTS_COLORS[4], LTS_COLORS[2]], 'line-width': w(1.6), 'line-opacity': 0.9 } });
    add({ id: 'highlight', type: 'line', source: 'net', layout: { 'line-cap': 'round' }, filter: NONE, paint: { 'line-color': '#facc15', 'line-width': w(7), 'line-opacity': 0.85 } });
    add({ id: 'upg-casing', type: 'line', source: 'net', layout: { 'line-cap': 'round' }, paint: { 'line-color': '#ffffff', 'line-width': w(4.2), 'line-opacity': 0.95 } });
    add({ id: 'upg', type: 'line', source: 'net', paint: { 'line-color': UPGRADE, 'line-width': w(2.8), 'line-dasharray': [1.6, 1.1] } });
    add({ id: 'upg-after', type: 'line', source: 'net', layout: { 'line-cap': 'round', visibility: 'none' }, paint: { 'line-color': '#1a9850', 'line-width': w(2.8) } });
    add({ id: 'dest', type: 'circle', source: 'dest', paint: {
      'circle-radius': ['interpolate', ['linear'], ['zoom'], 11, 3.5, 15, 7],
      'circle-color': ['match', ['get', 'category'], ...Object.entries(CAT_COLORS).flat(), '#555'],
      'circle-stroke-color': '#fff', 'circle-stroke-width': 1.5 } });

    m.on('click', (e) => this.onClick(e));
    m.on('mousemove', (e) => {
      const f = m.queryRenderedFeatures(this.box(e.point, 5), { layers: this.clickable() });
      m.getCanvas().style.cursor = f.length ? 'pointer' : '';
    });
  }

  box(p, r) { return [[p.x - r, p.y - r], [p.x + r, p.y + r]]; }
  clickable() { return ['dest', ...NET_LAYERS].filter((id) => this.map.getLayoutProperty(id, 'visibility') !== 'none'); }

  setData(layers, lts) {
    this.data = layers;
    this.state.lts = lts;
    this.state.plan = layers.plan_corridors || [];
    this.categories = layers.categories || {};
    this.map.getSource('net').setData(layers.network);
    this.map.getSource('dest').setData(layers.destinations);
    this.map.getSource('boundary').setData(layers.boundary);
    // islands: largest components by km get distinct colours, the rest grey
    const comps = new Map();
    for (const f of layers.network.features) {
      const p = f.properties;
      if (p.lts <= lts && p.comp != null && p.comp_km > 0) comps.set(p.comp, p.comp_km);
    }
    this.compKm = comps;
    this.topIslands = [...comps.entries()].sort((a, b) => b[1] - a[1]).slice(0, ISLAND_PALETTE.length);
    const match = ['match', ['get', 'comp']];
    this.topIslands.forEach(([c], i) => match.push(c, ISLAND_PALETTE[i]));
    match.push('#b8b8b8');
    this.baseIslandExpr = this.topIslands.length ? match : '#b8b8b8';
    this.map.setPaintProperty('net-islands', 'line-color', this.baseIslandExpr);
    this.applyFilters();
  }

  // Colour expression for the islands layer after upgrades: baseline islands that merge
  // (per the scenario's island_merge keys) share one colour; upgraded corridors take the
  // colour of the island they join.
  islandColorExpr(after) {
    if (!after || !this.compKm || !this.merge) return this.baseIslandExpr;
    const key = (c) => this.merge[String(c)] ?? `b${c}`;
    const size = new Map();
    for (const [c, km] of this.compKm) size.set(key(c), (size.get(key(c)) || 0) + km);
    const top = [...size.entries()].sort((a, b) => b[1] - a[1]).slice(0, ISLAND_PALETTE.length);
    const colorOf = new Map(top.map(([k], i) => [k, ISLAND_PALETTE[i]]));
    const byComp = ['match', ['get', 'comp']];
    for (const [c] of this.compKm) { const col = colorOf.get(key(c)); if (col) byComp.push(c, col); }
    const compExpr = byComp.length > 2 ? [...byComp, '#b8b8b8'] : '#b8b8b8';
    const byCorr = ['match', CID];
    for (const [cid, k] of Object.entries(this.corrIsland || {})) { const col = colorOf.get(k); if (col) byCorr.push(cid, col); }
    return byCorr.length > 2 ? [...byCorr, compExpr] : compExpr;
  }

  fitBoundary() {
    const ring = this.data?.boundary?.features?.[0]?.geometry;
    if (!ring) return;
    const coords = ring.type === 'Polygon' ? ring.coordinates.flat() : ring.coordinates.flat(2);
    const b = coords.reduce((bb, [x, y]) => [Math.min(bb[0], x), Math.min(bb[1], y), Math.max(bb[2], x), Math.max(bb[3], y)], [180, 90, -180, -90]);
    this.map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: 24, duration: 0 });
  }

  setScenario(selected, merge, corrIsland) {
    this.state.selected = selected || [];
    this.merge = merge || {};
    this.corrIsland = corrIsland || {};
    this.applyFilters();
  }
  setAfter(on) { this.state.after = on; this.applyFilters(); }
  setVisible(key, on) { this.state.visible[key] = on; this.applyFilters(); }

  applyFilters() {
    if (!this.ready) return;
    const { lts, selected, plan, after, visible, highlight } = this.state;
    const m = this.map;
    const inSel = ['in', CID, ['literal', selected]];
    const vis = (id, on) => m.setLayoutProperty(id, 'visibility', on ? 'visible' : 'none');
    m.setFilter('net-low', ['<=', ['get', 'lts'], lts]);
    const islandBase = ['all', ['<=', ['get', 'lts'], lts], ['>', ['get', 'comp_km'], 0]];
    m.setFilter('net-islands', after ? ['any', islandBase, inSel] : islandBase);
    m.setPaintProperty('net-islands', 'line-color', this.islandColorExpr(after));
    m.setFilter('net-high', after ? ['all', ['>', ['get', 'lts'], lts], ['!', inSel]] : ['>', ['get', 'lts'], lts]);
    m.setFilter('plan', ['in', CID, ['literal', plan]]);
    m.setFilter('upg', inSel);
    m.setFilter('upg-casing', inSel);
    m.setFilter('upg-after', inSel);
    m.setFilter('highlight', highlight.length ? ['in', CID, ['literal', highlight]] : NONE);
    m.setPaintProperty('upg-casing', 'line-color', after ? UPGRADE : '#ffffff');
    vis('net-low', visible.low);
    vis('net-islands', visible.islands);
    vis('net-high', visible.high);
    vis('plan', visible.plan);
    vis('dest', visible.destinations);
    vis('upg-casing', visible.upgrades);
    vis('upg', visible.upgrades && !after);
    vis('upg-after', visible.upgrades && after);
    vis('highlight', true);
  }

  highlight(corridorIds) {
    this.state.highlight = corridorIds || [];
    this.applyFilters();
    if (!corridorIds?.length || !this.data) return;
    const ids = new Set(corridorIds);
    let b = [180, 90, -180, -90];
    for (const f of this.data.network.features) {
      if (!ids.has(f.properties.corridor_id)) continue;
      for (const [x, y] of f.geometry.coordinates.flat(f.geometry.type === 'MultiLineString' ? 1 : 0)) {
        b = [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)];
      }
    }
    if (b[0] > b[2]) return;
    this.map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: 90, maxZoom: 16.5, duration: 900 });
  }

  // ---------- popups ----------
  fitPopup() {
    requestAnimationFrame(() => {
      const pr = this.popup.getElement()?.getBoundingClientRect();
      const mr = this.map.getContainer().getBoundingClientRect();
      if (!pr) return;
      let dy = 0;
      if (pr.bottom > mr.bottom - 8) dy = pr.bottom - mr.bottom + 8;
      if (pr.top - dy < mr.top + 8) dy = pr.top - mr.top - 8;
      if (dy) this.map.panBy([0, dy], { duration: 300 });
    });
  }

  async onClick(e) {
    const feats = this.map.queryRenderedFeatures(this.box(e.point, 6), { layers: this.clickable() });
    if (!feats.length) return;
    document.getElementById('map-hint')?.remove();
    const dest = feats.find((f) => f.layer.id === 'dest');
    if (dest) return this.destPopup(dest, e.lngLat);
    const pri = ['upg', 'upg-after', 'net-high', 'net-low', 'net-islands'];
    feats.sort((a, b) => pri.indexOf(a.layer.id) - pri.indexOf(b.layer.id));
    this.segPopup(feats[0].properties, e.lngLat);
  }

  async segPopup(p, lngLat) {
    const title = p.name && p.name !== 'null' ? p.name : 'Unnamed segment';
    this.popup.setLngLat(lngLat).setHTML(`<div class="pop"><h4>${esc(title)}</h4><p class="muted">Loading details…</p></div>`).addTo(this.map);
    let s;
    try { s = await api(`/api/segment/${p.eid}`); } catch (err) {
      this.popup.setHTML(`<div class="pop"><h4>${esc(title)}</h4><p class="err">${esc(err.message)}</p></div>`);
      return;
    }
    const rows = [
      ['Stress', `${ltsBadge(s.lts)} <span class="muted">${s.lts <= this.state.lts ? 'low stress' : 'high stress'}</span>`],
      ['Facility', esc(FACILITY[s.bike_facility] || s.bike_facility)],
      ['Length', len(s.length_m)],
      s.speed_mph ? ['Speed', `${Math.round(s.speed_mph)} mph${s.lanes_per_direction ? ` · ${s.lanes_per_direction} lane${s.lanes_per_direction > 1 ? 's' : ''}/dir` : ''}`] : null,
      ['LTS source', esc(SOURCE[s.lts_source] || s.lts_source)],
    ].filter(Boolean);
    let html = `<div class="pop"><h4>${esc(s.street || title)}</h4><dl>${rows.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join('')}</dl>`;
    if (s.corridor) {
      const rec = s.recommended_in_current_scenario;
      const x = s.explanation;
      html += `<div class="pop-corr ${rec ? 'rec' : ''}"><div class="pop-corr-head">${rec ? '<span class="tag tag-blue">Recommended</span>' : '<span class="tag">Candidate, not selected</span>'}</div>
        <p><strong>${esc(s.corridor.label)}</strong></p>
        <p>${esc(s.corridor.intervention)} &rarr; ${ltsBadge(s.corridor.post_lts)}<br><span class="muted">${len(s.corridor.length_m)} · ~${usd(s.corridor.cost_medium)} (medium cost)</span></p>`;
      if (x) {
        html += `<p class="pop-why">Role: <strong>${esc(roleShort(x.role))}</strong><br>Contribution: <strong>${pp(x.leave_one_out_gain_pp)}</strong> (alone ${pp(x.standalone_gain_pp)})<br>
          <span class="muted">Links islands with ${x.n_destinations_in_joined_islands} destinations · ${esc(x.data_confidence)}</span></p>`;
      }
      html += '</div>';
    }
    this.popup.setHTML(html + '</div>');
    this.fitPopup();
  }

  async destPopup(f, lngLat) {
    const p = f.properties;
    const head = `<div class="pop"><h4>${esc(p.name)}</h4><p><span class="cat-dot" style="background:${CAT_COLORS[p.category] || '#555'}"></span>${esc(p.category_label || this.categories[p.category] || p.category)}</p>`;
    const today = `<dl><dt>Residents with low-stress access</dt><dd>${pct(p.residents_share)}</dd><dt>Destinations reachable</dt><dd>${p.destinations_reachable}</dd></dl>`;
    this.popup.setLngLat(lngLat).setHTML(head + today + '</div>').addTo(this.map);
    try {
      const rows = await api(`/api/destinations?category=${encodeURIComponent(p.category)}`);
      const r = rows.find((x) => x.dest_id === p.dest_id);
      if (!r) return;
      this.popup.setHTML(head + `<dl><dt>Residents with low-stress access</dt><dd>${pct(p.residents_share)} today → <strong>${pct(r.residents_share)}</strong> with plan</dd>
        <dt>Destinations reachable</dt><dd>${p.destinations_reachable} → <strong>${r.destinations_reachable}</strong></dd></dl><p class="muted small">“With plan” reflects the current shared scenario.</p></div>`);
      this.fitPopup();
    } catch { /* keep baseline popup */ }
  }
}

// Light vector basemap (OpenFreeMap Positron, no API key). Falls back to a plain background
// so the vector data still renders if the basemap is unreachable.
async function loadBasemapStyle() {
  const plain = { version: 8, sources: {}, layers: [{ id: 'bg', type: 'background', paint: { 'background-color': '#eef0ec' } }] };
  try {
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), 6000);
    const res = await fetch('https://tiles.openfreemap.org/styles/positron', { signal: ctl.signal });
    clearTimeout(t);
    if (!res.ok) return plain;
    const style = await res.json();
    style.layers = style.layers.filter((l) => !/poi|housenumber/.test(l.id));
    return style;
  } catch { return plain; }
}

export function roleShort(role = '') {
  const r = role.toLowerCase();
  if (r.startsWith('partly')) return 'partly complementary';
  if (r.startsWith('complementary')) return 'complementary';
  if (r.includes('own')) return 'stand-alone value';
  if (r.includes('no measurable')) return 'no measurable gain';
  return role;
}
