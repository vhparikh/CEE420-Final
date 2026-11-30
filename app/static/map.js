// The map: comfortable vs busy streets, recommended upgrades, key places, simple popups.
import { esc, usd, len, pct, api } from './util.js';

const C = { low: '#3f9b5f', high: '#e0583a', upg: '#2563eb', dest: '#334155', hl: '#f59e0b' };
const CID = ['coalesce', ['get', 'corridor_id'], ''];
const NONE = ['==', ['get', 'eid'], -1];
const CAT = {
  school: 'School', grocery: 'Food & grocery', health: 'Pharmacy & health', library: 'Public library',
  civic: 'Civic & community', park: 'Park', transit: 'Train station', commercial: 'Shopping area', university: 'University',
};

export class NetMap {
  constructor(el) {
    this.selected = [];
    this.after = true;
    this.highlightIds = [];
    this.ready = this.init(el);
  }

  async init(el) {
    const style = await basemapStyle();
    this.map = new maplibregl.Map({
      container: el, style, center: [-74.665, 40.352], zoom: 12.2, minZoom: 10, maxZoom: 18,
      attributionControl: false, cooperativeGestures: window.matchMedia('(max-width: 900px)').matches,
    });
    this.map.addControl(new maplibregl.AttributionControl({ compact: true,
      customAttribution: 'Streets: OpenStreetMap contributors · Stress: DVRPC' }), 'bottom-right');
    this.map.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
    this.popup = new maplibregl.Popup({ maxWidth: '290px', focusAfterOpen: false });
    new ResizeObserver(() => this.map.resize()).observe(el);
    await new Promise((r) => this.map.on('load', r));
    this.map.getContainer().querySelector('.maplibregl-ctrl-attrib')?.classList.remove('maplibregl-compact-show');
    const m = this.map;
    const empty = { type: 'FeatureCollection', features: [] };
    for (const s of ['net', 'dest', 'boundary']) m.addSource(s, { type: 'geojson', data: empty });
    const w = (b) => ['interpolate', ['linear'], ['zoom'], 11, b * 0.55, 14, b * 1.3, 17, b * 2.6];
    const below = m.getStyle().layers.find((l) => l.type === 'symbol')?.id;
    const add = (l) => m.addLayer(l, l.id === 'dest' ? undefined : below);
    add({ id: 'boundary', type: 'line', source: 'boundary', paint: { 'line-color': '#55615b', 'line-width': 1.2, 'line-dasharray': [3, 2] } });
    add({ id: 'low', type: 'line', source: 'net', filter: ['<=', ['get', 'lts'], 2], paint: { 'line-color': C.low, 'line-width': w(1.1), 'line-opacity': 0.75 } });
    add({ id: 'high', type: 'line', source: 'net', filter: ['>', ['get', 'lts'], 2], paint: { 'line-color': C.high, 'line-width': w(1.8) } });
    add({ id: 'hl', type: 'line', source: 'net', filter: NONE, layout: { 'line-cap': 'round' }, paint: { 'line-color': C.hl, 'line-width': w(9), 'line-opacity': 0.6 } });
    const wu = (b) => ['interpolate', ['linear'], ['zoom'], 11, b, 14, b * 1.6, 17, b * 2.6];
    add({ id: 'upg-case', type: 'line', source: 'net', filter: NONE, layout: { 'line-cap': 'round' }, paint: { 'line-color': '#fff', 'line-width': wu(7) } });
    add({ id: 'upg', type: 'line', source: 'net', filter: NONE, layout: { 'line-cap': 'round' }, paint: { 'line-color': C.upg, 'line-width': wu(4.5) } });
    add({ id: 'dest', type: 'circle', source: 'dest', paint: {
      'circle-radius': ['interpolate', ['linear'], ['zoom'], 11, 3, 15, 6], 'circle-color': C.dest,
      'circle-stroke-color': '#fff', 'circle-stroke-width': 1.5 } });
    m.on('click', (e) => this.onClick(e));
    for (const id of ['high', 'low', 'upg', 'dest']) {
      m.on('mouseenter', id, () => { m.getCanvas().style.cursor = 'pointer'; });
      m.on('mouseleave', id, () => { m.getCanvas().style.cursor = ''; });
    }
  }

  setData(layers) {
    this.data = layers;
    this.map.getSource('net').setData(layers.network);
    this.map.getSource('dest').setData(layers.destinations);
    this.map.getSource('boundary').setData(layers.boundary);
    this.fitTown();
    this.apply();
  }

  fitTown() {
    const g = this.data?.boundary?.features?.[0]?.geometry;
    if (!g) return;
    const pts = g.type === 'Polygon' ? g.coordinates.flat() : g.coordinates.flat(2);
    const b = pts.reduce((a, [x, y]) => [Math.min(a[0], x), Math.min(a[1], y), Math.max(a[2], x), Math.max(a[3], y)], [180, 90, -180, -90]);
    this.map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: 30, duration: 0 });
  }

  setSelected(ids) { this.selected = ids || []; this.apply(); }
  setAfter(on) { this.after = on; this.apply(); this.drawMarkers(); }

  // Numbered markers matching the project list (HTML markers need no font server).
  setProjects(projects, onPick) {
    this.projects = projects || [];
    this.onPick = onPick;
    this.drawMarkers();
  }

  drawMarkers() {
    for (const mk of this.markers || []) mk.remove();
    this.markers = [];
    if (!this.after || !this.data || !this.map) return;
    const byCid = new Map();
    for (const f of this.data.network.features) {
      const c = f.properties.corridor_id;
      if (c) (byCid.get(c) || byCid.set(c, []).get(c)).push(f);
    }
    this.projects.slice(0, 8).forEach((p, i) => {
      let best = null;
      let bestLen = -1;
      for (const c of p.corridor_ids) for (const f of byCid.get(c) || []) {
        if (f.properties.length_m > bestLen) { bestLen = f.properties.length_m; best = f; }
      }
      if (!best) return;
      const co = best.geometry.type === 'MultiLineString' ? best.geometry.coordinates[0] : best.geometry.coordinates;
      const at = co[Math.floor(co.length / 2)];
      const el = document.createElement('button');
      el.type = 'button';
      el.className = 'pin';
      el.textContent = String(i + 1);
      el.setAttribute('aria-label', `Project ${i + 1}: ${p.street}`);
      el.addEventListener('click', (e) => { e.stopPropagation(); this.onPick?.(p); });
      this.markers.push(new maplibregl.Marker({ element: el, anchor: 'center' }).setLngLat(at).addTo(this.map));
    });
  }

  apply() {
    if (!this.map?.getLayer('upg')) return;
    const inSel = ['in', CID, ['literal', this.selected]];
    const show = this.after && this.selected.length;
    this.map.setFilter('upg', show ? inSel : NONE);
    this.map.setFilter('upg-case', show ? inSel : NONE);
    this.map.setFilter('hl', this.highlightIds.length ? ['in', CID, ['literal', this.highlightIds]] : NONE);
  }

  focus(ids) {
    this.highlightIds = ids || [];
    this.apply();
    if (!ids?.length || !this.data) return;
    const set = new Set(ids);
    let b = [180, 90, -180, -90];
    for (const f of this.data.network.features) {
      if (!set.has(f.properties.corridor_id)) continue;
      for (const [x, y] of f.geometry.coordinates.flat(f.geometry.type === 'MultiLineString' ? 1 : 0)) {
        b = [Math.min(b[0], x), Math.min(b[1], y), Math.max(b[2], x), Math.max(b[3], y)];
      }
    }
    if (b[0] <= b[2]) this.map.fitBounds([[b[0], b[1]], [b[2], b[3]]], { padding: 110, maxZoom: 16, duration: 800 });
  }

  async onClick(e) {
    const p = e.point;
    const feats = this.map.queryRenderedFeatures([[p.x - 6, p.y - 6], [p.x + 6, p.y + 6]], { layers: ['dest', 'upg', 'high', 'low'] });
    if (!feats.length) { this.popup.remove(); return; }
    const order = ['dest', 'upg', 'high', 'low'];
    feats.sort((a, b) => order.indexOf(a.layer.id) - order.indexOf(b.layer.id));
    const f = feats[0];
    if (f.layer.id === 'dest') return this.destPopup(f.properties, e.lngLat);
    return this.streetPopup(f.properties, e.lngLat);
  }

  async streetPopup(p, at) {
    const name = p.name && p.name !== 'null' ? p.name : 'Unnamed street or path';
    const low = p.lts <= 2;
    const head = `<div class="pop"><h4>${esc(name)}</h4><p><span class="tag ${low ? 'low' : 'high'}">${low ? 'Comfortable' : 'Busy / stressful'}</span>
      <span class="muted">stress level ${p.lts} of 4</span></p>`;
    this.popup.setLngLat(at).setHTML(head + '</div>').addTo(this.map);
    let s;
    try { s = await api(`/api/segment/${p.eid}`); } catch { return; }
    let html = head;
    if (s.speed_mph) html += `<p class="muted">${Math.round(s.speed_mph)} mph${s.off_street_path ? '' : ''}</p>`;
    if (s.corridor) {
      const rec = s.recommended_in_current_scenario;
      html += `<p style="margin-top:6px">${rec ? '<span class="tag rec">Recommended</span> ' : ''}<strong>Possible fix:</strong> ${esc(s.corridor.intervention)} · ${len(s.corridor.length_m)} · about ${usd(s.corridor.cost_medium)}</p>`;
      const x = s.explanation;
      if (rec && x) {
        html += `<p class="muted">${x.n_destinations_in_joined_islands} key places in the areas it links${x.standalone_gain_pp < 0.05 ? '; it pays off together with other picks.' : '.'}</p>`;
      } else if (!rec) {
        html += '<p class="muted">Not picked at this budget and priority.</p>';
      }
    }
    this.popup.setHTML(html + '</div>');
  }

  destPopup(p, at) {
    const html = `<div class="pop"><h4>${esc(p.name)}</h4><p class="muted">${esc(CAT[p.category] || p.category)}</p>
      <p>${pct(p.residents_share)} of residents can reach it today on comfortable streets.</p></div>`;
    this.popup.setLngLat(at).setHTML(html).addTo(this.map);
  }
}

// OpenFreeMap light basemap when reachable; otherwise a plain background (the streets still draw).
async function basemapStyle() {
  const plain = { version: 8, sources: {}, layers: [{ id: 'bg', type: 'background', paint: { 'background-color': '#eef1ef' } }] };
  try {
    const ctl = new AbortController();
    const t = setTimeout(() => ctl.abort(), 5000);
    const r = await fetch('https://tiles.openfreemap.org/styles/positron', { signal: ctl.signal });
    clearTimeout(t);
    if (!r.ok) return plain;
    const s = await r.json();
    s.layers = s.layers.filter((l) => !/poi|housenumber/.test(l.id));
    return s;
  } catch { return plain; }
}
