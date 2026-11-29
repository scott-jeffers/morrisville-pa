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
const base = { 'Streets': esri('Canvas/World_Light_Gray_Base'), 'Satellite': esri('World_Imagery', { maxNativeZoom: 19 }) };
const labels = esri('Canvas/World_Light_Gray_Reference', { pane: 'shadowPane' });
base.Streets.addTo(map); labels.addTo(map);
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
fetch('data/flow.geojson').then(r => r.json()).then(g => {
  L.geoJSON(g, { interactive: false, style: f => ({ color: '#1c5a73', weight: flowW(f.properties.ac), opacity: .7, lineCap: 'round' }) }).addTo(map);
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

async function reverseName(ll) {
  try {
    const u = `https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=17&lat=${ll[0]}&lon=${ll[1]}`;
    const j = await (await fetch(u, { headers: { 'Accept-Language': 'en' } })).json();
    const a = j.address || {}; return a.road || a.water || a.park || j.name || '';
  } catch (e) { return ''; }
}

async function runTrace(ll, label) {
  if (!BOUNDS.contains(ll)) { show(`<h3>That's outside Morrisville</h3><p>This map covers Morrisville Borough. Pan back toward the river and try again.</p>`); return; }
  show('<p class="result-empty">Tracing…</p>');
  await gridReady;
  const [r, c] = toCell(ll);
  if (r < 0 || c < 0 || r >= G.h || c >= G.w || !G.dir[r * G.w + c] && !G.riv[r * G.w + c]) { show('<p class="result-empty">No elevation data here. Try a spot on land.</p>'); return; }
  if (G.riv[r * G.w + c]) { show(`<h3>That's ${['', 'the river', 'the canal', 'a pond'][G.riv[r * G.w + c]]}</h3><p>Tap a rooftop or yard on land.</p>`); return; }
  const t = trace(r, c), up = upslope(r, c);
  const lls = t.path.filter((_, i) => i % 3 === 0 || i === t.path.length - 1).map(p => toLL(p[0], p[1]));
  traceLayer.clearLayers();
  L.polyline(lls, { color: '#fff', weight: 9, opacity: .85, lineCap: 'round' }).addTo(traceLayer);
  L.polyline(lls, { color: '#b33a2b', weight: 4.5, className: 'trace-line', lineCap: 'round' }).addTo(traceLayer);
  L.marker(ll, { icon: pinIcon, keyboard: false }).addTo(traceLayer);
  const endLL = lls[lls.length - 1]; L.marker(endLL, { icon: endIcon, keyboard: false }).addTo(traceLayer);
  map.fitBounds(L.latLngBounds(lls).pad(.25), { maxZoom: 18 });
  const startLow = !!G.low[r * G.w + c];
  const where = await reverseName(endLL);
  const near = where ? ` near <b>${esc(where)}</b>` : '';
  let head, body, tip;
  if (startLow) {
    head = 'This spot is a low spot';
    body = `Surface water from <b>${up.acres < 1 ? 'the surrounding yards' : (up.capped ? 'a large area' : Math.round(up.acres) + ' acres')}</b> uphill drains toward here, and lidar shows nowhere for it to go on the surface but a pipe or a pump.`;
    tip = 'Low spots flood first. Test your sump pump, keep valuables off the basement floor, ask a plumber about a backwater valve, and consider flood insurance even outside FEMA zones.';
  } else if (t.end === 'pool') {
    head = `Your rain runs ${fmtFt(t.dist)} downhill, then collects`;
    body = `It ends in a low spot${near} that can fill about <b>${t.poolIn >= 24 ? (t.poolIn / 12).toFixed(1) + ' feet' : t.poolIn + ' inches'}</b> deep before spilling over. That spot relies on a storm drain to empty.`;
    tip = 'Keep that drain clear of leaves before storms, and keep your own downspouts on your lawn so less of your roof water joins the pile-up.';
  } else if (t.end === 'canal' || t.end === 'pond') {
    const nm = t.end === 'pond' ? 'a pond' : (endLL[1] < -74.765 ? 'the Delaware Canal' : 'the canal');
    head = `Your rain runs ${fmtFt(t.dist)} to ${nm}`;
    body = `Over the ground it reaches ${nm}${near}. In real storms much of it travels there through storm pipes.`;
    tip = t.end === 'canal' ? 'The canal can\'t drain to the river when the Delaware is high, so behind the levee every gallon counts. Extend your downspouts onto grass and keep the curb drain clear.' : 'Extend your downspouts onto grass so more of it soaks in before it ever reaches the street.';
  } else if (t.end === 'river') {
    head = `Your rain runs ${fmtFt(t.dist)} to the river`;
    body = `Over the ground it reaches the Delaware${near}. In real storms most of it travels in pipes — and behind the levee, through gates and pumps.`;
    tip = 'Every gallon your yard soaks in is one the pipes and pumps don\'t have to move. Extend your downspouts onto grass.';
  } else if (t.end === 'flat') {
    head = `Your rain runs ${fmtFt(t.dist)} downhill, then spreads out`;
    body = `It reaches a flat, low area${near} where surface water has no clear way downhill and depends on storm drains.`;
    tip = 'Flat areas flood when inlets clog. Keep the drain at your curb clear, and extend your downspouts onto grass.';
  } else {
    head = `Your rain runs ${fmtFt(t.dist)} downhill`;
    body = `It leaves the mapped area${near}.`;
    tip = 'Extend your downspouts onto grass so more of it soaks in before it ever reaches the street.';
  }
  const thru = !startLow && up.acres >= 1 ? `<p>About <b>${up.capped ? 'a large area' : Math.round(up.acres) + ' acres'}</b> of ground also drains through this spot on its way down.</p>` : '';
  show(`<h3>${head}</h3><p>${body}</p>${thru}<p class="tip">${tip}</p>`);
  store.set('rr-last', [ll.lat, ll.lng]);
}
function show(h) { $('#result').innerHTML = h; }
function esc(s) { return String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[ch]); }

map.on('click', e => runTrace(e.latlng));

$('#find').addEventListener('submit', async e => {
  e.preventDefault();
  const q = $('#addr').value.trim(); if (!q) return;
  show('<p class="result-empty">Looking up that address…</p>');
  try {
    const u = `https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&bounded=1&viewbox=-74.812,40.226,-74.752,40.190&q=${encodeURIComponent(q + ', Morrisville, Pennsylvania')}`;
    const j = await (await fetch(u, { headers: { 'Accept-Language': 'en' } })).json();
    if (!j.length) { show('<h3>Address not found</h3><p>Try just the house number and street, like "35 Union St", or tap your home on the map.</p>'); return; }
    runTrace(L.latLng(+j[0].lat, +j[0].lon));
  } catch (err) { show('<h3>Address search is unavailable</h3><p>Tap your home on the map instead.</p>'); }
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
