// F-35 Lightning II — "LOW OBSERVABLE" editorial deck (v2)
const pptxgen = require('pptxgenjs');
const fs = require('fs');
const G = require('./planform.js');
const SCRIPT = require('./script.js');

const A = __dirname + '/assets/';
const OUT = process.argv[2] || 'deck.pptx';
const INFO = JSON.parse(fs.readFileSync(A + 'info.json'));

// ---------- design system ----------
const C = {
  paper: 'F3F4F1', ink: '121518', steel: '6E777C', hair: 'C9CFD1', facet1: 'E6E9E8', facet2: 'DCE1E2', facet3: 'EDEFEE',
  orange: 'FF5A1F', white: 'FFFFFF',
  night: '0F1214', nline: '2A3135', ntext: 'E9ECEC', nmuted: '8B959B',
};
const F = {
  disp: 'Bahnschrift Condensed', dispL: 'Bahnschrift Light Condensed', dispS: 'Bahnschrift SemiBold Condensed',
  lab: 'Bahnschrift SemiBold', num: 'Bahnschrift Light', body: 'Segoe UI',
};
const W = 13.333, H = 7.5, M = 0.6, R = W - M;
// official logo files, untouched (4481 x 886 px, native aspect kept)
const LOGO_DARKTEXT = A + 'logo_image9.png';
const LOGO_WHITETEXT = A + 'logo_image10.png';
const LOGO_AR = 886 / 4481;

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.author = 'PDO';
pres.company = 'Petroleum Development Oman';
pres.title = 'F-35 Lightning II — Low Observable';
pres.theme = { headFontFace: F.disp, bodyFontFace: F.body };

const logoC = (file) => ({ image: { path: file, x: 10.38, y: 0.2, w: 2.6, h: 2.6 * LOGO_AR, altText: 'Petroleum Development Oman logo' } });
const folio = (dark) => ([
  { line: { x: M, y: 7.0, w: R - M, h: 0, line: { color: dark ? C.nline : C.hair, width: 0.5 } } },
  { text: { text: 'F-35 LIGHTNING II   ·   LOW OBSERVABLE', options: { x: M, y: 7.07, w: 6, h: 0.25, fontFace: F.lab, fontSize: 8, color: dark ? C.nmuted : C.steel, charSpacing: 3, margin: 0 } } },
]);
const titlePh = (dark) => ({ placeholder: { options: { name: 'title', type: 'title', x: M, y: 0.72, w: 9.4, h: 0.9, fontFace: F.disp, fontSize: 40, color: dark ? C.white : C.ink, valign: 'top', align: 'left', margin: 0 }, text: '' } });
const slideNum = (dark) => ({ x: 12.13, y: 7.05, w: 0.6, h: 0.25, fontFace: F.lab, fontSize: 8, color: dark ? C.nmuted : C.steel, align: 'right', margin: 0 });
pres.defineSlideMaster({ title: 'PAPER', background: { color: C.paper }, objects: [logoC(LOGO_DARKTEXT), ...folio(false), titlePh(false)], slideNumber: slideNum(false) });
pres.defineSlideMaster({ title: 'INK', background: { color: C.night }, objects: [logoC(LOGO_WHITETEXT), ...folio(true), titlePh(true)], slideNumber: slideNum(true) });
pres.defineSlideMaster({ title: 'BLANK', background: { color: C.paper }, objects: [titlePh(false)] });

// ---------- helpers ----------
const ANIM = {};
let SN = 0, K = 0;
const nm = (n) => n || ('o' + (++K));
function newSlide(master, section) {
  SN++;
  if (section) pres.addSection({ title: section });
  const s = pres.addSlide({ masterName: master, sectionTitle: sec(section) });
  s._no = SN; s._dark = master === 'INK';
  ANIM[SN] = { steps: [], transition: 'fade' };
  const sc = SCRIPT[SN - 1];
  if (sc) s.addNotes(sc.text);
  return s;
}
let _sec = null; function sec(x) { if (x) _sec = x; return _sec; }
const anim = (s, st) => ANIM[s._no].steps.push(st);
const trans = (s, t) => { ANIM[s._no].transition = t; };
function T(s, text, o, name) {
  s.addText(text, Object.assign({ isTextBox: true, fontFace: F.body, color: s._dark ? C.ntext : C.ink, margin: 0, valign: 'top', fit: 'none' }, o, { objectName: nm(name) }));
}
function kicker(s, num, label) {
  T(s, [{ text: num + '   ', options: { color: C.orange } }, { text: label, options: { color: s._dark ? C.nmuted : C.steel } }],
    { x: M, y: 0.42, w: 8, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 4 }, 'Kicker');
}
// Title shape (converted to the slide's title placeholder in post-processing)
function title(s, text, o = {}) {
  T(s, text, Object.assign({ x: M, y: 0.72, w: 9.4, h: 0.9, fontFace: F.disp, fontSize: 40, color: s._dark ? C.white : C.ink }, o), 'Title');
}
const shp = (s, type, o, name) => s.addShape(type, Object.assign({ line: { type: 'none' } }, o, { objectName: nm(name) }));
const rect = (s, o, n) => shp(s, pres.ShapeType.rect, o, n);
const oval = (s, o, n) => shp(s, pres.ShapeType.ellipse, o, n);
function line(s, x1, y1, x2, y2, o, name) {
  s.addShape(pres.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001), flipH: x2 < x1, flipV: y2 < y1, line: Object.assign({ color: C.ink, width: 0.75 }, o), objectName: nm(name) });
}
function poly(s, pts, o, name) {
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const minx = Math.min(...xs), miny = Math.min(...ys);
  const points = pts.map((p, i) => ({ x: p[0] - minx, y: p[1] - miny, ...(i === 0 ? { moveTo: true } : {}) }));
  if (!o.open) points.push({ close: true });
  const oo = Object.assign({}, o); delete oo.open;
  s.addShape(pres.ShapeType.custGeom, Object.assign({ x: minx, y: miny, w: Math.max(Math.max(...xs) - minx, 0.01), h: Math.max(Math.max(...ys) - miny, 0.01), points, line: { type: 'none' } }, oo, { objectName: nm(name) }));
}
function img(s, file, o, name) { s.addImage(Object.assign({ path: A + file }, o, { objectName: nm(name) })); }
const imgH = (file, w) => { const k = { hero: INFO.hero, rear: INFO.rear }[file]; return k ? w * k[1] / k[0] : null; };
// faceted "stealth" shards (decorative)
function facets(s, set) {
  set.forEach((f, i) => poly(s, f.p, { fill: { color: f.c } }, 'Facet' + i));
}
// numbered marker
function marker(s, x, y, n, d = 0.3, name) {
  oval(s, { x: x - d / 2, y: y - d / 2, w: d, h: d, fill: { color: C.orange } }, name);
  T(s, String(n), { x: x - d / 2, y: y - d / 2, w: d, h: d, fontFace: F.lab, fontSize: 10, color: C.white, align: 'center', valign: 'middle' }, name + 'n');
}

// =====================================================================
// 1 · COVER
// =====================================================================
{
  const s = newSlide('BLANK', 'Opening');
  facets(s, [
    { p: [[7.2, 0], [W, 0], [W, 3.2], [10.6, 5.1]], c: C.facet1 },
    { p: [[10.6, 5.1], [W, 3.2], [W, 7.5], [8.9, 7.5]], c: C.facet2 },
    { p: [[7.2, 0], [10.6, 5.1], [8.9, 7.5], [6.4, 7.5], [8.1, 4.2]], c: C.facet3 },
  ]);
  T(s, 'A TECHNICAL BRIEFING', { x: M, y: 0.5, w: 5, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 5, color: C.steel }, 'Kick');
  line(s, M, 0.86, M + 0.6, 0.86, { color: C.orange, width: 2 }, 'KickBar');
  title(s, [{ text: 'F', options: {} }, { text: '-', options: { color: C.orange } }, { text: '35', options: {} }],
    { x: 0.32, y: -0.15, w: 9.6, h: 4.9, fontSize: 330, fontFace: F.disp });
  const hw = 9.2, hh = imgH('hero', hw);
  img(s, 'hero.png', { x: 4.55, y: 3.05, w: hw, h: hh, altText: '3D render of an F-35 in a banking turn' }, '!!jet');
  T(s, 'Lightning II', { x: M, y: 5.0, w: 4.2, h: 0.6, fontFace: F.dispL, fontSize: 34, color: C.ink }, 'Sub');
  T(s, 'Why the fastest no longer wins', { x: M, y: 5.6, w: 4.4, h: 0.4, fontSize: 15, color: C.steel }, 'Tag');
  s.addImage({ path: LOGO_DARKTEXT, x: 0.22, y: 6.15, w: 5.0, h: 5.0 * LOGO_AR, altText: 'Petroleum Development Oman logo', objectName: 'Logo' });
  T(s, 'FIG. 01 — F-35B, REAL-TIME 3D MODEL', { x: 9.2, y: 7.0, w: 3.6, h: 0.22, fontFace: F.lab, fontSize: 7, charSpacing: 2, color: C.steel, align: 'right' }, 'Fig');
  anim(s, { trig: 'auto', fx: 'wipeUp', names: ['Title'], dur: 900 });
  anim(s, { trig: 'after', fx: 'flyRight', names: ['!!jet'], dur: 1300 });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Sub', 'Tag'], dur: 600 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Kick', 'KickBar', 'Fig'], dur: 600 });
}

// =====================================================================
// 2 · 14.07.2011
// =====================================================================
{
  const s = newSlide('PAPER', 'The story');
  trans(s, 'morph');
  kicker(s, '02', 'THE FIRST DELIVERY');
  title(s, '14.07.2011', { y: 0.85, w: 8.6, h: 2.0, fontFace: F.dispL, fontSize: 132, charSpacing: -2 });
  img(s, 'hero.png', { x: 9.0, y: 1.25, w: 3.7, h: imgH('hero', 3.7), altText: 'F-35 3D render' }, '!!jet');
  // route
  const pts = []; for (let i = 0; i <= 40; i++) { const t = i / 40; pts.push([1.1 + t * 10.9, 3.95 - Math.sin(t * Math.PI) * 0.55]); }
  poly(s, pts, { open: true, line: { color: C.ink, width: 1, dashType: 'dash' } }, 'Route');
  oval(s, { x: 1.0, y: 3.85, w: 0.2, h: 0.2, fill: { color: C.ink } }, 'DotA');
  oval(s, { x: 11.9, y: 3.85, w: 0.2, h: 0.2, fill: { color: C.orange } }, 'DotB');
  T(s, 'FORT WORTH, TEXAS', { x: M, y: 4.18, w: 3, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 3 }, 'LabA');
  T(s, 'EGLIN AFB, FLORIDA', { x: 9.7, y: 4.18, w: 3.03, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 3, align: 'right' }, 'LabB');
  T(s, '≈ 90 MINUTES', { x: 5.5, y: 3.1, w: 2.3, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 3, color: C.orange, align: 'center' }, 'LabT');
  T(s, 'Lt Col Eric Smith flies the first production F-35A to the US Air Force training wing. Any mistake would make the evening news.',
    { x: 3.2, y: 4.18, w: 6.3, h: 0.6, fontSize: 12.5, color: C.steel, align: 'center' }, 'Story');
  const stats = [['$2T+', 'estimated lifetime cost to buy, fly and maintain (US GAO)'], ['~1,300', 'aircraft delivered by early 2026'], ['20', 'countries in the programme']];
  stats.forEach((st, i) => {
    const x = M + i * 4.1;
    line(s, x, 5.2, x + 3.75, 5.2, { color: C.ink, width: 0.75 }, 'SL' + i);
    T(s, st[0], { x, y: 5.28, w: 3.75, h: 0.95, fontFace: F.disp, fontSize: 54 }, 'SN' + i);
    T(s, st[1], { x, y: 6.25, w: 3.6, h: 0.5, fontSize: 11, color: C.steel }, 'SC' + i);
  });
  anim(s, { trig: 'auto', fx: 'wipeRight', names: ['Title'], dur: 800, delay: 300 });
  anim(s, { trig: 'after', fx: 'fade', names: ['DotA', 'LabA'], dur: 300 });
  anim(s, { trig: 'after', fx: 'wipeRight', names: ['Route'], dur: 1200 });
  anim(s, { trig: 'after', fx: 'fade', names: ['DotB', 'LabB', 'LabT', 'Story'], dur: 400 });
  [0, 1, 2].forEach(i => anim(s, { trig: i ? 'with' : 'after', fx: 'fadeUp', names: ['SL' + i, 'SN' + i, 'SC' + i], dur: 500, delay: i * 200 }));
}

// =====================================================================
// 3 · A CENTURY
// =====================================================================
{
  const s = newSlide('PAPER');
  kicker(s, '03', 'A CENTURY OF AIR COMBAT');
  title(s, 'How do you win in the air?');
  const ev = [['1903', 'FIRST FLIGHT', 'The Wright brothers fly.'], ['1911', 'FIRST AIR ATTACK', 'Bombs dropped by hand over Libya.'],
    ['1914', 'KNIGHTS OF THE SKY', 'WWI: one-on-one dogfights.'], ['1939', 'SPEED & AGILITY', 'WWII: the faster, tighter turner wins.'],
    ['1960s', 'MACH 2+', 'F-4 Phantom: twice the speed of sound.'], ['1973', 'RADAR MISSILES', 'Missiles change the rules.'],
    ['2006', 'F-35 FIRST FLIGHT', 'A new answer.']];
  const step = (R - M) / 7;
  line(s, M, 4.35, R, 4.35, { color: C.ink, width: 0.75 }, 'Axis');
  ev.forEach((e, i) => {
    const x = M + i * step, last = i === ev.length - 1;
    T(s, e[0], { x, y: 3.25, w: step - 0.1, h: 1.0, fontFace: F.dispL, fontSize: e[0].length > 4 ? 46 : 50, color: last ? C.orange : C.ink }, 'Y' + i);
    oval(s, { x: x - 0.06, y: 4.29, w: 0.12, h: 0.12, fill: { color: last ? C.orange : C.ink } }, 'D' + i);
    T(s, e[1], { x, y: 4.6, w: step - 0.15, h: 0.45, fontFace: F.lab, fontSize: 9, charSpacing: 2, color: last ? C.orange : C.ink }, 'L' + i);
    T(s, e[2], { x, y: 5.05, w: step - 0.2, h: 0.8, fontSize: 10.5, color: C.steel }, 'C' + i);
  });
  T(s, '120 YEARS', { x: M, y: 1.95, w: 4, h: 0.3, fontFace: F.lab, fontSize: 10, charSpacing: 5, color: C.steel }, 'Span');
  anim(s, { trig: 'auto', fx: 'wipeRight', names: ['Axis'], dur: 1000 });
  ev.forEach((e, i) => anim(s, { trig: 'with', fx: 'fadeUp', names: ['Y' + i, 'D' + i, 'L' + i, 'C' + i], dur: 500, delay: 300 + i * 260 }));
}

// =====================================================================
// 4 · ON PAPER IT SHOULD LOSE
// =====================================================================
{
  const s = newSlide('PAPER');
  kicker(s, '04', 'THE PARADOX');
  title(s, 'On paper, it should lose.', { y: 1.15, w: 5.4, h: 2.9, fontSize: 72 });
  T(s, 'Judged by the classic measures of a fighter (speed, agility, firepower), the F-35 is beaten by older and cheaper aircraft. It is also more expensive to buy and maintain.',
    { x: M, y: 4.35, w: 4.9, h: 1.3, fontSize: 13, color: C.steel }, 'Lead');
  const X0 = 6.55, BW = 5.6;
  const bar = (y, label, v, max, val, hot, n) => {
    T(s, label, { x: X0, y, w: 2.4, h: 0.25, fontSize: 11 }, n + 'l');
    T(s, val, { x: R - 1.2, y, w: 1.2, h: 0.25, fontFace: F.lab, fontSize: 11, align: 'right', color: hot ? C.orange : C.ink }, n + 'v');
    rect(s, { x: X0, y: y + 0.3, w: BW, h: 0.1, fill: { color: C.facet2 } }, n + 't');
    rect(s, { x: X0, y: y + 0.3, w: BW * v / max, h: 0.1, fill: { color: hot ? C.orange : C.ink } }, n + 'b');
  };
  const hdr = (y, t, note, n) => {
    line(s, X0, y, R, y, { color: C.ink, width: 0.75 }, n + 'r');
    T(s, t, { x: X0, y: y + 0.1, w: 3, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 3 }, n + 'h');
    if (note) T(s, note, { x: R - 3, y: y + 0.1, w: 3, h: 0.25, fontSize: 9, color: C.steel, align: 'right' }, n + 'x');
  };
  hdr(1.15, 'TOP SPEED', 'Mach', 'A');
  bar(1.55, 'F-4 Phantom (1960s)', 2.2, 2.4, 'Mach 2.2', false, 'A1');
  bar(2.05, 'F-35', 1.6, 2.4, 'Mach 1.6', true, 'A2');
  hdr(2.85, 'WING LOADING', 'kg/m², lower turns tighter (approx.)', 'B');
  bar(3.25, 'Rafale', 310, 560, '≈ 310', false, 'B1');
  bar(3.75, 'Su-35', 410, 560, '≈ 410', false, 'B2');
  bar(4.25, 'F-35A', 526, 560, '500+', true, 'B3');
  hdr(5.05, 'WEAPONS', 'stealth configuration', 'C');
  T(s, 'Su-35', { x: X0, y: 5.45, w: 1.4, h: 0.25, fontSize: 11 }, 'C1l');
  T(s, 'F-35', { x: X0, y: 5.95, w: 1.4, h: 0.25, fontSize: 11 }, 'C2l');
  for (let i = 0; i < 12; i++) rect(s, { x: X0 + 1.45 + i * 0.27, y: 5.42, w: 0.07, h: 0.32, fill: { color: C.ink } }, 'C1p' + i);
  for (let i = 0; i < 4; i++) rect(s, { x: X0 + 1.45 + i * 0.27, y: 5.92, w: 0.07, h: 0.32, fill: { color: C.orange } }, 'C2p' + i);
  T(s, 'up to 12', { x: R - 1.2, y: 5.45, w: 1.2, h: 0.25, fontFace: F.lab, fontSize: 11, align: 'right' }, 'C1v');
  T(s, '4 internal', { x: R - 1.2, y: 5.95, w: 1.2, h: 0.25, fontFace: F.lab, fontSize: 11, align: 'right', color: C.orange }, 'C2v');
  anim(s, { trig: 'auto', fx: 'wipeRight', names: ['Title'], dur: 800 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Lead'], dur: 600, delay: 600 });
  const g = (p, keys) => keys.map(k => p + k);
  anim(s, { trig: 'after', fx: 'fade', names: [...g('A', ['r', 'h', 'x']), ...g('A1', ['l', 'v', 't']), ...g('A2', ['l', 'v', 't'])], dur: 400 });
  anim(s, { trig: 'with', fx: 'wipeRight', names: ['A1b', 'A2b'], dur: 700, delay: 200 });
  anim(s, { trig: 'after', fx: 'fade', names: [...g('B', ['r', 'h', 'x']), ...g('B1', ['l', 'v', 't']), ...g('B2', ['l', 'v', 't']), ...g('B3', ['l', 'v', 't'])], dur: 400 });
  anim(s, { trig: 'with', fx: 'wipeRight', names: ['B1b', 'B2b', 'B3b'], dur: 700, delay: 200 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Cr', 'Ch', 'Cx', 'C1l', 'C2l', 'C1v', 'C2v'], dur: 400 });
  anim(s, { trig: 'with', fx: 'wipeRight', names: [...Array.from({ length: 12 }, (_, i) => 'C1p' + i), ...Array.from({ length: 4 }, (_, i) => 'C2p' + i)], dur: 600, delay: 200 });
}

// =====================================================================
// 5 · 1973 — DARK RADAR
// =====================================================================
{
  const s = newSlide('INK', 'Stealth');
  trans(s, 'fadeBlack');
  const cx = 2.1, cy = 3.9;
  [1.3, 2.6, 3.9, 5.2].forEach((r, i) => oval(s, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, line: { color: C.nline, width: 0.75 } }, 'Ring' + i));
  line(s, cx - 5.4, cy, cx + 5.4, cy, { color: C.nline, width: 0.5 }, 'CrossH');
  line(s, cx, cy - 4.2, cx, cy + 4.2, { color: C.nline, width: 0.5 }, 'CrossV');
  shp(s, pres.ShapeType.pie, { x: cx - 5.2, y: cy - 5.2, w: 10.4, h: 10.4, angleRange: [300, 345], fill: { color: C.orange, transparency: 82 } }, 'Sweep');
  oval(s, { x: cx - 0.09, y: cy - 0.09, w: 0.18, h: 0.18, fill: { color: C.white } }, 'Station');
  const bx = 5.35, by = 2.35;
  // 1 waves
  [1.6, 2.3, 3.0].forEach((r, i) => shp(s, pres.ShapeType.arc, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, angleRange: [318, 352], line: { color: C.white, width: 1.5 } }, 'Wave' + i));
  // 2 echo
  oval(s, { x: bx - 0.11, y: by - 0.11, w: 0.22, h: 0.22, fill: { color: C.orange } }, 'Blip');
  oval(s, { x: bx - 0.32, y: by - 0.32, w: 0.64, h: 0.64, line: { color: C.orange, width: 1 } }, 'BlipRing');
  T(s, 'ECHO', { x: bx + 0.42, y: by - 0.13, w: 1, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 3, color: C.orange }, 'EchoL');
  // 3 missile
  line(s, cx, cy, bx, by, { color: C.orange, width: 1.5, dashType: 'dash', endArrowType: 'triangle' }, 'Missile');
  T(s, 'SURFACE-TO-AIR MISSILE', { x: 2.45, y: 3.25, w: 2.6, h: 0.25, fontFace: F.lab, fontSize: 8, charSpacing: 2, color: C.orange, rotate: -26 }, 'MisL');
  kicker(s, '05', '1973');
  title(s, 'The sky becomes a screen', { x: 7.2, y: 1.15, w: 5.5, h: 1.6, fontSize: 48 });
  const steps = [['01', 'A radar sends out radio waves'], ['02', 'The waves bounce off the aircraft'], ['03', 'The echo guides a missile to it']];
  steps.forEach((st, i) => T(s, [{ text: st[0] + '   ', options: { color: C.orange } }, { text: st[1] }], { x: 7.2, y: 2.95 + i * 0.5, w: 5.5, h: 0.35, fontFace: F.dispS, fontSize: 17, color: C.ntext }, 'Step' + i));
  rect(s, { x: 7.2, y: 4.75, w: 0.06, h: 1.25, fill: { color: C.orange } }, 'QBar');
  T(s, 'The age of the samurai was over.\nThe age of the ninja had begun.', { x: 7.45, y: 4.72, w: 5.3, h: 1.0, fontFace: F.dispL, fontSize: 26, color: C.white }, 'Quote');
  T(s, 'From the source documentary', { x: 7.45, y: 5.75, w: 5, h: 0.25, fontSize: 10, color: C.nmuted }, 'QSrc');
  anim(s, { trig: 'auto', fx: 'fade', names: ['Title'], dur: 700 });
  anim(s, { trig: 'with', fx: 'spinLoop', names: ['Sweep'], dur: 4000 });
  anim(s, { trig: 'click', fx: 'wipeRight', names: ['Wave0', 'Wave1', 'Wave2', 'Step0'], dur: 700 });
  anim(s, { trig: 'click', fx: 'zoom', names: ['Blip', 'BlipRing'], dur: 400 });
  anim(s, { trig: 'with', fx: 'fade', names: ['EchoL', 'Step1'], dur: 400 });
  anim(s, { trig: 'click', fx: 'wipeRight', names: ['Missile'], dur: 900 });
  anim(s, { trig: 'with', fx: 'fade', names: ['MisL', 'Step2'], dur: 400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['QBar', 'Quote', 'QSrc'], dur: 800, delay: 400 });
}

// =====================================================================
// 6 · 1962 — THE SOVIET EQUATION
// =====================================================================
{
  const s = newSlide('PAPER');
  trans(s, 'fadeBlack');
  kicker(s, '06', 'THE SOVIET EQUATION');
  T(s, '1962', { x: 0.42, y: 0.75, w: 6.2, h: 3.2, fontFace: F.disp, fontSize: 210, color: 'D9DEDF' }, 'Year');
  title(s, 'A paper from Moscow made stealth possible', { x: 7.0, y: 1.0, w: 5.73, h: 1.6, fontSize: 36 });
  T(s, 'Physicist Pyotr Ufimtsev showed that radar echoes come mostly from edges and from surfaces facing the radar. Lockheed’s engineers read it very carefully, built a faceted model, and the radar could barely see it.',
    { x: 7.0, y: 2.75, w: 5.6, h: 1.4, fontSize: 13, color: C.steel }, 'Body');
  // diagrams
  const dg = (x0, faceted, n) => {
    line(s, x0, 4.55, x0 + 2.65, 4.55, { color: C.hair, width: 0.5 }, n + 'r');
    line(s, x0, 5.45, x0 + 1.35, 5.45, { color: C.ink, width: 1, endArrowType: 'triangle' }, n + 'in');
    if (!faceted) {
      rect(s, { x: x0 + 1.55, y: 4.85, w: 0.12, h: 1.2, fill: { color: C.ink } }, n + 'f');
      line(s, x0 + 1.45, 5.65, x0 + 0.05, 5.65, { color: C.orange, width: 1.75, endArrowType: 'triangle' }, n + 'out');
    } else {
      poly(s, [[x0 + 1.45, 5.45], [x0 + 1.95, 4.85], [x0 + 2.45, 5.45], [x0 + 1.95, 6.05]], { fill: { color: C.ink } }, n + 'f');
      line(s, x0 + 1.55, 5.3, x0 + 1.0, 4.75, { color: C.steel, width: 1, endArrowType: 'triangle' }, n + 'out');
      line(s, x0 + 1.55, 5.6, x0 + 1.0, 6.15, { color: C.steel, width: 1, endArrowType: 'triangle' }, n + 'out2');
    }
    T(s, faceted ? 'ANGLED FACETS' : 'SURFACE FACING THE RADAR', { x: x0, y: 4.62, w: 2.7, h: 0.22, fontFace: F.lab, fontSize: 8.5, charSpacing: 2 }, n + 't');
    T(s, faceted ? 'Echo deflected away' : 'Strong echo straight back', { x: x0, y: 6.25, w: 2.7, h: 0.25, fontSize: 10.5, color: faceted ? C.steel : C.orange }, n + 'c');
  };
  dg(M, false, 'D1'); dg(3.55, true, 'D2');
  const chain = [['1962', 'Ufimtsev’s equations'], ['1970s', 'Have Blue faceted demonstrator'], ['1991', 'F-117 strikes first in the Gulf War'], ['2006', 'F-35 first flight']];
  chain.forEach((c, i) => {
    const x = 7.0 + i * 1.45, last = i === 3;
    line(s, x, 4.55, x + 1.32, 4.55, { color: last ? C.orange : C.ink, width: last ? 2 : 0.75 }, 'K' + i + 'r');
    T(s, c[0], { x, y: 4.7, w: 1.35, h: 0.55, fontFace: F.dispL, fontSize: 28, color: last ? C.orange : C.ink }, 'K' + i + 'y');
    T(s, c[1], { x, y: 5.3, w: 1.3, h: 0.9, fontSize: 10, color: C.steel }, 'K' + i + 'c');
  });
  T(s, 'THE STEALTH LINEAGE', { x: 7.0, y: 4.2, w: 4, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 4, color: C.steel }, 'ChainH');
  anim(s, { trig: 'auto', fx: 'wipeRight', names: ['Year'], dur: 900 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Title', 'Body'], dur: 700, delay: 400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['D1r', 'D1t', 'D1f', 'D1in'], dur: 400 });
  anim(s, { trig: 'after', fx: 'wipeLeft', names: ['D1out'], dur: 500 });
  anim(s, { trig: 'with', fx: 'fade', names: ['D1c'], dur: 400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['D2r', 'D2t', 'D2f', 'D2in'], dur: 400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['D2out', 'D2out2', 'D2c'], dur: 500 });
  anim(s, { trig: 'after', fx: 'fade', names: ['ChainH'], dur: 300 });
  [0, 1, 2, 3].forEach(i => anim(s, { trig: 'with', fx: 'fadeRight', names: ['K' + i + 'r', 'K' + i + 'y', 'K' + i + 'c'], dur: 500, delay: i * 250 }));
}

// =====================================================================
// 7 · DESIGNED TO DISAPPEAR (top-view render + callouts)
// =====================================================================
const TOP_AR = 1487 / 1028; // nose-left image w/h
{
  const s = newSlide('PAPER');
  kicker(s, '07', 'DESIGNED TO DISAPPEAR');
  title(s, 'Every line has a job');
  const ix = 0.75, iy = 1.75, iw = 7.6, ih = iw / TOP_AR;
  img(s, 'top_left.png', { x: ix, y: iy, w: iw, h: ih, altText: 'Top view of the F-35, 3D render' }, '!!top');
  const P = (u, v) => [ix + u * iw, iy + v * ih];
  const pts = [P(0.545, 0.16), P(0.90, 0.37), P(0.50, 0.615), P(0.645, 0.50), P(0.44, 0.39), P(0.70, 0.83)];
  const items = [['ALIGNED EDGES', 'Wings and tails share a few angles, so echoes go out in narrow beams, away from the radar.'],
    ['CANTED TWIN TAILS', 'No vertical tail on a flat wing, so no corner to reflect radar straight back.'],
    ['SAWTOOTH EDGES', 'Zig-zag edges on doors and panels scatter the waves.'],
    ['INTERNAL WEAPONS', 'Missiles and bombs ride inside the body, not under the wings.'],
    ['HIDDEN ENGINE FACE', 'Curved intakes hide the spinning fan, which would shine on radar.'],
    ['ABSORBENT COATING', 'Radar-absorbing material soaks up part of the energy that arrives.']];
  items.forEach((it, i) => {
    const y = 1.75 + i * 0.83;
    marker(s, 9.0, y + 0.13, i + 1, 0.28, 'M' + i);
    T(s, it[0], { x: 9.3, y: y + 0.02, w: 3.4, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 2 }, 'I' + i + 't');
    T(s, it[1], { x: 9.3, y: y + 0.28, w: 3.43, h: 0.55, fontSize: 9.5, color: C.steel }, 'I' + i + 'd');
    const [px, py] = pts[i];
    oval(s, { x: px - 0.07, y: py - 0.07, w: 0.14, h: 0.14, fill: { color: C.orange }, line: { color: C.white, width: 1 } }, 'P' + i);
    marker(s, px + 0.28, py - 0.28, i + 1, 0.26, 'Q' + i);
  });
  T(s, 'FIG. 07 — TOP VIEW · FEATURE POSITIONS ILLUSTRATIVE', { x: M, y: 6.72, w: 6, h: 0.2, fontFace: F.lab, fontSize: 7, charSpacing: 2, color: C.steel }, 'Fig');
  anim(s, { trig: 'auto', fx: 'fade', names: ['!!top'], dur: 800 });
  items.forEach((_, i) => {
    anim(s, { trig: 'click', fx: 'zoom', names: ['P' + i, 'Q' + i, 'Q' + i + 'n'], dur: 350 });
    anim(s, { trig: 'with', fx: 'fadeRight', names: ['M' + i, 'M' + i + 'n', 'I' + i + 't', 'I' + i + 'd'], dur: 450 });
  });
}

// =====================================================================
// 8 · A GOLF BALL ON RADAR
// =====================================================================
{
  const s = newSlide('PAPER');
  trans(s, 'morph');
  kicker(s, '08', 'RADAR CROSS-SECTION');
  title(s, 'A golf ball on radar');
  const tw = 3.5;
  img(s, 'top_left.png', { x: M, y: 2.05, w: tw, h: tw / TOP_AR, altText: 'Top view of the F-35' }, '!!top');
  line(s, M, 4.75, M + tw, 4.75, { color: C.ink, width: 0.75, beginArrowType: 'arrow', endArrowType: 'arrow' }, 'Dim');
  T(s, 'REAL LENGTH', { x: M, y: 4.95, w: 3.5, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 3, color: C.steel }, 'L1');
  T(s, '15.7 m', { x: M, y: 5.2, w: 3.8, h: 1.2, fontFace: F.disp, fontSize: 80 }, 'N1');
  // car door
  poly(s, [[5.25, 2.95], [5.85, 2.35], [7.35, 2.35], [7.35, 3.95], [5.25, 3.95]], { line: { color: C.ink, width: 1 } }, 'Door');
  line(s, 5.25, 3.0, 7.35, 3.0, { color: C.hair, width: 0.5 }, 'DoorL');
  rect(s, { x: 6.8, y: 3.2, w: 0.35, h: 0.06, fill: { color: C.ink } }, 'DoorH');
  T(s, 'CONVENTIONAL FIGHTER', { x: 4.95, y: 4.95, w: 3.2, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 3, color: C.steel }, 'L2');
  T(s, 'a car door, or bigger', { x: 4.95, y: 5.25, w: 3.4, h: 1.1, fontFace: F.dispL, fontSize: 34 }, 'N2');
  // golf ball + marble (click)
  oval(s, { x: 9.15, y: 3.05, w: 0.6, h: 0.6, fill: { color: C.white }, line: { color: C.ink, width: 1 } }, 'Ball');
  for (let i = 0; i < 7; i++) { const a = i / 7 * 2 * Math.PI; oval(s, { x: 9.45 + Math.cos(a) * 0.17 - 0.025, y: 3.35 + Math.sin(a) * 0.17 - 0.025, w: 0.05, h: 0.05, fill: { color: C.hair } }, 'Dim' + i); }
  oval(s, { x: 10.35, y: 3.25, w: 0.3, h: 0.3, fill: { color: C.orange } }, 'Marble');
  T(s, 'F-35', { x: 8.95, y: 3.8, w: 1, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 2, align: 'center' }, 'BallL');
  T(s, 'F-22', { x: 10.0, y: 3.8, w: 1, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 2, align: 'center' }, 'MarbL');
  T(s, 'ON RADAR*', { x: 8.95, y: 4.95, w: 3.5, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 3, color: C.orange }, 'L3');
  T(s, '≈ 4.3 cm', { x: 8.95, y: 5.2, w: 3.8, h: 1.2, fontFace: F.disp, fontSize: 80, color: C.orange }, 'N3');
  T(s, '* Published estimates: a golf ball (F-35) and a marble (F-22). Real radar cross-section values are classified.', { x: M, y: 6.6, w: 9, h: 0.25, fontSize: 9, color: C.steel }, 'Note');
  anim(s, { trig: 'auto', fx: 'wipeRight', names: ['Dim'], dur: 600, delay: 500 });
  anim(s, { trig: 'with', fx: 'fadeUp', names: ['L1', 'N1'], dur: 600, delay: 700 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Door', 'DoorL', 'DoorH', 'L2', 'N2'], dur: 600 });
  anim(s, { trig: 'click', fx: 'zoom', names: ['Ball', ...Array.from({ length: 7 }, (_, i) => 'Dim' + i), 'BallL'], dur: 500 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['Marble', 'MarbL'], dur: 400 });
  anim(s, { trig: 'with', fx: 'fadeUp', names: ['L3', 'N3', 'Note'], dur: 600 });
}

// =====================================================================
// 9 · UNDER THE SKIN (assembled 3D layers)  →  10 · EXPLODED (Morph)
// =====================================================================
const XAR = INFO.x_inner[0] / INFO.x_inner[1];
const LAYERS = ['x_inner', 'x_cockpit', 'x_skin', 'x_glass'];
{
  const s = newSlide('PAPER', 'Inside');
  kicker(s, '09', 'UNDER THE SKIN');
  const w = 8.6, h = w / XAR, x = 4.35, y = 1.85;
  title(s, 'Under the skin', { x: M, y: 1.45, w: 4.0, h: 2.9, fontSize: 88 });
  LAYERS.forEach(L => img(s, L + '.png', { x, y, w, h, altText: 'F-35B 3D model layer' }, '!!' + L));
  T(s, 'A real 3D model of the F-35B, the short take-off and vertical-landing version. Next: we take it apart.', { x: M, y: 4.5, w: 3.5, h: 1.1, fontSize: 13, color: C.steel }, 'Lead');
  T(s, 'FIG. 09 — F-35B, 3D MODEL', { x: 9.2, y: 6.72, w: 3.53, h: 0.2, fontFace: F.lab, fontSize: 7, charSpacing: 2, color: C.steel, align: 'right' }, 'Fig');
  anim(s, { trig: 'auto', fx: 'wipeRight', names: ['Title'], dur: 800 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Lead'], dur: 600, delay: 500 });
}
{
  const s = newSlide('PAPER');
  trans(s, 'morph');
  kicker(s, '10', 'EXPLODED VIEW');
  title(s, 'Taken apart');
  const w = 7.4, h = w / XAR, x = 4.95;
  const pos = { x_inner: [x, 3.05], x_skin: [x, 1.38], x_cockpit: [x + 0.25, 1.9 - 0.603 * h], x_glass: [x + 0.25, 0.95 - 0.608 * h] };
  LAYERS.forEach(L => img(s, L + '.png', { x: pos[L][0], y: pos[L][1], w, h, altText: 'F-35B 3D model layer' }, '!!' + L));
  const lab = (n, t, d, lx, ly, ax, ay, right) => {
    const lw = right ? 2.2 : 3.0;
    T(s, t, { x: lx, y: ly, w: lw, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 2, align: right ? 'right' : 'left' }, n + 't');
    T(s, d, { x: lx, y: ly + 0.27, w: lw, h: 0.55, fontSize: 10, color: C.steel, align: right ? 'right' : 'left' }, n + 'd');
    line(s, lx + lw + 0.05, ly + 0.12, ax, ay, { color: C.orange, width: 0.75 }, n + 'l');
    oval(s, { x: ax - 0.05, y: ay - 0.05, w: 0.1, h: 0.1, fill: { color: C.orange } }, n + 'p');
  };
  const gx = (L, u) => pos[L][0] + u * w, gy = (L, v) => pos[L][1] + v * h;
  lab('A', 'CANOPY', 'One-piece canopy over the pilot.', 8.0, 0.85, gx('x_glass', 0.72), gy('x_glass', 0.66), true);
  lab('B', 'COCKPIT', 'Where every sensor comes together.', 8.0, 1.75, gx('x_cockpit', 0.71), gy('x_cockpit', 0.72), true);
  lab('C', 'OUTER SKIN', 'Stealth-shaped and covered in radar-absorbing coating.', M, 2.35, gx('x_skin', 0.17), gy('x_skin', 0.33), false);
  lab('D', 'THE MACHINE', 'Internal weapons bays, fuel, the lift fan of this B model and the F135 engine.', M, 4.95, gx('x_inner', 0.2), gy('x_inner', 0.6), false);
  ['A', 'B', 'C', 'D'].forEach((k, i) => anim(s, { trig: i ? 'after' : 'auto', fx: 'fade', names: [k + 'l', k + 'p', k + 't', k + 'd'], dur: 450, delay: i ? 150 : 500 }));
}

// =====================================================================
// 11 · F135 ENGINE (blueprint schematic)
// =====================================================================
{
  const s = newSlide('PAPER');
  kicker(s, '11', 'THE HEART');
  title(s, 'Pratt & Whitney F135');
  // ghost profile + zoom bracket
  const sw = 5.6, sh = sw * 388 / 1600, sx = R - sw, sy = 0.95;
  img(s, 'side_full.png', { x: sx, y: sy, w: sw, h: sh, transparency: 55, altText: 'F-35 side profile' }, 'Ghost');
  const ex0 = sx + 0.52 * sw, ex1 = sx + 0.9 * sw, eyb = sy + sh * 0.62;
  rect(s, { x: ex0, y: sy + sh * 0.3, w: ex1 - ex0, h: sh * 0.5, line: { color: C.orange, width: 1, dashType: 'dash' } }, 'Box');
  const Y0 = 2.7, Y1 = 5.3, MID = (Y0 + Y1) / 2, X0 = M, X1 = R;
  line(s, ex0, sy + sh * 0.8, X0, Y0 - 0.15, { color: C.hair, width: 0.5 }, 'ZL');
  line(s, ex1, sy + sh * 0.8, X1, Y0 - 0.15, { color: C.hair, width: 0.5 }, 'ZR');
  line(s, X0, MID, X1, MID, { color: C.hair, width: 0.5, dashType: 'lgDashDot' }, 'Axis');
  // engine outline (casing)
  const L = X1 - X0, ux = t => X0 + t * L;
  const mods = [
    { k: 'fan', a: 0.0, b: 0.12, h0: 1.25, h1: 1.25, n: 3, t: 'FAN', d: '3 stages pull the air in' },
    { k: 'cmp', a: 0.12, b: 0.34, h0: 0.95, h1: 0.62, n: 6, t: 'COMPRESSOR', d: '6 stages squeeze it hard' },
    { k: 'cmb', a: 0.34, b: 0.46, h0: 0.62, h1: 0.62, n: 0, t: 'COMBUSTOR', d: 'fuel burns continuously' },
    { k: 'tur', a: 0.46, b: 0.57, h0: 0.7, h1: 0.95, n: 3, t: 'TURBINES', d: '1 high- and 2 low-pressure stages' },
    { k: 'aft', a: 0.57, b: 0.87, h0: 0.95, h1: 0.95, n: 0, t: 'AFTERBURNER', d: 'extra fuel in the exhaust' },
    { k: 'noz', a: 0.87, b: 1.0, h0: 0.95, h1: 0.7, n: 0, t: 'NOZZLE', d: 'shapes the final jet' },
  ];
  poly(s, [[ux(0), MID - 1.25], [ux(0.12), MID - 1.25], [ux(0.34), MID - 0.62], [ux(0.46), MID - 0.62], [ux(0.57), MID - 0.95], [ux(0.87), MID - 0.95], [ux(1), MID - 0.7],
    [ux(1), MID + 0.7], [ux(0.87), MID + 0.95], [ux(0.57), MID + 0.95], [ux(0.46), MID + 0.62], [ux(0.34), MID + 0.62], [ux(0.12), MID + 1.25], [ux(0), MID + 1.25]],
    { line: { color: C.ink, width: 1 } }, 'Casing');
  mods.forEach((m, i) => {
    const x0 = ux(m.a), x1 = ux(m.b);
    // highlight shape for this module (revealed on click)
    poly(s, [[x0, MID - m.h0], [x1, MID - m.h1], [x1, MID + m.h1], [x0, MID + m.h0]], { fill: { color: C.orange, transparency: 72 }, line: { color: C.orange, width: 1.5 } }, 'H' + i);
    // stage lines (blueprint detail)
    for (let j = 0; j < m.n; j++) {
      const t = (j + 0.5) / m.n, xx = x0 + t * (x1 - x0), hh = (m.h0 + (m.h1 - m.h0) * t) * 0.86;
      line(s, xx, MID - hh, xx, MID + hh, { color: C.ink, width: 1.25 }, `S${i}_${j}`);
    }
    if (m.k === 'cmb') { rect(s, { x: x0 + 0.12, y: MID - 0.42, w: x1 - x0 - 0.24, h: 0.84, line: { color: C.ink, width: 0.75 }, rectRadius: 0.1 }, 'CmbIn'); }
    if (m.k === 'aft') { for (let j = 0; j < 3; j++) line(s, x0 + 0.35 + j * 0.25, MID - 0.55, x0 + 0.35 + j * 0.25, MID + 0.55, { color: C.ink, width: 0.75, dashType: 'sysDot' }, 'Spray' + j); }
    if (i > 0) line(s, x0, MID - m.h0, x0, MID + m.h0, { color: C.hair, width: 0.5 }, 'Sep' + i);
    T(s, `0${i + 1}  ${m.t}`, { x: x0 + 0.04, y: Y1 + 0.2, w: x1 - x0 - 0.08, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 1 }, 'T' + i);
    T(s, m.d, { x: x0 + 0.04, y: Y1 + 0.47, w: x1 - x0 - 0.12, h: 0.6, fontSize: 9.5, color: C.steel }, 'D' + i);
  });
  T(s, 'AIR IN', { x: X0, y: MID - 1.62, w: 1.2, h: 0.25, fontFace: F.lab, fontSize: 8, charSpacing: 3, color: C.steel }, 'In');
  T(s, [{ text: '43,000 lbf', options: { fontFace: F.disp, fontSize: 30, color: C.ink } }, { text: '   thrust with afterburner · 28,000 dry · derived from the F-22’s F119', options: { fontSize: 11, color: C.steel } }],
    { x: M, y: 1.6, w: 6.6, h: 0.6, valign: 'bottom' }, 'Thrust');
  anim(s, { trig: 'auto', fx: 'fade', names: ['Ghost', 'Box', 'ZL', 'ZR'], dur: 600 });
  anim(s, { trig: 'after', fx: 'wipeRight', names: ['Casing', 'Axis', 'In', ...mods.flatMap((m, i) => [...Array.from({ length: m.n }, (_, j) => `S${i}_${j}`)]), 'CmbIn', 'Spray0', 'Spray1', 'Spray2', 'Sep1', 'Sep2', 'Sep3', 'Sep4', 'Sep5'], dur: 1200 });
  mods.forEach((m, i) => {
    anim(s, { trig: 'click', fx: i === 0 ? 'fade' : 'wipeRight', names: ['H' + i], dur: 500 });
    anim(s, { trig: 'with', fx: 'fadeUp', names: ['T' + i, 'D' + i], dur: 450 });
  });
}

// =====================================================================
// 12 · EYES EVERYWHERE (sensor wheel)
// =====================================================================
{
  const s = newSlide('PAPER', 'Sensors & data');
  kicker(s, '12', 'SENSORS');
  title(s, 'Eyes everywhere');
  const cx = 6.67, cy = 4.3, r = 2.35;
  const ih = 3.3, iw = ih * 1028 / 1487;
  // DAS ring: six sectors
  for (let i = 0; i < 6; i++) shp(s, pres.ShapeType.blockArc, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, angleRange: [i * 60 + 3, i * 60 + 57], arcThicknessRatio: 0.045, fill: { color: 'A9B2B6' } }, 'Das' + i);
  shp(s, pres.ShapeType.pie, { x: cx - 1.75, y: (cy - ih / 2 + 0.1) - 1.75, w: 3.5, h: 3.5, angleRange: [245, 295], fill: { color: C.orange, transparency: 70 } }, 'Cone');
  img(s, 'top_up.png', { x: cx - iw / 2, y: cy - ih / 2, w: iw, h: ih, altText: 'Top view of the F-35' }, 'Jet');
  const nose = [cx, cy - ih / 2 + 0.12];
  oval(s, { x: cx - 0.06, y: cy - ih / 2 + 0.55, w: 0.12, h: 0.12, fill: { color: C.orange } }, 'Eots');
  // left column labels (anchor right edge), right column labels (anchor left edge)
  const LBL = [
    ['R', 'APG-81 RADAR', 'Northrop Grumman. Tracks air and ground targets at once and maps the ground.', M, 1.75, true, cx - 0.45, 1.88],
    ['E', 'EOTS TARGETING', 'A camera and laser under the nose to guide weapons.', M, 3.1, true, cx - 0.08, cy - ih / 2 + 0.61],
    ['D', 'DAS · SIX INFRARED CAMERAS', 'All-round view, day and night. Detects missile launches.', 9.33, 1.75, false, cx + r * Math.cos(-Math.PI / 4), cy + r * Math.sin(-Math.PI / 4)],
    ['H', 'HELMET DISPLAY', 'Projects the camera view: the pilot can look “through” the floor.', 9.33, 3.75, false, cx + 0.12, cy - 0.35],
  ];
  LBL.forEach(([n, t, d, x, y, right, ax, ay]) => {
    T(s, t, { x, y, w: 3.4, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 2, align: right ? 'left' : 'left' }, n + 't');
    T(s, d, { x, y: y + 0.28, w: 3.4, h: 0.8, fontSize: 10.5, color: C.steel }, n + 'd');
    const sx = right ? x + 3.45 : x - 0.1;
    line(s, sx, y + 0.12, ax, ay, { color: C.orange, width: 0.75 }, n + 'l');
    oval(s, { x: ax - 0.05, y: ay - 0.05, w: 0.1, h: 0.1, fill: { color: C.orange } }, n + 'p');
  });
  T(s, '360°', { x: cx + r - 0.2, y: cy + r - 0.55, w: 1.2, h: 0.5, fontFace: F.dispL, fontSize: 26, color: C.ink }, 'Deg');
  anim(s, { trig: 'auto', fx: 'zoom', names: ['Jet'], dur: 600 });
  for (let i = 0; i < 6; i++) anim(s, { trig: 'with', fx: 'fade', names: ['Das' + i], dur: 300, delay: 400 + i * 150 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Deg'], dur: 400, delay: 1300 });
  anim(s, { trig: 'after', fx: 'wipeUp', names: ['Cone'], dur: 600 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Rt', 'Rd', 'Rl', 'Rp'], dur: 400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Dt', 'Dd', 'Dl', 'Dp'], dur: 400, delay: 300 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Eots', 'Et', 'Ed', 'El', 'Ep'], dur: 400, delay: 300 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Ht', 'Hd', 'Hl', 'Hp'], dur: 400, delay: 300 });
}

// =====================================================================
// 13 · THE PLAYMAKER
// =====================================================================
{
  const s = newSlide('PAPER');
  kicker(s, '13', 'SENSOR FUSION');
  title(s, 'The playmaker');
  const px = M, py = 1.8, pw = 7.0, ph = 4.75, lc = { color: C.hair, width: 1 };
  rect(s, { x: px, y: py, w: pw, h: ph, line: lc }, 'Pitch');
  line(s, px + pw / 2, py, px + pw / 2, py + ph, lc, 'Half');
  oval(s, { x: px + pw / 2 - 0.65, y: py + ph / 2 - 0.65, w: 1.3, h: 1.3, line: lc }, 'Circle');
  rect(s, { x: px, y: py + ph / 2 - 1.3, w: 1.1, h: 2.6, line: lc }, 'BoxL');
  rect(s, { x: px + pw - 1.1, y: py + ph / 2 - 1.3, w: 1.1, h: 2.6, line: lc }, 'BoxR');
  const c = [px + pw / 2, py + ph / 2];
  const mates = [['AIRCRAFT', px + 5.6, py + 1.0], ['SHIPS', px + 5.9, py + 3.75], ['GROUND FORCES', px + 1.5, py + 3.9], ['COMMAND', px + 1.6, py + 0.9]];
  mates.forEach((m, i) => {
    { const dx = m[1] - c[0], dy = m[2] - c[1], L = Math.hypot(dx, dy); line(s, c[0] + dx / L * 0.34, c[1] + dy / L * 0.34, m[1] - dx / L * 0.2, m[2] - dy / L * 0.2, { color: C.orange, width: 1.25, dashType: 'dash', endArrowType: 'triangle' }, 'Pass' + i); }
    oval(s, { x: m[1] - 0.14, y: m[2] - 0.14, w: 0.28, h: 0.28, fill: { color: C.ink } }, 'Mate' + i);
    T(s, m[0], { x: m[1] - 1.0, y: m[2] < c[1] ? m[2] - 0.45 : m[2] + 0.2, w: 2.0, h: 0.25, fontFace: F.lab, fontSize: 8.5, charSpacing: 2, align: 'center' }, 'MateL' + i);
  });
  oval(s, { x: c[0] - 0.3, y: c[1] - 0.3, w: 0.6, h: 0.6, fill: { color: C.orange }, line: { color: C.paper, width: 3 } }, 'Ten');
  T(s, '10', { x: c[0] - 0.3, y: c[1] - 0.3, w: 0.6, h: 0.6, fontFace: F.dispS, fontSize: 20, color: C.white, align: 'center', valign: 'middle' }, 'TenN');
  T(s, 'F-35', { x: c[0] - 0.6, y: c[1] + 0.34, w: 1.2, h: 0.25, fontFace: F.lab, fontSize: 9, charSpacing: 2, align: 'center', color: C.orange }, 'TenL');
  T(s, '8,000,000+', { x: 8.1, y: 1.8, w: 4.63, h: 1.1, fontFace: F.disp, fontSize: 66 }, 'Loc');
  T(s, 'lines of code merge every sensor into one simple picture for the pilot.', { x: 8.1, y: 2.95, w: 4.5, h: 0.7, fontSize: 13, color: C.steel }, 'LocD');
  line(s, 8.1, 3.85, R, 3.85, { color: C.ink, width: 0.75 }, 'Rule');
  T(s, 'A hard-to-detect data link shares that picture with aircraft, ships and ground forces, without giving away the F-35’s position.', { x: 8.1, y: 4.0, w: 4.5, h: 1.0, fontSize: 13, color: C.steel }, 'Link');
  T(s, 'The No. 10 reads the whole pitch, then passes so a teammate can score.', { x: 8.1, y: 5.35, w: 4.6, h: 1.0, fontFace: F.dispL, fontSize: 22, color: C.ink }, 'Line');
  anim(s, { trig: 'auto', fx: 'fade', names: ['Pitch', 'Half', 'Circle', 'BoxL', 'BoxR'], dur: 600 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['Ten', 'TenN', 'TenL'], dur: 450 });
  anim(s, { trig: 'with', fx: 'fadeUp', names: ['Loc', 'LocD'], dur: 500 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Mate0', 'Mate1', 'Mate2', 'Mate3', 'MateL0', 'MateL1', 'MateL2', 'MateL3'], dur: 400 });
  [0, 1, 2, 3].forEach(i => anim(s, { trig: i ? 'with' : 'after', fx: 'fade', names: ['Pass' + i], dur: 500, delay: i * 200 }));
  anim(s, { trig: 'with', fx: 'fade', names: ['Rule', 'Link'], dur: 500 });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Line'], dur: 600 });
}

// =====================================================================
// 14 · BY THE NUMBERS
// =====================================================================
{
  const s = newSlide('PAPER');
  kicker(s, '14', 'F-35A AT A GLANCE');
  title(s, 'By the numbers');
  const cells = [['1.6', 'MACH', 'top speed'], ['9', 'G', 'manoeuvre limit'], ['50,000', 'FT', 'service ceiling'],
    ['1,093', 'KM', 'combat radius, internal fuel'], ['43,000', 'LBF', 'thrust with afterburner'], ['25', 'MM', 'GAU-22/A four-barrel cannon']];
  cells.forEach((c, i) => {
    const x = M + (i % 3) * 4.15, y = 1.85 + Math.floor(i / 3) * 2.35;
    line(s, x, y, x + 3.8, y, { color: C.ink, width: 0.75 }, 'R' + i);
    T(s, [{ text: c[0], options: { fontFace: F.dispL, fontSize: 70 } }, { text: '  ' + c[1], options: { fontFace: F.lab, fontSize: 13, color: C.orange } }], { x, y: y + 0.12, w: 3.8, h: 1.25 }, 'N' + i);
    T(s, c[2], { x, y: y + 1.42, w: 3.6, h: 0.3, fontSize: 11.5, color: C.steel }, 'C' + i);
  });
  T(s, [{ text: 'None of them is a world record. ', options: { color: C.ink } }, { text: 'The advantage is the system.', options: { color: C.orange } }], { x: M, y: 6.45, w: 10, h: 0.4, fontFace: F.dispS, fontSize: 20 }, 'Punch');
  cells.forEach((_, i) => anim(s, { trig: i ? 'with' : 'auto', fx: 'fadeUp', names: ['R' + i, 'N' + i, 'C' + i], dur: 500, delay: i * 180 }));
  anim(s, { trig: 'after', fx: 'wipeRight', names: ['Punch'], dur: 700, delay: 300 });
}

// =====================================================================
// 15 · THREE VARIANTS (triptych)
// =====================================================================
{
  const s = newSlide('PAPER', 'Variants & questions');
  kicker(s, '15', 'ONE DESIGN, THREE MISSIONS');
  title(s, 'A family of three', { w: 6 });
  const pw = 3.9, gap = 0.215, py = 2.45, ph = 3.15;
  const V = [['A', 'CONVENTIONAL TAKE-OFF', 'For air forces: the version we have been looking at.'],
    ['B', 'SHORT TAKE-OFF, VERTICAL LANDING', 'Lift fan + swivelling nozzle: flies from short runways and small ships.'],
    ['C', 'CARRIER VARIANT', 'Larger folding wings, stronger landing gear for catapults and arrested landings.']];
  V.forEach((v, i) => {
    const x = M + i * (pw + gap), k = 'V' + v[0];
    if (i < 2) img(s, i ? 'var_b.jpg' : 'var_a.jpg', { x, y: py, w: pw, h: ph, sizing: { type: 'cover', w: pw, h: ph }, altText: i ? 'F-35B hovering' : 'F-35A in flight' }, k + 'img');
    else {
      rect(s, { x, y: py, w: pw, h: ph, fill: { color: C.white }, line: { color: C.hair, width: 0.75 } }, k + 'img');
      // blueprint plan view of the C (nose up), A outline dashed for comparison
      const k2 = 0.142, ox = x + pw / 2, oy = py + 0.28;
      const sc = G.toShape(G.outlineC, ox, oy, k2, 'up');
      s.addShape(pres.ShapeType.custGeom, { ...sc, fill: { color: C.facet1 }, line: { color: C.ink, width: 1 }, objectName: k + 'plan' });
      const sa = G.toShape(G.outline, ox, oy, k2, 'up');
      s.addShape(pres.ShapeType.custGeom, { ...sa, fill: { type: 'none' }, line: { color: C.orange, width: 0.75, dashType: 'dash' }, objectName: k + 'planA' });
      const wy = oy + 15.75 * k2 - 0.3;
      line(s, ox - 6.55 * k2, wy + 0.42, ox + 6.55 * k2, wy + 0.42, { color: C.ink, width: 0.75, beginArrowType: 'arrow', endArrowType: 'arrow' }, k + 'dim');
      T(s, '13.1 m SPAN · FOLDING WINGS', { x: x + 0.1, y: wy + 0.5, w: pw - 0.2, h: 0.22, fontFace: F.lab, fontSize: 8, charSpacing: 2, align: 'center' }, k + 'dimL');
      T(s, '- - -  F-35A OUTLINE (10.7 m)', { x: x + 1.6, y: py + 0.12, w: pw - 1.75, h: 0.2, fontFace: F.lab, fontSize: 7, charSpacing: 1, color: C.orange, align: 'right' }, k + 'key');
    }
    T(s, v[0], { x: x + 0.05, y: 1.2, w: 1.6, h: 1.75, fontFace: F.disp, fontSize: 130, color: i === 0 ? C.orange : C.ink }, k + 'L');
    T(s, v[1], { x, y: py + ph + 0.15, w: pw, h: 0.25, fontFace: F.lab, fontSize: 9.5, charSpacing: 2 }, k + 't');
    T(s, v[2], { x, y: py + ph + 0.43, w: pw - 0.1, h: 0.6, fontSize: 10.5, color: C.steel }, k + 'd');
  });
  anim(s, { trig: 'auto', fx: 'wipeUp', names: ['VAimg'], dur: 700 });
  anim(s, { trig: 'with', fx: 'fadeUp', names: ['VAL', 'VAt', 'VAd'], dur: 600, delay: 300 });
  anim(s, { trig: 'click', fx: 'wipeUp', names: ['VBimg'], dur: 700 });
  anim(s, { trig: 'with', fx: 'fadeUp', names: ['VBL', 'VBt', 'VBd'], dur: 600, delay: 300 });
  anim(s, { trig: 'click', fx: 'wipeUp', names: ['VCimg'], dur: 600 });
  anim(s, { trig: 'with', fx: 'fadeUp', names: ['VCL', 'VCt', 'VCd'], dur: 600, delay: 300 });
  anim(s, { trig: 'after', fx: 'wipeUp', names: ['VCplan'], dur: 700 });
  anim(s, { trig: 'after', fx: 'fade', names: ['VCplanA', 'VCdim', 'VCdimL', 'VCkey'], dur: 500 });
}

// =====================================================================
// 16 · PRICE & QUESTIONS (dark)
// =====================================================================
{
  const s = newSlide('INK');
  trans(s, 'fadeBlack');
  kicker(s, '16', 'THE PRICE, AND THE QUESTIONS');
  title(s, 'All this power comes at a price');
  const cols = [['$2T+', 'COST', 'Lifetime estimate to buy, fly and maintain (US GAO).', false], ['≈ 55%', 'READINESS', 'Mission-capable rate of the fleet, 2023 (US GAO).', true],
    ['KEYS', 'CONTROL', 'The US keeps the software and data keys. Exception: Israel’s F-35I “Adir”, with major national modifications.', false]];
  cols.forEach((c, i) => {
    const x = M + i * 4.15;
    line(s, x, 1.95, x + 3.8, 1.95, { color: C.nline, width: 0.75 }, 'R' + i);
    T(s, c[1], { x, y: 2.08, w: 3.8, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 4, color: C.nmuted }, 'K' + i);
    T(s, c[0], { x, y: 2.35, w: 3.8, h: 1.2, fontFace: F.disp, fontSize: 72, color: c[3] ? C.orange : C.white }, 'N' + i);
    T(s, c[2], { x, y: 3.6, w: 3.6, h: 0.9, fontSize: 11.5, color: C.ntext }, 'D' + i);
  });
  // the distance line
  const ly = 6.15;
  oval(s, { x: M, y: ly - 0.09, w: 0.18, h: 0.18, fill: { color: C.white } }, 'DotA');
  line(s, M + 0.18, ly, R - 0.18, ly, { color: C.nmuted, width: 0.75, dashType: 'dash' }, 'Dist');
  oval(s, { x: R - 0.18, y: ly - 0.09, w: 0.18, h: 0.18, fill: { color: C.orange } }, 'DotB');
  T(s, 'THE ONE WHO STRIKES', { x: M, y: ly + 0.2, w: 3, h: 0.25, fontFace: F.lab, fontSize: 8.5, charSpacing: 3, color: C.nmuted }, 'LA');
  T(s, 'THE ONE WHO IS STRUCK', { x: R - 3, y: ly + 0.2, w: 3, h: 0.25, fontFace: F.lab, fontSize: 8.5, charSpacing: 3, color: C.nmuted, align: 'right' }, 'LB');
  T(s, 'Its greatest leap may be distance.', { x: M, y: 4.85, w: 12, h: 0.8, fontFace: F.dispL, fontSize: 40, color: C.white }, 'Q');
  cols.forEach((_, i) => anim(s, { trig: i ? 'with' : 'auto', fx: 'fadeUp', names: ['R' + i, 'K' + i, 'N' + i, 'D' + i], dur: 500, delay: 300 + i * 250 }));
  anim(s, { trig: 'click', fx: 'fade', names: ['DotA', 'LA'], dur: 300 });
  anim(s, { trig: 'after', fx: 'wipeRight', names: ['Dist'], dur: 1400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['DotB', 'LB'], dur: 300 });
  anim(s, { trig: 'with', fx: 'fadeUp', names: ['Q'], dur: 700 });
}

// =====================================================================
// 17 · CLOSING
// =====================================================================
{
  const s = newSlide('BLANK', 'Close');
  trans(s, 'fadeBlack');
  facets(s, [
    { p: [[8.4, 0], [W, 0], [W, 2.6], [11.2, 4.4]], c: C.facet1 },
    { p: [[11.2, 4.4], [W, 2.6], [W, 7.5], [10.2, 7.5]], c: C.facet2 },
    { p: [[8.4, 0], [11.2, 4.4], [10.2, 7.5], [8.6, 7.5], [9.6, 3.6]], c: C.facet3 },
  ]);
  const rw = 4.4;
  img(s, 'rear.png', { x: 8.1, y: 0.75, w: rw, h: imgH('rear', rw), altText: 'F-35 flying away, 3D render' }, 'Jet');
  title(s, [{ text: 'See first.', options: { breakLine: true } }, { text: 'Be seen ', options: {} }, { text: 'last.', options: { color: C.orange } }],
    { x: M, y: 0.9, w: 8.4, h: 3.4, fontSize: 104, lineSpacingMultiple: 0.9 });
  T(s, 'For a century, the fastest and most agile aircraft won. The F-35 shows a new rule.', { x: M, y: 4.35, w: 6.8, h: 0.7, fontSize: 15, color: C.steel }, 'Lead');
  s.addImage({ path: LOGO_DARKTEXT, x: 0.2, y: 5.15, w: 7.2, h: 7.2 * LOGO_AR, altText: 'Petroleum Development Oman logo', objectName: 'Logo' });
  T(s, 'THANK YOU', { x: 8.6, y: 5.55, w: 4.13, h: 0.4, fontFace: F.dispS, fontSize: 26, align: 'right' }, 'Thanks');
  T(s, 'QUESTIONS WELCOME', { x: 8.6, y: 6.0, w: 4.13, h: 0.25, fontFace: F.lab, fontSize: 10, charSpacing: 4, color: C.orange, align: 'right' }, 'Q');
  T(s, '3D model: “F-35B Lightning II” by shangus930 (Sketchfab, via Objaverse), CC BY-SA 4.0; livery is the artist’s. Photos: US Air Force / US Marine Corps, public domain. Source: Al Daheeh, “The Greatest Warplane”; figures checked against US GAO, USAF, Lockheed Martin, Pratt & Whitney, Northrop Grumman.',
    { x: M, y: 6.82, w: 12.1, h: 0.45, fontSize: 7, color: C.steel }, 'Credits');
  anim(s, { trig: 'auto', fx: 'wipeRight', names: ['Title'], dur: 1000 });
  anim(s, { trig: 'with', fx: 'fadeRight', names: ['Jet'], dur: 1600, delay: 300 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Lead', 'Thanks', 'Q'], dur: 600 });
}

pres.writeFile({ fileName: OUT }).then(() => {
  fs.writeFileSync(OUT.replace(/\.pptx$/, '.anim.json'), JSON.stringify(ANIM, null, 1));
  console.log('written', OUT, SN, 'slides');
});
