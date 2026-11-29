/* Rain Ready Morrisville — map, raindrop tracer, checklist. No build step. */
'use strict';
const $ = s => document.querySelector(s);
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } }
};
const BOUNDS = L.latLngBounds([40.190, -74.812], [40.226, -74.752]);

/* ---------- map ---------- */
const map = L.map('map', { zoomControl: true, scrollWheelZoom: false, maxBounds: BOUNDS.pad(0.6), minZoom: 13, tap: true })
  .setView([40.2085, -74.7845], 15);
map.on('focus', () => map.scrollWheelZoom.enable());
const esri = (s, o = {}) => L.tileLayer(`https://server.arcgisonline.com/ArcGIS/rest/services/${s}/MapServer/tile/{z}/{y}/{x}`, { maxZoom: 19, maxNativeZoom: 16, attribution: 'Basemap &copy; Esri, HERE, Garmin, &copy; OpenStreetMap contributors', ...o });
const base = {
  'Streets': L.layerGroup([esri('Canvas/World_Light_Gray_Base'), esri('Canvas/World_Light_Gray_Reference', { pane: 'shadowPane' })]),
  'Satellite': L.layerGroup([esri('World_Imagery', { maxNativeZoom: 19 }), esri('Reference/World_Transportation', { pane: 'shadowPane', opacity: .55, maxNativeZoom: 19 })])
};
base.Streets.addTo(map);
let userPickedBase = false, autoBase = false;
map.on('baselayerchange', () => { if (!autoBase) userPickedBase = true; });
function useSatellite() { if (userPickedBase || map.hasLayer(base.Satellite)) return; autoBase = true; map.removeLayer(base.Streets); base.Satellite.addTo(map); map.fire('baselayerchange', { name: 'Satellite', layer: base.Satellite }); autoBase = false; }
L.control.layers(base, null, { position: 'bottomleft' }).addTo(map);
map.zoomControl.setPosition('bottomright');

const FEMA_DL = encodeURIComponent(JSON.stringify([{ id: 28, source: { type: 'mapLayer', mapLayerId: 28 }, drawingInfo: { showLabels: false } }]));
const FemaTiles = L.TileLayer.extend({ getTileUrl(c) {
  const s = this.getTileSize(), nw = c.scaleBy(s), se = nw.add(s), m = this._map, z = c.z;
  const a = L.CRS.EPSG3857.project(m.unproject(nw, z)), b = L.CRS.EPSG3857.project(m.unproject(se, z));
  return `https://hazards.fema.gov/arcgis/rest/services/public/NFHL/MapServer/export?bbox=${a.x},${b.y},${b.x},${a.y}&bboxSR=3857&imageSR=3857&size=${s.x},${s.y}&dynamicLayers=${FEMA_DL}&transparent=true&format=png32&dpi=96&f=image`;
} });
const fema = new FemaTiles('', { opacity: .5, attribution: 'FEMA NFHL', minZoom: 12, maxZoom: 19 });
$('#femaT').addEventListener('change', e => e.target.checked ? fema.addTo(map) : map.removeLayer(fema));

map.createPane('low'); map.getPane('low').style.zIndex = 380;
fetch('data/lowspots.json').then(r => r.json()).then(j => L.imageOverlay('data/lowspots.png', j.bounds, { pane: 'low', opacity: .85, interactive: false }).addTo(map));
fetch('data/boundary.geojson').then(r => r.json()).then(g => L.geoJSON(g, { interactive: false, style: { color: '#123446', weight: 2.5, dashArray: '2 7', lineCap: 'round', fill: false } }).addTo(map));
const flowW = ac => ac < 3 ? 1.2 : ac < 10 ? 2 : ac < 40 ? 3.2 : ac < 120 ? 4.6 : 6;
let flowLayer = null;
fetch('data/flow.geojson').then(r => r.json()).then(g => {
  flowLayer = L.geoJSON(g, { interactive: false, style: f => ({ color: '#1c5a73', weight: flowW(f.properties.ac), opacity: .8, lineCap: 'round' }) }).addTo(map);
});

/* ---------- flow-direction grid ---------- */
proj4.defs('EPSG:26918', '+proj=utm +zone=18 +ellps=GRS80 +towgs84=0,0,0,0,0,0,0 +units=m +no_defs');
let G = null;
const gridReady = Promise.all([fetch('data/fdir.json').then(r => r.json()), new Promise((ok, no) => {
  const im = new Image(); im.onload = () => ok(im); im.onerror = no; im.src = 'data/fdir.png';
})]).then(([meta, im]) => {
  const c = document.createElement('canvas'); c.width = meta.w; c.height = meta.h;
  const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0);
  const px = x.getImageData(0, 0, meta.w, meta.h).data, n = meta.w * meta.h;
  const dir = new Uint8Array(n), dep = new Uint8Array(n), riv = new Uint8Array(n), low = new Uint8Array(n);
  for (let i = 0; i < n; i++) { dir[i] = Math.round(px[i * 4] / 28); dep[i] = px[i * 4 + 1]; const b = px[i * 4 + 2]; riv[i] = b >= 240 ? 1 : b >= 190 ? 2 : b >= 160 ? 3 : 0; low[i] = b >= 100 && b < 150 ? 1 : 0; }
  G = { ...meta, dir, dep, riv, low };
});
// D8 codes 1..8 = N, NE, E, SE, S, SW, W, NW
const DR = [0, -1, -1, 0, 1, 1, 1, 0, -1], DC = [0, 0, 1, 1, 1, 0, -1, -1, -1];
const toCell = ll => { const [x, y] = proj4('EPSG:4326', 'EPSG:26918', [ll.lng, ll.lat]); return [Math.floor((G.y0 - y) / G.res), Math.floor((x - G.x0) / G.res)]; };
const toLL = (r, c) => { const [lon, lat] = proj4('EPSG:26918', 'EPSG:4326', [G.x0 + (c + .5) * G.res, G.y0 - (r + .5) * G.res]); return [lat, lon]; };

function lowDepth(i0) {  // deepest point of the connected low spot, in inches
  const seen = new Set([i0]), q = [i0]; let mx = 0;
  while (q.length && seen.size < 60000) {
    const i = q.pop(); mx = Math.max(mx, G.dep[i]); const r = (i / G.w) | 0, c = i - r * G.w;
    for (let k = 1; k <= 8; k++) { const rr = r + DR[k], cc = c + DC[k]; if (rr < 0 || cc < 0 || rr >= G.h || cc >= G.w) continue;
      const j = rr * G.w + cc; if (G.low[j] && !seen.has(j)) { seen.add(j); q.push(j); } }
  }
  return Math.round(mx * 5 / 2.54);
}
function nearWater(r, c) {
  for (let d = 1; d <= 8; d++) for (let dr = -d; dr <= d; dr++) for (let dc = -d; dc <= d; dc++) {
    const rr = r + dr, cc = c + dc; if (rr < 0 || cc < 0 || rr >= G.h || cc >= G.w) continue;
    const v = G.riv[rr * G.w + cc]; if (v) return ['', 'river', 'canal', 'pond'][v];
  }
  return '';
}
function trace(r0, c0) {
  const path = []; let r = r0, c = c0, dist = 0, end = 'edge', poolDepth = 0;
  const seen = new Set();
  for (let k = 0; k < 20000; k++) {
    if (r < 0 || c < 0 || r >= G.h || c >= G.w) { end = 'edge'; break; }
    const i = r * G.w + c;
    if (seen.has(i)) { end = 'edge'; break; }
    seen.add(i); path.push([r, c]);
    if (G.riv[i]) { end = ['', 'river', 'canal', 'pond'][G.riv[i]]; break; }
    if (G.low[i] && k > 0) { end = 'pool'; poolDepth = lowDepth(i); break; }
    const code = G.dir[i]; if (!code) { end = nearWater(r, c) || 'flat'; break; }
    dist += (DR[code] && DC[code]) ? 2.83 : 2;
    r += DR[code]; c += DC[code];
  }
  return { path, dist, end, poolIn: poolDepth };
}
function upslope(r0, c0, cap = 400000) {  // cells that drain through (r0,c0)
  const q = new Int32Array(cap); let h = 0, t = 0; q[t++] = r0 * G.w + c0; let n = 0;
  while (h < t && t < cap) {
    const i = q[h++]; n++; const r = (i / G.w) | 0, c = i - r * G.w;
    for (let k = 1; k <= 8; k++) {
      const rr = r - DR[k], cc = c - DC[k];
      if (rr < 0 || cc < 0 || rr >= G.h || cc >= G.w) continue;
      const j = rr * G.w + cc; if (G.dir[j] === k) q[t++] = j;
    }
  }
  return { acres: n * G.res * G.res / 4046.86, capped: t >= cap };
}

let traceLayer = L.layerGroup().addTo(map);
const pinIcon = L.divIcon({ className: '', html: '<div class="pin"></div>', iconSize: [18, 18], iconAnchor: [9, 9] });
const endIcon = L.divIcon({ className: '', html: '<div class="endpin"></div>', iconSize: [16, 16], iconAnchor: [8, 8] });
const ft = m => Math.round(m * 3.281 / 10) * 10;
const fmtFt = m => { const f = ft(m); return f >= 2640 ? (m * 3.281 / 5280).toFixed(1) + ' miles' : f.toLocaleString() + ' feet'; };

/* ---------- Bucks County address points + parcels (local, no outside geocoder) ---------- */
let ADDR = [], PARCELS = null;
const addrReady = fetch('data/addresses.json').then(r => r.json()).then(a => { ADDR = a; });
const parcelsReady = () => PARCELS ? Promise.resolve(PARCELS) : fetch('data/parcels.json').then(r => r.json()).then(p => (PARCELS = p));
const norm = s => s.toLowerCase().replace(/[.,#]/g, ' ').replace(/\b(avenue)\b/g, 'ave').replace(/\b(street)\b/g, 'st').replace(/\b(road)\b/g, 'rd')
  .replace(/\b(drive)\b/g, 'dr').replace(/\b(lane)\b/g, 'ln').replace(/\b(boulevard)\b/g, 'blvd').replace(/\b(court)\b/g, 'ct').replace(/\b(place)\b/g, 'pl')
  .replace(/\b(north)\b/g, 'n').replace(/\b(south)\b/g, 's').replace(/\b(east)\b/g, 'e').replace(/\b(west)\b/g, 'w')
  .replace(/\bmorrisville\b.*$/, '').replace(/\s+/g, ' ').trim();
function search(q) {
  const n = norm(q); if (!n) return [];
  const exact = [], pre = [], loose = [];
  const words = n.split(' ');
  for (const a of ADDR) {
    const k = norm(a[0]);
    if (k === n) exact.push(a); else if (k.startsWith(n)) pre.push(a);
    else if (words.every(w => k.split(' ').some(x => x.startsWith(w)))) loose.push(a);
  }
  return exact.concat(pre, loose).slice(0, 8);
}
function inRing(pt, ring) {
  let ins = false; const [x, y] = pt;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) ins = !ins;
  }
  return ins;
}
async function parcelAt(ll) {
  const P = await parcelsReady(), pt = [ll.lng, ll.lat];
  for (let i = 0; i < P.length; i++) { const r = P[i][0]; if (r && inRing(pt, r)) return i; }
  return -1;
}
function nearestAddr(lat, lng, maxM = 80) {
  let best = null, bd = 1e9; const kx = Math.cos(lat * Math.PI / 180);
  for (const a of ADDR) { const dx = (a[2] - lng) * kx, dy = a[1] - lat, d = dx * dx + dy * dy; if (d < bd) { bd = d; best = a; } }
  return best && Math.sqrt(bd) * 111320 <= maxM ? best : null;
}
const streetOf = a => a ? a[0].replace(/^\d+\S*\s+/, '') : '';
// smooth a jagged grid path for display (Chaikin)
function smooth(pts, n = 2) {
  for (let k = 0; k < n; k++) {
    if (pts.length < 3) break; const o = [pts[0]];
    for (let i = 0; i < pts.length - 1; i++) { const [a, b] = [pts[i], pts[i + 1]];
      o.push([.75 * a[0] + .25 * b[0], .75 * a[1] + .25 * b[1]], [.25 * a[0] + .75 * b[0], .25 * a[1] + .75 * b[1]]); }
    o.push(pts[pts.length - 1]); pts = o;
  }
  return pts;
}

async function runTrace(ll, opts = {}) {
  if (!BOUNDS.contains(ll)) { show(`<h3>That's outside Morrisville</h3><p>This map covers Morrisville Borough. Pan back toward the river and try again.</p>`); return; }
  show('<p class="result-empty">Tracing…</p>');
  await Promise.all([gridReady, addrReady]);
  // which property is this?
  let pIdx = opts.parcel ?? -1, label = opts.label || '';
  await parcelsReady();
  if (pIdx < 0) pIdx = await parcelAt(ll);
  if (!label && pIdx >= 0) { const a = ADDR.find(x => x[3] === pIdx); if (a) label = a[0]; }
  const [r, c] = toCell(ll);
  if (r < 0 || c < 0 || r >= G.h || c >= G.w || !G.dir[r * G.w + c] && !G.riv[r * G.w + c]) { show('<p class="result-empty">No elevation data here. Try a spot on land.</p>'); return; }
  if (G.riv[r * G.w + c]) { show(`<h3>That's ${['', 'the river', 'the canal', 'a pond'][G.riv[r * G.w + c]]}</h3><p>Tap a rooftop or yard on land.</p>`); return; }
  const t = trace(r, c), up = upslope(r, c);
  const raw = t.path.filter((_, i) => i % 2 === 0 || i === t.path.length - 1).map(p => toLL(p[0], p[1]));
  raw[0] = [ll.lat, ll.lng];
  const lls = smooth(raw);
  useSatellite();
  traceLayer.clearLayers(); flowLayer && flowLayer.setStyle({ opacity: .35 });
  if (pIdx >= 0 && PARCELS) L.polygon(PARCELS[pIdx].map(rg => rg.map(([x, y]) => [y, x])), { color: '#f2c14e', weight: 3, fillColor: '#f2c14e', fillOpacity: .18, interactive: false }).addTo(traceLayer);
  L.polyline(lls, { color: '#fff', weight: 10, opacity: .9, lineCap: 'round', lineJoin: 'round', interactive: false }).addTo(traceLayer);
  L.polyline(lls, { color: '#b33a2b', weight: 5, className: 'trace-line', lineCap: 'round', lineJoin: 'round', interactive: false }).addTo(traceLayer);
  const endLL = lls[lls.length - 1];
  L.marker(ll, { icon: pinIcon, keyboard: false, interactive: false }).addTo(traceLayer)
    .bindTooltip(label ? esc(label) : 'Start', { permanent: true, direction: 'top', offset: [0, -10], className: 'tip-start' });
  L.marker(endLL, { icon: endIcon, keyboard: false, interactive: false }).addTo(traceLayer);
  map.fitBounds(L.latLngBounds(lls).pad(.2), { maxZoom: 18, paddingTopLeft: [0, 60] });
  const startLow = !!G.low[r * G.w + c];
  const where = streetOf(nearestAddr(endLL[0], endLL[1], 120));
  const near = where ? ` near <b>${esc(where)}</b>` : '';
  let head, body, tip;
  if (startLow) {
    head = 'This spot is a low spot';
    body = `Surface water from <b>${up.acres < 1 ? 'the surrounding yards' : (up.capped ? 'a large area' : Math.round(up.acres) + ' acres')}</b> uphill drains toward here, and lidar shows nowhere for it to go on the surface but a pipe or a pump.`;
    tip = 'Low spots flood first. Test your sump pump, keep valuables off the basement floor, ask a plumber about a backwater valve, and consider flood insurance even outside FEMA zones.';
  } else if (t.end === 'pool') {
    head = `Rain here runs ${fmtFt(t.dist)} downhill, then collects`;
    body = `It ends in a low spot${near} that can fill about <b>${t.poolIn >= 24 ? (t.poolIn / 12).toFixed(1) + ' feet' : t.poolIn + ' inches'}</b> deep before spilling over. That spot relies on a storm drain to empty.`;
    tip = 'Keep that drain clear of leaves before storms, and keep your own downspouts on your lawn so less of your roof water joins the pile-up.';
  } else if (t.end === 'canal' || t.end === 'pond') {
    const nm = t.end === 'pond' ? 'a pond' : (endLL[1] < -74.765 ? 'the Delaware Canal' : 'the canal');
    head = `Rain here runs ${fmtFt(t.dist)} to ${nm}`;
    body = `Over the ground it reaches ${nm}${near}. In real storms much of it travels there through storm pipes.`;
    tip = t.end === 'canal' ? 'The canal can\'t drain to the river when the Delaware is high, so behind the levee every gallon counts. Extend your downspouts onto grass and keep the curb drain clear.' : 'Extend your downspouts onto grass so more of it soaks in before it ever reaches the street.';
  } else if (t.end === 'river') {
    head = `Rain here runs ${fmtFt(t.dist)} to the river`;
    body = `Over the ground it reaches the Delaware${near}. In real storms most of it travels in pipes — and behind the levee, through gates and pumps.`;
    tip = 'Every gallon your yard soaks in is one the pipes and pumps don\'t have to move. Extend your downspouts onto grass.';
  } else if (t.end === 'flat') {
    head = `Rain here runs ${fmtFt(t.dist)} downhill, then spreads out`;
    body = `It reaches a flat, low area${near} where surface water has no clear way downhill and depends on storm drains.`;
    tip = 'Flat areas flood when inlets clog. Keep the drain at your curb clear, and extend your downspouts onto grass.';
  } else {
    head = `Rain here runs ${fmtFt(t.dist)} downhill`;
    body = `It leaves the mapped area${near}.`;
    tip = 'Extend your downspouts onto grass so more of it soaks in before it ever reaches the street.';
  }
  const thru = !startLow && up.acres >= 1 ? `<p>About <b>${up.capped ? 'a large area' : Math.round(up.acres) + ' acres'}</b> of ground also drains through this spot on its way down.</p>` : '';
  const where0 = label ? `<p class="addr">${esc(label)}</p>` : '';
  const fix = label ? `<p class="fine">Location from Bucks County address points. Pin in the wrong place? Tap your actual roof on the map.</p>` : '';
  show(`${where0}<h3>${head}</h3><p>${body}</p>${thru}<p class="tip">${tip}</p>${fix}`);
}
function show(h) { $('#result').innerHTML = h; }
function esc(s) { return String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch]); }

map.on('click', e => runTrace(e.latlng));

/* ---------- address box with suggestions ---------- */
const box = $('#addr'), sug = $('#sug');
let hits = [], act = -1;
function renderSug() {
  sug.innerHTML = hits.map((a, i) => `<li role="option" id="s${i}" aria-selected="${i === act}" data-i="${i}">${esc(a[0])}</li>`).join('');
  sug.hidden = !hits.length; box.setAttribute('aria-expanded', hits.length ? 'true' : 'false');
  if (act >= 0) box.setAttribute('aria-activedescendant', 's' + act); else box.removeAttribute('aria-activedescendant');
}
function pick(a) {
  box.value = a[0]; hits = []; renderSug(); box.blur();
  runTrace(L.latLng(a[1], a[2]), { parcel: a[3], label: a[0] });
}
box.addEventListener('input', async () => { await addrReady; hits = box.value.trim().length >= 2 ? search(box.value) : []; act = -1; renderSug(); });
box.addEventListener('keydown', e => {
  if (!hits.length) return;
  if (e.key === 'ArrowDown') { act = (act + 1) % hits.length; renderSug(); e.preventDefault(); }
  else if (e.key === 'ArrowUp') { act = (act - 1 + hits.length) % hits.length; renderSug(); e.preventDefault(); }
  else if (e.key === 'Escape') { hits = []; renderSug(); }
});
sug.addEventListener('mousedown', e => { const li = e.target.closest('li'); if (li) { e.preventDefault(); pick(hits[+li.dataset.i]); } });
box.addEventListener('blur', () => setTimeout(() => { hits = []; renderSug(); }, 150));
$('#find').addEventListener('submit', async e => {
  e.preventDefault(); await addrReady;
  const q = box.value.trim(); if (!q) return;
  const h = act >= 0 && hits[act] ? [hits[act]] : search(q);
  if (h.length) return pick(h[0]);
  show('<h3>Address not found</h3><p>We search Bucks County\'s official address list for Morrisville Borough. Try the house number and street, like "431 Osborne Ave", or tap your home on the map.</p>');
});
$('#locate').addEventListener('click', () => {
  if (!navigator.geolocation) return show('<p>Location isn\'t available on this device. Tap the map instead.</p>');
  navigator.geolocation.getCurrentPosition(p => runTrace(L.latLng(p.coords.latitude, p.coords.longitude)),
    () => show('<p>We couldn\'t get your location. Tap your home on the map instead.</p>'), { enableHighAccuracy: true, timeout: 10000 });
});

/* ---------- checklist ---------- */
const LIST = [
  ['Roof & gutters', [['g1', 'Gutters cleaned out this season'], ['g2', 'Every downspout runs freely (tested with a hose)']]],
  ['Around the house', [['d1', 'Every downspout ends at least 4 feet from the wall, onto grass or garden'], ['d2', 'Ground slopes away from the foundation'], ['d3', 'The storm drain at my curb is clear of leaves']]],
  ['Basement', [['b1', 'Sump pump tested with a bucket of water'], ['b2', 'Sump discharges outside, away from the house, not into a sewer drain'], ['b3', 'Battery backup or water alarm in place'], ['b4', 'Cracks sealed; dehumidifier keeping it dry'], ['b5', 'Valuables and papers off the floor']]],
  ['Ready for the big one', [['r1', 'Signed up for ReadyBucks alerts'], ['r2', 'Checked my flood risk and whether flood insurance makes sense']]]
];
const total = LIST.reduce((n, g) => n + g[1].length, 0);
const done = store.get('rr-list', {});
$('#list').innerHTML = LIST.map(([g, items]) => `<fieldset><legend>${g}</legend>${items.map(([id, t]) =>
  `<label><input type="checkbox" name="${id}" ${done[id] ? 'checked' : ''}><span>${t}</span></label>`).join('')}</fieldset>`).join('');
function score() {
  const n = Object.values(done).filter(Boolean).length;
  $('#bar').style.width = (100 * n / total) + '%';
  $('#scoreTxt').textContent = n === total ? `All ${total} done. Thank you, neighbor.` : `${n} of ${total} done`;
}
$('#list').addEventListener('change', e => { done[e.target.name] = e.target.checked; store.set('rr-list', done); score(); });
$('#resetList').addEventListener('click', () => { for (const k in done) delete done[k]; store.set('rr-list', done); $('#list').querySelectorAll('input').forEach(i => i.checked = false); score(); });
$('#printList').addEventListener('click', () => window.print());
score();

/* ---------- credits ---------- */
fetch('img/credits.json').then(r => r.json()).then(cs => {
  $('#credits').innerHTML = cs.map(c => `<li>${esc(c.title)} — ${esc(c.author || 'unknown')}, <a href="${c.licurl || c.source}" rel="noopener">${esc(c.license)}</a>, via <a href="${c.source}" rel="noopener">Wikimedia Commons</a>.</li>`).join('');
}).catch(() => {});

/* flow-line color follows the basemap */
map.on('baselayerchange', e => flowLayer && flowLayer.setStyle({ color: e.name === 'Satellite' ? '#7fd3f0' : '#1c5a73' }));

/* ---------- symptom triage ---------- */
const GTITLE = {};
document.querySelectorAll('.guide').forEach(g => { GTITLE[g.id.slice(4)] = g.querySelector('h3').textContent; });
document.querySelectorAll('.sym button').forEach(b => b.addEventListener('click', () => {
  const on = b.getAttribute('aria-pressed') !== 'true';
  document.querySelectorAll('.sym button').forEach(x => x.setAttribute('aria-pressed', 'false'));
  document.querySelectorAll('.guide, .gindex a').forEach(x => x.classList.remove('rec'));
  const plan = $('#plan');
  if (!on) { plan.hidden = true; return; }
  b.setAttribute('aria-pressed', 'true');
  const ids = b.dataset.fix.split(' ');
  ids.forEach(id => { $('#fix-' + id).classList.add('rec'); document.querySelector(`.gindex a[data-open="${id}"]`).classList.add('rec'); });
  plan.innerHTML = `<p>Do these in order:</p><ol>${ids.map(id => `<li><a href="#fix-${id}">${esc(GTITLE[id])}</a></li>`).join('')}</ol>`;
  plan.hidden = false;
}));

/* ---------- "I did this" ties into the checklist ---------- */
function syncDone() {
  document.querySelectorAll('[data-done]').forEach(i => { i.checked = !!done[i.dataset.done]; });
  document.querySelectorAll('#list input').forEach(i => { i.checked = !!done[i.name]; });
  score();
}
document.querySelectorAll('[data-done]').forEach(i => i.addEventListener('change', () => { done[i.dataset.done] = i.checked; store.set('rr-list', done); syncDone(); }));
$('#list').addEventListener('change', syncDone);
syncDone();
