"""Headless QA gate for index.html.

Run `uv run qa_check.py`. It drives the built page in Chrome at 390x844 and 1440x900, in the light
and the dark theme, and exits 0 only when every check passes. Every expected value is recomputed
here from ministry_data.json, so the page is checked against the build and not against itself.

Results go to qa/qa_report.json and screenshots to qa/screenshots/.

Set QA_URL to run the same gate against a served copy: `QA_URL=https://example.org/ uv run qa_check.py`.
That run writes qa/qa_report.live.json.
"""

from __future__ import annotations

import json
import os
import re
import statistics
import sys
import time
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

from playwright.sync_api import sync_playwright

from build_data import xl_round
from voice import lint

ROOT = Path(__file__).resolve().parent
D = json.loads((ROOT / "ministry_data.json").read_text())
REPORT = json.loads((ROOT / "verification_report.json").read_text())
URL = os.environ.get("QA_URL") or (ROOT / "index.html").as_uri()
OUT = ROOT / "qa"
SHOTS = OUT / "screenshots"

GOS = ["matthew", "mark", "luke", "john"]
GN = {"matthew": "Matthew", "mark": "Mark", "luke": "Luke", "john": "John"}
CULTURES = ["Jewish", "Samaritan", "Gentile", "Mixed"]
STOPS, LEGS, N = D["stops"], D["legs"], len(D["stops"])
PLACE = {p["id"]: p for p in D["places"]}
ASSUME = {a["id"]: a for a in D["assumptions"]}
FEAST = {f["id"]: f for f in D["festivals"]}
IDX = {s["id"]: i for i, s in enumerate(STOPS)}
LEG_TO = {IDX[leg["to_stop_id"]]: leg for leg in LEGS}
PHASE_IDS = [p["id"] for p in D["phases"]]
PHASE_START = [next(i for i, s in enumerate(STOPS) if s["phase_id"] == p) for p in PHASE_IDS]
VISITS: dict[str, list[int]] = {}
for _i, _s in enumerate(STOPS):
    VISITS.setdefault(_s["place_id"], []).append(_i)
BOOK = D["workbook"]
HOURS = BOOK["columns"]["Legs"]["hours"]
PANDAS = {f"{sheet}!{at}": value for sheet, at, value in BOOK["checks"]}  # what Pandas computed for every formula cell
WALK, BOAT, CLIMB = (ASSUME[k]["value"] for k in ("walk_mph", "boat_mph", "climb_ft_per_hour"))
BG = {"light": "rgb(255, 255, 255)", "dark": "rgb(18, 19, 22)"}
META = {"light": "#ffffff", "dark": "#121316"}
LAKE = ["capernaum", "tabgha", "gennesaret", "magdala", "mount_beatitudes", "chorazin", "bethsaida", "bethsaida_plain", "gergesa", "decapolis_shore"]
READY = "window.__mj && __mj.audit.ready && !__mj.T.intro"
SEEN = "try { localStorage.setItem('mj.tour', '1'); for (const k of ['math', 'scrub', 'gospel']) localStorage.setItem('mj.hint.' + k, '1'); } catch (e) {}"
OPEN_ALL = "(root) => document.querySelectorAll(root + ' details').forEach((d) => { d.open = true; })"

results: list[dict] = []
facts: dict[str, dict] = {}
prose: list[tuple[str, str]] = []  # (where it was read, text) for the voice lint


def check(run: str, name: str, ok, detail="") -> bool:
    results.append({"run": run, "check": name, "ok": bool(ok), "detail": "" if ok else str(detail)[:1200]})
    if not ok:
        print(f"  FAIL [{run}] {name}: {str(detail)[:700]}")
    return bool(ok)


def nf(x: float, p: int = 0) -> str:  # the page's number format
    return f"{xl_round(x, p) or 0:,.{p}f}".replace("-", "−")


def num(text: str) -> float:
    return float(text.replace(",", "").replace("−", "-"))


def cell(ref: str):  # a workbook cell as the build wrote it
    sheet, col, row = re.fullmatch(r"(\w+)!([A-Z]+)(\d+)", ref).groups()
    index = 0
    for c in col:
        index = index * 26 + ord(c) - 64
    return BOOK["sheets"][sheet][int(row) - 1][index - 1]


def journey_at(i: int) -> list[str]:  # the four totals the page must show at stop i
    walk = boat = hours = 0.0
    fest = 0
    for j in range(i + 1):
        leg = LEG_TO.get(j)
        if leg:
            walk, boat, hours = leg["cum_walk_miles"], leg["cum_boat_miles"], leg["cum_hours"]
        f = STOPS[j]["festival_id"]
        fest += bool(f and FEAST[f]["went_to_jerusalem"])
    return [nf(walk), nf(boat), nf(hours), str(fest)]


def shown_ok(ref: str, text: str) -> bool:  # an input the inspector shows, against the build: Pandas for a formula cell, the sheet for a plain one
    want = PANDAS.get(ref, cell(ref))
    if isinstance(want, str):
        return text == want
    m = re.match(r"[−-]?[\d,]*\.?\d+", text)
    return bool(m) and num(m[0]) == xl_round(want, len(m[0].split(".")[1]) if "." in m[0] else 0)


def leg_hours(walk: float, boat: float) -> list[float]:  # the model, by hand
    return [xl_round(l["route_miles"] / boat, 2) if l["mode"] == "Boat" else xl_round(l["route_miles"] / walk + l["gain_ft"] / CLIMB, 2) for l in LEGS]


def rgb(code: str) -> list[float]:
    code = code.strip().lstrip("#")
    return [int(code[i:i + 2], 16) for i in (0, 2, 4)]


def lum(c) -> float:
    f = lambda v: v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4
    return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2])


def ratio(a, b) -> float:
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + .05) / (lo + .05)


def mix(top, base, a):
    return [t * a + b * (1 - a) for t, b in zip(top, base)]


# ---------------------------------------------------------------- what the page is asked

JS_STATE = r"""() => {
  const r = (s) => { const b = document.querySelector(s).getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }, cs = getComputedStyle(document.body);
  return { vh: innerHeight, vw: innerWidth, y: scrollY, kpis: r('#kpis'), map: r('#map'), transport: r('#transport'),
    texts: [...document.querySelectorAll('#kpis .kpi b')].map((b) => b.textContent), labels: [...document.querySelectorAll('#kpis .kpi span')].map((b) => b.textContent),
    theme: document.documentElement.dataset.theme, bg: cs.backgroundColor, meta: document.querySelector('meta[name=theme-color]').content,
    stored: localStorage.getItem('mj.theme'), tour: document.getElementById('tour').open, hints: [...document.querySelectorAll('.hint')].map((e) => e.id),
    hintText: [...document.querySelectorAll('.hint span')].map((e) => e.textContent), themeLabel: document.getElementById('theme-btn').getAttribute('aria-label') };
}"""

JS_TOUR = r"""() => {
  const t = document.getElementById('tour'), hole = document.getElementById('tour-hole'), b = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  return { open: t.open, at: __mj.tourAt(), count: document.getElementById('tour-count').textContent, text: document.getElementById('tour-text').textContent,
    next: document.getElementById('tour-next').textContent, card: b(t), hole: hole.hidden ? null : b(hole), vw: innerWidth, vh: innerHeight,
    stored: localStorage.getItem('mj.tour'), hints: document.querySelectorAll('.hint').length, y: scrollY };
}"""

JS_PLAY = r"""() => ({ p: __mj.T.p, playing: __mj.T.playing, pressed: document.getElementById('play').getAttribute('aria-pressed'), label: document.getElementById('play').getAttribute('aria-label'),
  view: __mj.view.mode, follow: document.querySelector('#views [data-view=follow]').getAttribute('aria-pressed'), kpis: [...document.querySelectorAll('#kpis .kpi b')].map((b) => b.textContent),
  hint: !!document.getElementById('hint-scrub') })"""

JS_FRAMES = r"""() => new Promise((done) => { const ts = []; const f = (t) => { ts.push(t); if (ts.length < 90) requestAnimationFrame(f); else done(ts); }; requestAnimationFrame(f); })"""

JS_SYNC = r"""() => { const out = [], scrub = document.getElementById('scrub'), q = (s) => [...document.querySelectorAll(s)];
  for (let i = 0; i <= +scrub.max; i++) {
    scrub.value = i; scrub.dispatchEvent(new Event('input', { bubbles: true }));
    const leg = __mj.legs.find((l) => l.to === i), pin = __mj.pins.find((p) => p.stops.some((s) => s.i === i));
    out.push({ kpis: q('#kpis .kpi b').map((b) => b.textContent), title: document.querySelector('#now h3').textContent, thumb: parseFloat(document.getElementById('thumb').style.left),
      done: q('#g-legs .leg.done').length, here: q('#g-pins .pin.here').map((g) => g.id), cur: q('#stoplist .stop.cur').map((r) => +r.dataset.i),
      chip: q('#phases .chip').findIndex((c) => c.getAttribute('aria-pressed') === 'true'), valuetext: scrub.getAttribute('aria-valuetext'),
      me: document.getElementById('me').getAttribute('transform'), pin: pin.g.getAttribute('transform'), hi: document.getElementById('hi').getAttribute('d') === (leg ? leg.d : ''),
      feast: !!document.getElementById('hi-feast').getAttribute('d'), todo: q('#g-pins .pin.todo').length, p: __mj.T.p });
  }
  return out; }"""

JS_FILTER = r"""() => { const q = (s) => [...document.querySelectorAll(s)], c = document.querySelector('#filter .check input');
  return { rows: q('#stoplist .stop:not(.dim)').map((r) => +r.dataset.i), pins: q('#g-pins .pin.dim').map((g) => g.id.slice(4)).sort(), legs: q('#g-legs .leg.dim').length,
    line: document.querySelector('#filter .line').textContent, pressed: q('#filter .chips .chip[aria-pressed=true]').map((e) => e.textContent),
    pressed2: q('#diff-filter .chips:last-child .chip[aria-pressed=true]').map((e) => e.textContent), only: [c.checked, c.disabled],
    cards: q('#diffs .diff > b').map((b) => b.textContent), more: (document.querySelector('#diffs .more') || {}).textContent || null,
    empty: (document.querySelector('#diffs .empty') || {}).textContent || null, rows4: q('#coverage .row4.dim').length, g: __mj.F.g, mark: document.getElementById('map-filter').hidden ? null : document.getElementById('map-filter').textContent };
}"""

JS_DRAWER = r"""() => { const d = document.getElementById('drawer'), q = (s) => d.querySelector(s), qq = (s) => [...d.querySelectorAll(s)], t = (e) => (e ? e.textContent : null);
  const part = (name) => qq('#d-body section').find((x) => t(x.querySelector('h3')) === name), rests = part('It rests on'), inputs = part('Inputs');
  const r = d.getBoundingClientRect(), c = q('#d-close').getBoundingClientRect(), top = document.elementFromPoint(c.left + c.width / 2, c.top + c.height / 2);
  return { open: d.open, modal: d.open && d.matches(':modal'), view: d.dataset.view || null, title: t(q('#d-title')), meta: qq('#d-meta > *').map(t), back: !q('#d-back').hidden,
    big: t(q('.bigval span')), formula: t(q('#f-formula')), state: q('#f-match') ? q('#f-match').dataset.state : null, match: t(q('#f-match')),
    heads: qq('#d-body h3').map(t), paras: qq('#d-body p').map(t), refs: qq('#d-body .ref').map(t), inputs: inputs ? inputs.querySelectorAll('.input, details').length : 0,
    rests: rests ? [...rests.querySelectorAll('.link > span')].map((x) => x.firstChild.textContent) : [], cites: qq('#d-body li.cite').length,
    dials: qq('#d-body input[data-assumption]').map((e) => e.dataset.assumption), mode: t(q('.mode')),
    facts: Object.fromEntries(qq('#d-body dl.facts > div').map((x) => [t(x.querySelector('dt')), t(x.querySelector('dd'))])),
    lead: [q('#d-title').getBoundingClientRect().left + parseFloat(getComputedStyle(q('#d-title')).paddingLeft), q('#d-body').getBoundingClientRect().left + parseFloat(getComputedStyle(q('#d-body')).paddingLeft)],
    inputRefs: inputs ? [...inputs.querySelectorAll('.input > small, summary small')].map(t) : [],
    rect: [r.left, r.top, r.right, r.bottom], closeOnTop: !!top && q('#d-close').contains(top), vw: innerWidth, vh: innerHeight };
}"""

JS_INPUTS = r"""async () => { const sec = [...document.querySelectorAll('#d-body section')].find((x) => x.querySelector('h3') && x.querySelector('h3').textContent === 'Inputs');
  if (!sec) return [];
  sec.querySelectorAll('details').forEach((x) => { x.open = true; });  // a range opens into its cells
  await new Promise((r) => setTimeout(r, 80));
  return [...sec.querySelectorAll('.input')].map((x) => [x.querySelector('small').textContent, x.querySelector('em').textContent]); }"""

JS_PACE = r"""() => ({ t: __mj.totals(), h: __mj.legHours(), walk: __mj.V.walk, boat: __mj.V.boat,
  shown: [...document.querySelectorAll('#dials .result .fig')].map((e) => e.textContent), out: [...document.querySelectorAll('#dials output')].map((e) => e.textContent) })"""

JS_FOCUS = r"""() => { const e = document.activeElement, s = getComputedStyle(e);
  return { id: e.id, cls: typeof e.className === 'string' ? e.className : '', href: e.getAttribute('href'), ring: s.outlineStyle !== 'none' && parseFloat(s.outlineWidth) >= 2, top: e.getBoundingClientRect().top,
    kbd: [...document.querySelectorAll('.pin.kbd')].map((g) => g.id), active: document.getElementById('svg').getAttribute('aria-activedescendant') }; }"""

JS_OVERFLOW = r"""() => { const vw = document.documentElement.clientWidth, out = [];
  for (const el of document.querySelectorAll('body *')) {
    if (el instanceof SVGElement && !(el instanceof SVGSVGElement)) continue; // drawn shapes are clipped by their own svg
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height || (r.right <= vw + .5 && r.left >= -.5)) continue;
    let clipped = false;
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) if (getComputedStyle(p).overflowX !== 'visible') { clipped = true; break; }
    if (!clipped) out.push(el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + '.' + (el.getAttribute('class') || '') + ` ${Math.round(r.left)}..${Math.round(r.right)}`);
  }
  return { doc: document.documentElement.scrollWidth, body: document.body.scrollWidth, vw, out }; }"""

JS_TARGETS = r"""(root) => { const out = [], seen = new Set(), sel = ['button', 'a[href]', 'input', 'summary', '[tabindex="0"]'].map((s) => root + ' ' + s).join(', ');
  const tag = (e) => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className ? '.' + e.className.trim().replace(/\s+/g, '.') : '');
  for (const el of document.querySelectorAll(sel)) {
    const t = el.type === 'checkbox' ? el.closest('label') : el;
    if (seen.has(t) || el.disabled || t.classList.contains('skip') || t instanceof SVGElement || !t.getClientRects().length) continue;
    seen.add(t);
    t.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
    const r = t.getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
    const mine = (x, y) => { const e = document.elementFromPoint(x, y); return !!e && t.contains(e); };
    const span = (dx, dy) => { let n = 0; while (n < 48 && mine(cx + dx * (n + 1), cy + dy * (n + 1))) n++; if (n < 48) while (mine(cx + dx * (n + .25), cy + dy * (n + .25))) n += .25; return n; };
    const hit = mine(cx, cy), top = document.elementFromPoint(cx, cy);
    out.push({ el: tag(t), label: (t.getAttribute('aria-label') || t.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 36), hit, w: hit ? span(-1, 0) + span(1, 0) + .25 : 0, h: hit ? span(0, -1) + span(0, 1) + .25 : 0,
      box: [Math.round(r.width), Math.round(r.height)], under: hit || !top ? null : tag(top), within: tag(t.parentElement) });
  }
  return out; }"""

JS_CONTRAST = r"""(root) => {
  const parse = (c) => {
    let m = /^rgba?\(([^)]+)\)$/.exec(c);
    if (m) { const p = m[1].split(/[\s,\/]+/).filter(Boolean).map(parseFloat); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; }
    m = /^color\(srgb ([^)]+)\)$/.exec(c);
    if (m) { const p = m[1].split(/[\s\/]+/).filter(Boolean).map(parseFloat); return [p[0] * 255, p[1] * 255, p[2] * 255, p.length > 3 ? p[3] : 1]; }
    return null; };
  const over = (f, b, a) => [f[0] * a + b[0] * (1 - a), f[1] * a + b[1] * (1 - a), f[2] * a + b[2] * (1 - a), 1];
  const lum = (c) => { const f = (v) => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const ground = (el) => { const layers = [];
    for (let e = el; e; e = e.parentElement) { const c = parse(getComputedStyle(e).backgroundColor); if (c && c[3] > 0) { layers.push(c); if (c[3] >= 1) break; } }
    let base = [255, 255, 255, 1]; for (const l of layers.reverse()) base = over(l, base, l[3]); return base; };
  const seen = new Map(), walker = document.createTreeWalker(document.querySelector(root), NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const el = n.parentElement, text = n.textContent.trim();
    if (!text || el.closest('svg, script, style, noscript, :disabled') || !el.getClientRects().length) continue;
    const s = getComputedStyle(el), fg0 = parse(s.color);
    if (s.visibility === 'hidden' || !fg0) continue;
    let op = fg0[3]; for (let e = el; e; e = e.parentElement) op *= parseFloat(getComputedStyle(e).opacity);
    const bg = ground(el), fg = over(fg0, bg, op), a = lum(fg), b = lum(bg), ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05);
    const size = parseFloat(s.fontSize), need = size >= 24 || (size >= 18.66 && +s.fontWeight >= 700) ? 3 : 4.5, key = fg.map(Math.round) + '|' + bg.map(Math.round) + '|' + need;
    if (!seen.has(key)) seen.set(key, { ratio: +ratio.toFixed(2), need, text: text.slice(0, 32), ink: 'rgb(' + fg.slice(0, 3).map(Math.round) + ')', on: 'rgb(' + bg.slice(0, 3).map(Math.round) + ')', el: el.tagName.toLowerCase() + '.' + el.className, size });
  }
  const all = [...seen.values()];
  return { pairs: all.length, fails: all.filter((x) => x.ratio < x.need), min: Math.min(...all.map((x) => x.ratio)) }; }"""

JS_SVG = r"""() => { const bad = [], geom = ['d', 'transform', 'x', 'y', 'cx', 'cy', 'r', 'rx', 'width', 'height', 'viewBox', 'points', 'dy', 'patternTransform', 'style'], okD = /^[MmLlHhVvCcSsQqTtAaZz0-9eE\s,.+-]*$/;
  const all = document.querySelectorAll('svg, svg *');
  for (const el of all) {
    const who = el.tagName + (el.id ? '#' + el.id : '') + (el.getAttribute('class') ? '.' + el.getAttribute('class') : '');
    for (const a of geom) { const v = el.getAttribute(a); if (v != null && /NaN|undefined|Infinity|null/.test(v)) bad.push(`${who} ${a}="${v.slice(0, 50)}"`); }
    if (el.tagName === 'use') { const id = (el.getAttribute('href') || '').slice(1); if (!id || !document.getElementById(id)) bad.push(who + ' points at nothing'); }
    if (el.tagName === 'path') { const d = el.getAttribute('d');
      if (d == null) bad.push(who + ' has no d'); else if (!okD.test(d)) bad.push(who + ' has a malformed d');
      else { let n; try { n = el.getTotalLength(); } catch (e) { n = NaN; } if (!isFinite(n)) bad.push(who + ' has no finite length'); } }
    if (el.tagName === 'text' && !el.textContent.trim()) bad.push(who + ' is empty');
    if (el.tagName === 'svg' && el.getClientRects().length && el.getAttribute('width') !== '0') { const r = el.getBoundingClientRect(); if (!(r.width > 0 && r.height > 0)) bad.push(who + ' has no size'); }
  }
  return { bad, count: all.length, pins: [...document.querySelectorAll('#g-pins .pin')].map((g) => [g.id.slice(4), g.getAttribute('class').split(' ')[1], g.querySelector('.shape').tagName]),
    legs: __mj.legs.map((l) => [l.mode, l.el.classList.contains('boat'), getComputedStyle(l.el).strokeDasharray !== 'none']), hit: Math.min(...[...document.querySelectorAll('#g-pins .hit')].map((c) => +c.getAttribute('r'))) }; }"""

JS_TOKENS = r"""() => { const s = getComputedStyle(document.documentElement), t = {};
  for (const k of ['ink', 'ink-3', 'land', 'sea', 'water', 'water-ink', 'jewish', 'samaritan', 'gentile', 'zone', 'bg']) t[k] = s.getPropertyValue('--' + k).trim(); return t; }"""

JS_MAP = r"""(i) => { const mapEl = document.getElementById('map'), m = mapEl.getBoundingClientRect(), eps = 1, name = (it) => it.lines.join(' ');
  const box = (el) => { const b = el.getBBox(), c = el.getScreenCTM(); return [c.a * b.x + c.e, c.d * b.y + c.f, c.a * (b.x + b.width) + c.e, c.d * (b.y + b.height) + c.f]; };
  const hit = (a, b) => a[0] + eps < b[2] && a[2] - eps > b[0] && a[1] + eps < b[3] && a[3] - eps > b[1];
  const inside = (x, y) => x > m.left + 4 && x < m.right - 4 && y > m.top + 4 && y < m.bottom - 4, reach = (x, y) => { const e = document.elementFromPoint(x, y); return !!e && !!e.closest('.pin'); };
  const labels = __mj.labels.filter((it) => it.show).map((it) => ({ it, name: name(it), b: box(it.el) }));
  const pins = __mj.pins.filter((p) => p.host === p).map((p) => { const c = p.g.getScreenCTM(); return { p, id: p.p.id, x: c.e, y: c.f, b: [c.e - 6, c.f - 6, c.e + 6, c.f + 6] }; });
  const ctl = [...mapEl.querySelectorAll('.mapctl, #scale')].map((e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; });
  const seen = pins.filter((p) => inside(p.x, p.y));
  const out = { overlaps: [], outside: [], covered: [], names: labels.map((l) => l.name), shown: seen.map((p) => p.id), stacked: __mj.pins.length - pins.length, k: __mj.cam.k, gap: Infinity };
  labels.forEach((a, n) => {
    if (a.b[0] < m.left - eps || a.b[2] > m.right + eps || a.b[1] < m.top - eps || a.b[3] > m.bottom + eps) out.outside.push(a.name);
    for (const b of labels.slice(n + 1)) if (hit(a.b, b.b)) out.overlaps.push(a.name + ' / ' + b.name);
    for (const p of pins) if ((!a.it.pin || a.it.pin.host !== p.p) && hit(a.b, p.b)) out.overlaps.push(a.name + ' / pin ' + p.id);
    for (const c of ctl) if (hit(a.b, c)) out.overlaps.push(a.name + ' / a control');
  });
  seen.forEach((a, n) => { if (!reach(a.x, a.y)) out.covered.push(a.id); for (const b of seen.slice(n + 1)) out.gap = Math.min(out.gap, Math.hypot(a.x - b.x, a.y - b.y)); });
  if (i != null) {
    const at = (pin) => { const c = pin.host.g.getScreenCTM(); return { id: pin.p.id, inside: inside(c.e, c.f), reach: reach(c.e, c.f) }; };
    const pinAt = (j) => __mj.pins.find((p) => p.stops.some((q) => q.i === j)), leg = __mj.legs.find((l) => l.to === i);
    out.cur = at(pinAt(i)); if (leg) out.from = at(pinAt(leg.from));
    out.curName = __mj.labels.filter((it) => it.show && it.el.classList.contains('cur')).map(name);
  }
  return out; }"""

JS_GEO = r"""(places) => { const MLON = 69.172 * Math.cos(32.5 * Math.PI / 180), xy = (lat, lon) => [(lon - 35.3) * MLON, (32.5 - lat) * 69];
  const land = document.querySelector('#g-land path'), waters = [...document.querySelectorAll('#g-water path.water')], lake = document.getElementById('lake');
  const inside = (el, x, y) => el.isPointInFill(new DOMPoint(x, y)), out = { offshore: [], wet: [], drift: [], dryBoat: [], wetRoad: [] };
  for (const [id, lat, lon] of places) {
    const [x, y] = xy(lat, lon), pin = __mj.pins.find((p) => p.p.id === id);
    if (!inside(land, x, y)) out.offshore.push(id);
    if (waters.some((w) => inside(w, x, y))) out.wet.push(id);
    if (pin && Math.hypot(pin.x - x, pin.y - y) > 1e-9) out.drift.push(id);
  }
  out.beach = 0;
  for (const l of __mj.legs) { const n = Math.ceil(l.len / .05), wet = []; // a point every twentieth of a mile
    for (let s = 0; s <= n; s++) { const t = s / n * l.len; let j = 1; while (j < l.cum.length - 1 && l.cum[j] < t) j++;
      const a = l.pts[j - 1], b = l.pts[j], u = (t - l.cum[j - 1]) / ((l.cum[j] - l.cum[j - 1]) || 1), x = a[0] + (b[0] - a[0]) * u, y = a[1] + (b[1] - a[1]) * u;
      wet.push(l.mode === 'Boat' ? inside(lake, x, y) : waters.some((w) => inside(w, x, y))); }
    if (l.mode === 'Boat') { const first = wet.indexOf(true), last = wet.lastIndexOf(true), ends = [first / n * l.len, (n - last) / n * l.len];
      out.beach = Math.max(out.beach, ...ends);
      if (first < 0 || wet.slice(first, last + 1).includes(false) || Math.max(...ends) > 1) out.dryBoat.push(`leg ${l.seq}: ${ends.map((e) => e.toFixed(2))} mi of land at its ends, ${wet.slice(first, last + 1).filter((v) => !v).length} dry points between`); }
    else if (wet.includes(true)) out.wetRoad.push(`leg ${l.seq}: ${(wet.filter(Boolean).length / n * l.len).toFixed(1)} mi in water`);
  }
  return out; }"""

JS_REPLAY = r"""([S, base]) => { const bad = []; let n = 0;
  for (const id of ['walk_mph', 'boat_mph']) { const g = S[id];
    g.values.forEach((v, i) => { __mj.setAssumption(id, v); const t = __mj.totals(), h = __mj.legHours();
      for (const k of ['walk_hours', 'boat_hours', 'total_hours', 'travel_days']) { n++; if (t[k] !== g[k][i]) bad.push([id, v, k, t[k], g[k][i]]); }
      h.forEach((x, j) => { n++; if (x !== g.leg_hours[i][j]) bad.push([id, v, 'leg ' + (j + 1), x, g.leg_hours[i][j]]); }); });
    __mj.setAssumption(id, base[id]); }
  return { n, count: bad.length, bad: bad.slice(0, 6), back: __mj.totals().total_hours }; }"""

JS_LEGS = r"""(col) => { const d = document.getElementById('drawer');
  const out = __mj.legs.map((l) => { const ref = 'Legs!' + col + l.row; __mj.closeDrawer(); __mj.inspect(ref);
    const o = { seq: l.seq, formula: d.querySelector('#f-formula').textContent, big: d.querySelector('.bigval span').textContent, state: d.querySelector('#f-match').dataset.state, rests: __mj.restsOn(ref),
      dials: [...d.querySelectorAll('input[data-assumption]')].map((e) => e.dataset.assumption), inputs: [...d.querySelectorAll('#d-body .input')].map((e) => [e.querySelector('small').textContent, e.querySelector('em').textContent]) };
    __mj.closeDrawer(); __mj.openStop(l.to); o.mode = d.querySelector('.mode').textContent; o.profile = !!d.querySelector('svg.profile'); return o; });
  __mj.closeDrawer(); return out; }"""

JS_STOPS = r"""(n) => { const d = document.getElementById('drawer'), out = [];
  for (let i = 0; i < n; i++) { __mj.closeDrawer(); __mj.openStop(i); d.querySelectorAll('details').forEach((x) => { x.open = true; });
    out.push({ title: d.querySelector('#d-title').textContent, refs: [...d.querySelectorAll('#d-body .ref')].map((e) => e.textContent), cites: d.querySelectorAll('li.cite').length, text: d.innerText }); }
  __mj.closeDrawer(); return out; }"""

JS_VIEW = r"""() => { const d = document.getElementById('drawer'); d.querySelectorAll('details').forEach((x) => { x.open = true; });
  return { view: d.dataset.view, title: d.querySelector('#d-title').textContent, refs: [...d.querySelectorAll('#d-body .ref')].map((e) => e.textContent),
    paras: [...d.querySelectorAll('#d-body p')].map((e) => e.textContent), links: d.querySelectorAll('#d-body .link').length, cites: d.querySelectorAll('li.cite').length, text: d.innerText }; }"""


# ---------------------------------------------------------------- the browser

def launch(p):
    try:
        return p.chromium.launch()
    except Exception:  # the bundled browser is not installed on this machine; the system Chrome is
        return p.chromium.launch(channel="chrome")


def open_page(browser, w, h, scheme="light", seen=False, **extra):
    mobile = w < 700
    ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=2 if mobile else 1,
                              is_mobile=mobile, has_touch=mobile, color_scheme=scheme, **extra)
    if seen:
        ctx.add_init_script(SEEN)
    page = ctx.new_page()
    page.set_default_timeout(10000)
    noise: list[str] = []
    page.on("console", lambda m: noise.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: noise.append(f"page error: {e}"))
    page.on("requestfailed", lambda r: noise.append(f"request failed: {r.url}"))
    return ctx, page, noise


def until(page, expr, timeout=10000, polling=30):
    """Wait until a page expression is true.

    page.wait_for_function evaluates its string inside the page, and a Content-Security-Policy without
    'unsafe-eval' refuses that. page.evaluate goes through the debugger, so it works on the served site too.
    The selector probe is there for its timeout: a page that has stopped answering fails here and does not hang.
    """
    end = time.time() + timeout / 1000
    while True:
        left = int((end - time.time()) * 1000)
        if left <= 0:
            raise TimeoutError(f"{timeout} ms passed and this is still false: {expr}")
        page.wait_for_selector("html", state="attached", timeout=left)
        if page.evaluate(expr):
            return
        page.wait_for_timeout(polling)


def layout(run, page, root, where, mobile):
    o = page.evaluate(JS_OVERFLOW)
    check(run, f"no horizontal overflow {where}", o["doc"] <= o["vw"] and o["body"] <= o["vw"] and not o["out"], o)
    t = page.evaluate(JS_TARGETS, root)
    covered = [x for x in t if not x["hit"]]
    check(run, f"no control lies under another {where} ({len(t)} controls)", not covered, covered[:6])
    if mobile:
        small = {(x["el"], x["within"], x["w"], x["h"]): x["label"] for x in t if x["hit"] and (x["h"] < 44 or x["w"] < 44)}
        check(run, f"every touch target is at least 44 by 44 px {where} ({len(t)} measured)", not small, [(*k, v) for k, v in small.items()][:14])
    c = page.evaluate(JS_CONTRAST, root)
    check(run, f"text contrast meets WCAG AA {where} ({c['pairs']} colour pairs, lowest {c['min']}:1)", not c["fails"], c["fails"][:6])


# ---------------------------------------------------------------- one viewport, one theme

def run(browser, w, h, scheme):
    name = f"{w}x{h} {scheme}"
    print(name)
    mobile, other = w < 700, "dark" if scheme == "light" else "light"
    ctx, page, noise = open_page(browser, w, h, scheme)
    ev = page.evaluate
    ok = lambda label, cond, detail="": check(name, label, cond, detail)
    shot = lambda label, **kw: page.screenshot(path=str(SHOTS / f"{'mobile' if mobile else 'desktop'}-{scheme}-{label}.png"), timeout=45000, **kw)
    wait = page.wait_for_timeout

    def act(sel):  # a tap on a phone, a click on a desktop
        if mobile:
            page.tap(sel)
            wait(40)  # the click a tap makes arrives a moment after the touch ends
        else:
            page.click(sel)

    # --- first visit
    page.goto(URL)
    until(page, READY, 30000)
    took = ev("performance.now()")
    v = ev(JS_STATE)
    fits = lambda s: s["y"] == 0 and all(s[k][1] >= 0 and s[k][3] <= s["vh"] + .5 for k in ("kpis", "map", "transport"))
    ok("the journey is drawn within five seconds of opening the page", took < 5000, f"{took:.0f} ms")
    ok("the first screen holds the totals, the map and the scrubber", fits(v), {k: v[k] for k in ("kpis", "map", "transport", "vh", "y")})
    ok("the four totals read as the build computed them", v["texts"] == [nf(k["value"]) for k in D["kpis"][:4]] and v["labels"] == [k["label"] for k in D["kpis"][:4]], (v["texts"], v["labels"]))
    ok("the theme follows the system on a first visit", v["theme"] == scheme and v["bg"] == BG[scheme] and v["meta"] == META[scheme] and v["stored"] is None, (v["theme"], v["bg"], v["meta"], v["stored"]))

    # --- the guided tour
    page.wait_for_selector("#tour[open]", timeout=5000)
    steps = []
    for i in range(5):
        wait(450)
        steps.append(ev(JS_TOUR))
        if i == 0:
            shot("tour")
        act("#tour-next")
    done = ev(JS_TOUR)
    prose.extend(("tour", t["text"]) for t in steps)

    def placed(t):
        c, hole = t["card"], t["hole"]
        if not hole:
            return False
        on_screen = c[0] >= 0 and c[1] >= 0 and c[2] <= t["vw"] + .5 and c[3] <= t["vh"] + .5
        seen = min(hole[2], t["vw"]) - max(hole[0], 0) > 40 and min(hole[3], t["vh"]) - max(hole[1], 0) > 40
        apart = c[2] <= hole[0] or c[0] >= hole[2] or c[3] <= hole[1] or c[1] >= hole[3]
        return on_screen and seen and apart

    ok("the guided tour opens by itself on a first visit and walks five steps", all(t["open"] for t in steps) and [t["count"] for t in steps] == [f"{i} of 5" for i in range(1, 6)] and steps[-1]["next"] == "Done", [t["count"] for t in steps])
    ok("each tour step shows its target with the card clear of it", all(placed(t) for t in steps), [(t["count"], t["card"], t["hole"]) for t in steps if not placed(t)])
    ok("finishing the tour closes it, remembers it and leaves three hints", not done["open"] and done["stored"] == "1" and done["hints"] == 3 and done["y"] == 0, done)
    act("#tour-btn")
    wait(450)
    again = ev(JS_TOUR)
    act("#tour-skip")
    skipped = ev(JS_TOUR)
    act("#tour-btn")
    page.keyboard.press("Escape")
    ok("the tour replays from the header, and Skip or Escape closes it", again["open"] and again["count"] == "1 of 5" and not skipped["open"] and not ev(JS_TOUR)["open"], (again["open"], again["count"], skipped["open"]))

    # --- theme
    def settle(theme):  # the change event arrives a moment after the emulation call returns
        try:
            until(page, f"document.documentElement.dataset.theme === '{theme}'", 2000)
        except Exception:
            pass

    page.emulate_media(color_scheme=other)
    settle(other)
    a = ev(JS_STATE)
    page.emulate_media(color_scheme=scheme)
    settle(scheme)
    b = ev(JS_STATE)
    ok("the theme follows a live change of the system setting", (a["theme"], a["bg"], b["theme"], b["bg"]) == (other, BG[other], scheme, BG[scheme]), (a["theme"], a["bg"], b["theme"], b["bg"]))
    act("#theme-btn")
    wait(520)
    c = ev(JS_STATE)
    ok("the toggle switches the theme and stores the choice", (c["theme"], c["bg"], c["stored"], c["meta"]) == (other, BG[other], other, META[other]) and scheme in c["themeLabel"], (c["theme"], c["bg"], c["stored"], c["meta"], c["themeLabel"]))
    page.reload()
    until(page, READY, 30000)
    wait(800)
    d = ev(JS_STATE)
    ok("the stored theme survives a reload and wins over the system setting", d["theme"] == other and d["bg"] == BG[other], (d["theme"], d["bg"]))
    ok("the tour stays closed on a later visit and the hints return", not d["tour"] and d["hints"] == ["hint-math", "hint-scrub", "hint-gospel"], (d["tour"], d["hints"]))
    prose.extend(("hint", t) for t in d["hintText"])
    act("#theme-btn")
    wait(520)
    e = ev(JS_STATE)
    ok("the toggle switches back", (e["theme"], e["bg"], e["stored"]) == (scheme, BG[scheme], scheme), (e["theme"], e["bg"], e["stored"]))
    ok("the first screen still holds everything with the hints showing", fits(e), {k: e[k] for k in ("kpis", "map", "transport", "vh", "y")})
    shot("load")

    # --- the engine in the page
    au = ev("({ ...__mj.audit, mismatches: __mj.audit.mismatches ? __mj.audit.mismatches.length : null })")
    cells = REPORT["parity"]["cells_compared"]
    ok("HyperFormula starts in the page and matches the build on every cell", au["ready"] and au["error"] is None and au["mismatches"] == 0 and au["cells"] == cells == len(BOOK["checks"]) and au["version"] == "3.5.0", au)
    ok("the page reports its own audit", f"{cells:,} of {cells:,} cells match the build" in ev("document.getElementById('verify').textContent"))
    facts[name] = {"journey_drawn_ms": round(took), "engine_ms": au["ms"], "cells": au["cells"]}

    # --- playback
    act("#play")
    until(page, "__mj.T.playing && __mj.T.p > .15", 8000)
    ts = ev(JS_FRAMES)
    gaps = [q - p for p, q in zip(ts, ts[1:])]
    s = ev(JS_PLAY)
    ok("play starts at the first stop, the map follows and the hint goes", s["playing"] and s["p"] < 8 and s["pressed"] == "true" and s["label"] == "Pause the journey" and s["view"] == "follow" and s["follow"] == "true" and not s["hint"], s)
    ok("the totals count up with the journey", num(s["kpis"][0]) < D["totals"]["walk_miles"] - 100, s["kpis"])
    slow = sum(g > 34 for g in gaps)
    facts[name]["frames"] = f"median {statistics.median(gaps):.1f} ms, worst {max(gaps):.0f} ms, {slow} of {len(gaps)} over 34 ms"
    ok("the route animation holds its frame rate", statistics.median(gaps) < 20 and slow <= 4, facts[name]["frames"])
    speeds = []
    for _ in range(3):
        act("#speed")
        speeds.append(ev("[__mj.T.speed, document.getElementById('speed').textContent]"))
    act("#play")
    s = ev(JS_PLAY)
    ok("the speed control cycles 2×, 4×, 1× and pause rests on a whole stop", speeds == [[2, "2×"], [4, "4×"], [1, "1×"]] and not s["playing"] and s["p"] == int(s["p"]) and s["pressed"] == "false" and s["label"] == "Play the journey", (speeds, s))
    ev("__mj.seek(62)")
    act("#play")
    until(page, "!__mj.T.playing && __mj.T.p === 64", 15000)
    s = ev(JS_PLAY)
    act("#play")
    until(page, "__mj.T.playing && __mj.T.p < 2", 5000)
    act("#play")
    ok("playback stops itself at the last stop and starts over from the first", s["pressed"] == "false" and not ev("__mj.T.playing"), s)
    hops = []
    for j in range(len(PHASE_IDS)):
        act(f"#phases .chip:nth-child({j + 1})")
        hops.append(ev("[__mj.T.p, [...document.querySelectorAll('#phases .chip')].findIndex((c) => c.getAttribute('aria-pressed') === 'true'), document.querySelector('#now h3').textContent, +document.getElementById('scrub').value]"))
    ok("each phase chip jumps to the first stop of its phase", hops == [[PHASE_START[j], j, STOPS[PHASE_START[j]]["title"], PHASE_START[j]] for j in range(len(PHASE_IDS))], hops)
    ev("scrollTo(0, 0)")  # the driver scrolls the page when it has to chase a chip along its row
    track = page.locator("#scrub")
    spot = {"x": track.bounding_box()["width"] * .25, "y": 24}
    track.tap(position=spot) if mobile else track.click(position=spot)
    wait(60)
    at = ev("[__mj.T.p, +document.getElementById('scrub').value, document.querySelector('#now h3').textContent]")
    ok("a touch on the timeline moves the journey there", 8 <= at[0] <= 24 and at[0] == at[1] and at[2] == STOPS[int(at[0])]["title"], at)

    # --- map, timeline, totals and stop card stay in step
    ev("__mj.setView('all')")
    wait(900)
    rows, bad = ev(JS_SYNC), []
    for i, r in enumerate(rows):
        st, leg, f = STOPS[i], LEG_TO.get(i), STOPS[i]["festival_id"]
        want = {"kpis": journey_at(i), "title": st["title"], "thumb": round(i / (N - 1) * 100, 6), "done": sum(k <= i for k in LEG_TO), "here": ["pin-" + st["place_id"]], "cur": [i],
                "chip": PHASE_IDS.index(st["phase_id"]), "valuetext": f"Stop {i + 1} of {N}: {st['title']}, {PLACE[st['place_id']]['name']}", "hi": True,
                "feast": bool(leg and f and FEAST[f]["went_to_jerusalem"]), "todo": sum(where[0] > i for where in VISITS.values()), "p": i}
        got = {**r, "thumb": round(r["thumb"], 6)}
        off = {k: (got[k], want[k]) for k in want if got[k] != want[k]}
        if off or r["me"] != r["pin"]:
            bad.append((i + 1, off, r["me"], r["pin"]))
    ok(f"map, timeline, totals and stop card agree at each of the {N} stops", len(rows) == N and not bad, bad[:3])
    feasts = D["festivals"]
    marks = ev("({ rail: document.querySelectorAll('#rail .flag').length, stay: document.querySelectorAll('#rail .flag.stay').length, pennant: !!document.querySelector('#pin-jerusalem .feast'), strip: document.querySelectorAll('#feasts .strip .flag').length,"
               " rows: [...document.querySelectorAll('#feasts button.feast')].map((b) => [b.querySelector('b').textContent, b.querySelector('em').textContent, b.querySelector('small').textContent]) })")
    ok("every feast is marked on the timeline, on the map and in the feast list",
       marks["rail"] == sum(bool(f["stop_id"]) for f in feasts) and marks["stay"] == sum(bool(f["stop_id"]) and not f["went_to_jerusalem"] for f in feasts) and marks["pennant"] and marks["strip"] == len(feasts)
       and marks["rows"] == [[f["name"], "Jerusalem" if f["went_to_jerusalem"] else "Galilee", f"{f['season']}, year {f['year']}. {f['refs'][0]}"] for f in feasts]
       and sum(r["feast"] for r in rows) == D["totals"]["festival_trips"], marks)

    # --- the dashboard against a fresh count from the stops
    ev("__mj.seek(64)")
    bars = lambda: ev("[...document.querySelectorAll('#travel .bar .val')].map((e) => e.textContent)")
    miles = bars()
    act("#travel .seg button:nth-child(2)")
    hrs = bars()
    act("#travel .seg button:nth-child(1)")
    ok("the travel chart gives miles and hours by phase", miles == [nf(p["miles"]) + " mi" for p in D["by_phase"]] and hrs == [nf(p["hours"]) + " h" for p in D["by_phase"]], (miles, hrs))
    dash = ev("({ cult: [...document.querySelectorAll('#culture .row')].map((r) => [r.querySelector('b').textContent, r.querySelector('em').textContent, r.querySelector('.pct').textContent]),"
              " grid: [...document.querySelectorAll('#coverage .row4')].map((r) => [...r.children].map((c) => c.classList.contains('solo') ? 2 : c.classList.contains('on') ? 1 : 0)),"
              " counts: [...document.querySelectorAll('#coverage .gc')].map((e) => +e.textContent), heat: [...document.querySelectorAll('#overlap .heat tbody tr')].map((r) => [...r.querySelectorAll('td button')].map((b) => +b.textContent)),"
              " lines: [...document.querySelectorAll('#coverage .lines button span')].map((e) => +e.textContent) })")
    cov = lambda st, g: st["coverage"][g]
    count = lambda c: sum(PLACE[st["place_id"]]["culture"] == c for st in STOPS)
    ok("the cultural footprint matches a recount of the stops", dash["cult"] == [[c, f"{count(c)} stops", nf(count(c) / N * 100, 1) + "%"] for c in CULTURES], dash["cult"])
    ok("the four-Gospel matrix, its counts and its unique stops match a recount",
       dash["grid"] == [[(2 if sum(st["coverage"].values()) == 1 else 1) if cov(st, g) else 0 for st in STOPS] for g in GOS] and dash["counts"] == [sum(cov(st, g) for st in STOPS) for g in GOS]
       and dash["lines"] == [sum(cov(st, g) and sum(st["coverage"].values()) == 1 for st in STOPS) for g in GOS] + [sum(all(st["coverage"].values()) for st in STOPS)], (dash["counts"], dash["lines"]))
    ok("the shared-stops table matches a recount", dash["heat"] == [[sum(cov(st, x) and cov(st, y) for st in STOPS) for y in GOS] for x in GOS], dash["heat"])

    # --- Gospel filters
    first = ev(JS_FILTER)
    act("#diffs .more")
    every = ev(JS_FILTER)
    ok("six differences show first and the rest come with one tap", len(first["cards"]) == 6 and first["more"] == f"Show all {len(D['differences'])}" and every["cards"] == [x["title"] for x in D["differences"]], (first["more"], len(every["cards"])))
    wrong = []
    for g in GOS:
        act(f'#filter .chip[data-g="{g}"]')
        f = ev(JS_FILTER)
        mine = [i for i, st in enumerate(STOPS) if cov(st, g)]
        solo = [i for i in mine if sum(STOPS[i]["coverage"].values()) == 1]
        want = {"rows": mine, "pins": sorted(p for p, where in VISITS.items() if not set(where) & set(mine)), "legs": sum(k not in mine for k in LEG_TO), "pressed": [GN[g]], "pressed2": [GN[g]],
                "only": [False, False], "rows4": 3, "g": g, "mark": GN[g], "cards": [x["title"] for x in D["differences"] if x["passages"].get(g)],
                "line": f"{GN[g]} records {len(mine)} of {N} stops. {len(solo)} {'is' if len(solo) == 1 else 'are'} in no other Gospel."}
        off = {k: (f[k], want[k]) for k in want if f[k] != want[k]}
        act("#filter .check")
        only = ev(JS_FILTER)
        act("#filter .check")
        if off or only["rows"] != solo or only["only"] != [True, False]:
            wrong.append((g, off, only["rows"], solo))
        prose.append(("filter", f["line"]))
    act("#filter .chip:first-child")
    f = ev(JS_FILTER)
    prose.append(("filter", f["line"]))
    ok("each Gospel filter dims the right stops, pins, roads and differences, and narrows to its unique stops", not wrong, wrong[:2])
    act('#filter .chip[data-g="luke"]')
    ev("document.getElementById('map').scrollIntoView({ block: 'center', behavior: 'instant' })")
    marked = ev(JS_FILTER)["mark"]
    act("#map-filter")
    cleared = ev(JS_FILTER)
    ok("the map names the Gospel it is showing, and one touch on the name clears the filter", f["mark"] is None and marked == "Luke" and cleared["g"] is None and cleared["mark"] is None and cleared["pins"] == [],
       (f["mark"], marked, cleared["g"], cleared["mark"]))
    ok("clearing the filter restores every stop", f["rows"] == list(range(N)) and f["only"] == [False, True] and f["g"] is None and not f["pins"] and f["pressed"] == ["All"], (len(f["rows"]), f["only"], f["g"]))
    kinds = []
    for kind in ("Chronology", "Arrangement", "Detail"):
        act(f'#diff-filter .chip:text-is("{kind}")')
        kinds.append(ev(JS_FILTER)["cards"] == [x["title"] for x in D["differences"] if x["kind"] == kind])
    gap = next(((k, g) for k in ("Chronology", "Arrangement", "Detail") for g in GOS if not any(x["kind"] == k and x["passages"].get(g) for x in D["differences"])), None)
    if gap:
        act(f'#diff-filter .chip:text-is("{gap[0]}")')
        act(f'#diff-filter .chip[data-g="{gap[1]}"]')
        empty = ev(JS_FILTER)
        kinds.append(bool(empty["empty"]) and not empty["cards"])
        prose.append(("filter", empty["empty"] or ""))
        act(f'#diff-filter .chip[data-g="{gap[1]}"]')
    act("#diff-filter .chips:first-child .chip:first-child")
    ok("the kind filter narrows the differences", all(kinds) and len(ev(JS_FILTER)["cards"]) == len(D["differences"]), kinds)

    # --- every total opens its math
    wrong, cells_shown = [], 0
    for n, k in enumerate(D["kpis"]):
        act(f"#kpis .kpi:nth-child({n + 1})" if n < 4 else f"#ledger button:nth-child({n - 3})")
        s = ev(JS_DRAWER)
        rests = [ASSUME[x]["label"] for x in ASSUME if x in k["assumptions"]]
        want = {"open": True, "view": "formula", "formula": cell(k["cell"]), "state": "match", "rests": rests}
        off = [key for key in want if s[key] != want[key]]
        off += [label for label, cond in (("value", s["big"] is not None and num(s["big"]) == k["value"]), ("cell", k["cell"] in s["meta"]), ("blurb", k["blurb"] in s["paras"]), ("inputs", s["inputs"] > 0),
                                          ("an input listed twice", len(s["inputRefs"]) == len(set(s["inputRefs"])) == s["inputs"]), ("title out of line with the text", abs(s["lead"][0] - s["lead"][1]) < 1),
                                          ("match text", "They match exactly." in (s["match"] or "")), ("engine source", s["cites"] >= 1),
                                          ("rests on", set(ev("(r) => __mj.restsOn(r)", k["cell"])) == set(k["assumptions"]))) if not cond]
        shown = ev(JS_INPUTS)  # every input cell, with the ranges opened
        cells_shown += len(shown)
        off += [f"input {ref} shows {val}" for ref, val in shown if not shown_ok(ref, val)][:3] + ([] if shown else ["no input values"])
        if rests:  # the source assumption: its basis, its sources, and the way back
            act("#d-body .link >> nth=0")
            a1 = ev(JS_DRAWER)
            one = next(ASSUME[x] for x in ASSUME if x in k["assumptions"])
            if not (a1["title"] == one["label"] and one["basis"] in a1["paras"] and a1["cites"] == len(set(one["sources"])) and a1["back"] and a1["formula"] is None and num(a1["big"]) == one["value"]):
                off.append("assumption view")
            act("#d-back")
            b1 = ev(JS_DRAWER)
            if b1["title"] != s["title"] or b1["back"]:
                off.append("back")
        prose.append(("inspector", s["match"] or ""))
        act("#d-close")
        if ev("document.getElementById('drawer').open"):
            off.append("close")
        if off:
            wrong.append((k["id"], off, s["formula"], s["big"], s["rests"]))
    ok(f"each of the {len(D['kpis'])} totals opens its exact formula, its inputs, its assumptions and their sources", not wrong, wrong[:3])
    ok("every input cell under the totals shows the value the build computed", not wrong and cells_shown > 300, cells_shown)
    facts[name]["input_cells_shown"] = cells_shown
    ok("the first tap on a total dismisses its hint", not ev("!!document.getElementById('hint-math')") and ev("localStorage.getItem('mj.hint.math')") == "1")
    opens = []
    for sel, view in (("#travel .bar >> nth=1", "formula"), ("#culture .row >> nth=2", "culture"), ("#overlap .heat td button >> nth=1", "formula"), ("#feasts button.feast >> nth=0", "feast"),
                      ("#coverage .lines button >> nth=3", "formula"), ("#calib .fig >> nth=0", "formula"), ("#assume .assume >> nth=0", "formula"), ("#diffs .diff >> nth=0", "diff"), ("#culture .sub .fig", "formula")):
        act(sel)
        s = ev(JS_DRAWER)
        opens.append((sel, s["open"] and s["view"] == view and bool(s["title"])))
        act("#d-close")
    ok("every chart bar, card and table figure opens its detail drawer", all(x[1] for x in opens), [x[0] for x in opens if not x[1]])

    # --- live recalculation
    grid, wrong = D["sensitivity"]["walk_mph"], []
    page.focus('#dials input[data-assumption="walk_mph"]')
    page.keyboard.press("Home")
    for i, val in enumerate(grid["values"]):
        s = ev(JS_PACE)
        shown = [nf(grid["total_hours"][i], 1), nf(grid["walk_hours"][i], 1), nf(grid["travel_days"][i], 1)]
        same = s["walk"] == val and all(s["t"][k] == grid[k][i] for k in ("walk_hours", "boat_hours", "total_hours", "travel_days")) and s["h"] == grid["leg_hours"][i] == leg_hours(val, BOAT)
        if not (same and s["shown"] == shown and s["out"][0] == f"{val:.2f} mph"):
            wrong.append((val, same, s["shown"], shown, s["out"][0]))
        page.keyboard.press("ArrowRight")
    ok(f"the walking-pace slider recalculates walking hours, trip hours and all {len(LEGS)} legs at each of its {len(grid['values'])} settings, equal to the build", not wrong, wrong[:2])
    act("#dials .btn")
    s = ev(JS_PACE)
    page.focus('#dials input[data-assumption="boat_mph"]')
    page.keyboard.press("End")
    s2, g2 = ev(JS_PACE), D["sensitivity"]["boat_mph"]
    act("#dials .btn")
    s3 = ev(JS_PACE)
    ok("the boat slider recalculates the crossings, and reset restores the defaults",
       s["walk"] == WALK and s["t"]["total_hours"] == D["totals"]["total_hours"] and s2["boat"] == g2["values"][-1] and s2["h"] == g2["leg_hours"][-1] and s2["t"]["total_hours"] == g2["total_hours"][-1]
       and s3["boat"] == BOAT and s3["h"] == [l["hours"] for l in LEGS], (s["walk"], s2["boat"], s3["boat"]))
    act("#kpis .kpi:nth-child(3)")
    page.focus('#d-body input[data-assumption="walk_mph"]')
    page.keyboard.press("End")
    one = ev(JS_DRAWER)
    page.focus('#d-body input[data-assumption="boat_mph"]')
    page.keyboard.press("End")
    two, live = ev(JS_DRAWER), ev(JS_PACE)
    by_hand = leg_hours(ASSUME["walk_mph"]["maximum"], ASSUME["boat_mph"]["maximum"])
    act('#d-body .btn:text-is("Reset the paces")')
    back = ev(JS_DRAWER)
    act("#d-close")
    prose.extend(("inspector", x["match"] or "") for x in (one, two))
    ok("the inspector recalculates from its own slider, and Pandas agrees at that pace", one["state"] == "match" and num(one["big"]) == grid["total_hours"][-1] and "at 3.50 mph" in one["match"], one["match"])
    ok("with both paces changed the engine computes a figure Pandas never saw, says so, and reset returns to the verified one",
       two["state"] == "live" and live["h"] == by_hand and abs(live["t"]["total_hours"] - sum(by_hand)) < .011 and "at the paces you set" in two["match"] and back["state"] == "match" and num(back["big"]) == D["totals"]["total_hours"],
       (two["state"], two["match"], back["state"], back["big"]))

    # --- a stop, its road and the math of its road
    i, st, leg = 45, STOPS[45], LEG_TO[45]
    ev("(i) => { const d = document.querySelector(`#stoplist .stop[data-i=\"${i}\"]`).closest('details'); if (!d.open) d.querySelector('summary').click(); }", i)
    act(f'#stoplist .stop[data-i="{i}"]')
    s = ev(JS_DRAWER)
    place, start = PLACE[st["place_id"]], PLACE[STOPS[IDX[leg["from_stop_id"]]]["place_id"]]["name"]
    ok("a stop opens its drawer with the text, the place, the road and the sources",
       s["open"] and s["view"] == "stop" and s["title"] == st["title"] and s["refs"] == [e["refs"][g] for e in st["events"] for g in GOS if e["refs"].get(g)] and s["mode"] == f"On foot from {start}"
       and (s["facts"].get("Route"), s["facts"].get("Time"), s["facts"].get("Climb"), s["facts"].get("Culture")) == (nf(leg["route_miles"], 1) + " mi", nf(leg["hours"], 1) + " h", nf(leg["gain_ft"]) + " ft", place["culture"])
       and all(hd in s["heads"] for hd in ("Why he went", "In the text", "Across the Gospels", place["name"], "The road here", "Sources")) and s["cites"] == len(set(st["sources"] + place["sources"]))
       and all(x in s["paras"] for x in (st["summary"], st["why"], st["harmony_note"], place["culture_note"], leg["note"])), (s["title"], s["mode"], s["facts"], s["heads"]))
    wait(450)
    s = ev(JS_DRAWER)
    ok("the drawer is a sheet on a phone and a side panel on a wide screen, clear of the title bar", s["modal"] == mobile and s["closeOnTop"] and (mobile or s["rect"][1] >= 56) and s["rect"][0] >= -.5 and s["rect"][2] <= s["vw"] + .5 and s["rect"][3] <= s["vh"] + .5, (s["modal"], s["rect"], s["closeOnTop"]))
    shot("stop")
    ev(OPEN_ALL, "#drawer")
    layout(name, page, "#drawer", "in the stop drawer", mobile)
    ev("document.getElementById('d-body').scrollTop = 0")
    act('#d-body .link:has-text("Show the math")')
    f = ev(JS_DRAWER)
    ref, flat = f"Legs!{HOURS}{leg['row']}", xl_round(leg["route_miles"] / WALK, 2)
    ok("the climb from Jericho applies the steep-road factor and the climb allowance, and its formula says so",
       f["formula"] == cell(ref) and num(f["big"]) == leg["hours"] == xl_round(leg["route_miles"] / WALK + leg["gain_ft"] / CLIMB, 2) and leg["hours"] - flat >= 1 and f["state"] == "match" and f["dials"] == ["walk_mph"]
       and f["rests"] == [ASSUME[x]["label"] for x in ("walk_mph", "climb_ft_per_hour", "earth_radius_mi", "wind_steep")] and [(g["road"], g["factor"]) for g in leg["segments"]] == [("steep", ASSUME["wind_steep"]["value"])],
       (f["formula"], f["big"], f["rests"], leg["hours"], flat))
    wait(450)
    shot("formula")
    ev(OPEN_ALL, "#drawer")
    wait(120)
    layout(name, page, "#drawer", "in the formula inspector", mobile)
    page.focus('#d-body input[data-assumption="walk_mph"]')
    page.keyboard.press("End")
    g = ev(JS_DRAWER)
    fast = grid["leg_hours"][-1][leg["row"] - 2]
    act("#d-back")
    t = ev(JS_DRAWER)
    ev("(v) => __mj.setAssumption('walk_mph', v)", WALK)
    act("#d-close")
    ok("a leg's hours follow the slider, in the inspector and in the stop drawer", num(g["big"]) == fast and g["state"] == "match" and "at 3.50 mph" in g["match"] and t["facts"].get("Time") == nf(fast, 1) + " h", (g["big"], fast, t["facts"].get("Time")))
    ev("__mj.setView('all', true); document.getElementById('map').scrollIntoView({ block: 'center', behavior: 'instant' })")
    wait(900)
    if not mobile:
        shot("map")
    act("#pin-sychar")
    s = ev(JS_DRAWER)
    act("#d-close")
    k0, taps = ev("__mj.cam.k"), 0
    while taps < 4 and not ev("document.getElementById('drawer').open"):
        act("#pin-capernaum")
        taps += 1
        wait(750)
    s2, k1 = ev(JS_DRAWER), ev("__mj.cam.k")
    act("#d-close")
    ok("a tap on a pin opens its stop", s["open"] and s["title"] in [x["title"] for x in STOPS if x["place_id"] == "sychar"], s["title"])
    ok("a tap on the crowded lake zooms in first, and the next tap opens the stop", 1 < taps <= 4 and k1 > k0 * 2 and s2["title"] in [x["title"] for x in STOPS if x["place_id"] == "capernaum"], (taps, k0, k1, s2["title"]))

    # --- keyboard
    ev("__mj.setView('all', true); scrollTo(0, 0)")
    wait(900)
    order = ev("[...document.querySelectorAll('a[href], button, input, summary, [tabindex=\"0\"]')][0].className")
    page.focus(".skip")
    skip = ev(JS_FOCUS)
    page.keyboard.press("Enter")
    page.keyboard.press("Tab")
    landed = ev(JS_FOCUS)
    page.focus(".skip")
    seq = []
    links = [] if mobile else ["#stops-block", "#numbers", "#differ", "#method"]  # the wide header carries the section links
    for _ in range(3 + len(links)):
        page.keyboard.press("Tab")
        seq.append(ev(JS_FOCUS))
    ok("the skip link comes first, shows on focus and lands in the page", order == "skip" and skip["top"] >= 0 and landed["cls"] == "kpi", (order, skip["top"], landed))
    ok("Tab moves through the header into the totals with a visible focus ring", [x["id"] or x["cls"] or x["href"] for x in seq] == links + ["tour-btn", "theme-btn", "kpi"] and all(x["ring"] for x in seq), seq)
    if links:
        jumps = []
        for href in links:
            page.click(f'.toc a[href="{href}"]')
            wait(150)
            jumps.append(ev("(id) => { const h = document.querySelector(id + ' h2').getBoundingClientRect(); return h.top >= 60 && h.top < innerHeight / 2; }", href))
        ev("history.replaceState(null, '', location.href.split('#')[0]); scrollTo(0, 0)")
        ok("each section link in the header lands on its section, clear of the header", jumps == [True] * 4, jumps)
        ok("every phase chip shows at once on a wide screen", ev("(() => { const c = document.getElementById('phases'); return c.scrollWidth <= c.clientWidth + 1 && !c.classList.contains('more'); })()"))
    page.focus("#svg")
    page.keyboard.press("ArrowRight")
    wait(600)
    m = ev(JS_FOCUS)
    page.keyboard.press("Enter")
    d1 = ev(JS_DRAWER)
    page.keyboard.press("Escape")
    wait(120)
    after = ev("[document.getElementById('drawer').open, document.activeElement.id]")
    ok("the map answers the arrow keys and Enter, and Escape closes the drawer and hands focus back", len(m["kbd"]) == 1 and m["active"] == m["kbd"][0] and d1["open"] and d1["view"] == "stop" and after == [False, "svg"], (m["kbd"], m["active"], d1["title"], after))
    ev("__mj.seek(64)")
    page.focus("#scrub")
    page.keyboard.press("ArrowLeft")
    a = ev("[__mj.T.p, getComputedStyle(document.getElementById('thumb')).boxShadow.split('rgb').length > 2]")
    page.focus("#play")
    page.keyboard.press("Space")
    b = ev("__mj.T.playing")
    page.keyboard.press("Space")
    c = ev("__mj.T.playing")
    page.focus("#coverage .grid4")
    page.keyboard.press("ArrowLeft")
    read = ev("document.querySelector('#coverage .readout b').textContent")
    page.keyboard.press("Enter")
    d2 = ev(JS_DRAWER)
    ev("__mj.closeDrawer()")
    ok("the timeline, the play button and the coverage matrix work from the keyboard", a == [63, True] and b and not c and d2["open"] and read.split(". ", 1)[1] == d2["title"], (a, b, c, read, d2["title"]))

    # --- layout, graphics and colour
    ev("__mj.setView('all', true); __mj.seek(64); scrollTo(0, 0)")
    wait(900)
    if not mobile:
        shot("full", full_page=True)
    ev("document.getElementById('coverage').scrollIntoView({ block: 'center', behavior: 'instant' })")
    ev("document.activeElement.blur()")  # the picture shows the chart at rest, with no focus ring left by the keyboard test
    wait(250)
    shot("matrix")
    ev(OPEN_ALL, "main")
    layout(name, page, "body", "on the page", mobile)
    g = ev(JS_SVG)
    shapes = {"Jewish": "circle", "Samaritan": "path", "Gentile": "rect", "Mixed": "path"}
    ok(f"no broken SVG among {g['count']} elements", not g["bad"], g["bad"][:8])
    ok("pins carry the shape of their culture, and boat legs are dashed while roads are solid",
       sorted(g["pins"]) == sorted([p["id"], p["culture"].lower(), shapes[p["culture"]]] for p in D["places"] if p["visited"]) and g["legs"] == [[l["mode"], l["mode"] == "Boat", l["mode"] == "Boat"] for l in LEGS] and g["hit"] >= 22, (g["hit"], g["legs"][:3]))
    t = ev(JS_TOKENS)
    land, z = rgb(t["land"]), float(t["zone"])
    grounds = [land] + [mix(rgb(t[c]), land, z) for c in ("jewish", "samaritan", "gentile")]
    text = {"place names": min(ratio(rgb(t["ink"]), x) for x in grounds), "region and waypoint names": min(ratio(rgb(t["ink-3"]), x) for x in grounds),
            "water names on the sea": ratio(rgb(t["water-ink"]), rgb(t["sea"])), "water names on a lake": ratio(rgb(t["water-ink"]), rgb(t["water"]))}
    marks = {c: ratio(rgb(t[c]), land) for c in ("jewish", "samaritan", "gentile")}
    ok("map lettering meets WCAG AA on every ground it sits on", all(x >= 4.5 for x in text.values()), {k: round(x, 2) for k, x in text.items()})
    ok("each pin colour stands at least 3:1 off the land", all(x >= 3 for x in marks.values()), {k: round(x, 2) for k, x in marks.items()})
    ok("no console errors, warnings or page errors", not noise, noise[:6])
    ctx.close()


# ---------------------------------------------------------------- the map at every stop

def map_sweep(browser, w, h):
    name = f"{w}x{h} map"
    print(name)
    mobile = w < 700
    ctx, page, noise = open_page(browser, w, h, seen=True, reduced_motion="reduce")
    ev = page.evaluate
    page.goto(URL)
    until(page, READY, 30000)
    ev("document.fonts.ready.then(() => 1)")
    calm = ev("[__mj.T.intro, __mj.T.p, getComputedStyle(document.getElementById('drawer')).transitionDuration, performance.now()]")
    ev("__mj.seek(0); __mj.play()")
    page.wait_for_timeout(1700)
    stepped = ev("[__mj.T.p, __mj.T.playing]")
    ev("__mj.pause(); __mj.setView('galilee', true)")
    still = ev("__mj.cam.k")
    page.wait_for_timeout(200)
    check(name, "with reduced motion there is no opening sweep, play steps from stop to stop, and the camera cuts",
          calm[0] is False and calm[1] == N - 1 and max(float(x.strip().rstrip("s")) for x in calm[2].split(",")) <= .01 and stepped == [1, True] and still == ev("__mj.cam.k"), (calm, stepped, still))
    ev("document.getElementById('map').style.width = '2px'")  # a resize can pass through a sliver of a map
    page.wait_for_timeout(250)
    try:
        until(page, "__mj.cam.k > 0", 4000, 100)
    except Exception:  # the page no longer answers: nothing more can be asked of it
        check(name, "a map squeezed to two pixels wide keeps a positive scale and the page keeps answering", False, "the page stopped answering")
        ctx.close()
        return
    ev("document.getElementById('map').style.width = ''")
    page.wait_for_timeout(250)
    check(name, "a map squeezed to two pixels wide keeps a positive scale and the page keeps answering", ev("__mj.cam.k > 0 && document.getElementById('map').clientWidth > 300"))
    ev("document.getElementById('map').scrollIntoView({ block: 'center', behavior: 'instant' })")
    for view in ("all", "galilee", "jerusalem"):
        ev("(v) => __mj.setView(v, true)", view)
        m = ev(JS_MAP, None)
        check(name, f"{view} view: no name overlaps another name, a pin or a control ({len(m['names'])} names, {len(m['shown'])} pins)", not m["overlaps"] and not m["outside"], (m["overlaps"][:6], m["outside"][:6]))
        check(name, f"{view} view: no pin sits under a map control", not m["covered"], m["covered"])
        if view == "galilee":
            towns = [PLACE[x]["name"] for x in ("capernaum", "bethsaida", "magdala", "chorazin", "gergesa")] + ["Tiberias"]
            check(name, "Galilee view: the ten lake stops stand apart and the six lake towns are named",
                  set(LAKE) <= set(m["shown"]) and m["gap"] >= 14 and all(x in m["names"] for x in towns), (round(m["gap"], 1), [x for x in towns if x not in m["names"]], [x for x in LAKE if x not in m["shown"]]))
        facts.setdefault(name, {})[view] = f"{len(m['shown'])} pins shown, {m['stacked']} stacked, {len(m['names'])} names, nearest pins {m['gap']:.0f} px apart"
    ev("__mj.setView('follow', true)")
    bad = []
    for i in range(N):
        ev("(i) => __mj.seek(i)", i)
        m = ev(JS_MAP, i)
        problems = [*m["overlaps"], *("outside: " + x for x in m["outside"])]
        for who in ("cur", "from"):
            if who in m and not (m[who]["inside"] and m[who]["reach"]):
                problems.append(f"{who} pin {m[who]['id']} is {'covered' if m[who]['inside'] else 'out of frame'}")
        if not m["curName"]:
            problems.append("the stop has no name on the map")
        if problems:
            bad.append((i + 1, STOPS[i]["place_id"], problems))
    check(name, f"following the journey: at each of the {N} stops the pin is in frame, named and clear of the controls, and no name overlaps", not bad, bad[:5])
    check(name, "no console errors, warnings or page errors", not noise, noise[:6])
    ctx.close()


# ---------------------------------------------------------------- once: geography, every slider point, every leg, every drawer

def deep(browser):
    name = "deep"
    print("deep pass")
    ctx, page, noise = open_page(browser, 390, 844, seen=True)
    ev = page.evaluate
    ok = lambda label, cond, detail="": check(name, label, cond, detail)
    page.goto(URL)
    until(page, READY, 30000)

    g = ev(JS_GEO, [[p["id"], p["lat"], p["lon"]] for p in D["places"]])
    ok(f"each of the {len(D['places'])} places stands on land, out of the water, where its coordinates put it", not (g["offshore"] or g["wet"] or g["drift"]), (g["offshore"], g["wet"], g["drift"]))
    ok("every boat crossing stays on the lake from landing to landing, with under a mile of shore at either end, and no road crosses open water", not (g["dryBoat"] or g["wetRoad"]), (g["dryBoat"], g["wetRoad"]))

    r = ev(JS_REPLAY, [D["sensitivity"], {"walk_mph": WALK, "boat_mph": BOAT}])
    ok(f"all {r['n']:,} slider points replay in the page equal to the build", r["n"] == REPORT["parity"]["sweep_points_compared"] and r["count"] == 0 and r["back"] == D["totals"]["total_hours"], r)

    rows, wrong = ev(JS_LEGS, HOURS), []
    for l, o in zip(LEGS, rows):
        boat = l["mode"] == "Boat"
        roads = {"wind_" + s["road"] for s in l["segments"]}
        want = {"formula": cell(f"Legs!{HOURS}{l['row']}"), "big": nf(l["hours"], 2), "state": "match", "dials": ["boat_mph" if boat else "walk_mph"], "profile": not boat,
                "mode": ("By boat" if boat else "On foot") + " from " + PLACE[STOPS[IDX[l["from_stop_id"]]]["place_id"]]["name"]}
        off = {k: (o[k], want[k]) for k in want if o[k] != want[k]}
        refs = [ref for ref, _ in o["inputs"]]
        if len(refs) != len(set(refs)) or len(refs) < 3 or not all(shown_ok(ref, val) for ref, val in o["inputs"]):
            off["inputs"] = o["inputs"]
        if set(o["rests"]) != ({"boat_mph", "earth_radius_mi"} if boat else {"walk_mph", "climb_ft_per_hour", "earth_radius_mi"}) | roads:
            off["rests"] = o["rests"]
        if boat != (roads == {"wind_lake"}) or l["hours"] != leg_hours(WALK, BOAT)[l["seq"] - 1] or (not boat and l["gain_ft"] > 0 and l["hours"] < xl_round(l["route_miles"] / WALK, 2)):
            off["model"] = (l["hours"], sorted(roads))
        if off:
            wrong.append((l["seq"], off))
    climbs = [l for l in LEGS if l["mode"] == "Walking" and l["gain_ft"] > 0 and l["hours"] > xl_round(l["route_miles"] / WALK, 2)]
    ok(f"all {len(LEGS)} legs name their mode, show their own formula and rest on the speed and road class of their own kind", len(rows) == len(LEGS) and not wrong, wrong[:3])
    ok("uphill legs take longer than the same miles on the flat", len(climbs) >= 10, len(climbs))
    ascents = [l for l in LEGS if STOPS[IDX[l["from_stop_id"]]]["place_id"] == "jericho" and l["gain_ft"] > 2500]  # the road up from Jericho toward Jerusalem
    for l in ascents:
        flat, o = xl_round(l["route_miles"] / WALK, 2), rows[l["seq"] - 1]
        ok(f"leg {l['seq']}, up from Jericho: {l['route_miles']} mi and {l['gain_ft']:,} ft of climb take {l['hours']} h, against {flat} h on the flat",
           l["hours"] == xl_round(l["route_miles"] / WALK + l["gain_ft"] / CLIMB, 2) and o["big"] == nf(l["hours"], 2) and l["hours"] - flat > 1
           and all(s["road"] == "steep" and s["factor"] == ASSUME["wind_steep"]["value"] for s in l["segments"]) and "climb_ft_per_hour" in o["rests"] and "wind_steep" in o["rests"],
           (l["hours"], flat, o["big"], o["rests"]))
    ok("the ascent from Jericho is in the model", len(ascents) >= 1, len(ascents))
    facts[name] = {"slider_points": r["n"], "legs": len(rows), "legs_slowed_by_climb": len(climbs), "longest_shore_stretch_of_a_boat_leg_mi": round(g["beach"], 2)}

    stops, wrong = ev(JS_STOPS, N), []
    for i, (st, o) in enumerate(zip(STOPS, stops)):
        if o["title"] != st["title"] or o["refs"] != [e["refs"][x] for e in st["events"] for x in GOS if e["refs"].get(x)] or o["cites"] != len(set(st["sources"] + PLACE[st["place_id"]]["sources"])):
            wrong.append((i + 1, o["title"], o["refs"][:3]))
        prose.append((f"stop {i + 1}", o["text"]))
    ok(f"all {N} stop drawers show the passages and sources of the dataset, reference for reference", len(stops) == N and not wrong, wrong[:3])

    def tapped(sel, n):
        out = []
        for j in range(n):
            ev("__mj.closeDrawer()")
            page.locator(sel).nth(j).tap()
            page.wait_for_timeout(40)
            out.append(ev(JS_VIEW))
            prose.append((sel, out[-1]["text"]))
        ev("__mj.closeDrawer()")
        return out

    fe = tapped("#feasts button.feast", len(D["festivals"]))
    ok("every feast opens with its passages", [(x["view"], x["refs"]) for x in fe] == [("feast", f["refs"]) for f in D["festivals"]] and all(f["summary"] in x["paras"] and f["significance"] in x["paras"] for f, x in zip(D["festivals"], fe)), [x["title"] for x in fe])
    page.tap("#diffs .more")
    df = tapped("#diffs .diff", len(D["differences"]))
    ok("every difference opens with its passages, a reading that fits the accounts together, other readings and sources",
       [(x["view"], x["title"], x["refs"]) for x in df] == [("diff", d["title"], [d["passages"][x] for x in GOS if d["passages"].get(x)]) for d in D["differences"]]
       and all(d["observation"] in x["paras"] and d["resolution"] in x["paras"] and (not d.get("other_views") or d["other_views"] in x["paras"]) and x["cites"] == len(set(d["sources"])) >= 1 for d, x in zip(D["differences"], df)), [x["title"] for x in df][:4])
    cu = tapped("#culture .row", len(CULTURES))
    ok("every culture opens the list of its stops", [(x["view"], x["links"]) for x in cu] == [("culture", 1 + sum(PLACE[s["place_id"]]["culture"] == c for s in STOPS)) for c in CULTURES], [(x["title"], x["links"]) for x in cu])
    asm = tapped("#assume .assume", len(D["assumptions"]))
    ok("every assumption opens with its basis and its sources", [(x["view"], x["title"]) for x in asm] == [("formula", a["label"]) for a in D["assumptions"]] and all(a["basis"] in x["paras"] and x["cites"] == len(set(a["sources"])) >= 1 for a, x in zip(D["assumptions"], asm)), [x["title"] for x in asm])

    ev(OPEN_ALL, "main")
    prose.append(("page", ev("document.body.innerText")))
    prose.extend(("label", x) for x in ev("[...document.querySelectorAll('[aria-label], [title]')].flatMap((e) => [e.getAttribute('aria-label'), e.getAttribute('title')]).filter(Boolean)"))
    prose.extend(("head", x) for x in ev("[document.title, document.querySelector('meta[name=description]').content, document.querySelector('noscript').textContent]"))
    ok("no console errors, warnings or page errors", not noise, noise[:6])
    ctx.close()


def slow_phone(browser):
    print("slow phone")
    ctx, page, _ = open_page(browser, 390, 844, seen=True)
    ctx.new_cdp_session(page).send("Emulation.setCPUThrottlingRate", {"rate": 4})
    page.goto(URL)
    until(page, READY, 60000)
    t = page.evaluate("({ drawn: Math.round(performance.now()), paint: Math.round((performance.getEntriesByType('paint').find((e) => e.name === 'first-contentful-paint') || { startTime: -1 }).startTime), engine: __mj.audit.ms })")
    facts["slow phone"] = t
    check("slow phone", "at a 4x CPU slowdown the page paints within two seconds and the journey is drawn within five", 0 <= t["paint"] < 2000 and t["drawn"] < 5000, t)
    ctx.close()


def map_controls(browser):
    """The controls added to the map: stepping, going to a stop, the layers, full screen and a pin's name under the mouse."""
    print("map controls")
    run = "map controls"
    state = "({p: __mj.T.p, playing: __mj.T.playing, n: document.querySelector('#count-n').textContent, scrub: +document.querySelector('#scrub').value, prev: document.querySelector('#prev').disabled, next: document.querySelector('#next').disabled})"

    ctx, page, noise = open_page(browser, 390, 844, seen=True)
    page.goto(URL)
    until(page, READY, 30000)
    page.evaluate("__mj.seek(10)")
    page.tap("#next")
    mid = page.evaluate(state)
    until(page, "!__mj.T.playing", 15000)
    after = page.evaluate(state)
    check(run, "Next walks the road to the next stop and halts there, and the counter and the scrubber agree",
          mid["playing"] and after["p"] == 11 and after["scrub"] == 11 and after["n"].startswith("12 / 65"), [mid, after])
    page.tap("#prev")
    back = page.evaluate(state)
    page.evaluate("__mj.stepPhase(1)")
    phase = page.evaluate(state)
    page.evaluate("__mj.seek(0)")
    first = page.evaluate(state)
    page.evaluate("__mj.seek(64)")
    last = page.evaluate(state)
    check(run, "Previous jumps back one stop, a phase step lands on a later stop, and the buttons are off at the two ends",
          back["p"] == 10 and phase["p"] > 10 and first["prev"] and not first["next"] and last["next"] and not last["prev"], [back, phase, first, last])

    page.tap("#count")
    until(page, "document.querySelector('#goto').open")
    page.fill("#goto-q", "capernaum")
    hits = page.evaluate("[...document.querySelectorAll('#goto-list li:not([hidden])')].map((l) => +l.dataset.i)")
    there = page.evaluate("__mj.pins.find((p) => p.p.id === 'capernaum').stops.map((q) => q.i)")
    page.fill("#goto-q", "zzqq")
    none = page.evaluate("!document.querySelector('#goto-none').hidden && !document.querySelector('#goto-list li:not([hidden])')")
    page.fill("#goto-q", "capernaum")
    page.keyboard.press("Enter")
    page.wait_for_timeout(400)
    went = page.evaluate("({open: document.querySelector('#goto').open, p: __mj.T.p})")
    check(run, "Go to a stop finds every stop at Capernaum, says when nothing matches, and Enter goes to the first and closes the list",
          bool(hits) and set(there) <= set(hits) and none and not went["open"] and went["p"] == hits[0], [hits, there, none, went])

    page.tap("#key-btn")
    page.tap("#layers [data-layer=names]")
    page.tap("#layers [data-layer=tint]")
    page.wait_for_timeout(200)
    lay = page.evaluate("""(() => {
      const shown = __mj.labels.filter((l) => l.show && l.kind === 'place');
      return { cls: document.querySelector('#svg').getAttribute('class'), zones: getComputedStyle(document.querySelector('#g-zones')).display,
               places: shown.map((l) => l.pin.p.id), here: (__mj.pins.find((p) => p.g.classList.contains('here')) || {p: {}}).p.id };
    })()""")
    page.reload()
    until(page, READY, 30000)
    kept = page.evaluate("({...__mj.layer, cls: document.querySelector('#svg').getAttribute('class')})")
    check(run, "Layers hide what they name, a hidden name takes no room but the stop in hand keeps its own, and the choice lasts a reload",
          "no-names" in lay["cls"] and lay["zones"] == "none" and lay["places"] == [lay["here"]] and not kept["names"] and not kept["tint"] and "no-tint" in kept["cls"], [lay, kept])
    page.evaluate("localStorage.removeItem('mj.layers')")
    heard = list(noise)
    ctx.close()

    # Full screen: the browser's own where it is offered, the whole window where it is not, as in iPhone Safari.
    out = {}
    for mode in ("browser", "window"):
        ctx, page, noise = open_page(browser, 390, 844, seen=True)
        if mode == "window":
            ctx.add_init_script("delete Element.prototype.requestFullscreen; delete Element.prototype.webkitRequestFullscreen; Object.defineProperty(Document.prototype, 'fullscreenEnabled', { get: () => false });")
        page.goto(URL)
        until(page, READY, 30000)
        before = page.evaluate("document.querySelector('#map').getBoundingClientRect().height")
        page.tap("#full")
        until(page, "__mj.full().on")
        page.wait_for_timeout(300)
        on = page.evaluate("""(() => { const r = (s) => document.querySelector(s).getBoundingClientRect();
          return { ...__mj.full(), map: r('#map').height, top: r('.stage').top, bottom: r('.stage').bottom, vh: innerHeight, steps: r('#steprow').bottom <= innerHeight }; })()""")
        if mode == "window":
            page.go_back()
        else:
            page.keyboard.press("Escape")
        until(page, "!__mj.full().on")
        off = page.evaluate("({...__mj.full(), cls: document.documentElement.className, map: document.querySelector('#map').getBoundingClientRect().height})")
        out[mode] = {"before": before, "on": on, "off": off}
        heard += noise
        ctx.close()

    def filled(o, fake):
        return (o["on"]["fake"] == fake and o["on"]["map"] > o["before"] * 1.25 and o["on"]["top"] <= 1 and o["on"]["bottom"] >= o["on"]["vh"] - 1
                and o["on"]["steps"] and o["off"]["cls"] == "" and abs(o["off"]["map"] - o["before"]) < 2)
    check(run, "Full screen gives the map, the scrubber and the step buttons the whole screen and Esc leaves; where the browser has none, the map fills the window and Back leaves",
          filled(out["browser"], False) and filled(out["window"], True), out)

    ctx, page, noise = open_page(browser, 1440, 900, seen=True)
    page.goto(URL)
    until(page, READY, 30000)
    page.evaluate("__mj.setView('all', true)")
    page.wait_for_timeout(900)
    at = page.evaluate("(() => { const p = __mj.pins.find((q) => q.p.id === 'jericho'); const r = p.g.querySelector('.hit').getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2]; })()")
    page.mouse.move(*at)
    page.wait_for_timeout(250)
    tip = page.evaluate("({hidden: document.querySelector('#pintip').hidden, text: document.querySelector('#pintip').textContent})")
    page.mouse.move(5, 5)
    page.wait_for_timeout(150)
    gone = page.evaluate("document.querySelector('#pintip').hidden")
    check(run, "On a desktop the mouse over a pin names the place and its stops, and the name goes when the mouse leaves",
          not tip["hidden"] and tip["text"].startswith("Jericho") and "stop" in tip["text"] and gone, [tip, gone])
    heard += noise
    check(run, "no console errors, warnings or page errors while using the controls", not heard, heard[:6])
    ctx.close()


def tribes(browser):
    """The land of Numbers 34 and the tribal shares of Joshua 13 to 19: the Land view, a tribe's card, and the stop card's tribe."""
    print("tribes")
    run = "tribes"
    ctx, page, noise = open_page(browser, 390, 844, seen=True)
    page.goto(URL)
    until(page, READY, 30000)
    off = page.evaluate("({tribes: __mj.layer.tribes, cls: document.querySelector('#svg').getAttribute('class'), zones: getComputedStyle(document.querySelector('#g-zones')).display})")
    page.tap("#views [data-view=land]")
    page.wait_for_timeout(1300)
    land = page.evaluate("""(() => {
      const m = document.querySelector('#map').getBoundingClientRect(), r = document.querySelector('.landline').getBoundingClientRect();
      const shown = __mj.labels.filter((l) => l.show);
      return { tribes: __mj.layer.tribes, mode: __mj.view.mode, inside: r.left >= m.left - 2 && r.right <= m.right + 2 && r.top >= m.top - 2 && r.bottom <= m.bottom + 2,
               shares: document.querySelectorAll('#g-tribes .tribe').length, zones: getComputedStyle(document.querySelector('#g-zones')).display,
               regions: shown.filter((l) => l.kind === 'region').length, names: shown.filter((l) => l.kind === 'tribe').length };
    })()""")
    check(run, "The tribes are off at first; the Land view turns them on, frames the whole border of Numbers 34, draws the twelve shares and hides the tint and names of the Gospel regions",
          not off["tribes"] and "no-tribes" in off["cls"] and off["zones"] != "none" and land["tribes"] and land["mode"] == "land" and land["inside"]
          and land["shares"] == 12 and land["zones"] == "none" and land["regions"] == 0 and land["names"] >= 4, [off, land])

    page.evaluate("__mj.openTribe('judah')")
    page.wait_for_timeout(500)
    card = page.evaluate("""({ open: document.querySelector('#drawer').open, title: document.querySelector('#d-title').textContent,
      refs: [...document.querySelectorAll('#d-meta .ref')].map((e) => e.textContent), points: document.querySelectorAll('#d-body .bpts li').length,
      body: document.querySelector('#d-body').textContent, sel: [...document.querySelectorAll('#g-tribes .tribe.sel')].length })""")
    page.keyboard.press("Escape")
    page.wait_for_timeout(400)
    cleared = page.evaluate("document.querySelectorAll('#g-tribes .tribe.sel').length")
    check(run, "A tribe's card gives its passage, the towns named on its border with a certainty grade, the note that borders are approximate, and lights the share until it closes",
          card["open"] and card["title"] == "Judah" and card["refs"] == ["Joshua 15:1-12"] and card["points"] >= 5 and "approximate" in card["body"]
          and "Probable" in card["body"] and card["sel"] == 1 and cleared == 0, [card, cleared])

    # A real tap on a share, in the Negev where no pin sits.
    spot = page.evaluate("(() => { const [x, y] = __mj.xy(30.95, 34.75), m = document.querySelector('#map').getBoundingClientRect(), c = __mj.cam; return [m.left + m.width / 2 + (x - c.cx) * c.k, m.top + m.height / 2 + (y - c.cy) * c.k]; })()")
    page.mouse.click(*spot)
    page.wait_for_timeout(500)
    tapped = page.evaluate("({ open: document.querySelector('#drawer').open, title: document.querySelector('#d-title').textContent })")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    check(run, "A tap on a share opens that tribe's card", tapped["open"] and tapped["title"] == "Judah", tapped)

    cap = page.evaluate("__mj.pins.find((p) => p.p.id === 'capernaum').stops[0].i")
    page.evaluate(f"__mj.openStop({cap})")
    page.wait_for_timeout(500)
    fact = page.evaluate("(() => { const dt = [...document.querySelectorAll('#d-body dt')].find((e) => e.textContent === 'Tribal share'); return dt ? dt.nextElementSibling.textContent : null; })()")
    page.evaluate("[...document.querySelectorAll('#d-body dt')].find((e) => e.textContent === 'Tribal share').nextElementSibling.querySelector('button').click()")
    page.wait_for_timeout(400)
    went = page.evaluate("({ title: document.querySelector('#d-title').textContent, back: !document.querySelector('#d-back').hidden, stop: [...document.querySelectorAll('#d-body .link small')].some((e) => e.textContent.includes('Capernaum')) })")
    page.keyboard.press("Escape")
    page.wait_for_timeout(300)
    check(run, "A stop's card names the tribe whose land it lay in, and the name opens that tribe, which lists the stop again",
          fact == "Naphtali" and went["title"] == "Naphtali" and went["back"] and went["stop"], [fact, went])

    page.evaluate("__mj.setView('all', true)")
    page.tap("#key-btn")
    page.tap("#layers [data-layer=tribes]")
    page.wait_for_timeout(300)
    back = page.evaluate("({ zones: getComputedStyle(document.querySelector('#g-zones')).display, tribes: getComputedStyle(document.querySelector('#g-tribes')).display, regions: __mj.labels.filter((l) => l.show && l.kind === 'region').length })")
    page.reload()
    until(page, READY, 30000)
    kept = page.evaluate("__mj.layer.tribes")
    check(run, "Turning the tribes off brings back the Gospel regions, and the choice lasts a reload",
          back["zones"] != "none" and back["tribes"] == "none" and back["regions"] > 0 and kept is False, [back, kept])
    page.evaluate("localStorage.removeItem('mj.layers')")
    check(run, "no console errors, warnings or page errors with the tribes on the map", not noise, noise[:6])
    ctx.close()


def license_notice(browser):
    print("license")
    ctx, page, _ = open_page(browser, 390, 844, seen=True)
    page.goto(URL)
    until(page, READY, 60000)
    foot = page.evaluate("({ text: document.getElementById('foot').innerText, links: [...document.querySelectorAll('#foot a')].map((a) => a.getAttribute('href')),"
                         " notices: [...document.body.childNodes].filter((n) => n.nodeType === 8).map((n) => n.data).pop() || '' })")
    ctx.close()
    links = {"LICENSE.txt", "THIRD-PARTY-NOTICES.txt", "https://github.com/red11scout/ministry-journeys", "https://github.com/handsontable/hyperformula/tree/" + D["meta"]["engine"].split()[-1]}
    check("license", "the footer gives the copyright line, the license, the lack of warranty and the tag that holds the build, and it links to the license, the notices, the source and the engine's source",
          all(words in foot["text"] for words in ("Copyright", "GNU General Public License, version 3", "no warranty", "starts with 'live-'"))
          and links <= set(foot["links"]) and re.fullmatch(r"HyperFormula \d+\.\d+\.\d+", D["meta"]["engine"]), [foot["text"], foot["links"]])
    notices, terms = (ROOT / "THIRD-PARTY-NOTICES.txt").read_text(encoding="utf-8"), (ROOT / "LICENSE.txt").read_text(encoding="utf-8")
    check("license", "the page carries the third-party notices in a comment, word for word", foot["notices"].strip("\n") == notices.strip("\n"), [len(foot["notices"]), foot["notices"][:60]])
    check("license", "the license file holds the GNU General Public License, version 3, and the notices name the engine in the page and the typeface",
          "GNU GENERAL PUBLIC LICENSE" in terms and "Version 3, 29 June 2007" in terms and all(part in notices for part in (D["meta"]["engine"], "Libre Franklin")), [len(terms), len(notices)])
    live, served = bool(os.environ.get("QA_URL")), {}
    for name in ("LICENSE.txt", "THIRD-PARTY-NOTICES.txt"):
        with urllib.request.urlopen(urljoin(URL, name), timeout=30) as r:
            served[name] = [r.read() == (ROOT / name).read_bytes(), r.headers.get_content_type(), r.headers.get_content_charset()]
    allowed = (ROOT / ".vercelignore").read_text(encoding="utf-8").split()
    check("license", "the license and the notices sit beside the page, byte for byte, the upload list lets both through, and a served copy comes as UTF-8 text",
          all(same and (not live or (kind, charset) == ("text/plain", "utf-8")) for same, kind, charset in served.values()) and all(f"!/{name}" in allowed for name in served), [served, allowed])


def copy_audit():
    hits = []
    for where, text in prose:
        for line in text.splitlines():
            hits += [f"{where} | {p}" for p in lint(line)]
    for path in ("src/app.html", "src/app.js"):
        for n, line in enumerate((ROOT / path).read_text().splitlines(), 1):
            hits += [f"{path}:{n} | {p}" for p in lint(line)]

    def walk(node, path):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, f"{path}.{k}")
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")
        elif isinstance(node, str) and " " in node and not path.startswith(("$.workbook.sheets", "$.workbook.checks")):
            hits.extend(f"{path} | {p}" for p in lint(node))

    walk(D, "$")
    hits = sorted(set(hits))
    facts["copy"] = {"rendered_blocks": len(prose), "words_rendered": sum(len(t.split()) for _, t in prose)}
    check("copy", f"every string the page shows, every line of its source and every string in the dataset keeps the house voice ({len(prose)} rendered blocks)", not hits, hits[:14])


def guarded(label, fn, *args):
    try:
        fn(*args)
    except Exception as e:  # a step that cannot finish is a failure, and the other runs still report
        check(label, "the run finished", False, f"{type(e).__name__}: {str(e)[:600]}")


def main() -> int:
    SHOTS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with sync_playwright() as p:
        browser = launch(p)
        for w, h in ((390, 844), (1440, 900)):
            for scheme in ("light", "dark"):
                guarded(f"{w}x{h} {scheme}", run, browser, w, h, scheme)
            guarded(f"{w}x{h} map", map_sweep, browser, w, h)
        guarded("deep", deep, browser)
        guarded("slow phone", slow_phone, browser)
        guarded("map controls", map_controls, browser)
        guarded("tribes", tribes, browser)
        guarded("license", license_notice, browser)
        version = browser.version
        browser.close()
    copy_audit()
    failed = [r for r in results if not r["ok"]]
    runs = {}
    for r in results:
        runs.setdefault(r["run"], [0, 0])[0 if r["ok"] else 1] += 1
    summary = {"passed": not failed, "target": os.environ.get("QA_URL") or "index.html", "checks": len(results), "failed": len(failed), "browser": f"Chrome {version}", "seconds": round(time.time() - t0, 1),
               "viewports": ["390x844", "1440x900"], "themes": ["light", "dark"], "by_run": {k: {"passed": a, "failed": b} for k, (a, b) in runs.items()}}
    (OUT / ("qa_report.live.json" if os.environ.get("QA_URL") else "qa_report.json")).write_text(json.dumps({"summary": summary, "facts": facts, "results": results}, indent=1, ensure_ascii=False) + "\n")
    print()
    for k, (a, b) in runs.items():
        print(f"  {k:<22} {a:>3} passed{f', {b} FAILED' if b else ''}")
    print(f"\n{'QA PASSED' if not failed else 'QA FAILED'}: {len(results) - len(failed)} of {len(results)} checks in {summary['seconds']} s on {summary['browser']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
