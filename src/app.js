(() => {
'use strict';

// ---------------------------------------------------------------- basics
const D = JSON.parse(document.getElementById('data').textContent);
const NS = 'http://www.w3.org/2000/svg';
const root = document.documentElement;
const $ = (q, r = document) => r.querySelector(q);
const $$ = (q, r = document) => [...r.querySelectorAll(q)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
const wide = matchMedia('(min-width: 1040px)');
const store = {
  get(k) { try { return localStorage.getItem('mj.' + k); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem('mj.' + k, v); } catch (e) { /* private mode: nothing to keep */ } },
};

function build(node, attrs, kids) {
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) node.addEventListener(k.slice(2), v);
    else if (k === 'text') node.textContent = v;
    else node.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) node.append(kid.nodeType ? kid : String(kid));
  return node;
}
const h = (tag, attrs, ...kids) => build(document.createElement(tag), attrs, kids);
const s = (tag, attrs, ...kids) => build(document.createElementNS(NS, tag), attrs, kids);
const icon = (name, cls = '') => s('svg', { class: 'i ' + cls, 'aria-hidden': 'true' }, s('use', { href: '#i-' + name }));
const btn = (attrs, ...kids) => h('button', { type: 'button', ...attrs }, kids);

// ROUND as the spreadsheet computes it, so the page formats exactly what the build compared.
const xl = (x, p = 0) => { const m = 10 ** p; return x < 0 ? -Math.round(-x * m) / m : Math.round(x * m) / m; };
const minus = (t) => t.replace('-', '−'); // a true minus sign
const nf = (x, p = 0) => minus((xl(x, p) || 0).toLocaleString('en-US', { minimumFractionDigits: p, maximumFractionDigits: p }));
const raw = (v) => typeof v === 'number' ? minus(v.toLocaleString('en-US', { maximumFractionDigits: 6 })) : String(v);
const clamp = (v, a, b) => Math.min(Math.max(v, a), b);
const ease = (u) => u < .5 ? 2 * u * u : 1 - (2 - 2 * u) ** 2 / 2;

const idx = (list) => Object.fromEntries(list.map((x) => [x.id, x]));
const P = idx(D.places), PH = idx(D.phases), FE = idx(D.festivals), DF = idx(D.differences), CI = idx(D.citations), AS = idx(D.assumptions);
const stops = D.stops, legs = D.legs, N = stops.length;
const GOS = ['matthew', 'mark', 'luke', 'john'];
const GN = { matthew: 'Matthew', mark: 'Mark', luke: 'Luke', john: 'John' };
const GA = { matthew: 'Mt', mark: 'Mk', luke: 'Lk', john: 'Jn' };
const CULTURES = ['Jewish', 'Samaritan', 'Gentile', 'Mixed'];
const stopIx = Object.fromEntries(stops.map((x, i) => [x.id, i]));
stops.forEach((x, i) => { x.i = i; x.place = P[x.place_id]; x.leg = null; x.count = GOS.filter((g) => x.coverage[g]).length; });
legs.forEach((l, i) => { l.i = i; l.to = stopIx[l.to_stop_id]; l.from = stopIx[l.from_stop_id]; stops[l.to].leg = l; });
const phaseStart = D.phases.map((ph) => stops.findIndex((x) => x.phase_id === ph.id));
const yearText = (x) => x.year ? `${x.season}, year ${x.year}` : `${x.season}, before the first Passover`;

// ---------------------------------------------------------------- the workbook
const names = D.workbook.names, cols = D.workbook.columns, labels = D.workbook.labels, sheets = D.workbook.sheets;
const CHECKS = new Map(D.workbook.checks.map(([sheet, a, v]) => [sheet + '!' + a, v]));
const V = {
  hf: null, walk: AS.walk_mph.value, boat: AS.boat_mph.value,
  totals: { ...D.totals }, hours: legs.map((l) => l.hours), cumHours: legs.map((l) => l.cum_hours),
  phases: D.by_phase.map((p) => ({ ...p })),
};
const audit = { ready: false, cells: CHECKS.size, mismatches: null, ms: null, version: null, error: null };
const splitRef = (ref) => { const m = /^(\w+)!([A-Z]+)(\d+)$/.exec(ref); return { sheet: m[1], col: m[2], row: +m[3] }; };
const colIndex = (letters) => [...letters].reduce((n, c) => n * 26 + c.charCodeAt(0) - 64, 0) - 1;
const addr = (ref) => V.hf.simpleCellAddressFromString(ref, 0);
function val(ref) {
  if (V.hf) return V.hf.getCellValue(addr(ref));
  const { sheet, col, row } = splitRef(ref), cell = sheets[sheet][row - 1][colIndex(col)];
  return typeof cell === 'string' && cell[0] === '=' ? CHECKS.get(ref) : cell;
}
function refresh() {
  for (const k of Object.keys(V.totals)) V.totals[k] = val(names[k]);
  const L = cols.Legs, n = legs.length, hf = V.hf;
  const column = (key) => hf.getRangeValues(hf.simpleCellRangeFromString(`Legs!${L[key]}2:${L[key]}${n + 1}`, 0)).map((r) => r[0]);
  V.hours = column('hours'); V.cumHours = column('cum_hours');
  V.phases.forEach((p, i) => { for (const k of Object.keys(cols.PhaseTotals)) if (k !== 'phase') p[k] = val(`PhaseTotals!${cols.PhaseTotals[k]}${i + 2}`); });
}
function bootEngine() {
  const t0 = performance.now();
  try {
    const tag = document.createElement('script');
    tag.textContent = document.getElementById('hf-src').textContent;
    document.head.append(tag);
    V.hf = window.HyperFormula.buildFromSheets(sheets, { licenseKey: 'gpl-v3' });
    audit.version = window.HyperFormula.version;
    audit.mismatches = [];
    for (const [ref, expected] of CHECKS) { const got = val(ref); if (got !== expected) audit.mismatches.push({ cell: ref, pandas: expected, hyperformula: String(got) }); }
    refresh();
  } catch (e) { audit.error = String(e && e.message || e); V.hf = null; }
  audit.ms = Math.round(performance.now() - t0); audit.ready = true;
  $$('input[data-assumption]').forEach((el) => { el.disabled = !V.hf; });
  renderVerify(); refreshBound();
}
function setAssumption(id, value) {
  if (!V.hf) return;
  value = Math.round(value * 100) / 100;
  V[id === 'walk_mph' ? 'walk' : 'boat'] = value;
  V.hf.setCellContents(addr(names[id]), value);
  refresh();
  $$(`input[data-assumption="${id}"]`).forEach((el) => { el.value = value; el.previousElementSibling.lastChild.textContent = `${value.toFixed(2)} ${AS[id].unit}`; });
  refreshBound(); paint(); renderTravel(); paintMatch();
}
const atDefault = () => V.walk === AS.walk_mph.value && V.boat === AS.boat_mph.value;
// What Pandas computed for this cell at the pace now set, when its grid covers it.
function pandas(ref) {
  if (atDefault()) return CHECKS.has(ref) ? { value: CHECKS.get(ref), at: null } : null;
  const one = V.boat === AS.boat_mph.value ? 'walk_mph' : V.walk === AS.walk_mph.value ? 'boat_mph' : null;
  if (!one) return null;
  const grid = D.sensitivity[one], v = one === 'walk_mph' ? V.walk : V.boat, i = grid.values.indexOf(v);
  if (i < 0) return null;
  const at = `${v.toFixed(2)} ${AS[one].unit}`, { sheet, col, row } = splitRef(ref);
  for (const k of ['walk_hours', 'boat_hours', 'total_hours', 'travel_days']) if (names[k] === ref) return { value: grid[k][i], at };
  if (sheet === 'Legs' && col === cols.Legs.hours) return { value: grid.leg_hours[i][row - 2], at };
  return null;
}

// A figure bound to a workbook cell: it follows the engine, and a tap opens its math.
const figText = (ref, p, suffix) => { const v = val(ref); return typeof v === 'number' ? nf(v, p) + suffix : String(v); };
const fig = (ref, p = 0, suffix = '') => h('span', { 'data-cell': ref, 'data-p': p, 'data-s': suffix, text: figText(ref, p, suffix) });
const figBtn = (ref, p = 0, suffix = '', label = '') => btn({ class: 'fig', 'data-cell': ref, 'data-p': p, 'data-s': suffix, 'aria-label': label ? `${label}: ${figText(ref, p, suffix)}. Show the math.` : null, onclick: (e) => { e.stopPropagation(); inspect(ref); } }, figText(ref, p, suffix));
function refreshBound() { for (const el of $$('[data-cell]')) el.textContent = figText(el.dataset.cell, +el.dataset.p, el.dataset.s); }

// ---------------------------------------------------------------- map geometry (hand-drawn, approximate)
const LAT0 = 32.5, LON0 = 35.3, MLAT = 69.0, MLON = 69.172 * Math.cos(LAT0 * Math.PI / 180);
const xy = (lat, lon) => [(lon - LON0) * MLON, (LAT0 - lat) * MLAT]; // world units are miles
const XY = (p) => xy(p.lat, p.lon);
const ll = (pairs) => pairs.map(([a, b]) => xy(a, b));
const pt = (p) => +p[0].toFixed(3) + ' ' + +p[1].toFixed(3);
function catmull(pts) { // passes through every point
  const at = (i) => pts[clamp(i, 0, pts.length - 1)];
  let d = 'M' + pt(pts[0]);
  for (let i = 0; i < pts.length - 1; i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), e = at(i + 2);
    d += 'C' + pt([b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6]) + ' ' + pt([c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6]) + ' ' + pt(c);
  }
  return d;
}
function bspline(pts) { // closed; stays inside the polygon's corners, so shore towns stay dry
  const n = pts.length, mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
  let d = 'M' + pt(mid(pts[n - 1], pts[0]));
  for (let i = 0; i < n; i++) d += 'Q' + pt(pts[i]) + ' ' + pt(mid(pts[i], pts[(i + 1) % n]));
  return d + 'Z';
}
const COAST = [[34.6, 35.97], [34.45, 35.82], [34.3, 35.68], [34.12, 35.64], [33.95, 35.55], [33.8, 35.47], [33.68, 35.42], [33.563, 35.368], [33.5, 35.33], [33.455, 35.29], [33.38, 35.25], [33.33, 35.22], [33.283, 35.205], [33.272, 35.19], [33.262, 35.207], [33.2, 35.19], [33.14, 35.16], [33.094, 35.103], [33.05, 35.1], [32.98, 35.08], [32.928, 35.066], [32.9, 35.075], [32.86, 35.075], [32.83, 35.055], [32.82, 35.02], [32.83, 34.985], [32.835, 34.955], [32.8, 34.955], [32.7, 34.94], [32.615, 34.915], [32.5, 34.89], [32.4, 34.865], [32.33, 34.85], [32.2, 34.81], [32.1, 34.775], [32.055, 34.75], [31.95, 34.7], [31.8, 34.64], [31.67, 34.555], [31.52, 34.43], [31.32, 34.24], [31.22, 34.08], [31.16, 33.92], [31.13, 33.78], [31.1, 33.4]];
const LAKE = [[32.888, 35.617], [32.879, 35.575], [32.872, 35.549], [32.848, 35.527], [32.825, 35.518], [32.79, 35.543], [32.766, 35.55], [32.718, 35.572], [32.711, 35.571], [32.703, 35.585], [32.707, 35.603], [32.727, 35.622], [32.76, 35.636], [32.783, 35.637], [32.8, 35.642], [32.826, 35.645], [32.84, 35.648], [32.855, 35.647], [32.868, 35.64], [32.88, 35.628]];
const DEAD = [[31.765, 35.515], [31.76, 35.5], [31.72, 35.47], [31.66, 35.445], [31.6, 35.42], [31.52, 35.4], [31.46, 35.395], [31.38, 35.385], [31.3, 35.375], [31.1, 35.37], [31.1, 35.5], [31.3, 35.545], [31.4, 35.565], [31.5, 35.575], [31.6, 35.58], [31.7, 35.575], [31.74, 35.565], [31.765, 35.55]];
const HULEH = [[33.1, 35.6], [33.105, 35.625], [33.08, 35.64], [33.05, 35.635], [33.035, 35.615], [33.05, 35.595], [33.08, 35.59]];
const JORDAN = [[32.711, 35.571], [32.68, 35.578], [32.65, 35.57], [32.61, 35.575], [32.57, 35.565], [32.53, 35.575], [32.5, 35.57], [32.45, 35.575], [32.4, 35.56], [32.35, 35.565], [32.3, 35.555], [32.25, 35.565], [32.2, 35.55], [32.15, 35.545], [32.1, 35.535], [32.05, 35.54], [32, 35.53], [31.95, 35.54], [31.9, 35.535], [31.86, 35.545], [31.8375, 35.5455], [31.8, 35.55], [31.765, 35.55]];
const UPPER = [[33.248, 35.652], [33.2, 35.63], [33.13, 35.62], [33.1, 35.612]];
const UPPER2 = [[33.035, 35.615], [33, 35.625], [32.95, 35.63], [32.91, 35.622], [32.888, 35.617]];
const BANIAS = [[33.248, 35.694], [33.22, 35.66], [33.2, 35.63]];
const KIDRON = [[31.79, 35.237], [31.784, 35.2385], [31.779, 35.2392], [31.774, 35.2385], [31.768, 35.2365], [31.76, 35.238]];
const TEMPLE = [[31.7806, 35.2336], [31.7811, 35.2366], [31.7755, 35.2372], [31.7751, 35.2346]];
const ZONES = [
  ['jewish', [[33.1, 35.25], [33.12, 35.45], [33.05, 35.6], [32.9, 35.62], [32.72, 35.57], [32.62, 35.56], [32.56, 35.45], [32.55, 35.3], [32.62, 35.18], [32.8, 35.15], [32.98, 35.18]]],
  ['samaritan', [[32.5, 35.2], [32.47, 35.33], [32.42, 35.45], [32.25, 35.47], [32.08, 35.42], [32.02, 35.25], [32.05, 35.05], [32.25, 35], [32.42, 35.05]]],
  ['jewish', [[32, 35.02], [32.02, 35.25], [32.06, 35.42], [32, 35.53], [31.85, 35.54], [31.77, 35.52], [31.7, 35.46], [31.55, 35.4], [31.35, 35.37], [31.2, 35.3], [31.2, 34.85], [31.5, 34.75], [31.8, 34.8]]],
  ['jewish', [[32.42, 35.6], [32.4, 35.75], [32.15, 35.8], [31.85, 35.82], [31.6, 35.78], [31.5, 35.68], [31.55, 35.6], [31.77, 35.56], [31.84, 35.548], [32, 35.54], [32.2, 35.57]]],
  ['gentile', [[32.885, 35.66], [32.9, 35.9], [32.7, 36.05], [32.3, 36.05], [32.18, 35.9], [32.4, 35.78], [32.44, 35.6], [32.47, 35.52], [32.52, 35.47], [32.56, 35.52], [32.62, 35.6], [32.72, 35.63], [32.8, 35.642], [32.86, 35.65]]],
  ['gentile', [[33.75, 35.4], [33.72, 35.62], [33.45, 35.5], [33.25, 35.42], [33.1, 35.28], [32.95, 35.2], [32.8, 35.13], [32.72, 35.02], [32.8, 34.93], [33, 35.02], [33.25, 35.12], [33.5, 35.28]]],
  ['mixed', [[33.42, 35.62], [33.45, 36.05], [32.95, 36.05], [32.9, 35.68], [32.89, 35.63], [33.05, 35.64], [33.25, 35.64]]],
];
const REFS = [['Tiberias', 32.79, 35.54], ['Sepphoris', 32.752, 35.279], ['Hippos', 32.779, 35.659], ['Gadara', 32.655, 35.678], ['Pella', 32.449, 35.615], ['Gerasa', 32.281, 35.891], ['Caesarea', 32.5, 34.892], ['Joppa', 32.053, 34.75], ['Ptolemais', 32.921, 35.068], ['Machaerus', 31.567, 35.624], ['Bethlehem', 31.705, 35.207],
  ['Sebaste', 32.276, 35.195], ['Hebron', 31.524, 35.11], ['Lydda', 31.951, 34.888], ['Ashkelon', 31.664, 34.546], ['Gamla', 32.903, 35.74]];
const REGIONS = [ // each name has a few spots to choose from; the one with the least road under it wins
  [['GALILEE'], [[33, 35.38], [33.1, 35.3], [32.94, 35.24], [32.63, 35.2]]],
  [['SAMARIA'], [[32.3, 35.15], [32.34, 35.08], [32.2, 35.12]]],
  [['JUDEA'], [[31.58, 35.06], [31.55, 35], [31.62, 34.92], [31.47, 35.05]]],
  [['PEREA'], [[32.02, 35.73], [31.78, 35.72], [32.12, 35.75]]],
  [['DECAPOLIS'], [[32.58, 35.9], [32.46, 35.93], [32.66, 35.95]]],
  [['PHOENICIA'], [[33.4, 35.47], [33.47, 35.56], [33.14, 35.3]]],
  [['TETRARCHY', 'OF PHILIP'], [[33.08, 35.88], [33, 35.95]]],
];
// Water names: [lines, spots, min zoom, max zoom, sides]. A side of c sits on the spot; the others sit beside it.
const WATERS = [
  [['The Great Sea'], [[32.95, 34.55], [32.45, 34.55]], 0, 0, ['c']],
  [['Sea of', 'Galilee'], [[32.765, 35.597], [32.8, 35.59], [32.745, 35.605], [32.835, 35.6], [32.815, 35.56], [32.78, 35.615], [32.855, 35.585]], 9, 0, ['c']],
  [['Sea of Galilee'], [[32.775, 35.645], [32.74, 35.632]], 0, 9, ['br', 'r', 'tr', 'b']],
  [['Dead Sea'], [[31.5, 35.49], [31.62, 35.49]], 9, 0, ['c']],
  [['Dead Sea'], [[31.55, 35.58], [31.62, 35.58], [31.7, 35.575]], 0, 9, ['r', 'br', 'tr']],
  [['Jordan River'], [[32.41, 35.565], [32.33, 35.56], [32.1, 35.535], [31.97, 35.535]], 0, 0, ['r', 'br', 'tr']],
  [['Kidron Valley'], [[31.7715, 35.2386], [31.766, 35.237]], 120, 0, ['r', 'br', 'tr']],
];
const NAMES = { cana: ['Cana'], perea_road: ['Perea road'], bethany_jordan: ['Bethany', 'beyond Jordan'], mount_beatitudes: ['Mount of', 'Beatitudes'], bethsaida_plain: ['Plain of', 'Bethsaida'], caiaphas: ['House of', 'Caiaphas'], decapolis_shore: ['Decapolis', 'shore'], caesarea_philippi: ['Caesarea', 'Philippi'], wilderness: ['Wilderness', 'of Judea'], judea_jordan: ['Judea by', 'the Jordan'], mount_olives: ['Mount', 'of Olives'] }; // map lettering; long names break in two
const MAJOR = ['jerusalem', 'capernaum', 'nazareth', 'sychar', 'jericho', 'tyre', 'sidon', 'caesarea_philippi', 'bethany_jordan', 'cana', 'nain', 'hermon', 'emmaus', 'ephraim', 'bethany', 'gergesa', 'magdala'];
const LEFT = new Set(['magdala', 'gennesaret', 'tabgha', 'capernaum', 'tyre', 'sidon', 'nazareth', 'cana', 'upper_room', 'praetorium', 'caiaphas', 'golgotha', 'emmaus', 'judea_jordan', 'jerusalem']);
const TOP = new Set(MAJOR.slice(0, 8));

legs.forEach((l) => {
  l.pts = [stops[l.from].place_id, ...l.segments.map((g) => g.to_place_id)].map((id) => XY(P[id]));
  l.cum = [0];
  for (let i = 1; i < l.pts.length; i++) l.cum.push(l.cum[i - 1] + Math.hypot(l.pts[i][0] - l.pts[i - 1][0], l.pts[i][1] - l.pts[i - 1][1]));
  l.len = l.cum[l.cum.length - 1];
  l.d = 'M' + l.pts.map(pt).join('L');
});
function along(l, f) {
  const t = f * l.len;
  let j = 1;
  while (j < l.cum.length - 1 && l.cum[j] < t) j++;
  const a = l.pts[j - 1], b = l.pts[j], u = (t - l.cum[j - 1]) / ((l.cum[j] - l.cum[j - 1]) || 1);
  return { x: a[0] + (b[0] - a[0]) * u, y: a[1] + (b[1] - a[1]) * u, ang: Math.atan2(b[1] - a[1], b[0] - a[0]), j };
}
const partial = (l, f) => { const q = along(l, f); return 'M' + [...l.pts.slice(0, q.j), [q.x, q.y]].map(pt).join('L'); };

const mapEl = $('#map'), svg = $('#svg'), geo = $('#geo'), hi = $('#hi'), hiFeast = $('#hi-feast'), me = $('#me');
let W = 0, H = 0, kAll = 3;
const cam = { cx: 0, cy: 0, k: 3 };
const view = { mode: 'all', pinned: false };
const pins = D.places.filter((p) => p.visited).map((p) => {
  const [x, y] = XY(p), here = stops.filter((q) => q.place_id === p.id);
  return { p, x, y, stops: here, score: (MAJOR.includes(p.id) ? 100 - MAJOR.indexOf(p.id) : 0) + here.length };
}).sort((a, b) => a.stops[0].i - b.stops[0].i);
const pinOf = Object.fromEntries(pins.map((pin) => [pin.p.id, pin]));
const labelItems = [];
const chevs = [];
// What the map shows. Each layer is a class on the SVG, and the names of a hidden layer take no room.
const LAYERS = [['roads', 'Roads'], ['names', 'Place names'], ['towns', 'Other towns of the day'], ['regions', 'Region names'], ['tint', 'Region tint'], ['tribes', 'Tribes of Israel']];
const layer = Object.fromEntries(LAYERS.map(([id]) => [id, id !== 'tribes']));
try { Object.assign(layer, JSON.parse(store.get('layers') || '{}')); } catch (e) { /* a stored value from an older page: keep the defaults */ }
const LAYER_OF = { place: () => layer.names, ref: () => layer.towns, region: () => layer.regions && !layer.tribes, water: () => layer.regions, tribe: () => layer.tribes, border: () => layer.tribes };
// The tribes of Joshua 13 to 19 and the land of Numbers 34. Neighbors take different tints; the name, not the tint, says which tribe it is.
const TERR = idx(D.territories), LAND = D.territories.find((t) => t.kind === 'Land'), TRIBES = D.territories.filter((t) => t.kind === 'Tribe');
const HUE = { asher: 0, naphtali: 1, zebulun: 2, issachar: 0, manasseh: 3, ephraim: 1, benjamin: 2, dan: 0, judah: 1, simeon: 2, reuben: 0, gad: 4 };
const ringD = (r) => 'M' + ll(r).map(pt).join('L') + 'Z';
let ctrlBoxes = [];

function shape(culture) {
  if (culture === 'Samaritan') return [s('path', { class: 'shape', d: 'M0-6.6L6.6 0 0 6.6-6.6 0Z' })];
  if (culture === 'Gentile') return [s('rect', { class: 'shape', x: -4.7, y: -4.7, width: 9.4, height: 9.4, rx: 1.3 })];
  if (culture === 'Mixed') return [s('path', { class: 'shape a', d: 'M0-5.3A5.3 5.3 0 0 0 0 5.3Z' }), s('path', { class: 'shape b', d: 'M0-5.3A5.3 5.3 0 0 1 0 5.3Z' })];
  return [s('circle', { class: 'shape', r: 5.1 })];
}
function buildMap() {
  const coast = ll(COAST), land = catmull(coast) + `L${coast[coast.length - 1][0].toFixed(2)} 300L260 300L260 -300L${coast[0][0].toFixed(2)} -300Z`;
  $('#g-land').append(s('path', { class: 'land', d: land }));
  $('#landclip-path').setAttribute('d', land);
  for (const [kind, poly] of ZONES) $('#g-zones').append(s('path', { class: 'zone ' + kind, d: bspline(ll(poly)), fill: kind === 'mixed' ? 'url(#mix)' : null }));
  for (const t of TRIBES) {
    t.el = s('path', { class: `tribe t${HUE[t.id]}`, d: [...t.rings, ...t.holes].map(ringD).join(''), 'fill-rule': 'evenodd' });
    t.el.addEventListener('click', () => { if (performance.now() - lastDrag > 260) openView({ type: 'tribe', id: t.id }); });
    $('#g-tribes').append(t.el);
  }
  $('#g-tribes').append(s('path', { class: 'landline', d: LAND.rings.map(ringD).join('') }));
  $('#g-water').append(
    s('path', { class: 'river', d: catmull(ll(JORDAN)) }), s('path', { class: 'river thin', d: catmull(ll(UPPER)) }),
    s('path', { class: 'river thin', d: catmull(ll(UPPER2)) }), s('path', { class: 'river thin', d: catmull(ll(BANIAS)) }),
    s('path', { class: 'water', id: 'lake', d: bspline(ll(LAKE)) }), s('path', { class: 'water', d: bspline(ll(DEAD)) }), s('path', { class: 'water', d: bspline(ll(HULEH)) }));
  $('#g-detail').append(s('path', { class: 'detail', d: 'M' + ll(TEMPLE).map(pt).join('L') + 'Z' }), s('path', { class: 'river thin', d: catmull(ll(KIDRON)) }));
  for (const l of legs) { l.el = s('path', { class: 'leg' + (l.mode === 'Boat' ? ' boat' : ''), d: l.d }); $('#g-legs').append(l.el); }

  const text = (cls, lines, size) => s('text', { class: cls }, lines.map((t, i) => s('tspan', { x: 0, dy: i ? size * 1.2 : 0 }, t)));
  const add = (item) => { item.el = text(item.cls, item.lines, item.size); $('#g-labels').append(item.el); labelItems.push(item); };
  for (const pin of pins) {
    const p = pin.p, n = pin.stops.length;
    pin.g = s('g', { class: 'pin ' + p.culture.toLowerCase(), id: 'pin-' + p.id, role: 'button', 'aria-label': `${p.name}, ${p.culture} town, ${n} ${n === 1 ? 'stop' : 'stops'}` },
      s('circle', { class: 'hit', r: 22 }), s('circle', { class: 'more', r: 9.5 }), s('circle', { class: 'ring', r: 12.5 }), shape(p.culture),
      p.id === 'jerusalem' && s('path', { class: 'feast', d: 'M0-8V-22l9.5 3.5-9.5 3.5' }));
    pin.g.addEventListener('click', () => { pinTip(pin, false); tapPin(pin); });
    pin.g.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') pinTip(pin, true); });
    pin.g.addEventListener('pointerleave', () => pinTip(pin, false));
    add({ kind: 'place', pin, x: pin.x, y: pin.y, lines: NAMES[p.id] || [p.name], cls: 'lbl', size: 11.5, font: '560 11.5px "Libre Franklin"', prio: (TOP.has(p.id) ? 2000 : 1000) + pin.score, sides: LEFT.has(p.id) ? ['l', 'r', 'tl', 'bl', 'tr', 'br', 't', 'b'] : ['r', 'l', 'tr', 'br', 'tl', 'bl', 't', 'b'] });
  }
  [...pins].sort((a, b) => a.score - b.score).forEach((pin) => $('#g-pins').append(pin.g));
  const waypoints = D.places.filter((p) => !p.visited).map((p) => [p.name, p.lat, p.lon]);
  for (const [name, lat, lon] of [...REFS, ...waypoints]) {
    const [x, y] = xy(lat, lon), dot = s('circle', { class: 'refdot', r: 2.3 });
    $('#g-refs').append(dot);
    add({ kind: 'ref', dot, x, y, lines: [name], cls: 'lbl ref', size: 10.5, font: '450 10.5px "Libre Franklin"', prio: 100, minK: 5, sides: ['r', 'l', 'tr', 'br', 'tl', 'bl', 't', 'b'] });
  }
  const spotsOf = (spots) => spots.map(([a, b]) => { const [x, y] = xy(a, b); return { x, y }; });
  for (const t of TRIBES) for (const spots of t.labels) add({ kind: 'tribe', alts: spotsOf(spots), lines: [t.name.toUpperCase()], cls: 'lbl tribe', size: 10, font: '700 10px "Libre Franklin"', track: 1.5, prio: 3100, sides: ['c'] });
  for (const b of [...LAND.points, TERR.dan.later].filter((q) => q.lat != null)) {
    const [x, y] = xy(b.lat, b.lon), dot = s('path', { class: 'bpt', d: 'M0-3.6L3.6 0 0 3.6-3.6 0Z' });
    $('#g-bpts').append(dot);
    add({ kind: 'border', dot, x, y, lines: [b.name.replace(/^The /, '')], cls: 'lbl bpt', size: 10, font: 'italic 500 10px "Libre Franklin"', prio: 2400, sides: ['r', 'l', 'tr', 'br', 'tl', 'bl', 't', 'b'] });
  }
  for (const [lines, spots] of REGIONS) add({ kind: 'region', alts: spotsOf(spots), lines, cls: 'lbl region', size: 9.5, font: '650 9.5px "Libre Franklin"', track: 1.62, prio: lines.length > 1 ? 1500 : 3000, maxK: 30, sides: ['c'] });
  for (const [lines, spots, minK, maxK, sides] of WATERS) add({ kind: 'water', alts: spotsOf(spots), lines, cls: 'lbl water' + (sides[0] === 'c' && minK ? ' inlake' : ''), size: 11, font: 'italic 520 11px "Libre Franklin"', prio: 2900, minK, maxK, sides });
  for (let i = 0; i < 4; i++) { const c = s('path', { class: 'chev', d: 'M-3.6-4.2L4.4 0-3.6 4.2Z' }); $('#g-chev').append(c); chevs.push(c); }
}
function measureLabels() {
  const ctx = document.createElement('canvas').getContext('2d');
  for (const it of labelItems) {
    ctx.font = it.font;
    it.w = Math.max(...it.lines.map((t) => ctx.measureText(t).width + (it.track || 0) * t.length));
    it.h = it.size * 1.2 * it.lines.length;
  }
}
const sx = (x, c = cam) => W / 2 + (x - c.cx) * c.k, sy = (y, c = cam) => H / 2 + (y - c.cy) * c.k;
// The box a name takes beside its point. Sides: r l t b, the four corners (tr br tl bl), and c for centred on it.
function boxFor(it, X, Y, side, gap = 0) {
  const w = it.w, hh = it.h, d = side.length === 2 ? 6 + gap * .7 : 0;
  const x0 = side.endsWith('r') ? X + (d || 9 + gap) : side.endsWith('l') ? X - (d || 9 + gap) - w : X - w / 2;
  const y0 = side[0] === 't' ? Y - (d ? d - 1 : 11 + gap) - hh : side[0] === 'b' ? Y + (d ? d - 1 : 11 + gap) : Y - hh / 2;
  return [x0, y0, x0 + w, y0 + hh];
}
const hit = (a, b) => a[0] < b[2] && a[2] > b[0] && a[1] < b[3] && a[3] > b[1];
function routePoints(c) { // the roads as screen points, so a name can keep off them
  const out = [], step = 7 / c.k;
  for (const l of legs) for (let t = 0; t <= l.len; t += step) {
    const q = along(l, t / (l.len || 1)), X = sx(q.x, c), Y = sy(q.y, c);
    if (X > 0 && X < W && Y > 0 && Y < H) out.push([X, Y]);
  }
  return out;
}
// Decide which pins and names show at a camera. Greedy by priority, no overlaps.
// A pin that sits on another is covered by it, and the best name of the group is shown once.
// A name takes the free side with the least road under it.
function decide(c = cam) {
  const cur = T.intro ? null : pinOf[stops[Math.round(T.p)].place_id], boxes = [...ctrlBoxes], shown = [], ink = routePoints(c);
  for (const pin of [...pins].sort((a, b) => (b === cur) - (a === cur) || b.score - a.score)) {
    const X = sx(pin.x, c), Y = sy(pin.y, c), over = shown.find((o) => Math.hypot(o.X - X, o.Y - Y) < 11.5);
    pin.stack = false; pin.named = false; pin.host = over ? over.pin : pin;
    if (over) over.pin.stack = true; else { shown.push({ pin, X, Y }); boxes.push(Object.assign([X - 7.5, Y - 7.5, X + 7.5, Y + 7.5], { pin })); }
  }
  const curHost = cur && cur.host, mine = (it) => !!it.pin && it.pin.host === curHost;
  for (const it of [...labelItems].sort((a, b) => mine(b) - mine(a) || b.prio - a.prio)) {
    it.show = false;
    const home = it.pin ? it.pin.host : it, gaps = home === curHost ? [5, 11, 18] : [0]; // the stop in hand is always named: its name may stand off a little to find room
    if ((it.minK && c.k < it.minK) || (it.maxK && c.k >= it.maxK) || (it.pin && home.named) || !(LAYER_OF[it.kind]() || mine(it))) continue; // with names off, the stop in hand keeps its name
    let best = null;
    (it.alts || [home]).forEach((at, spot) => {
      const X = sx(at.x, c), Y = sy(at.y, c);
      if (X < -10 || X > W + 10 || Y < -10 || Y > H + 10) return;
      gaps.forEach((gap, ring) => it.sides.forEach((side, rank) => {
        const b = boxFor(it, X, Y, side, gap);
        if (b[0] < 5 || b[2] > W - 5 || b[1] < 5 || b[3] > H - 5 || boxes.some((o) => o.pin !== home && hit(o, b))) return; // a corner slot may tuck in beside its own pin
        const cost = rank + spot + 9 * ring + 2 * ink.reduce((n, q) => n + (q[0] > b[0] && q[0] < b[2] && q[1] > b[1] && q[1] < b[3]), 0);
        if (!best || cost < best.cost) best = { side, b, cost, at, X, Y };
      }));
    });
    if (!best) continue;
    const { b, side } = best, anchor = side.endsWith('r') ? 'start' : side.endsWith('l') ? 'end' : 'middle';
    Object.assign(it, { show: true, at: best.at, anchor, bx: (anchor === 'start' ? b[0] : anchor === 'end' ? b[2] : (b[0] + b[2]) / 2) - best.X, by: b[1] - best.Y });
    if (it.pin) home.named = true;
    boxes.push([b[0] - 2, b[1] - 1, b[2] + 2, b[3] + 1]);
  }
  for (const pin of pins) { pin.g.classList.toggle('off', pin.host !== pin); pin.g.classList.toggle('stack', pin.stack); }
  for (const it of labelItems) {
    it.el.classList.toggle('off', !it.show);
    it.el.classList.toggle('cur', it.show && mine(it));
    if (it.dot) it.dot.style.display = (!it.minK || c.k >= it.minK) && LAYER_OF[it.kind]() ? '' : 'none';
    if (it.show) it.el.setAttribute('text-anchor', it.anchor);
  }
}
function position() {
  const k = cam.k, ox = W / 2 - cam.cx * k, oy = H / 2 - cam.cy * k;
  geo.setAttribute('transform', `translate(${ox.toFixed(2)} ${oy.toFixed(2)}) scale(${k.toFixed(4)})`);
  $('#mix').setAttribute('patternTransform', `rotate(45) scale(${(1 / k).toFixed(5)})`);
  for (const pin of pins) pin.g.setAttribute('transform', `translate(${(ox + pin.x * k).toFixed(1)} ${(oy + pin.y * k).toFixed(1)})`);
  for (const it of labelItems) {
    if (it.at) it.el.setAttribute('transform', `translate(${(ox + it.at.x * k + it.bx).toFixed(1)} ${(oy + it.at.y * k + it.by + it.size * .86).toFixed(1)})`);
    if (it.dot) it.dot.setAttribute('transform', `translate(${(ox + it.x * k).toFixed(1)} ${(oy + it.y * k).toFixed(1)})`);
  }
  positionMe();
  const want = 76, step = [.1, .25, .5, 1, 2, 5, 10, 20, 50].reduce((best, v) => v * k <= want ? v : best, .1);
  $('#scale span').textContent = (step < 1 ? String(step).replace(/^0/, '') : step) + (step === 1 ? ' mile' : ' miles');
  $('#scale i').style.width = (step * k).toFixed(0) + 'px';
}
const M = { x: 0, y: 0, ang: 0, moving: false, op: 1, leg: null, frac: 0 };
function positionMe() {
  const k = cam.k, ox = W / 2 - cam.cx * k, oy = H / 2 - cam.cy * k;
  me.setAttribute('transform', `translate(${(ox + M.x * k).toFixed(1)} ${(oy + M.y * k).toFixed(1)})`);
  me.style.opacity = M.op;
  me.classList.toggle('moving', M.moving);
  me.children[1].setAttribute('transform', `rotate(${(M.ang * 180 / Math.PI + 90).toFixed(1)})`);
  me.children[1].style.display = M.moving ? '' : 'none';
  const l = M.leg, n = l ? clamp(Math.floor(l.len * k / 80), l.len * k > 30 ? 1 : 0, 4) : 0;
  chevs.forEach((c, i) => {
    const f = (i + .5) / n, on = i < n && f <= M.frac - .04 * (M.moving ? 1 : 0);
    c.style.display = on ? '' : 'none';
    if (on) { const q = along(l, f); c.setAttribute('transform', `translate(${(ox + q.x * k).toFixed(1)} ${(oy + q.y * k).toFixed(1)}) rotate(${(q.ang * 180 / Math.PI).toFixed(1)})`); }
  });
}
const covered = (X, Y) => ctrlBoxes.find((b) => X > b[0] - 9 && X < b[2] + 9 && Y > b[1] - 9 && Y < b[3] + 9); // the map control over a screen point, if any
function fit(points, o = {}) {
  const pad = { t: 30, r: 34, b: 70, l: 34, ...o.pad }, min = o.min ?? 1;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (const [x, y] of points) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const frame = () => {
    // The frame never counts as less than a sliver. A map squeezed to nothing mid-resize must still give a positive scale: a negative one never ends the road sampling in routePoints.
    const k = Math.min(Math.max(W - pad.l - pad.r, 40) / Math.max(x1 - x0, min), Math.max(H - pad.t - pad.b, 40) / Math.max(y1 - y0, min), o.maxK ?? 190);
    return { cx: (x0 + x1) / 2 - (pad.l - pad.r) / (2 * k), cy: (y0 + y1) / 2 - (pad.t - pad.b) / (2 * k), k };
  };
  let c = frame();
  for (let pass = 0; pass < 3; pass++) { // a stop must not sit under a control: widen the cheaper margin and frame again
    const b = points.map(([x, y]) => covered(sx(x, c), sy(y, c))).find(Boolean);
    if (!b) break;
    const right = b[0] > W / 2, low = b[1] > H / 2;
    const dx = Math.max(right ? W - b[0] + 12 - pad.r : b[2] + 12 - pad.l, 4), dy = Math.max(low ? H - b[1] + 12 - pad.b : b[3] + 12 - pad.t, 4);
    if (dx < dy) pad[right ? 'r' : 'l'] += dx; else pad[low ? 'b' : 't'] += dy;
    c = frame();
  }
  return c;
}
const fitLand = () => fit(LAND.rings[0].map(([a, b]) => xy(a, b)));
let kLand = 1;
const kMin = () => (layer.tribes ? Math.min(kAll, kLand) : kAll) * .85;
const fitAll = () => fit([...pins.map((p) => [p.x, p.y]), xy(31.5, 35.48)]); // every stop, and the head of the Dead Sea
const AREA = {
  galilee: ['capernaum', 'tabgha', 'gennesaret', 'magdala', 'mount_beatitudes', 'chorazin', 'bethsaida', 'bethsaida_plain', 'gergesa', 'decapolis_shore'], // the lake, where the stops crowd
  jerusalem: ['jerusalem', 'mount_olives', 'gethsemane', 'upper_room', 'caiaphas', 'praetorium', 'golgotha', 'bethany'],
};
function clampCam(c) { const wide = layer.tribes; c.k = clamp(c.k, kMin(), 260); c.cx = clamp(c.cx, wide ? -95 : -62, wide ? 120 : 78); c.cy = clamp(c.cy, wide ? -140 : -92, wide ? 135 : 88); return c; }
let camRaf = 0;
function settle() { svg.classList.toggle('zoomed', cam.k > kAll * 1.12); decide(); position(); }
function flyTo(target, ms = 720) {
  target = clampCam({ ...target });
  cancelAnimationFrame(camRaf);
  if (reduced.matches || !ms) { Object.assign(cam, target); settle(); return; }
  decide(target);
  const from = { ...cam }, t0 = performance.now();
  const step = (now) => {
    const u = Math.min((now - t0) / ms, 1), e = u < .5 ? 4 * u * u * u : 1 - (2 - 2 * u) ** 3 / 2;
    cam.k = from.k * (target.k / from.k) ** e; cam.cx = from.cx + (target.cx - from.cx) * e; cam.cy = from.cy + (target.cy - from.cy) * e;
    position();
    if (u < 1) camRaf = requestAnimationFrame(step); else settle();
  };
  camRaf = requestAnimationFrame(step);
}
function followTarget(i, ahead) {
  const here = stops[i], next = stops[i + 1];
  if (ahead && next) return next.leg ? fit(next.leg.pts, { min: .9 }) : fit([XY(here.place), XY(next.place)], { min: 3 });
  return here.leg ? fit(here.leg.pts, { min: .9 }) : fit([XY(here.place)], { min: 4 });
}
function follow(i, ahead) {
  if (view.mode !== 'follow') return;
  const t = clampCam(followTarget(i, ahead)), pts = ahead && stops[i + 1] && stops[i + 1].leg ? stops[i + 1].leg.pts : stops[i].leg ? stops[i].leg.pts : [XY(stops[i].place)];
  const inside = pts.every(([x, y]) => { const X = sx(x), Y = sy(y); return X > 40 && X < W - 40 && Y > 44 && Y < H - 80 && !covered(X, Y); });
  if (inside && cam.k > t.k * .55 && cam.k < t.k * 1.5) { decide(); position(); return; } // already framed: keep still, and name the new stop
  flyTo(t, clamp(760 / T.speed, 320, 760));
}
function setView(mode, user) {
  view.mode = mode;
  if (user) view.pinned = mode !== 'follow';
  $$('#views button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.view === mode)));
  if (mode === 'land' && !layer.tribes) { layer.tribes = true; store.set('layers', JSON.stringify(layer)); applyLayers(); }
  if (mode === 'all') flyTo(fitAll());
  else if (mode === 'land') flyTo(fitLand());
  else if (mode === 'follow') { const i = Math.floor(T.p); flyTo(followTarget(i, T.playing && i < N - 1)); }
  else if (AREA[mode]) flyTo(fit(AREA[mode].map((id) => XY(P[id])), { min: 1 }));
}
function customView() { view.mode = 'custom'; view.pinned = true; $$('#views button').forEach((b) => b.setAttribute('aria-pressed', 'false')); }
function zoomAround(X, Y, k) {
  k = clamp(k, kMin(), 260);
  const wx = cam.cx + (X - W / 2) / cam.k, wy = cam.cy + (Y - H / 2) / cam.k;
  cam.k = k; cam.cx = wx - (X - W / 2) / k; cam.cy = wy - (Y - H / 2) / k; clampCam(cam);
}
function tapPin(pin) {
  if (performance.now() - lastDrag < 260) return;
  const X = sx(pin.x), Y = sy(pin.y), near = pins.filter((o) => o !== pin && Math.hypot(sx(o.x) - X, sy(o.y) - Y) < 20);
  if (near.length && cam.k < 150) { customView(); flyTo(fit([pin, ...near].map((o) => [o.x, o.y]), { min: .8, pad: { t: 56, r: 64, b: 96, l: 64 } }), 520); return; }
  const at = Math.floor(T.p), past = pin.stops.filter((q) => q.i <= at);
  openStop((past.length ? past[past.length - 1] : pin.stops[0]).i);
}

// Pan, pinch and keys.
const ptrs = new Map();
let drag = null, pinch = null, moved = false, lastDrag = 0, frame = 0, kbd = -1;
const schedule = () => { if (!frame) frame = requestAnimationFrame(() => { frame = 0; decide(); position(); }); };
svg.addEventListener('pointerdown', (e) => {
  if (e.button) return;
  stopIntro();
  ptrs.set(e.pointerId, [e.clientX, e.clientY]); moved = false;
  if (ptrs.size === 1) drag = { x: e.clientX, y: e.clientY, cx: cam.cx, cy: cam.cy };
  else if (ptrs.size === 2) { const [a, b] = [...ptrs.values()]; pinch = { d: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, k: cam.k }; drag = null; }
});
svg.addEventListener('pointermove', (e) => {
  if (!ptrs.has(e.pointerId)) return;
  ptrs.set(e.pointerId, [e.clientX, e.clientY]);
  const r = svg.getBoundingClientRect();
  if (pinch && ptrs.size === 2) {
    const [a, b] = [...ptrs.values()];
    cancelAnimationFrame(camRaf); customView(); moved = true;
    zoomAround((a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top, pinch.k * Math.hypot(a[0] - b[0], a[1] - b[1]) / pinch.d);
    svg.classList.add('zoomed'); schedule();
  } else if (drag) {
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (!moved && Math.hypot(dx, dy) < 6) return;
    if (!moved) { moved = true; cancelAnimationFrame(camRaf); customView(); svg.classList.add('dragging'); try { svg.setPointerCapture(e.pointerId); } catch (err) { /* pointer already gone */ } }
    cam.cx = drag.cx - dx / cam.k; cam.cy = drag.cy - dy / cam.k; clampCam(cam); schedule();
  }
});
const pointerEnd = (e) => {
  ptrs.delete(e.pointerId);
  if (ptrs.size < 2) pinch = null;
  if (!ptrs.size) { drag = null; svg.classList.remove('dragging'); if (moved) { lastDrag = performance.now(); settle(); } }
};
svg.addEventListener('pointerup', pointerEnd); svg.addEventListener('pointercancel', pointerEnd);
svg.addEventListener('wheel', (e) => {
  if (!(e.ctrlKey || e.metaKey)) return; // plain wheel scrolls the page
  e.preventDefault(); cancelAnimationFrame(camRaf); customView();
  const r = svg.getBoundingClientRect();
  zoomAround(e.clientX - r.left, e.clientY - r.top, cam.k * Math.exp(-e.deltaY * .012)); svg.classList.add('zoomed'); schedule();
}, { passive: false });
svg.addEventListener('dblclick', (e) => {
  if (e.target.closest('.pin')) return;
  const r = svg.getBoundingClientRect(), from = { ...cam };
  zoomAround(e.clientX - r.left, e.clientY - r.top, cam.k * 2);
  const to = { ...cam }; Object.assign(cam, from); customView(); flyTo(to, 320);
});
const zoomBy = (f) => { customView(); flyTo({ ...cam, k: cam.k * f }, 280); };
function markKbd() { pins.forEach((p, i) => p.g.classList.toggle('kbd', i === kbd)); $$('.pin .ring').forEach((r) => { r.style.opacity = ''; }); if (kbd >= 0) { pins[kbd].g.querySelector('.ring').style.opacity = 1; svg.setAttribute('aria-activedescendant', pins[kbd].g.id); } }
svg.addEventListener('keydown', (e) => {
  const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
  if (d) {
    e.preventDefault(); stopIntro();
    kbd = kbd < 0 ? pins.indexOf(pinOf[stops[Math.floor(T.p)].place_id]) : (kbd + d + pins.length) % pins.length;
    const pin = pins[kbd], X = sx(pin.x), Y = sy(pin.y);
    if (pin.host !== pin || X < 30 || X > W - 30 || Y < 30 || Y > H - 70) { customView(); flyTo(fit([[pin.x, pin.y]], { min: 5 }), 420); }
    markKbd();
  } else if ((e.key === 'Enter' || e.key === ' ') && kbd >= 0) { e.preventDefault(); const pin = pins[kbd], at = Math.floor(T.p), past = pin.stops.filter((q) => q.i <= at); openStop((past.length ? past[past.length - 1] : pin.stops[0]).i); }
  else if (e.key === '+' || e.key === '=') zoomBy(1.7);
  else if (e.key === '-') zoomBy(1 / 1.7);
});
svg.addEventListener('blur', () => { kbd = -1; markKbd(); svg.removeAttribute('aria-activedescendant'); });
function resize(force) {
  const r = mapEl.getBoundingClientRect();
  if (!r.width || (force !== true && r.width === W && r.height === H)) return;
  W = r.width; H = r.height;
  ctrlBoxes = $$('.mapctl, #scale', mapEl).map((el) => { const b = el.getBoundingClientRect(); return [b.left - r.left - 4, b.top - r.top - 4, b.right - r.left + 4, b.bottom - r.top + 4]; });
  kAll = fitAll().k; kLand = fitLand().k;
  if (view.mode === 'custom') { clampCam(cam); settle(); } else { const keep = view.pinned; cancelAnimationFrame(camRaf); Object.assign(cam, clampCam(view.mode === 'all' ? fitAll() : view.mode === 'land' ? fitLand() : view.mode === 'follow' ? followTarget(Math.floor(T.p)) : fit(AREA[view.mode].map((id) => XY(P[id])), { min: 1 }))); view.pinned = keep; settle(); }
}

// ---------------------------------------------------------------- the timeline
const T = { p: 0, playing: false, speed: 1, intro: false, inked: -2, raf: 0, hold: 0, last: 0, timer: 0, until: -1 };
const dur = stops.slice(1).map((x) => x.leg ? 520 + 150 * Math.sqrt(x.leg.route_miles) : 720);
const cum = [];
{ let walk = 0, boat = 0, fest = 0, li = -1;
  stops.forEach((x) => {
    if (x.leg) { walk = x.leg.cum_walk_miles; boat = x.leg.cum_boat_miles; li = x.leg.i; }
    if (x.festival_id && FE[x.festival_id].went_to_jerusalem) fest++;
    cum.push({ walk, boat, fest, li });
  }); }
function soFar(p) {
  const i = Math.min(Math.floor(p), N - 1), f = p - i, c = cum[i], nx = stops[i + 1];
  let walk = c.walk, boat = c.boat, hours = c.li >= 0 ? V.cumHours[c.li] : 0;
  if (f > 0 && nx && nx.leg) { const e = T.intro ? f : ease(f); if (nx.leg.mode === 'Boat') boat += e * nx.leg.route_miles; else walk += e * nx.leg.route_miles; hours += e * V.hours[nx.leg.i]; }
  return { walk_miles: walk, boat_miles: boat, total_hours: hours, festival_trips: c.fest };
}
const scrub = $('#scrub'), kpiEls = {}, bands = [];
function paint() {
  const p = T.p, i = Math.min(Math.floor(p), N - 1), f = p - i, nx = stops[i + 1], leg = f > 0 && nx ? nx.leg : null, e = T.intro ? f : ease(f);
  if (i !== T.inked) {
    T.inked = i;
    for (const l of legs) l.el.classList.toggle('done', l.to <= i);
    for (const pin of pins) { pin.g.classList.toggle('todo', pin.stops[0].i > i); pin.g.classList.toggle('here', !T.intro && pin.p.id === stops[i].place_id); }
  }
  M.op = 1; M.moving = false; M.leg = null; M.frac = 0;
  let road = leg; // the leg drawn heavy: the one under way, or the one that led here
  if (leg) {
    const q = along(leg, e);
    hi.setAttribute('d', partial(leg, e)); hi.classList.toggle('boat', leg.mode === 'Boat');
    Object.assign(M, { x: q.x, y: q.y, ang: q.ang, moving: true, leg: T.intro ? null : leg, frac: e });
  } else if (f > 0 && nx) { // an appearance: no road is narrated, so none is drawn
    const a = XY(stops[i].place), b = XY(nx.place), far = f >= .5;
    hi.setAttribute('d', ''); Object.assign(M, { x: far ? b[0] : a[0], y: far ? b[1] : a[1], op: far ? 2 * f - 1 : 1 - 2 * f });
  } else {
    const here = stops[i], [x, y] = XY(here.place), inbound = T.intro ? null : here.leg;
    hi.setAttribute('d', inbound ? inbound.d : ''); if (inbound) hi.classList.toggle('boat', inbound.mode === 'Boat');
    Object.assign(M, { x, y, leg: inbound, frac: 1 }); road = inbound;
  }
  const feast = road && FE[stops[road.to].festival_id];
  hiFeast.setAttribute('d', feast && feast.went_to_jerusalem ? hi.getAttribute('d') : '');
  positionMe();
  const now = soFar(p);
  for (const k of Object.keys(kpiEls)) kpiEls[k].textContent = nf(now[k], 0);
  const pct = p / (N - 1) * 100;
  for (const b of bands) b.el.style.setProperty('--f', clamp((pct - b.a) / (b.b - b.a), 0, 1).toFixed(4));
  $('#thumb').style.left = pct + '%';
}
// A whole stop was reached or chosen: everything that names the stop follows.
function onStop(i, quiet) {
  scrub.value = i;
  scrub.setAttribute('aria-valuetext', `Stop ${i + 1} of ${N}: ${stops[i].title}, ${stops[i].place.name}`);
  $('#count-n').textContent = `${i + 1} / ${N} · ${stops[i].place.name}`; $('#count-t').textContent = stops[i].title;
  $('#count').setAttribute('aria-label', `Stop ${i + 1} of ${N}: ${stops[i].title}. Go to another stop.`);
  $('#prev').disabled = i === 0; $('#next').disabled = i === N - 1;
  const ph = D.phases.findIndex((q) => q.id === stops[i].phase_id);
  $$('#phases .chip').forEach((c, j) => { c.setAttribute('aria-pressed', String(j === ph)); if (j === ph && !quiet && c.offsetParent) c.parentNode.scrollTo({ left: c.offsetLeft - 16, behavior: reduced.matches ? 'auto' : 'smooth' }); });
  $$('#stoplist .stop.cur').forEach((r) => r.classList.remove('cur'));
  const rowEl = $(`#stoplist .stop[data-i="${i}"]`); if (rowEl) rowEl.classList.add('cur');
  paintNow(i);
  const pin = pinOf[stops[i].place_id]; pin.g.parentNode.append(pin.g);
  if (view.mode === 'follow') follow(i, T.playing && i < N - 1); else decide(), position();
  if (drawer.open && stack.length && stack[stack.length - 1].type === 'stop' && stack[stack.length - 1].i !== i) { stack[stack.length - 1] = { type: 'stop', i }; paintDrawer(); }
}
function seek(i, quiet) { pause(); T.p = clamp(i, 0, N - 1); T.inked = -2; onStop(T.p, quiet); paint(); }
function tick(now) {
  if (!T.playing) return;
  const dt = Math.min(now - T.last, 80); T.last = now;
  if (now >= T.hold) {
    const i = Math.floor(T.p);
    T.p += dt * T.speed / dur[i];
    if (T.p >= i + 1) {
      T.p = i + 1; T.hold = now + 420 / T.speed;
      if (T.p >= N - 1 || T.p === T.until) { onStop(T.p); paint(); pause(); return; } // the end, or the one stop a step asked for
      onStop(T.p);
    }
    paint();
  }
  T.raf = requestAnimationFrame(tick);
}
function play() {
  stopIntro(); dismissHint('scrub');
  if (T.p >= N - 1) { T.p = 0; T.inked = -2; }
  T.playing = true;
  $('#play').setAttribute('aria-pressed', 'true'); $('#play').setAttribute('aria-label', 'Pause the journey');
  $('#now').removeAttribute('aria-live');
  if (!view.pinned && view.mode !== 'follow') setView('follow');
  onStop(Math.floor(T.p)); paint();
  if (reduced.matches) { T.timer = setInterval(() => { if (T.p >= N - 1) return pause(); T.p = Math.floor(T.p) + 1; T.inked = -2; onStop(T.p); paint(); if (T.p >= N - 1) pause(); }, Math.max(650, 1500 / T.speed)); return; }
  T.last = performance.now(); T.hold = T.last + 300; T.raf = requestAnimationFrame(tick);
}
function pause() {
  T.until = -1;
  if (!T.playing) return;
  T.playing = false; cancelAnimationFrame(T.raf); clearInterval(T.timer);
  $('#play').setAttribute('aria-pressed', 'false'); $('#play').setAttribute('aria-label', 'Play the journey');
  $('#now').setAttribute('aria-live', 'polite');
  if (T.p !== Math.floor(T.p)) { T.p = Math.round(T.p); T.inked = -2; onStop(T.p); paint(); }
}
function stopIntro() { if (!T.intro) return; T.intro = false; T.p = N - 1; T.inked = -2; onStop(N - 1, true); paint(); afterIntro(); }
function intro() {
  if (!T.intro) return afterIntro();
  const t0 = performance.now(), ms = 2600;
  const step = (now) => {
    if (!T.intro) return;
    const u = Math.min((now - t0) / ms, 1);
    T.p = (N - 1) * ease(u); paint();
    if (u < 1) requestAnimationFrame(step); else stopIntro();
  };
  requestAnimationFrame(step);
}
function buildTransport() {
  const rail = $('#rail');
  D.phases.forEach((ph, j) => {
    const a = phaseStart[j], b = (phaseStart[j + 1] ?? N) - 1;
    const left = Math.max(0, (a - .5) / (N - 1) * 100), right = Math.min(100, (b + .5) / (N - 1) * 100);
    const el = h('i', { style: `left:calc(${left}% + 1px);width:calc(${right - left}% - 2px)` });
    bands.push({ el, a: left, b: right }); $('#bands').append(el);
    $('#phases').append(btn({ class: 'chip', 'aria-pressed': 'false', onclick: () => { stopIntro(); dismissHint('scrub'); seek(a); if (view.mode === 'all' && !view.pinned) setView('follow'); } }, ph.short));
  });
  const chips = $('#phases'), fade = () => chips.classList.toggle('more', chips.scrollLeft + chips.clientWidth < chips.scrollWidth - 6);
  chips.addEventListener('scroll', fade, { passive: true }); new ResizeObserver(fade).observe(chips);
  for (const f of D.festivals) {
    if (!f.stop_id) continue;
    rail.insertBefore(s('svg', { class: 'flag' + (f.went_to_jerusalem ? '' : ' stay'), viewBox: '0 0 12 15', style: `left:${stopIx[f.stop_id] / (N - 1) * 100}%`, 'aria-hidden': 'true' }, s('path', { d: 'M1 15V1l9.5 3.4L1 7.8' })), $('#thumb'));
  }
  scrub.max = N - 1;
  scrub.addEventListener('input', () => { stopIntro(); dismissHint('scrub'); seek(+scrub.value); });
  $('#play').addEventListener('click', () => (T.playing ? pause() : play()));
  $('#speed').addEventListener('click', (e) => { T.speed = { 1: 2, 2: 4, 4: 1 }[T.speed]; e.currentTarget.textContent = T.speed + '×'; e.currentTarget.setAttribute('aria-label', `Playback speed, ${T.speed} times`); if (T.playing && reduced.matches) { pause(); play(); } });
  $$('#views button').forEach((b) => b.addEventListener('click', () => { stopIntro(); setView(b.dataset.view, true); }));
  $('#zoom-in').addEventListener('click', () => zoomBy(1.8)); $('#zoom-out').addEventListener('click', () => zoomBy(1 / 1.8));
  $('#map-filter').addEventListener('click', () => setFilter(null));
  $('#key-btn').addEventListener('click', (e) => { const open = $('#key').hidden; $('#key').hidden = !open; e.currentTarget.setAttribute('aria-expanded', String(open)); });
  $('#prev').addEventListener('click', () => stepBy(-1)); $('#next').addEventListener('click', () => stepBy(1));
  $('#count').addEventListener('click', openGoto);
  $('#full').addEventListener('click', () => setFull(!full));
  buildLayers(); buildGoto();
}

// ---------------------------------------------------------------- stepping through the stops
// Next walks the road to the next stop and halts there. Back jumps. Shift with an arrow key moves a whole phase.
function stepBy(d) {
  stopIntro(); dismissHint('scrub'); pause();
  const i = Math.round(T.p), j = clamp(i + d, 0, N - 1);
  if (j === i) return;
  if (!view.pinned && view.mode !== 'follow') setView('follow');
  if (d === 1 && !reduced.matches && j > i) { T.p = i; T.inked = -2; T.until = j; play(); } else seek(j);
}
function stepPhase(d) {
  const i = Math.round(T.p), ph = D.phases.findIndex((q) => q.id === stops[i].phase_id);
  const to = d < 0 && i > phaseStart[ph] ? phaseStart[ph] : phaseStart[clamp(ph + d, 0, D.phases.length - 1)];
  stopIntro(); dismissHint('scrub');
  if (!view.pinned && view.mode !== 'follow') setView('follow');
  seek(to);
}
document.addEventListener('keydown', (e) => {
  if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey) return;
  const t = e.target;
  if (t.closest && t.closest('input, textarea, select, [contenteditable], #svg, dialog')) return; // fields, the map's own keys and open panels keep their keys
  if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); const d = e.key === 'ArrowRight' ? 1 : -1; e.shiftKey ? stepPhase(d) : stepBy(d); }
  else if (e.key === 'f' || e.key === 'F') { e.preventDefault(); setFull(!full); }
  else if (e.key === 'Escape' && full && !document.querySelector('dialog[open]')) setFull(false);
});

// ---------------------------------------------------------------- go to a stop
const fold = (t) => t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[\u2013\u2014]/g, '-');
const goto = $('#goto');
function buildGoto() {
  const list = $('#goto-list');
  for (const x of stops) {
    const refs = x.events.flatMap((ev) => Object.values(ev.refs || {}));
    x.hay = fold([x.title, x.place.name, x.place.modern, x.summary, ...x.events.map((ev) => ev.title), ...refs].join(' | '));
    list.append(h('li', { 'data-i': x.i }, btn({ class: 'g-stop', onclick: () => { closeGoto(); stopIntro(); dismissHint('scrub'); if (!view.pinned && view.mode !== 'follow') setView('follow'); seek(x.i); } },
      h('span', { class: 'n' }, x.seq), h('span', null, h('b', null, x.title), h('small', null, x.place.name + (refs.length ? ' · ' + refs[0] : ''))))));
  }
  $('#goto-q').addEventListener('input', filterGoto);
  $('#goto-q').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); /* else the same press lands on the button that opened this list */ const first = $('#goto-list li:not([hidden]) button'); if (first) first.click(); } });
  $('#goto-close').addEventListener('click', closeGoto);
  goto.addEventListener('click', (e) => { if (e.target === goto) closeGoto(); }); // a tap on the backdrop
}
function filterGoto() {
  const words = fold($('#goto-q').value).split(/\s+/).filter(Boolean);
  let shown = 0;
  for (const li of $$('#goto-list li')) { const ok = words.every((w) => stops[+li.dataset.i].hay.includes(w)); li.hidden = !ok; shown += ok; }
  $('#goto-none').hidden = shown > 0;
}
function openGoto() {
  pause(); stopIntro();
  $('#goto-q').value = ''; filterGoto();
  const at = Math.round(T.p);
  $$('#goto-list li').forEach((li) => li.classList.toggle('cur', +li.dataset.i === at));
  goto.showModal();
  const cur = $('#goto-list li.cur'); if (cur) cur.scrollIntoView({ block: 'center' });
  if (matchMedia('(pointer: fine)').matches) $('#goto-q').focus(); else if (cur) cur.querySelector('button').focus();
}
function closeGoto() { if (goto.open) goto.close(); }

// ---------------------------------------------------------------- full screen
// Where the browser lets a page go full screen, the map does. iPhone Safari allows it only for video, so there the map fills the window instead, and Back leaves.
const stage = $('.stage');
let full = false, fake = false;
const realFS = () => document.fullscreenElement || document.webkitFullscreenElement;
function syncFull() {
  root.classList.toggle('mapfull', full);
  $('#full').setAttribute('aria-pressed', String(full));
  $('#full').setAttribute('aria-label', full ? 'Leave full screen' : 'Show the map full screen');
}
function setFull(on) {
  if (on === full) return;
  if (on) {
    const go = stage.requestFullscreen || stage.webkitRequestFullscreen;
    const fallback = () => { fake = true; full = true; history.pushState({ mapfull: 1 }, ''); syncFull(); };
    if (go && (document.fullscreenEnabled || document.webkitFullscreenEnabled)) {
      try { const r = go.call(stage, { navigationUI: 'hide' }); if (r && r.catch) r.catch(fallback); } catch (err) { fallback(); }
    } else fallback();
  } else if (fake) history.back(); // popstate leaves
  else if (realFS()) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
}
const onFS = () => { if (fake) return; full = !!realFS(); syncFull(); };
document.addEventListener('fullscreenchange', onFS); document.addEventListener('webkitfullscreenchange', onFS);
addEventListener('popstate', () => { if (fake) { fake = false; full = false; syncFull(); } });

// ---------------------------------------------------------------- layers
function applyLayers() {
  for (const [id] of LAYERS) svg.classList.toggle('no-' + id, !layer[id]);
  $$('#layers button.lay').forEach((b) => b.setAttribute('aria-pressed', String(layer[b.dataset.layer])));
  clampCam(cam); decide(); position();
}
function buildLayers() {
  $('#layers').append(h('b', null, 'Show'), ...LAYERS.map(([id, name]) => btn({ class: 'lay', 'data-layer': id, 'aria-pressed': 'true', onclick: () => { layer[id] = !layer[id]; store.set('layers', JSON.stringify(layer)); applyLayers(); } }, h('i', { 'aria-hidden': 'true' }), name)));
  $('#layers').append(btn({ class: 'lay-about', onclick: () => openView({ type: 'land' }) }, 'About the tribal borders', icon('right')));
  for (const [id] of LAYERS) svg.classList.toggle('no-' + id, !layer[id]);
  $$('#layers button.lay').forEach((b) => b.setAttribute('aria-pressed', String(layer[b.dataset.layer])));
}

// ---------------------------------------------------------------- a pin's name under the mouse
const pintip = $('#pintip');
function pinTip(pin, on) {
  if (!on || drag || pinch) { pintip.hidden = true; return; }
  const n = pin.stops.map((q) => q.seq);
  pintip.replaceChildren(h('b', null, pin.p.name), h('br'), `${pin.p.culture} town · ${n.length === 1 ? 'stop ' + n[0] : 'stops ' + n.join(', ')}`);
  pintip.hidden = false;
  const X = sx(pin.x), Y = sy(pin.y), w = pintip.offsetWidth, hh = pintip.offsetHeight;
  pintip.style.left = clamp(X - w / 2, 6, W - w - 6) + 'px';
  pintip.style.top = (Y - hh - 16 < 6 ? Y + 16 : Y - hh - 16) + 'px';
}

// ---------------------------------------------------------------- small parts used everywhere
const cultureMark = (c) => s('svg', { viewBox: '-8 -8 16 16', class: 'pin ' + c.toLowerCase(), 'aria-hidden': 'true', style: 'cursor:default' }, shape(c));
const cultureTag = (p) => h('span', { class: 'tag' }, cultureMark(p.culture), p.culture);
const feastTag = (f) => h('span', { class: 'tag feast' }, s('svg', { viewBox: '0 0 12 15', 'aria-hidden': 'true' }, s('path', { d: 'M1 15V1l9.5 3.4L1 7.8', fill: f.went_to_jerusalem ? 'var(--gold)' : 'none', stroke: 'var(--ink)', 'stroke-width': 1.2, 'stroke-linejoin': 'round' })), f.name === 'Unnamed feast' ? 'A feast' : f.name);
const gospels = (x) => h('span', { class: 'gos', role: 'img', 'aria-label': 'Recorded in ' + GOS.filter((g) => x.coverage[g]).map((g) => GN[g]).join(', ') }, GOS.map((g) => h('i', { class: x.coverage[g] ? '' : 'no' }, GA[g])));
const cite = (id) => { const c = CI[id]; return h('li', { class: 'cite' }, h('b', null, c.author), '. ', h('i', null, c.title), c.year ? ` (${c.year})` : '', c.locator ? `, ${c.locator}` : '', '.', h('small', null, c.supports)); };
const cites = (ids) => h('ul', null, [...new Set(ids)].map(cite));
const sec = (title, ...kids) => h('section', null, title && h('h3', null, title), kids);
const link = (title, sub, fn) => btn({ class: 'link', onclick: fn }, h('span', null, title, sub && h('small', null, sub)), icon('right'));
const modeMark = (boat) => s('svg', { viewBox: '0 0 26 6', 'aria-hidden': 'true' }, s('path', { d: 'M1 3h24', 'stroke-dasharray': boat ? '5 4' : null }));

function paintNow(i) {
  const x = stops[i], fe = x.festival_id && FE[x.festival_id];
  $('#now').replaceChildren(
    h('div', null, h('h3', null, x.title), h('div', { class: 'meta' }, h('span', null, `Stop ${x.seq} of ${N}`), h('span', null, x.place.name), h('span', null, yearText(x)))),
    h('div', { class: 'step' },
      btn({ class: 'icon-btn', 'aria-label': 'Previous stop', disabled: i === 0, onclick: () => { stopIntro(); seek(i - 1); } }, icon('left')),
      btn({ class: 'icon-btn', 'aria-label': 'Next stop', disabled: i === N - 1, onclick: () => { stopIntro(); seek(i + 1); } }, icon('right'))),
    h('p', { class: 'sum' }, x.summary),
    h('div', { class: 'foot' }, btn({ class: 'btn', onclick: () => openStop(i) }, 'Open this stop'), cultureTag(x.place), fe && feastTag(fe), gospels(x)));
}
function buildKpis() {
  const box = $('#kpis');
  for (const k of D.kpis.slice(0, 4)) {
    const b = h('b', { class: 'fig' }, nf(k.value, 0)); kpiEls[k.id] = b;
    box.append(btn({ class: 'kpi', 'aria-label': `${k.label}. Show the math.`, onclick: () => { dismissHint('math'); inspect(k.cell); } }, b, h('span', null, k.label)));
  }
  $('#dek').textContent = `The four Gospels give ${N} stops. This map sets them in order and counts the miles.`;
  for (const k of D.kpis.slice(4)) $('#ledger').append(btn({ onclick: () => inspect(k.cell), 'aria-label': `${k.label}. Show the math.` }, h('b', { class: 'fig', 'data-cell': k.cell, 'data-p': k.decimals, 'data-s': '' }, nf(k.value, k.decimals)), k.label.toLowerCase()));
}

// ---------------------------------------------------------------- stops and the Gospel filter
const F = { g: null, solo: false, kind: null };
const matches = (x) => !F.g || (x.coverage[F.g] && (!F.solo || x.count === 1));
function renderFilter() {
  const chips = () => h('div', { class: 'chips', role: 'group', 'aria-label': 'Show stops recorded in' },
    btn({ class: 'chip', 'aria-pressed': String(!F.g), onclick: () => setFilter(null) }, 'All'),
    GOS.map((g) => btn({ class: 'chip', 'aria-pressed': String(F.g === g), 'data-g': g, onclick: () => setFilter(F.g === g ? null : g) }, GN[g])));
  const line = F.g
    ? h('p', { class: 'line' }, `${GN[F.g]} records `, figBtn(names[F.g + '_stops']), ` of ${N} stops. `, figBtn(names['only_' + F.g]), V.totals['only_' + F.g] === 1 ? ' is in no other Gospel.' : ' are in no other Gospel.')
    : h('p', { class: 'line' }, 'All ', figBtn(names.stops), ' stops are showing. ', figBtn(names.all_four), ' of them stand in all four Gospels.');
  const only = h('label', { class: 'check' }, h('input', { type: 'checkbox', checked: F.solo, disabled: !F.g, onchange: (e) => { F.solo = e.target.checked; applyFilter(); } }), 'Only the stops no other Gospel has');
  $('#filter').replaceChildren(...[chips(), $('#hint-gospel'), line, only].filter(Boolean));
  const kinds = h('div', { class: 'chips', role: 'group', 'aria-label': 'Kind of difference' },
    [null, 'Chronology', 'Arrangement', 'Detail'].map((k) => btn({ class: 'chip', 'aria-pressed': String(F.kind === k), onclick: () => { F.kind = k; renderFilter(); renderDiffs(); } }, k || 'All')));
  $('#diff-filter').replaceChildren(kinds, chips());
}
function setFilter(g) { dismissHint('gospel'); F.g = g; if (!g) F.solo = false; applyFilter(); }
function applyFilter() {
  renderFilter();
  const mf = $('#map-filter'), had = !mf.hidden; // the map says which Gospel it is showing, and one touch clears it
  mf.hidden = !F.g;
  if (F.g) { mf.replaceChildren(GN[F.g], icon('x')); mf.setAttribute('aria-label', `Clear the ${GN[F.g]} filter`); }
  if (F.g || had) resize(true); // the marker changes the size of a map control
  $$('#stoplist .stop').forEach((r) => r.classList.toggle('dim', !matches(stops[+r.dataset.i])));
  for (const pin of pins) pin.g.classList.toggle('dim', !pin.stops.some(matches));
  for (const l of legs) l.el.classList.toggle('dim', !matches(stops[l.to]));
  $$('#coverage .row4').forEach((r) => r.classList.toggle('dim', !!F.g && r.dataset.g !== F.g));
  renderDiffs();
}
function buildList() {
  const list = $('#stoplist');
  D.phases.forEach((ph, j) => {
    const mine = stops.filter((x) => x.phase_id === ph.id), row = D.by_phase[j];
    list.append(h('details', { class: 'phase', open: j === D.phases.length - 1 },
      h('summary', null, h('b', null, ph.name), h('em', null, `${mine.length} stops`, h('br'), `${nf(row.miles, 0)} mi`), icon('down'), h('small', null, ph.span)),
      h('p', null, ph.summary),
      mine.map((x) => { const fe = x.festival_id && FE[x.festival_id]; return btn({ class: 'stop', 'data-i': x.i, onclick: () => openStop(x.i) }, h('span', { class: 'n' }, x.seq), h('span', null, h('b', null, x.title), h('small', null, h('span', null, x.place.name), fe && feastTag(fe))), gospels(x)); })));
  });
}

// ---------------------------------------------------------------- charts
const tip = $('#tip');
function tipOn(el, make) {
  const show = () => { tip.replaceChildren(...make()); tip.hidden = false; const r = el.getBoundingClientRect(), w = tip.offsetWidth; tip.style.left = clamp(r.left + r.width / 2 - w / 2, 8, innerWidth - w - 8) + 'px'; tip.style.top = Math.max(8, r.top - tip.offsetHeight - 6) + 'px'; };
  el.addEventListener('pointerenter', (e) => { if (e.pointerType === 'mouse') show(); }); el.addEventListener('focus', show);
  el.addEventListener('pointerleave', () => { tip.hidden = true; }); el.addEventListener('blur', () => { tip.hidden = true; });
}
let unit = 'miles';
function renderTravel() {
  const u = unit === 'miles' ? { w: 'walk_miles', b: 'boat_miles', all: 'miles', s: 'mi', p: 0, word: 'miles' } : { w: 'walk_hours', b: 'boat_hours', all: 'hours', s: 'h', p: 0, word: 'hours' };
  const C = cols.PhaseTotals, max = Math.max(...V.phases.map((p) => p[u.all])), top = V.phases.reduce((a, b) => (b[u.w] > a[u.w] ? b : a));
  const rows = V.phases.map((p, i) => {
    const ph = D.phases[i], row = btn({ class: 'bar', 'aria-label': `${ph.name}: ${nf(p[u.w], 1)} ${u.word} on foot, ${nf(p[u.b], 1)} by boat. Show the math.`, onclick: () => inspect(`PhaseTotals!${C[u.all]}${i + 2}`) },
      h('span', { class: 'name' }, ph.short),
      h('span', { class: 'rail' }, h('i', { class: 'walk', style: `width:${p[u.w] / max * 100}%` }), p[u.b] > 0 && h('i', { class: 'boat', style: `width:${Math.max(p[u.b] / max * 100, .8)}%` })),
      h('span', { class: 'val fig', 'data-cell': `PhaseTotals!${C[u.all]}${i + 2}`, 'data-p': u.p, 'data-s': ' ' + u.s }, nf(p[u.all], u.p) + ' ' + u.s));
    tipOn(row, () => [h('b', null, ph.name), h('br'), `On foot ${nf(p[u.w], 1)} ${u.s}`, h('br'), `By boat ${nf(p[u.b], 1)} ${u.s}`]);
    return row;
  });
  const cellBtn = (key, i, p) => h('td', null, figBtn(`PhaseTotals!${C[key]}${i + 2}`, p));
  $('#travel').replaceChildren(
    h('div', { class: 'chart-head' }, h('h3', null, 'Travel by phase'),
      h('div', { class: 'seg flat', role: 'group', 'aria-label': 'Unit' }, ['miles', 'hours'].map((k) => btn({ 'aria-pressed': String(unit === k), onclick: () => { unit = k; renderTravel(); } }, k[0].toUpperCase() + k.slice(1))))),
    h('p', { class: 'sub' }, `The longest stretch on foot was the ${D.phases[V.phases.indexOf(top)].name}: ${nf(top[u.w], 0)} ${u.word}.`),
    h('div', { class: 'legend' }, h('span', null, h('i'), 'On foot'), h('span', null, h('i', { class: 'boat' }), 'By boat')),
    h('div', { class: 'bars' }, rows),
    h('details', { class: 'tv' }, h('summary', null, 'See the table'), h('div', { class: 'scroll' }, h('table', null,
      h('thead', null, h('tr', null, ['Phase', 'Foot mi', 'Boat mi', 'Foot h', 'Boat h'].map((t) => h('th', { scope: 'col' }, t)))),
      h('tbody', null, D.phases.map((ph, i) => h('tr', null, h('td', null, ph.short), cellBtn('walk_miles', i, 1), cellBtn('boat_miles', i, 1), cellBtn('walk_hours', i, 2), cellBtn('boat_hours', i, 2))),
        h('tr', null, h('td', null, h('b', null, 'All')), ['walk_miles', 'boat_miles', 'walk_hours', 'boat_hours'].map((k, j) => h('td', null, figBtn(names[k], j < 2 ? 1 : 2)))))))));
}
function renderCulture() {
  const t = V.totals;
  $('#culture').replaceChildren(
    h('h3', null, 'Whose ground he stood on'),
    h('p', { class: 'sub' }, 'The Gospels seldom say how long he stayed, so this counts stops. Each stop takes the culture of its town. ', figBtn(names.jewish_stops), ` of the ${N} were in Jewish towns.`),
    h('div', { class: 'split', role: 'img', 'aria-label': CULTURES.map((c) => `${c} ${t[c.toLowerCase() + '_stops']} stops`).join(', ') },
      CULTURES.map((c) => { const k = c.toLowerCase(), n = t[k + '_stops']; return h('i', { class: k, style: `flex:${n} 1 0` }); })),
    h('div', { class: 'rows' }, CULTURES.map((c) => { const k = c.toLowerCase(); return btn({ class: 'row', onclick: () => openView({ type: 'culture', c }) }, cultureMark(c), h('b', null, c), h('em', null, fig(names[k + '_stops']), ' stops'), h('span', { class: 'pct' }, fig(names[k + '_pct'], 1, '%'))); })));
}
let sel = N - 1;
function renderCoverage() {
  const grid = h('div', { class: 'grid4', tabindex: 0, role: 'group', 'aria-label': 'Which Gospels record each stop. Use the left and right arrow keys to move between stops and Enter to open one.' });
  for (const g of GOS) {
    grid.append(h('abbr', { class: 'gl', title: GN[g] }, GA[g]),
      h('div', { class: 'cells row4', 'data-g': g }, stops.map((x, i) => h('i', { 'data-i': i, class: (x.coverage[g] ? (x.count === 1 ? 'solo' : 'on') : '') + (i && phaseStart.includes(i) ? ' ph' : '') }))),
      h('span', { class: 'gc' }, fig(names[g + '_stops'])));
  }
  const cross = h('div', { class: 'cross' }), read = h('div', { class: 'readout', 'aria-live': 'polite' });
  grid.append(cross);
  const pick = (i) => {
    sel = clamp(i, 0, N - 1);
    const x = stops[sel], cellEl = grid.querySelector(`.cells i[data-i="${sel}"]`), gr = grid.getBoundingClientRect(), cr = cellEl.getBoundingClientRect();
    cross.style.left = (cr.left - gr.left + cr.width / 2 - 1) + 'px';
    const who = GOS.filter((g) => x.coverage[g]).map((g) => GN[g]);
    read.replaceChildren(h('div', null, h('b', null, `${x.seq}. ${x.title}`), h('small', null, who.length === 4 ? 'All four Gospels' : who.length === 1 ? `${who[0]} alone` : who.join(', '))), btn({ class: 'btn quiet', onclick: () => openStop(sel) }, 'Open'));
  };
  const at = (e) => { const c = document.elementFromPoint(e.clientX, e.clientY); if (c && c.dataset && c.dataset.i != null && grid.contains(c)) pick(+c.dataset.i); };
  grid.addEventListener('pointerdown', at); grid.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse' || e.buttons || e.pressure > 0) at(e); });
  grid.addEventListener('keydown', (e) => { if (e.key === 'ArrowRight') { e.preventDefault(); pick(sel + 1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); pick(sel - 1); } else if (e.key === 'Enter') openStop(sel); });
  $('#coverage').replaceChildren(
    h('h3', null, 'What each Gospel records'),
    h('p', { class: 'sub' }, 'One column for each stop, in order. One row for each Gospel.'),
    h('div', { class: 'legend' }, h('span', null, h('i'), 'One Gospel alone'), h('span', null, h('i', { class: 'mid' }), 'Shared'), h('span', null, h('i', { class: 'gap' }), 'Absent')),
    grid, read,
    h('div', { class: 'lines' }, GOS.map((g) => btn({ onclick: () => inspect(names['only_' + g]) }, h('b', null, GN[g]), ' gives ', fig(names['only_' + g]), V.totals['only_' + g] === 1 ? ' stop' : ' stops', ' that no other Gospel has.')),
      btn({ onclick: () => inspect(names.all_four) }, h('b', null, 'All four'), ' record ', fig(names.all_four), ' of the stops.')));
  requestAnimationFrame(() => pick(sel));
}
function renderOverlap() {
  const key = (a, b) => (a === b ? a + '_stops' : GOS.indexOf(a) < GOS.indexOf(b) ? `${a}_${b}` : `${b}_${a}`);
  $('#overlap').replaceChildren(
    h('h3', null, 'Stops two Gospels share'),
    h('p', { class: 'sub' }, 'Read across a row and down a column. The diagonal is each Gospel\'s own count.'),
    h('table', { class: 'heat' },
      h('thead', null, h('tr', null, h('th', null), GOS.map((g) => h('th', { scope: 'col' }, GN[g])))),
      h('tbody', null, GOS.map((a) => h('tr', null, h('th', { scope: 'row' }, h('abbr', { title: GN[a] }, GA[a])), GOS.map((b) => { const k = key(a, b), v = V.totals[k]; return h('td', null, btn({ style: `background:color-mix(in srgb, var(--ink) ${Math.round(v / N * 46)}%, transparent)`, 'aria-label': `${GN[a]}${a === b ? '' : ' and ' + GN[b]}: ${v} stops. Show the math.`, onclick: () => inspect(names[k]) }, v)); }))))));
}
function renderFeasts() {
  const went = V.totals.festival_trips, stay = V.totals.festivals_named - went;
  // A schematic axis in years, from the autumn before the first Passover. It places the feasts and measures nothing.
  const when = (f) => f.year - 1 + { Spring: 0, Summer: .25, Autumn: .5, Winter: .7 }[f.season], at = (y) => ((y + .5) / 3.75 * 100).toFixed(2) + '%';
  $('#feasts').replaceChildren(
    h('h3', null, 'Feasts'),
    h('p', { class: 'sub' }, 'John records the feasts, and the chronology rests on them. Jesus went up to Jerusalem for ', figBtn(names.festival_trips), ` and stayed in Galilee for ${stay}.`),
    h('div', { class: 'strip', 'aria-hidden': 'true' },
      [1, 2, 3, 4].map((y) => h('span', { style: `left:${at(y - 1)}` }, 'Year ' + y)),
      D.festivals.map((f) => s('svg', { class: 'flag' + (f.went_to_jerusalem ? '' : ' stay'), viewBox: '0 0 12 15', style: `left:${at(when(f))}` }, s('path', { d: 'M1 15V1l9.5 3.4L1 7.8' })))),
    h('div', { class: 'feasts' }, D.festivals.map((f) => btn({ class: 'feast' + (f.went_to_jerusalem ? '' : ' stay'), onclick: () => openView({ type: 'feast', id: f.id }) },
      s('svg', { viewBox: '0 0 14 18', 'aria-hidden': 'true' }, s('path', { d: 'M1.5 18V1.5l11 4-11 4' })),
      h('span', null, h('b', null, f.name), h('small', null, `${f.season}, year ${f.year}. ${f.refs[0]}`)),
      h('em', null, f.went_to_jerusalem ? 'Jerusalem' : 'Galilee')))));
}
let allDiffs = false;
function renderDiffs() {
  const list = D.differences.filter((x) => (!F.kind || x.kind === F.kind) && (!F.g || x.passages[F.g])), shown = allDiffs ? list : list.slice(0, 6);
  const card = (x) => btn({ class: 'diff', onclick: () => openView({ type: 'diff', id: x.id }) },
    h('b', null, x.title), h('p', null, x.observation),
    h('span', { class: 'tags' }, h('span', { class: 'kind' }, x.kind), h('span', { class: 'gos', role: 'img', 'aria-label': 'Passages in ' + GOS.filter((g) => x.passages[g]).map((g) => GN[g]).join(', ') }, GOS.map((g) => h('i', { class: x.passages[g] ? '' : 'no' }, GA[g])))));
  const more = list.length > shown.length && btn({ class: 'btn quiet more', onclick: () => { allDiffs = true; renderDiffs(); $$('#diffs .diff')[shown.length].focus(); } }, `Show all ${list.length}`);
  $('#diffs').replaceChildren(...(list.length ? [...shown.map(card), more].filter(Boolean)
    : [h('p', { class: 'empty' }, F.g ? `No difference of that kind touches ${GN[F.g]}. Choose another kind or another Gospel.` : 'No difference of that kind is listed.')]));
}

// ---------------------------------------------------------------- method
const places = (a) => /^wind_|_mph$/.test(a.id) ? 2 : (String(a.value).split('.')[1] || '').length; // decimals an assumption is shown with
function dial(id) {
  const a = AS[id], v = id === 'walk_mph' ? V.walk : V.boat;
  return h('div', { class: 'dial' },
    h('label', null, h('span', null, a.label), h('output', null, `${v.toFixed(2)} ${a.unit}`)),
    h('input', { type: 'range', min: a.minimum, max: a.maximum, step: a.step, value: v, 'data-assumption': id, 'aria-label': a.label, disabled: !V.hf, oninput: (e) => setAssumption(id, parseFloat(e.target.value)) }),
    h('div', { class: 'ends' }, h('span', null, `${a.minimum.toFixed(1)} ${a.unit}`), h('span', null, `${a.maximum.toFixed(1)} ${a.unit}`)));
}
const resetBtn = () => btn({ class: 'btn quiet', onclick: () => { setAssumption('walk_mph', AS.walk_mph.value); setAssumption('boat_mph', AS.boat_mph.value); } }, 'Reset the paces');
function renderMethod() {
  $('#dials').replaceChildren(
    h('h3', null, 'Change the pace'),
    h('p', { class: 'sub' }, 'Move a slider. HyperFormula recalculates every leg and every total on this page.'),
    dial('walk_mph'), dial('boat_mph'),
    h('div', { class: 'result' }, h('span', null, h('b', null, figBtn(names.total_hours, 1)), 'hours in motion'), h('span', null, h('b', null, figBtn(names.walk_hours, 1)), 'hours on foot'), h('span', null, h('b', null, figBtn(names.travel_days, 1)), 'days on the road'), resetBtn()));
  $('#assume').replaceChildren(h('h3', null, 'Assumptions'), h('p', { class: 'sub' }, 'Ten numbers drive the model. Each has a stated basis and a source.'),
    h('div', { class: 'assumes' }, D.assumptions.map((a) => btn({ class: 'assume', onclick: () => inspect(a.cell) }, h('b', null, a.label), h('em', null, fig(a.cell, places(a), ' ' + a.unit))))));
  const C = cols.Calibration;
  $('#calib').replaceChildren(h('h3', null, 'Checked against ancient distances'),
    h('p', { class: 'sub' }, 'Josephus and the Gospels give a few distances in stadia. The model has to land near them.'),
    h('div', { class: 'scroll' }, h('table', null,
      h('thead', null, h('tr', null, ['Road', 'Ancient mi', 'Model mi', 'Gap'].map((t) => h('th', { scope: 'col' }, t)))),
      h('tbody', null, D.calibration.map((c, i) => h('tr', null, h('td', null, c.label, h('small', { style: 'display:block;color:var(--ink-3)' }, `${c.stadia} stadia. ${c.enforced ? `Must land within ${c.tolerance_pct}%.` : 'For reference only.'}`)),
        h('td', null, figBtn(`Calibration!${C.attested_miles}${i + 2}`, 2)), h('td', null, figBtn(`Calibration!${C.model_miles}${i + 2}`, 2)), h('td', null, figBtn(`Calibration!${C.diff_pct}${i + 2}`, 1, '%'))))))));
  $('#notes').replaceChildren(h('h3', null, 'Method'), h('div', { style: 'margin-top:10px' }, D.method.map((m) => h('details', { class: 'note' }, h('summary', null, m.title, icon('down')), h('p', null, m.text)))));
  const kinds = [...new Set(D.citations.map((c) => c.kind))];
  $('#sources').replaceChildren(h('h3', null, 'Sources'), h('p', { class: 'sub' }, `${D.citations.length} works are cited.`),
    h('div', { style: 'margin-top:10px' }, kinds.map((k) => { const list = D.citations.filter((c) => c.kind === k); return h('details', { class: 'note' }, h('summary', null, `${k} (${list.length})`, icon('down')), h('ul', null, list.map((c) => cite(c.id)))); })));
  const pair = (label, href, text) => h('span', { class: 'pair' }, `${label}: `, h('a', { href }, text), '.');  // a label stays on the line of its link
  $('#foot').replaceChildren(
    h('p', null, pair('Data', 'ministry_data.json', 'ministry_data.json'), ' ', pair('Checks', 'verification_report.json', 'verification_report.json')),
    h('p', null, pair('License', 'LICENSE.txt', 'GNU GPL, version 3'), ' ', pair('Source', 'https://github.com/red11scout/ministry-journeys', 'this project on GitHub'), ' ',
      pair('Engine', `https://github.com/handsontable/hyperformula/tree/${D.meta.engine.split(' ').pop()}`, `${D.meta.engine} on GitHub`), ' ', pair('Notices', 'THIRD-PARTY-NOTICES.txt', 'third-party notices')),
    h('p', null, `Copyright 2026 red11scout. This page is free software. You may share it and change it under the GNU General Public License, version 3. It comes with no warranty. The source of this build is the newest tag in the project on GitHub whose name starts with 'live-'.`),
    h('p', null, `${D.meta.engine} by Handsoncode runs the formulas, under the same license. The type is Libre Franklin, under the SIL Open Font License. The notices name each part the page carries and its license. The map outlines are drawn by hand and are approximate.`),
    h('p', { class: 'mono' }, `Version ${D.meta.version}. Source hash ${D.meta.source_sha256.slice(0, 16)}.`));
}
function renderVerify() {
  const li = (ok, ...kids) => h('li', { class: ok === null ? 'wait' : '' }, icon(ok === null ? 'wait' : 'check'), h('span', null, kids));
  const live = !audit.ready ? li(null, 'The formula engine is starting in your browser.')
    : audit.error ? li(null, h('span', { class: 'bad' }, 'The formula engine did not start here. The figures shown are the verified ones from the build.'))
      : audit.mismatches.length ? li(null, h('span', { class: 'bad' }, `Your browser found ${audit.mismatches.length} cells that differ from the build. Please report it.`))
        : li(true, `Your browser ran every formula again just now. ${nf(audit.cells)} of ${nf(audit.cells)} cells match the build.`);
  $('#verify').replaceChildren(h('h3', null, 'Verification'), h('ul', { class: 'verify', style: 'margin-top:12px' },
    li(true, `Pandas and HyperFormula agree exactly on all ${nf(CHECKS.size)} formula cells and all ${nf(D.meta.sweep_points)} slider points.`),
    live,
    li(true, `${nf(D.meta.scripture_references)} Scripture references were checked against the chapter and verse counts of their books.`),
    li(true, `The build runs ${D.meta.assertions} checks. If one fails, the build stops and this page is not made. A record that breaks the schema stops it. So does an ancient distance outside its band.`)));
}

// ---------------------------------------------------------------- the drawer
const drawer = $('#drawer'), stack = [];
function openView(v) {
  if (!drawer.open) { stack.length = 0; if (wide.matches) drawer.show(); else drawer.showModal(); }
  stack.push(v); paintDrawer(); $('#d-title').focus({ preventScroll: true });
}
function closeDrawer() { if (drawer.open) drawer.close(); }
function paintDrawer() {
  const v = stack[stack.length - 1], out = VIEWS[v.type](v);
  $('#d-title').textContent = out.title;
  $('#d-meta').replaceChildren(...(out.meta || []).filter(Boolean));
  $('#d-body').replaceChildren(...out.body.filter(Boolean));
  $('#d-body').scrollTop = 0;
  $('#d-back').hidden = stack.length < 2;
  drawer.dataset.view = v.type;
  for (const t of TRIBES) t.el.classList.toggle('sel', v.type === 'tribe' && v.id === t.id);
  paintMatch();
}
const openStop = (i) => { stopIntro(); if (Math.round(T.p) !== i || T.playing) seek(i); if (drawer.open && stack.length && stack[stack.length - 1].type === 'stop') { stack[stack.length - 1] = { type: 'stop', i }; paintDrawer(); } else openView({ type: 'stop', i }); };
const inspect = (ref) => openView({ type: 'formula', ref });
$('#d-close').addEventListener('click', closeDrawer);
$('#d-back').addEventListener('click', () => { stack.pop(); paintDrawer(); });
drawer.addEventListener('click', (e) => { if (e.target === drawer) closeDrawer(); });
drawer.addEventListener('close', () => { for (const t of TRIBES) t.el.classList.remove('sel'); stack.length = 0; drawer.style.transform = ''; });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && drawer.open && !$('#tour').open) closeDrawer(); });
{ // drag the sheet down to close it
  let y0 = null;
  const head = $('#d-head');
  head.addEventListener('pointerdown', (e) => { if (wide.matches || e.target.closest('button')) return; y0 = e.clientY; head.setPointerCapture(e.pointerId); drawer.style.transition = 'none'; });
  head.addEventListener('pointermove', (e) => { if (y0 != null) drawer.style.transform = `translateY(${Math.max(0, e.clientY - y0)}px)`; });
  const end = (e) => { if (y0 == null) return; const dy = e.clientY - y0; y0 = null; drawer.style.transition = ''; if (dy > 90) closeDrawer(); else drawer.style.transform = ''; };
  head.addEventListener('pointerup', end); head.addEventListener('pointercancel', end);
}

function profile(leg) {
  const ids = [stops[leg.from].place_id, ...leg.segments.map((g) => g.to_place_id)], xs = [0];
  leg.segments.forEach((g) => xs.push(xs[xs.length - 1] + g.route_miles));
  const ys = ids.map((id) => P[id].elevation_ft), w = 320, hh = 84, top = 16, bot = 16, min = Math.min(...ys, 0), max = Math.max(...ys, 0);
  const X = (v) => 4 + v / (xs[xs.length - 1] || 1) * (w - 8), Y = (v) => top + (max - v) / ((max - min) || 1) * (hh - top - bot);
  const line = ys.map((v, i) => `${X(xs[i]).toFixed(1)} ${Y(v).toFixed(1)}`).join('L'), last = ys.length - 1;
  return s('svg', { class: 'profile', viewBox: `0 0 ${w} ${hh}`, role: 'img', 'aria-label': `Elevation along this road, from ${nf(ys[0])} feet at ${P[ids[0]].name} to ${nf(ys[last])} feet at ${P[ids[last]].name}.` },
    s('path', { class: 'area', d: `M${line}L${X(xs[last]).toFixed(1)} ${Y(min).toFixed(1)}L${X(0).toFixed(1)} ${Y(min).toFixed(1)}Z` }),
    s('path', { class: 'sea', d: `M0 ${Y(0).toFixed(1)}H${w}` }),
    s('path', { class: 'ln', d: 'M' + line }),
    s('circle', { cx: X(0), cy: Y(ys[0]), r: 3.5 }), s('circle', { cx: X(xs[last]), cy: Y(ys[last]), r: 3.5 }),
    s('text', { x: 0, y: Y(ys[0]) > hh / 2 ? Y(ys[0]) - 8 : Y(ys[0]) + 16 }, `${nf(ys[0])} ft`),
    s('text', { x: w, y: Y(ys[last]) > hh / 2 ? Y(ys[last]) - 8 : Y(ys[last]) + 16, 'text-anchor': 'end' }, `${nf(ys[last])} ft`),
    Math.abs(Y(0) - Y(ys[0])) > 16 && Math.abs(Y(0) - Y(ys[last])) > 16 && s('text', { x: w / 2, y: Y(0) - 4, 'text-anchor': 'middle' }, 'sea level'));
}
const fact = (label, value) => h('div', null, h('dt', null, label), h('dd', null, value));
const BASIS = { Text: 'A Gospel narrates this move.', Inferred: 'No Gospel narrates this move. The stops on each side imply it.', 'Stand-in': 'A Gospel narrates this move but names no town, only a district or an unnamed village. The pin stands in for it.' };
const APPROX = 'Every border here is approximate. The lists name towns, springs and brooks, and many can be placed only roughly. The lines follow Aharoni, and Rainey and Notley.';
const bpoint = (b) => h('li', null, h('b', null, b.name), ` · ${b.site} · `, h('span', { class: 'ref' }, b.ref), b.note && h('small', null, b.note));
const VIEWS = {
  tribe({ id }) {
    const t = TERR[id], here = stops.filter((x) => x.place.tribe_id === id);
    return {
      title: t.name,
      meta: [h('span', null, 'Tribal share'), ...t.refs.map((r) => h('span', { class: 'ref' }, r))],
      body: [
        sec(null, h('p', null, t.summary), t.note && h('p', null, t.note)),
        sec('Named on the border', h('ul', { class: 'bpts' }, t.points.map(bpoint))),
        t.later && sec('Later', h('ul', { class: 'bpts' }, bpoint(t.later))),
        here.length > 0 && sec('Stops of the ministry in this land', h('div', { class: 'links' }, here.map((x) => link(x.title, `Stop ${x.seq}, ${x.place.name}`, () => openStop(x.i))))),
        sec(null, h('p', { class: 'soft' }, APPROX), h('div', { class: 'links' }, link(LAND.name, LAND.refs[0], () => openView({ type: 'land' })))),
        sec('Sources', cites(t.sources)),
      ],
    };
  },
  land() {
    return {
      title: LAND.name,
      meta: [h('span', null, 'The whole land'), h('span', { class: 'ref' }, LAND.refs[0])],
      body: [
        sec(null, h('p', null, LAND.summary), h('p', null, LAND.note)),
        sec('Named on the border', h('ul', { class: 'bpts' }, LAND.points.map(bpoint))),
        sec('The twelve shares', h('div', { class: 'links' }, TRIBES.map((t) => link(t.name, t.refs.join('; '), () => openView({ type: 'tribe', id: t.id }))))),
        sec(null, h('p', { class: 'soft' }, APPROX)),
        sec('Sources', cites(LAND.sources)),
      ],
    };
  },
  stop({ i }) {
    const x = stops[i], p = x.place, leg = x.leg, fe = x.festival_id && FE[x.festival_id], L = cols.Legs, G = cols.Segments;
    const road = leg ? sec('The road here',
      h('span', { class: 'mode' }, modeMark(leg.mode === 'Boat'), leg.mode === 'Boat' ? 'By boat' : 'On foot', ` from ${stops[leg.from].place.name}`),
      h('dl', { class: 'facts' },
        fact('Route', figBtn(`Legs!${L.route_miles}${leg.row}`, 1, ' mi', 'Route miles')), fact('Time', figBtn(`Legs!${L.hours}${leg.row}`, 1, ' h', 'Hours')),
        fact('Straight line', figBtn(`Legs!${L.straight_miles}${leg.row}`, 1, ' mi', 'Straight-line miles')),
        fact('Climb', figBtn(`Legs!${L.gain_ft}${leg.row}`, 0, ' ft', 'Feet climbed')), fact('Descent', figBtn(`Legs!${L.loss_ft}${leg.row}`, 0, ' ft', 'Feet descended'))),
      leg.mode === 'Walking' && profile(leg),
      h('p', null, leg.note), h('p', { class: 'soft' }, BASIS[leg.basis]),
      h('div', { class: 'links' }, link('Show the math', 'The formula for the hours on this road', () => inspect(`Legs!${L.hours}${leg.row}`))),
      h('details', { class: 'note' }, h('summary', null, `The ${leg.segments.length === 1 ? 'one link' : leg.segments.length + ' links'} of this road`, icon('down')),
        h('div', { class: 'scroll' }, h('table', null,
          h('thead', null, h('tr', null, ['Link', 'Straight', 'Factor', 'Route', 'Climb'].map((t) => h('th', { scope: 'col' }, t)))),
          h('tbody', null, leg.segments.map((g) => h('tr', null, h('td', null, `${P[g.from_place_id].name} to ${P[g.to_place_id].name}`, h('small', { style: 'display:block;color:var(--ink-3)' }, g.road + ' road')),
            h('td', null, figBtn(`Segments!${G.straight_miles}${g.row}`, 2)), h('td', null, figBtn(`Segments!${G.factor}${g.row}`, 2)), h('td', null, figBtn(`Segments!${G.route_miles}${g.row}`, 1)), h('td', null, figBtn(`Segments!${G.gain_ft}${g.row}`, 0)))))))))
      : sec('The road here', h('p', { class: 'soft' }, x.arrival === 'start' ? 'The journey starts here. No road is counted before it.' : 'The text gives no road to this place. He appeared here after he rose, and no miles are counted.'));
    return {
      title: x.title,
      meta: [h('span', null, `Stop ${x.seq} of ${N}`), h('span', null, PH[x.phase_id].short), cultureTag(p), fe && feastTag(fe)],
      body: [
        sec(null, h('p', { class: 'soft' }, `${x.when}. ${yearText(x)}.`), h('p', null, x.summary)),
        sec('Why he went', h('p', null, x.why)),
        sec('In the text', x.events.map((ev) => h('div', { class: 'event' }, h('b', null, ev.title), h('div', { class: 'refs' }, GOS.filter((g) => ev.refs[g]).map((g) => h('span', { class: 'ref' }, ev.refs[g]))))), x.also.length > 0 && h('p', { class: 'soft' }, `See also ${x.also.join('; ')}.`)),
        sec('Across the Gospels', gospels(x), h('p', null, x.harmony_note), x.difference_ids.length > 0 && h('div', { class: 'links' }, x.difference_ids.map((id) => link(DF[id].title, DF[id].kind, () => openView({ type: 'diff', id }))))),
        fe && sec('The feast', h('div', { class: 'links' }, link(fe.name, `${fe.season}, year ${fe.year}`, () => openView({ type: 'feast', id: fe.id })))),
        sec(p.name, h('p', null, p.culture_note),
          h('dl', { class: 'facts' }, fact('Region', p.region), p.tribe_id && fact('Tribal share', btn({ class: 'inl', onclick: () => openView({ type: 'tribe', id: p.tribe_id }) }, TERR[p.tribe_id].name)), fact('Culture', p.culture), fact('Elevation', `${nf(p.elevation_ft)} ft`), fact('Position', `${p.lat.toFixed(3)}° N, ${p.lon.toFixed(3)}° E`), fact('Today', p.modern), fact('Site', p.site)),
          p.site_note && h('p', { class: 'soft' }, p.site_note)),
        road,
        sec('Sources', cites([...x.sources, ...p.sources])),
        h('div', { class: 'd-nav' },
          btn({ class: 'btn quiet', disabled: i === 0, onclick: () => seek(i - 1) }, icon('left'), 'Previous'),
          btn({ class: 'btn quiet', disabled: i === N - 1, onclick: () => seek(i + 1) }, 'Next', icon('right'))),
        !wide.matches && btn({ class: 'btn', style: 'justify-content:center', onclick: () => { closeDrawer(); mapEl.scrollIntoView({ block: 'center', behavior: reduced.matches ? 'auto' : 'smooth' }); } }, icon('pin'), 'Show it on the map'),
      ],
    };
  },
  feast({ id }) {
    const f = FE[id];
    return {
      title: f.name === 'Unnamed feast' ? 'An unnamed feast' : `${f.name} (${f.also_called})`,
      meta: [h('span', null, `${f.season}, year ${f.year}`), h('span', null, f.month), feastTag(f)],
      body: [
        sec(null, h('p', { class: 'soft' }, f.went_to_jerusalem ? 'He went up to Jerusalem for this feast.' : 'He stayed in Galilee through this feast.'), h('p', null, f.summary)),
        sec('What the feast meant', h('p', null, f.significance)),
        sec('In the text', h('div', { class: 'refs' }, f.refs.map((r) => h('span', { class: 'ref' }, r)))),
        f.stop_id && sec('On the road', h('div', { class: 'links' }, link(stops[stopIx[f.stop_id]].title, `Stop ${stopIx[f.stop_id] + 1}, ${stops[stopIx[f.stop_id]].place.name}`, () => openStop(stopIx[f.stop_id])))),
        sec('Sources', cites(f.sources)),
      ],
    };
  },
  diff({ id }) {
    const x = DF[id];
    return {
      title: x.title, meta: [h('span', { class: 'kind' }, x.kind)],
      body: [
        sec('The difference', h('p', null, x.observation), h('div', { class: 'refs' }, GOS.filter((g) => x.passages[g]).map((g) => h('span', { class: 'ref' }, x.passages[g])))),
        sec('How the accounts fit together', h('p', null, x.resolution)),
        sec('Other readings', h('p', null, x.other_views)),
        x.stop_ids.length > 0 && sec('On the road', h('div', { class: 'links' }, x.stop_ids.map((sid) => { const q = stops[stopIx[sid]]; return link(q.title, `Stop ${q.seq}, ${q.place.name}`, () => openStop(q.i)); }))),
        sec('Sources', cites(x.sources)),
      ],
    };
  },
  culture({ c }) {
    const k = c.toLowerCase(), mine = stops.filter((x) => x.place.culture === c);
    return {
      title: `${c} towns`, meta: [cultureTag({ culture: c }), h('span', null, fig(names[k + '_stops']), ' stops'), h('span', null, fig(names[k + '_pct'], 1, '%'), ' of the journey')],
      body: [
        sec(null, h('p', { class: 'soft' }, 'A stop takes the culture of its town. The count comes from the workbook.'), h('div', { class: 'links' }, link('Show the math', names[k + '_stops'], () => inspect(names[k + '_stops'])))),
        sec('Stops', h('div', { class: 'links' }, mine.map((x) => link(x.title, `Stop ${x.seq}, ${x.place.name}`, () => openStop(x.i))))),
      ],
    };
  },
  formula({ ref }) {
    const d = describe(ref), formula = V.hf ? (V.hf.doesCellHaveFormula(addr(ref)) ? V.hf.getCellFormula(addr(ref)) : null) : (() => { const c = sheets[d.sheet][d.row - 1][colIndex(d.col)]; return typeof c === 'string' && c[0] === '=' ? c : null; })();
    const v = val(ref), kpi = D.kpis.find((k) => k.cell === ref), a = d.sheet === 'Assumptions' ? D.assumptions[d.row - 2] : null;
    const pre = V.hf && formula ? [...new Map(V.hf.getCellPrecedents(addr(ref)).map((p) => [JSON.stringify(p), p])).values()] : [], deps = V.hf && formula ? assumptionsUnder(ref) : [];
    const input = (p) => {
      if (p.start) {
        const first = V.hf.simpleCellAddressToString(p.start, { includeSheetName: true }), dd = describe(first), count = (p.end.row - p.start.row + 1) * (p.end.col - p.start.col + 1);
        const range = first + ':' + V.hf.simpleCellAddressToString(p.end, { includeSheetName: false });
        const box = h('details', { class: 'note', ontoggle: (e) => { if (!e.target.open || e.target.dataset.done) return; e.target.dataset.done = 1; const kids = []; for (let r = p.start.row; r <= p.end.row; r++) for (let c = p.start.col; c <= p.end.col; c++) { const one = V.hf.simpleCellAddressToString({ sheet: p.start.sheet, row: r, col: c }, { includeSheetName: true }); kids.push(inputRow(one)); } e.target.append(h('div', null, kids)); } },
          h('summary', null, h('span', null, p.start.col === p.end.col ? dd.label : `${dd.sheet} table`, h('small', { class: 'mono', style: 'display:block;color:var(--ink-3)' }, `${range}, ${count} cells`)), icon('down')));
        return box;
      }
      return inputRow(V.hf.simpleCellAddressToString(p, { includeSheetName: true }));
    };
    return {
      title: d.label, meta: [d.ctx && h('span', null, d.ctx), h('span', { class: 'mono' }, ref)],
      body: [
        sec(null, h('div', { class: 'bigval' }, h('span', { 'data-cell': ref, 'data-p': d.p, 'data-s': '' }, typeof v === 'number' ? nf(v, d.p) : v), d.unit && h('small', null, d.unit)), kpi && h('p', null, kpi.blurb), a && h('p', null, a.basis)),
        formula ? sec('Formula', h('pre', { class: 'formula', id: 'f-formula' }, formula.split(/([,+*])/).map((t, i) => (i % 2 ? [t, h('wbr')] : t)) /* a long formula breaks after a comma or an operator, never inside a name */)) : sec('Formula', h('p', { class: 'soft' }, a ? 'This cell is an input. It holds a number, and the formulas read it.' : 'This cell holds a value from the dataset. The formulas read it.')),
        pre.length > 0 && sec('Inputs', h('div', null, pre.map(input))),
        deps.length > 0 && sec('It rests on', h('div', { class: 'links' }, deps.map((x) => link(x.label, fig(x.cell, places(x), ' ' + x.unit), () => inspect(x.cell))))),
        (deps.some((x) => x.id === 'walk_mph') || deps.some((x) => x.id === 'boat_mph')) && sec('Try another pace', deps.some((x) => x.id === 'walk_mph') && dial('walk_mph'), deps.some((x) => x.id === 'boat_mph') && dial('boat_mph'), resetBtn()),
        formula && sec('Checked twice', h('div', { class: 'match', id: 'f-match' })),
        a && sec('Sources', cites(a.sources)),
        !a && formula && sec('The engine', cites([D.meta.engine_citation])),
      ],
    };
  },
};
function inputRow(ref) {
  const d = describe(ref), v = val(ref), hasMath = V.hf && V.hf.doesCellHaveFormula(addr(ref));
  const kids = [h('b', null, d.ctx ? `${d.label}, ${d.ctx}` : d.label), h('em', { 'data-cell': typeof v === 'number' ? ref : null, 'data-p': d.p, 'data-s': d.unit ? ' ' + d.unit : '' }, typeof v === 'number' ? nf(v, d.p) + (d.unit ? ' ' + d.unit : '') : String(v)), h('small', null, ref)];
  return hasMath || d.sheet === 'Assumptions' ? btn({ class: 'input', onclick: () => inspect(ref) }, kids) : h('div', { class: 'input' }, kids);
}
function paintMatch() {
  const box = $('#f-match'), v = stack[stack.length - 1];
  if (!box || !v || v.type !== 'formula') return;
  const live = val(v.ref), pd = pandas(v.ref), show = (n) => (typeof n === 'number' ? raw(n) : String(n));
  if (!V.hf) box.replaceChildren(icon('wait'), h('span', null, 'The formula engine is starting. This figure is the one Pandas computed.'));
  else if (!pd) box.replaceChildren(icon('wait'), h('span', null, `HyperFormula computes ${show(live)} at the paces you set. Pandas checked this cell at the default paces, where both gave ${show(CHECKS.get(v.ref))}.`));
  else if (pd.value === live) box.replaceChildren(icon('check'), h('span', null, `Pandas computed ${show(pd.value)}${pd.at ? ` at ${pd.at}` : ''}. HyperFormula computes ${show(live)} from the formula above. They match exactly.`));
  else box.replaceChildren(icon('wait'), h('span', { class: 'bad' }, `Pandas computed ${show(pd.value)} and HyperFormula computes ${show(live)}. They differ. Please report it.`));
  box.dataset.state = !V.hf ? 'wait' : !pd ? 'live' : pd.value === live ? 'match' : 'differ';
}
const UNITS = [[/^path_miles$/, 'mi', 2], [/miles$|_mi$/, 'mi', 1], [/hours$/, 'h', 2], [/_ft$|^elev/, 'ft', 0], [/_pct$/, '%', 1], [/^travel_days$/, 'days', 1], [/_mph$/, 'mph', 2], [/^factor$|^wind_/, '', 2], [/^lat|^lon/, '°', 4], [/^stadia$/, 'stadia', 0]];
function describe(ref) {
  const { sheet, col, row } = splitRef(ref), key0 = Object.keys(cols[sheet]).find((k) => cols[sheet][k] === col);
  let key = key0, label = (labels[sheet] && labels[sheet][key0]) || key0, ctx = '';
  if (sheet === 'Totals') { key = sheets.Totals[row - 1][0]; label = labels.Totals[key] || key; }
  else if (sheet === 'Assumptions') { key = D.assumptions[row - 2].id; label = D.assumptions[row - 2].label; }
  else if (sheet === 'Legs') { const l = legs[row - 2]; ctx = `Leg ${l.seq}, ${stops[l.from].place.name} to ${stops[l.to].place.name}`; }
  else if (sheet === 'Segments') { const g = sheets.Segments[row - 1]; ctx = `${P[g[2]].name} to ${P[g[3]].name}`; }
  else if (sheet === 'Places') ctx = D.places[row - 2].name;
  else if (sheet === 'Stops') ctx = `Stop ${row - 1}, ${stops[row - 2].title}`;
  else if (sheet === 'PhaseTotals') ctx = D.phases[row - 2].name;
  else if (sheet === 'Calibration') ctx = D.calibration[row - 2].label;
  else if (sheet === 'Festivals') ctx = D.festivals[row - 2].name;
  const u = UNITS.find(([re]) => re.test(key)) || [null, '', 0];
  const a = sheet === 'Assumptions' ? D.assumptions[row - 2] : null;
  return { sheet, col, row, key, label, ctx, unit: a ? a.unit : u[1], p: a ? places(a) : key === 'straight_miles' && sheet !== 'Legs' && sheet !== 'Totals' ? 2 : key === 'model_miles' || key === 'attested_miles' ? 2 : u[2] };
}
const under = new Map();
// Every assumption a cell rests on, however far down. Three reads are narrowed to what they use:
// a winding factor reads one row of the table, a leg's hours read the speed of its own mode,
// and a conditional sum reads only the rows that meet its conditions.
function assumptionsUnder(ref) {
  if (under.has(ref)) return under.get(ref);
  const hf = V.hf, seen = new Set(), found = new Set(), todo = [addr(ref)];
  const A = hf.getSheetId('Assumptions'), LEGS = hf.getSheetId('Legs'), hoursCol = colIndex(cols.Legs.hours), boatRow = splitRef(names.boat_mph).row - 1;
  const roadOf = { [hf.getSheetId('Segments')]: ['Segments', colIndex(cols.Segments.road)], [hf.getSheetId('Calibration')]: ['Calibration', colIndex(cols.Calibration.road)] };
  const range = (text, sheet) => { const m = /^(?:(\w+)!)?\$?([A-Z]+)\$?(\d+):\$?[A-Z]+\$?(\d+)$/.exec(text); return { sheet: m[1] ? hf.getSheetId(m[1]) : sheet, col: colIndex(m[2]), row: +m[3] - 1, last: +m[4] - 1 }; };
  const wanted = (text, c) => text[0] === '"' ? text.slice(1, -1) : hf.getCellValue({ sheet: c.sheet, col: colIndex(/[A-Z]+/.exec(text)[0]), row: +/\d+/.exec(text)[0] - 1 });
  while (todo.length) {
    const c = todo.pop(), key = `${c.sheet}:${c.col}:${c.row}`;
    if (seen.has(key)) continue;
    seen.add(key);
    if (c.sheet === A) { if (c.col === 1) found.add(c.row - 1); continue; }
    if (!hf.doesCellHaveFormula(c)) continue;
    const sum = /^=(?:ROUND\()?SUMIFS?\(([^()]*)\)(?:,\d+\))?$/.exec(hf.getCellFormula(c));
    if (sum) {
      const args = sum[1].split(','), ifs = args.length > 3, target = range(ifs ? args[0] : args[2], c.sheet), tests = [];
      for (let i = ifs ? 1 : 0; i < (ifs ? args.length : 2); i += 2) tests.push([range(args[i], c.sheet), wanted(args[i + 1], c)]);
      for (let r = 0; r <= target.last - target.row; r++) if (tests.every(([rg, want]) => hf.getCellValue({ sheet: rg.sheet, col: rg.col, row: rg.row + r }) === want)) todo.push({ sheet: target.sheet, col: target.col, row: target.row + r });
      continue;
    }
    for (const p of hf.getCellPrecedents(c)) {
      if (!p.start) {
        const otherMode = c.sheet === LEGS && c.col === hoursCol && p.sheet === A && (legs[c.row - 1].mode === 'Boat') !== (p.row === boatRow);
        if (!otherMode) todo.push(p);
      } else if (p.start.sheet === A && roadOf[c.sheet]) {
        const [sheet, col] = roadOf[c.sheet];
        found.add(D.assumptions.findIndex((x) => x.id === 'wind_' + sheets[sheet][c.row][col]));
      } else for (let r = p.start.row; r <= p.end.row; r++) for (let q = p.start.col; q <= p.end.col; q++) todo.push({ sheet: p.start.sheet, row: r, col: q });
    }
  }
  const list = [...found].sort((x, y) => x - y).map((i) => D.assumptions[i]).filter(Boolean);
  under.set(ref, list);
  return list;
}

// ---------------------------------------------------------------- tour, hints, theme
const TOUR = [
  ['#map', 'This is the land he walked. Solid lines are roads and dashed lines are boat crossings. Tap a pin to open a stop.'],
  ['#transport', 'Press play, or drag the line through the years. The map and the totals move with it.'],
  ['#kpis', 'Every number has its math behind it. Tap one to read the formula, the inputs and the sources.'],
  ['#filter .chips', 'Choose a Gospel to see which stops it records.'],
  ['#tour-btn, #theme-btn', 'The moon switches to the dark theme. The compass runs this tour again.'],
];
const tour = $('#tour'), hole = $('#tour-hole');
let tourAt = -1;
function tourPlace() {
  if (tourAt < 0) return;
  const els = $$(TOUR[tourAt][0]), rects = els.map((e) => e.getBoundingClientRect());
  const r = { left: Math.min(...rects.map((q) => q.left)) - 6, top: Math.min(...rects.map((q) => q.top)) - 6, right: Math.max(...rects.map((q) => q.right)) + 6, bottom: Math.max(...rects.map((q) => q.bottom)) + 6 };
  Object.assign(hole.style, { left: r.left + 'px', top: r.top + 'px', width: r.right - r.left + 'px', height: r.bottom - r.top + 'px' });
  const cw = tour.offsetWidth, ch = tour.offsetHeight, below = r.bottom + 12 + ch < innerHeight, above = r.top - 12 - ch > 0, beside = !below && !above && r.right + 12 + cw < innerWidth;
  tour.style.left = (beside ? r.right + 12 : clamp(r.left, 12, innerWidth - cw - 12)) + 'px';
  tour.style.top = (below ? r.bottom + 12 : above ? r.top - 12 - ch : beside ? clamp(r.top, 12, innerHeight - ch - 12) : innerHeight - ch - 12) + 'px';
}
function tourStep(i) {
  tourAt = i;
  $('#tour-text').textContent = TOUR[i][1];
  $('#tour-count').textContent = `${i + 1} of ${TOUR.length}`;
  $('#tour-next').textContent = i === TOUR.length - 1 ? 'Done' : 'Next';
  $(TOUR[i][0]).scrollIntoView({ block: 'center', behavior: 'auto' });
  requestAnimationFrame(tourPlace);
}
function tourStart() {
  stopIntro(); pause(); closeDrawer();
  hole.hidden = false; tour.showModal(); tourStep(0); $('#tour-next').focus();
}
function tourEnd() {
  if (tourAt < 0) return;
  tourAt = -1; hole.hidden = true; if (tour.open) tour.close();
  store.set('tour', '1'); scrollTo({ top: 0, behavior: 'auto' }); showHints();
}
$('#tour-next').addEventListener('click', () => (tourAt === TOUR.length - 1 ? tourEnd() : tourStep(tourAt + 1)));
$('#tour-skip').addEventListener('click', tourEnd);
tour.addEventListener('close', tourEnd);
$('#tour-btn').addEventListener('click', tourStart);
addEventListener('scroll', tourPlace, { passive: true }); addEventListener('resize', tourPlace);

// Each hint sits in the page under the thing it points at, so it covers nothing.
const HINTS = { math: ['#kpis', 'Tap a number to see its formula.'], scrub: ['#transport', 'Drag the line to move through the years.'], gospel: ['#filter .chips', 'Choose a Gospel to see what it records.'] };
function showHints() {
  for (const [id, [target, text]] of Object.entries(HINTS)) {
    if (store.get('hint.' + id) || $('#hint-' + id)) continue;
    $(target).after(h('p', { class: 'hint', id: 'hint-' + id }, h('span', null, text), btn({ 'aria-label': 'Dismiss this hint', onclick: () => dismissHint(id) }, icon('x'))));
  }
}
function dismissHint(id) { const el = $('#hint-' + id); if (el) el.remove(); store.set('hint.' + id, '1'); }
let introDone = false;
function afterIntro() {
  if (introDone) return;
  introDone = true;
  if (store.get('tour')) return showHints();
  if (drawer.open) return drawer.addEventListener('close', () => setTimeout(tourStart, 250), { once: true });
  setTimeout(() => { if (!store.get('tour') && tourAt < 0) tourStart(); }, 350);
}
function syncTheme() {
  const dark = root.dataset.theme === 'dark';
  $('meta[name="theme-color"]').content = dark ? '#121316' : '#ffffff';
  $('#theme-btn').setAttribute('aria-label', dark ? 'Switch to the light theme' : 'Switch to the dark theme');
  $('#theme-btn').setAttribute('aria-pressed', String(dark));
}
$('#theme-btn').addEventListener('click', () => {
  root.classList.add('theming');
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  store.set('theme', root.dataset.theme); syncTheme();
  setTimeout(() => root.classList.remove('theming'), 380);
});
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', (e) => { if (!store.get('theme')) { root.dataset.theme = e.matches ? 'dark' : 'light'; syncTheme(); } });

// ---------------------------------------------------------------- start
buildMap(); buildKpis(); buildTransport(); buildList(); renderFilter();
renderTravel(); renderCulture(); renderCoverage(); renderOverlap(); renderFeasts(); renderDiffs(); renderMethod(); renderVerify();
syncTheme(); measureLabels();
T.intro = !reduced.matches; T.p = T.intro ? 0 : N - 1; // the route is inked in once, on load
resize(); onStop(N - 1, true); paint();
if (store.get('tour')) showHints();
new ResizeObserver(resize).observe(mapEl);
document.fonts.ready.then(() => { measureLabels(); decide(); position(); });
window.__mj = {
  audit, T, V, cam, view, F, seek, play, pause, openStop, inspect, setAssumption, setFilter, setView, tourStart, closeDrawer,
  totals: () => ({ ...V.totals }), legHours: () => [...V.hours], tourAt: () => tourAt, soFar: () => soFar(T.p), pins, legs,
  stepBy, stepPhase, setFull, full: () => ({ on: full, fake }), layer, openGoto, xy, openTribe: (id) => openView({ type: 'tribe', id }),
  restsOn: (ref) => assumptionsUnder(ref).map((a) => a.id), covered, labels: labelItems,
};
// First paint shows the land. Then the engine starts, and the journey is inked over the map.
requestAnimationFrame(() => setTimeout(() => { bootEngine(); intro(); }, 60));
})();
