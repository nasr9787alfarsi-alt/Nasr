const pptxgen = require('pptxgenjs');
const fs = require('fs');
const path = require('path');
const G = require('./planform.js');
const SCRIPT = require('./script.js');
const { applyTheme } = require('/root/.claude/skills/synced/08b08bca-ae16-4991-94fe-78d4fad40ef2_bf56dd94-1b8e-4016-aaf9-bd4f64d1b9f6/pptx/scripts/apply_theme.js');

const A = '/tmp/claude-0/s/450283400566/scratchpad/work/gen/';
const OUT = process.argv[2] || 'deck.pptx';

// ---------- Brand palette (PDO corporate theme) ----------
const THEME = {
  name: 'PDO Aerospace Night',
  headFontFace: 'Segoe UI Semibold',
  bodyFontFace: 'Segoe UI',
  colors: {
    dk1: '06100F', lt1: 'FFFFFF', dk2: '0C2420', lt2: 'F2F2F2',
    accent1: '00B477', accent2: '089AA2', accent3: '76DFA5', accent4: '59BDC2',
    accent5: 'ACEBC8', accent6: 'E2231A', hlink: '76DFA5', folHlink: '59BDC2',
  },
};
const C = {
  night: '06100F', panel: '0C2420', panel2: '10302B', line: '1F4A43',
  green: '00B477', teal: '089AA2', mint: '76DFA5', pale: 'ACEBC8', aqua: '59BDC2',
  white: 'FFFFFF', text: 'E8F1EF', muted: '9DB5B0', dim: '5E7B75', red: 'E2231A', amber: 'F2A93B',
};
const F = { head: 'Segoe UI Semibold', body: 'Segoe UI', light: 'Segoe UI Light', black: 'Segoe UI Black', mono: 'Consolas' };

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE'; // 13.333 x 7.5
pres.author = 'PDO';
pres.company = 'Petroleum Development Oman';
pres.title = 'F-35 Lightning II: Technical Briefing';
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };

// ---------- Layouts ----------
const LOGO_C = { path: A + 'logo_compact_white.png', x: 11.38, y: 0.42, w: 1.45, h: 1.45 * 356 / 1600 };
const footer = (bgfile) => ([
  { image: { path: A + bgfile, x: 0, y: 0, w: 13.333, h: 7.5, altText: '' } },
  { image: { ...LOGO_C, altText: 'PDO and For Oman logos' } },
  { text: { text: 'F-35 LIGHTNING II  ·  TECHNICAL BRIEFING', options: { x: 0.6, y: 6.98, w: 6, h: 0.3, fontFace: F.body, fontSize: 9, color: C.dim, charSpacing: 2, margin: 0 } } },
]);
const titlePh = { placeholder: { options: { name: 'title', type: 'title', x: 0.6, y: 0.78, w: 10.4, h: 0.85, fontFace: F.head, fontSize: 34, color: C.white, valign: 'top', align: 'left', margin: 0 }, text: '' } };
const slideNum = { x: 12.23, y: 6.98, w: 0.6, h: 0.3, fontFace: F.body, fontSize: 9, color: C.dim, align: 'right', margin: 0 };
['a', 'b', 'c', 'd'].forEach(k => {
  pres.defineSlideMaster({ title: 'CONTENT_' + k.toUpperCase(), background: { color: C.night }, objects: [...footer(`bg_${k}.jpg`), titlePh], slideNumber: slideNum });
});
pres.defineSlideMaster({ title: 'COVER', background: { color: C.night }, objects: [{ image: { path: A + 'bg_b.jpg', x: 0, y: 0, w: 13.333, h: 7.5, altText: '' } }] });

// ---------- Helpers ----------
const ANIM = {}; // slideNo -> steps
let SN = 0;
function newSlide(master, section) {
  SN++;
  if (section) pres.addSection({ title: section });
  const s = pres.addSlide({ masterName: master, sectionTitle: currentSection(section) });
  s._no = SN; ANIM[SN] = { steps: [], transition: 'fade' };
  const sc = SCRIPT[SN - 1];
  if (sc) s.addNotes(sc.text.replace(/\[CLICK\]\s*/g, '[CLICK] '));
  return s;
}
let _sec = null; function currentSection(s) { if (s) _sec = s; return _sec; }
function anim(s, step) { ANIM[s._no].steps.push(step); }
function transition(s, t) { ANIM[s._no].transition = t; }

function T(s, text, o, name) {
  s.addText(text, Object.assign({ isTextBox: true, fontFace: F.body, color: C.text, margin: 0, valign: 'top' }, o, name ? { objectName: name } : {}));
}
function kicker(s, num, label) {
  T(s, [{ text: num + '  ', options: { color: C.mint, bold: true } }, { text: label, options: { color: C.pale } }],
    { x: 0.6, y: 0.42, w: 8, h: 0.3, fontSize: 11, charSpacing: 3, fontFace: F.body }, 'Kicker');
}
function title(s, text) { s.addText(text, { placeholder: 'title' }); }
function rect(s, o, name) { s.addShape(pres.ShapeType.rect, Object.assign({ line: { type: 'none' } }, o, { objectName: name })); }
function rrect(s, o, name) { s.addShape(pres.ShapeType.roundRect, Object.assign({ line: { type: 'none' }, rectRadius: 0.08 }, o, { objectName: name })); }
function oval(s, o, name) { s.addShape(pres.ShapeType.ellipse, Object.assign({ line: { type: 'none' } }, o, { objectName: name })); }
function line(s, x1, y1, x2, y2, o, name) {
  const flipH = x2 < x1, flipV = y2 < y1;
  s.addShape(pres.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001), flipH, flipV, line: Object.assign({ color: C.mint, width: 1 }, o), objectName: name });
}
function poly(s, pts, o, name) { // pts: absolute inches [[x,y],...], closed
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const minx = Math.min(...xs), miny = Math.min(...ys);
  const points = pts.map((p, i) => ({ x: p[0] - minx, y: p[1] - miny, ...(i === 0 ? { moveTo: true } : {}) }));
  if (!o.open) points.push({ close: true });
  const oo = Object.assign({}, o); delete oo.open;
  s.addShape(pres.ShapeType.custGeom, Object.assign({ x: minx, y: miny, w: Math.max(Math.max(...xs) - minx, 0.01), h: Math.max(Math.max(...ys) - miny, 0.01), points, line: { type: 'none' } }, oo, { objectName: name }));
}
function img(s, file, o, name) { s.addImage(Object.assign({ path: A + file }, o, { objectName: name })); }
// HUD corner brackets around a box
function brackets(s, x, y, w, h, len, color, name, width = 1.25) {
  const c = color || C.mint;
  const L = len || 0.22;
  const corners = [
    [[x, y + L], [x, y], [x + L, y]],
    [[x + w - L, y], [x + w, y], [x + w, y + L]],
    [[x + w, y + h - L], [x + w, y + h], [x + w - L, y + h]],
    [[x + L, y + h], [x, y + h], [x, y + h - L]],
  ];
  corners.forEach((pts, i) => poly(s, pts, { open: true, line: { color: c, width } }, `${name}_${i}`));
}
function arc(s, cx, cy, r, a0, a1, thick, color, name, transp = 0) {
  s.addShape(pres.ShapeType.blockArc, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, angleRange: [a0, a1], arcThicknessRatio: thick, fill: { color, transparency: transp }, line: { type: 'none' }, objectName: name });
}
function ring(s, cx, cy, r, color, width, transp, name, dash) {
  oval(s, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { type: 'none' }, line: { color, width, transparency: transp || 0, dashType: dash || 'solid' } }, name);
}
// planform pieces; returns map of names
function planform(s, ox, oy, k, orient, prefix, opts = {}) {
  const fill = opts.fill || '0F2D28', stroke = opts.stroke || C.mint;
  const o = G.toShape(opts.c ? G.outlineC : G.outline, ox, oy, k, orient);
  s.addShape(pres.ShapeType.custGeom, { x: o.x, y: o.y, w: o.w, h: o.h, points: o.points, fill: { color: fill }, line: { color: stroke, width: opts.lw || 1.5 }, objectName: prefix + 'body' });
  [1, -1].forEach((sd, i) => {
    const t = G.toShape(G.vtail(sd), ox, oy, k, orient);
    s.addShape(pres.ShapeType.custGeom, { x: t.x, y: t.y, w: t.w, h: t.h, points: t.points, fill: { color: '153F38' }, line: { color: stroke, width: 1 }, objectName: prefix + 'tail' + i });
  });
  const cn = G.toShape(G.canopy, ox, oy, k, orient);
  s.addShape(pres.ShapeType.custGeom, { x: cn.x, y: cn.y, w: cn.w, h: cn.h, points: cn.points, fill: { color: C.teal, transparency: 15 }, line: { color: C.pale, width: 0.75 }, objectName: prefix + 'canopy' });
}
const P = (xy, ox, oy, k, orient) => G.pt(xy, ox, oy, k, orient);

// ======================================================================
// 1. COVER
// ======================================================================
{
  const s = newSlide('COVER', 'Opening');
  transition(s, 'fade');
  // reticle around hero
  const cx = 8.75, cy = 3.95;
  ring(s, cx, cy, 3.05, C.mint, 0.75, 72, 'Reticle outer');
  ring(s, cx, cy, 2.25, C.mint, 0.75, 80, 'Reticle mid', 'dash');
  arc(s, cx, cy, 3.05, 200, 250, 0.012, C.mint, 'Reticle arc A', 20);
  arc(s, cx, cy, 3.05, 20, 70, 0.012, C.mint, 'Reticle arc B', 20);
  for (let i = 0; i < 4; i++) {
    const a = i * Math.PI / 2;
    line(s, cx + Math.cos(a) * 3.2, cy + Math.sin(a) * 3.2, cx + Math.cos(a) * 3.55, cy + Math.sin(a) * 3.55, { color: C.mint, width: 1.25, transparency: 30 }, 'Reticle tick ' + i);
  }
  img(s, 'glow_teal.png', { x: cx - 3.6, y: cy - 3.2, w: 7.2, h: 6.4, transparency: 30 }, 'Hero glow');
  img(s, 'f35_hero.png', { x: 4.95, y: 1.48, w: 7.6, h: 7.6 * 906 / 1400, altText: 'F-35A Lightning II in flight (US Air Force photo, public domain)' }, '!!jet');
  // HUD readouts
  const ro = { fontFace: F.mono, fontSize: 10, color: C.mint, charSpacing: 2 };
  T(s, 'MACH 1.6', Object.assign({ x: 11.55, y: 1.25, w: 1.4, h: 0.25 }, ro), 'HUD 1');
  T(s, 'ALT 50,000 FT', Object.assign({ x: 11.55, y: 6.55, w: 1.6, h: 0.25 }, ro), 'HUD 2');
  T(s, '9.0 G', Object.assign({ x: 5.9, y: 6.55, w: 1.2, h: 0.25 }, ro), 'HUD 3');
  // brand + title
  img(s, 'logo_full_white.png', { x: 0.6, y: 0.5, w: 3.6, h: 3.6 * 174 / 1600, altText: 'For Oman and Petroleum Development Oman logos' }, 'Logo full');
  T(s, 'AEROSPACE TECHNOLOGY BRIEFING', { x: 0.62, y: 2.05, w: 5, h: 0.3, fontSize: 11, color: C.mint, charSpacing: 4, bold: true }, 'Cover kicker');
  T(s, 'F-35', { x: 0.5, y: 2.3, w: 5, h: 1.75, fontSize: 120, fontFace: F.black, color: C.white, bold: true, charSpacing: -2 }, 'Cover title');
  T(s, 'LIGHTNING II', { x: 0.62, y: 4.05, w: 5, h: 0.55, fontSize: 28, fontFace: F.light, color: C.pale, charSpacing: 14 }, 'Cover subtitle');
  T(s, 'The fighter that changed what it means to win in the air', { x: 0.62, y: 4.85, w: 4.3, h: 0.95, fontSize: 18, fontFace: F.light, color: C.text }, 'Cover tagline');
  T(s, 'Based on the Al Daheeh documentary “The Greatest Warplane”, with facts verified against public sources', { x: 0.62, y: 6.65, w: 5.2, h: 0.5, fontSize: 10, color: C.dim }, 'Cover source');

  anim(s, { trig: 'auto', fx: 'zoom', names: ['Reticle outer', 'Reticle mid'], dur: 900 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Hero glow', 'Reticle arc A', 'Reticle arc B', 'Reticle tick 0', 'Reticle tick 1', 'Reticle tick 2', 'Reticle tick 3'], dur: 900 });
  anim(s, { trig: 'with', fx: 'flyRight', names: ['!!jet'], dur: 1600, delay: 200 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Logo full'], dur: 500 });
  anim(s, { trig: 'with', fx: 'wipeLeft', names: ['Cover kicker'], dur: 500 });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Cover title'], dur: 700 });
  anim(s, { trig: 'after', fx: 'wipeLeft', names: ['Cover subtitle'], dur: 600 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Cover tagline', 'Cover source', 'HUD 1', 'HUD 2', 'HUD 3'], dur: 600 });
}

// ======================================================================
// 2. THE FIRST DELIVERY
// ======================================================================
{
  const s = newSlide('CONTENT_A', 'The story');
  transition(s, 'morph');
  kicker(s, '01', 'THE FIRST DELIVERY');
  title(s, 'A 90-minute flight with billions at stake');
  T(s, [
    { text: '14 July 2011. ', options: { bold: true, color: C.white } },
    { text: 'Lt. Col. Eric Smith takes off from Lockheed Martin’s plant in Fort Worth, Texas, in the first production F-35A for the US Air Force’s training wing.', options: { breakLine: true } },
    { text: ' ', options: { breakLine: true, fontSize: 8 } },
    { text: 'The smallest mistake would make headlines worldwide, and could shake a programme worth billions.', options: { color: C.muted } },
  ], { x: 0.6, y: 1.95, w: 5.3, h: 2.2, fontSize: 16, lineSpacingMultiple: 1.15 }, 'Story text');

  // route graphic
  const ax = 6.9, ay = 4.25, bx = 11.95, by = 3.55;
  s.addShape(pres.ShapeType.custGeom, { x: ax, y: 2.65, w: bx - ax, h: ay - 2.65, points: [
    { x: 0, y: ay - 2.65, moveTo: true },
    { x: bx - ax, y: by - 2.65, curve: { type: 'quadratic', x1: (bx - ax) * 0.5, y1: -0.4 } },
  ], line: { color: C.mint, width: 2, dashType: 'dash' }, objectName: 'Route' });
  [[ax, ay, 'FORT WORTH, TX', 'Lockheed Martin plant', 'Route A'], [bx, by, 'EGLIN AFB, FL', '33rd Fighter Wing', 'Route B']].forEach(([x, y, l1, l2, n]) => {
    ring(s, x, y, 0.2, C.mint, 1, 40, n + ' ring');
    oval(s, { x: x - 0.08, y: y - 0.08, w: 0.16, h: 0.16, fill: { color: C.mint } }, n + ' dot');
    T(s, [{ text: l1, options: { bold: true, color: C.white, breakLine: true } }, { text: l2, options: { color: C.muted } }], { x: x - 1.1, y: y + 0.3, w: 2.2, h: 0.6, fontSize: 11, align: 'center', charSpacing: 1 }, n + ' label');
  });
  T(s, '≈ 90 MIN', { x: 8.25, y: 3.45, w: 1.5, h: 0.3, fontSize: 12, fontFace: F.mono, color: C.mint, align: 'center', charSpacing: 3 }, 'Route time');
  img(s, 'f35_hero.png', { x: 9.75, y: 1.55, w: 2.3, h: 2.3 * 906 / 1400, altText: 'F-35A' }, '!!jet');

  // stat tiles
  const stats = [
    ['$2 trillion+', 'Estimated lifetime cost to buy, fly and maintain the US fleet', 'US GAO, 2024'],
    ['≈ 1,300', 'Aircraft delivered worldwide by early 2026', 'Lockheed Martin'],
    ['20', 'Countries taking part in the F-35 programme', 'Lockheed Martin, 2026'],
  ];
  stats.forEach(([n, d, src], i) => {
    const x = 0.6 + i * 4.1, y = 5.05;
    rrect(s, { x, y, w: 3.85, h: 1.6, fill: { color: C.panel, transparency: 25 }, line: { color: C.line, width: 0.75 } }, `Stat ${i} card`);
    T(s, n, { x: x + 0.25, y: y + 0.18, w: 3.4, h: 0.65, fontSize: 32, fontFace: F.light, color: C.mint }, `Stat ${i} value`);
    T(s, [{ text: d, options: { breakLine: true } }, { text: src, options: { color: C.dim, fontSize: 9 } }], { x: x + 0.25, y: y + 0.85, w: 3.45, h: 0.68, fontSize: 11.5, color: C.text }, `Stat ${i} label`);
  });
  anim(s, { trig: 'auto', fx: 'fade', names: ['Story text'], dur: 600, delay: 300 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Route A ring', 'Route A dot', 'Route A label'], dur: 400 });
  anim(s, { trig: 'after', fx: 'wipeLeft', names: ['Route'], dur: 1400 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Route time'], dur: 600, delay: 600 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['Route B ring', 'Route B dot', 'Route B label'], dur: 400 });
  [0, 1, 2].forEach(i => anim(s, { trig: 'after', fx: 'fadeUp', names: [`Stat ${i} card`, `Stat ${i} value`, `Stat ${i} label`], dur: 500 }));
}

// ======================================================================
// 3. TIMELINE
// ======================================================================
{
  const s = newSlide('CONTENT_D');
  transition(s, 'push');
  kicker(s, '02', 'A CENTURY OF AIR COMBAT');
  title(s, 'Every era found a new way to win in the air');
  const items = [
    ['1903', 'First powered flight', 'The Wright brothers fly. By 1907 the US Army has its first air unit.'],
    ['1911', 'First bombs from the sky', 'Over Libya, Italian Lt. Giulio Gavotti drops bombs by hand.'],
    ['1914–18', 'The dogfight era', 'Pilots duel one-on-one: the “knights of the sky”.'],
    ['1939–45', 'Speed and agility rule', 'Spitfire vs. Zero: whoever turns tighter and flies faster wins.'],
    ['1960s–73', 'Radar and missiles', 'Mach 2 jets like the F-4 Phantom meet radar-guided missiles.'],
    ['2006', 'F-35 first flight', 'A fighter built around one idea: not being seen.'],
  ];
  const y0 = 4.35, x0 = 0.95, step = 2.01;
  line(s, 0.6, y0, 12.73, y0, { color: C.line, width: 2 }, 'TL base');
  line(s, 0.6, y0, 12.73, y0, { color: C.mint, width: 2 }, 'TL line');
  items.forEach(([yr, h, d], i) => {
    const x = x0 + i * step, up = i % 2 === 0;
    const last = i === items.length - 1;
    oval(s, { x: x - 0.11, y: y0 - 0.11, w: 0.22, h: 0.22, fill: { color: last ? C.green : C.night }, line: { color: C.mint, width: 1.5 } }, `TL ${i} node`);
    line(s, x, up ? y0 - 0.15 : y0 + 0.15, x, up ? y0 - 0.5 : y0 + 0.5, { color: C.mint, width: 0.75, transparency: 40 }, `TL ${i} stem`);
    const ty = up ? 2.0 : 4.95;
    T(s, [
      { text: yr, options: { fontSize: 26, fontFace: F.light, color: last ? C.green : C.mint, breakLine: true } },
      { text: h, options: { fontSize: 14, bold: true, color: C.white, breakLine: true } },
      { text: d, options: { fontSize: 11.5, color: C.muted } },
    ], { x: x - 0.25, y: ty, w: 1.95, h: 1.85, valign: up ? 'bottom' : 'top', paraSpaceAfter: 2 }, `TL ${i} text`);
  });
  anim(s, { trig: 'auto', fx: 'wipeLeft', names: ['TL line'], dur: 2600, delay: 200 });
  items.forEach((_, i) => anim(s, { trig: i === 0 ? 'with' : 'after', fx: 'fadeUp', names: [`TL ${i} node`, `TL ${i} stem`, `TL ${i} text`], dur: 450, delay: i === 0 ? 300 : 0 }));
}

// ======================================================================
// 4. PARADOX
// ======================================================================
{
  const s = newSlide('CONTENT_A');
  transition(s, 'fade');
  kicker(s, '03', 'THE PARADOX');
  title(s, 'On paper, the F-35 should lose');
  const py = 1.95, ph = 3.85, pw = 3.9;
  const px = [0.6, 4.715, 8.83];
  ['TOP SPEED', 'WING LOADING', 'MISSILES CARRIED'].forEach((h, i) => {
    rrect(s, { x: px[i], y: py, w: pw, h: ph, fill: { color: C.panel, transparency: 30 }, line: { color: C.line, width: 0.75 } }, `Panel ${i}`);
    T(s, h, { x: px[i] + 0.3, y: py + 0.25, w: pw - 0.6, h: 0.3, fontSize: 10.5, bold: true, color: C.pale, charSpacing: 2 }, `Panel ${i} head`);
  });
  // speed gauge (270 deg sweep, max Mach 2.5)
  {
    const cx = px[0] + pw / 2, cy = py + 2.05, r = 1.25;
    const ang = f => (135 + 270 * f) % 360;
    arc(s, cx, cy, r, 135, 45, 0.11, C.line, 'Gauge track');
    arc(s, cx, cy, r, 135, ang(2.2 / 2.5), 0.11, C.aqua, 'Gauge F4');
    arc(s, cx, cy, r - 0.3, 135, 45, 0.1, C.line, 'Gauge track 2');
    arc(s, cx, cy, r - 0.3, 135, ang(1.6 / 2.5), 0.1, C.green, 'Gauge F35');
    T(s, 'MACH', { x: cx - 0.6, y: cy - 0.32, w: 1.2, h: 0.25, fontSize: 10, color: C.muted, align: 'center', charSpacing: 3 }, 'Gauge label');
    T(s, '1.6', { x: cx - 0.8, y: cy - 0.1, w: 1.6, h: 0.6, fontSize: 30, fontFace: F.light, color: C.white, align: 'center' }, 'Gauge value');
    T(s, [{ text: '■ ', options: { color: C.aqua } }, { text: 'F-4 Phantom II (1960s)  Mach 2.2', options: { breakLine: true } }, { text: '■ ', options: { color: C.green } }, { text: 'F-35A  Mach 1.6' }],
      { x: px[0] + 0.3, y: py + 3.2, w: pw - 0.5, h: 0.55, fontSize: 11.5, color: C.text }, 'Gauge legend');
  }
  // wing loading bars
  {
    const data = [['Rafale', 310, C.dim], ['Su-35', 410, C.dim], ['F-35A', 526, C.green]];
    const bx = px[1] + 0.3, bw = pw - 0.6, max = 600;
    data.forEach(([n, v, col], i) => {
      const y = py + 0.9 + i * 0.9;
      T(s, n, { x: bx, y, w: 1.5, h: 0.28, fontSize: 12, bold: true, color: C.white }, `WL ${i} name`);
      T(s, '≈ ' + v + ' kg/m²', { x: bx + bw - 1.6, y, w: 1.6, h: 0.28, fontSize: 12, color: i === 2 ? C.mint : C.muted, align: 'right' }, `WL ${i} val`);
      rrect(s, { x: bx, y: y + 0.36, w: bw, h: 0.2, fill: { color: C.line }, rectRadius: 0.1 }, `WL ${i} track`);
      rrect(s, { x: bx, y: y + 0.36, w: bw * v / max, h: 0.2, fill: { color: col === C.dim ? C.aqua : col }, rectRadius: 0.1 }, `WL ${i} bar`);
    });
    T(s, 'Lower = tighter turns. Approximate, at typical take-off weight', { x: bx, y: py + 3.45, w: bw, h: 0.25, fontSize: 9, color: C.dim }, 'WL note');
  }
  // missiles pictogram
  {
    const bx = px[2] + 0.3;
    const missile = (x, y, col, name) => {
      rrect(s, { x, y, w: 0.11, h: 0.62, fill: { color: col }, rectRadius: 0.05 }, name);
    };
    T(s, [{ text: 'F-35A', options: { bold: true, color: C.white } }, { text: '  4 inside (stealth)', options: { color: C.mint } }], { x: bx, y: py + 0.8, w: 3.3, h: 0.28, fontSize: 12 }, 'MS F35 label');
    for (let i = 0; i < 4; i++) missile(bx + i * 0.26, py + 1.2, C.green, `MS a${i}`);
    T(s, [{ text: 'Su-35', options: { bold: true, color: C.white } }, { text: '  up to 12 hardpoints', options: { color: C.muted } }], { x: bx, y: py + 2.05, w: 3.3, h: 0.28, fontSize: 12 }, 'MS Su label');
    for (let i = 0; i < 12; i++) missile(bx + i * 0.26, py + 2.45, C.aqua, `MS b${i}`);
    T(s, 'Gun: 25 mm (F-35A) vs 30 mm (Su-35)', { x: bx, y: py + 3.3, w: 3.3, h: 0.3, fontSize: 11.5, color: C.text }, 'MS gun');
  }
  T(s, [
    { text: 'Slower, less agile, fewer weapons, and more expensive to buy and maintain. ', options: { color: C.text } },
    { text: 'So why do air forces line up to buy it?', options: { color: C.mint, bold: true } },
  ], { x: 0.6, y: 6.1, w: 12.1, h: 0.45, fontSize: 16, italic: true }, 'Paradox line');

  anim(s, { trig: 'auto', fx: 'fade', names: ['Panel 0', 'Panel 0 head', 'Gauge track', 'Gauge track 2', 'Gauge label'], dur: 500, delay: 200 });
  anim(s, { trig: 'after', fx: 'wipeUp', names: ['Gauge F4'], dur: 900 });
  anim(s, { trig: 'after', fx: 'wipeUp', names: ['Gauge F35'], dur: 900 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Gauge value', 'Gauge legend'], dur: 500, delay: 400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Panel 1', 'Panel 1 head', 'WL 0 name', 'WL 1 name', 'WL 2 name', 'WL 0 track', 'WL 1 track', 'WL 2 track', 'WL note'], dur: 500 });
  [0, 1, 2].forEach(i => anim(s, { trig: 'after', fx: 'wipeLeft', names: [`WL ${i} bar`, `WL ${i} val`], dur: 700 }));
  anim(s, { trig: 'after', fx: 'fade', names: ['Panel 2', 'Panel 2 head', 'MS F35 label', 'MS Su label'], dur: 500 });
  anim(s, { trig: 'after', fx: 'wipeLeft', names: [0, 1, 2, 3].map(i => `MS a${i}`), dur: 500 });
  anim(s, { trig: 'after', fx: 'wipeLeft', names: [...Array(12).keys()].map(i => `MS b${i}`).concat(['MS gun']), dur: 900 });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Paradox line'], dur: 700 });
}

// ======================================================================
// 5. RADAR — 1973
// ======================================================================
{
  const s = newSlide('CONTENT_C', 'Stealth');
  transition(s, 'fade');
  kicker(s, '04', 'THE RULES CHANGE');
  title(s, '1973: the sky becomes a screen');
  // scope
  const cx = 3.55, cy = 4.4, R = 2.25;
  oval(s, { x: cx - R, y: cy - R, w: 2 * R, h: 2 * R, fill: { color: '0A1F1B' }, line: { color: C.mint, width: 1.25, transparency: 30 } }, 'Scope face');
  [0.75, 1.5].forEach((r, i) => ring(s, cx, cy, r, C.mint, 0.75, 70, 'Scope ring ' + i));
  line(s, cx - R, cy, cx + R, cy, { color: C.mint, width: 0.5, transparency: 70 }, 'Scope h');
  line(s, cx, cy - R, cx, cy + R, { color: C.mint, width: 0.5, transparency: 70 }, 'Scope v');
  img(s, 'sweep.png', { x: cx - R, y: cy - R, w: 2 * R, h: 2 * R }, 'Scope sweep');
  oval(s, { x: cx + 0.95, y: cy - 1.2, w: 0.16, h: 0.16, fill: { color: C.red } }, 'Blip');
  ring(s, cx + 1.03, cy - 1.12, 0.22, C.red, 1, 30, 'Blip ring');
  T(s, 'TRACK 01', { x: cx + 1.3, y: cy - 1.32, w: 1.2, h: 0.22, fontFace: F.mono, fontSize: 9, color: C.red, charSpacing: 2 }, 'Blip label');
  // steps
  const steps = [
    ['1', 'Radar sends radio waves', 'A ground radar fills the sky with pulses.'],
    ['2', 'The aircraft echoes them back', 'Metal surfaces reflect the pulses to the receiver.'],
    ['3', 'The echo guides a missile', 'A surface-to-air missile flies to the target.'],
  ];
  steps.forEach(([n, h, d], i) => {
    const y = 1.95 + i * 1.02;
    oval(s, { x: 6.6, y, w: 0.5, h: 0.5, fill: { color: i === 2 ? C.red : C.green } }, `Step ${i} dot`);
    T(s, n, { x: 6.6, y: y + 0.07, w: 0.5, h: 0.36, fontSize: 15, bold: true, color: C.white, align: 'center' }, `Step ${i} num`);
    T(s, [{ text: h, options: { bold: true, color: C.white, fontSize: 16, breakLine: true } }, { text: d, options: { color: C.muted, fontSize: 12.5 } }], { x: 7.3, y: y - 0.02, w: 5.4, h: 0.85 }, `Step ${i} text`);
  });
  rrect(s, { x: 6.6, y: 5.15, w: 6.13, h: 1.55, fill: { color: C.panel, transparency: 20 }, line: { color: C.line, width: 0.75 } }, 'Quote card');
  T(s, [
    { text: '“The age of the samurai, who faces his enemy head-on, was over. The age of the ninja had begun.”', options: { italic: true, color: C.white, fontSize: 16, breakLine: true } },
    { text: 'Ground missiles could now destroy multi-million-dollar jets. The new winner: whoever is never seen.', options: { color: C.mint, fontSize: 12 } },
  ], { x: 6.9, y: 5.3, w: 5.6, h: 1.3, valign: 'middle', paraSpaceAfter: 4 }, 'Quote text');

  anim(s, { trig: 'auto', fx: 'zoom', names: ['Scope face', 'Scope ring 0', 'Scope ring 1', 'Scope h', 'Scope v'], dur: 700 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Scope sweep'], dur: 600, delay: 300 });
  anim(s, { trig: 'after', fx: 'spinLoop', names: ['Scope sweep'], dur: 3000 });
  for (let i = 0; i < 3; i++) {
    anim(s, { trig: 'click', fx: 'fadeUp', names: [`Step ${i} dot`, `Step ${i} num`, `Step ${i} text`], dur: 500 });
    if (i === 1) anim(s, { trig: 'with', fx: 'zoom', names: ['Blip', 'Blip ring', 'Blip label'], dur: 400 });
  }
  anim(s, { trig: 'after', fx: 'fade', names: ['Quote card', 'Quote text'], dur: 800, delay: 600 });
}

// ======================================================================
// 6. STEALTH ORIGIN
// ======================================================================
{
  const s = newSlide('CONTENT_D');
  transition(s, 'fade');
  kicker(s, '05', 'THE SECRET INGREDIENT');
  title(s, 'A Soviet equation behind American stealth');
  const cards = [
    ['1962', 'Pyotr Ufimtsev', 'Soviet physicist shows radar echoes come mostly from edges and flat faces.'],
    ['1970s', 'Have Blue', 'Lockheed’s faceted model on a test pole almost vanishes from radar.'],
    ['1991', 'F-117 Nighthawk', 'Slower than sound, nearly invisible: first to strike Iraq’s air defences.'],
    ['2006', 'F-35', 'Smoother shaping plus radar-absorbing coatings, in a multi-role fighter.'],
  ];
  const cw = 2.8, gap = 0.31, y = 2.05;
  cards.forEach(([yr, h, d], i) => {
    const x = 0.6 + i * (cw + gap);
    rrect(s, { x, y, w: cw, h: 2.15, fill: { color: i === 3 ? '0E3A2F' : C.panel, transparency: 20 }, line: { color: i === 3 ? C.green : C.line, width: 0.75 } }, `Card ${i}`);
    T(s, [
      { text: yr, options: { fontSize: 24, fontFace: F.light, color: C.mint, breakLine: true } },
      { text: h, options: { fontSize: 15, bold: true, color: C.white, breakLine: true } },
      { text: d, options: { fontSize: 12, color: C.muted } },
    ], { x: x + 0.22, y: y + 0.18, w: cw - 0.4, h: 1.85, paraSpaceAfter: 3 }, `Card ${i} text`);
    if (i < 3) {
      const ax = x + cw + 0.04;
      poly(s, [[ax, y + 0.98], [ax + 0.2, y + 1.075], [ax, y + 1.17]], { fill: { color: C.mint } }, `Arrow ${i}`);
    }
  });
  // principle diagram: faceted surface deflecting waves
  rrect(s, { x: 0.6, y: 4.55, w: 12.13, h: 2.15, fill: { color: C.panel, transparency: 45 }, line: { color: C.line, width: 0.75 } }, 'Idea card');
  // left mini diagram: flat plate returns echo; right: faceted deflects
  const dg = (x0, faceted, nm) => {
    const by = 5.65;
    if (!faceted) {
      line(s, x0 + 1.6, by - 0.55, x0 + 1.6, by + 0.55, { color: C.white, width: 3 }, nm + ' plate');
      for (let k = -1; k <= 1; k++) {
        line(s, x0, by + k * 0.3, x0 + 1.5, by + k * 0.3, { color: C.aqua, width: 1.25, endArrowType: 'triangle' }, nm + ' in' + k);
        line(s, x0 + 1.5, by + k * 0.3 + 0.08, x0 + 0.1, by + k * 0.3 + 0.08, { color: C.red, width: 1.25, endArrowType: 'triangle', dashType: 'dash' }, nm + ' out' + k);
      }
    } else {
      poly(s, [[x0 + 1.25, by - 0.6], [x0 + 1.85, by], [x0 + 1.25, by + 0.6]], { open: true, line: { color: C.white, width: 3 } }, nm + ' plate');
      for (let k = -1; k <= 1; k += 2) {
        const yy = by + k * 0.3;
        const hx = x0 + 1.25 + (0.6 - 0.3) * 1.0; // hit point on facet
        line(s, x0, yy, hx, yy, { color: C.aqua, width: 1.25, endArrowType: 'triangle' }, nm + ' in' + k);
        line(s, hx, yy, hx - 0.2, yy + k * 0.45, { color: C.mint, width: 1.25, endArrowType: 'triangle', dashType: 'dash' }, nm + ' out' + k);
      }
    }
  };
  dg(1.0, false, 'Flat');
  T(s, 'FLAT FACE: ECHO RETURNS', { x: 0.85, y: 6.33, w: 2.4, h: 0.25, fontSize: 9.5, bold: true, color: C.red, charSpacing: 1, align: 'center' }, 'Flat cap');
  dg(3.9, true, 'Facet');
  T(s, 'ANGLED FACE: ECHO DEFLECTED', { x: 3.65, y: 6.33, w: 2.6, h: 0.25, fontSize: 9.5, bold: true, color: C.mint, charSpacing: 1, align: 'center' }, 'Facet cap');
  T(s, [
    { text: 'The key idea', options: { bold: true, color: C.mint, fontSize: 13, breakLine: true, charSpacing: 1 } },
    { text: 'You can’t make a jet small, but you can shape it so that almost no radar energy comes back to the receiver.', options: { color: C.white, fontSize: 16 } },
  ], { x: 6.85, y: 4.85, w: 5.6, h: 1.6, valign: 'middle', paraSpaceAfter: 4 }, 'Idea text');

  cards.forEach((_, i) => anim(s, { trig: i === 0 ? 'auto' : 'after', fx: 'fadeRight', names: [`Card ${i}`, `Card ${i} text`].concat(i > 0 ? [`Arrow ${i - 1}`] : []), dur: 500, delay: i === 0 ? 300 : 150 }));
  anim(s, { trig: 'after', fx: 'fade', names: ['Idea card', 'Flat plate', 'Facet plate', 'Flat cap', 'Facet cap'], dur: 500 });
  anim(s, { trig: 'after', fx: 'wipeLeft', names: ['Flat in-1', 'Flat in0', 'Flat in1', 'Facet in-1', 'Facet in1'], dur: 600 });
  anim(s, { trig: 'after', fx: 'wipeRight', names: ['Flat out-1', 'Flat out0', 'Flat out1'], dur: 600 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Facet out-1', 'Facet out1'], dur: 600 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Idea text'], dur: 600 });
}

// ======================================================================
// 7. DESIGNED TO DISAPPEAR
// ======================================================================
{
  const s = newSlide('CONTENT_A');
  transition(s, 'fade');
  kicker(s, '06', 'DESIGNED TO DISAPPEAR');
  title(s, 'Every line has one job: hide from radar');
  // planform nose-left, origin nose tip
  const ox = 0.75, oy = 4.25, k = 0.41, orient = 'left';
  img(s, 'glow_teal.png', { x: 1.0, y: 1.6, w: 6, h: 5.3, transparency: 55 }, 'Plan glow');
  planform(s, ox, oy, k, orient, '!!plan_');
  // feature 1: aligned-edge guide lines (wing LE and tail LE parallel)
  const pp = xy => P(xy, ox, oy, k, orient);
  const ext = (a, b, t0, t1) => { const d = [b[0] - a[0], b[1] - a[1]]; return [[a[0] + d[0] * t0, a[1] + d[1] * t0], [a[0] + d[0] * t1, a[1] + d[1] * t1]]; };
  const le = [pp([1.70, 6.7]), pp([5.35, 9.2])];
  const tle = [pp([1.95, 12.0]), pp([3.35, 14.05])];
  [[le, 'F1 a'], [tle, 'F1 b']].forEach(([seg, nm]) => { const e = ext(seg[0], seg[1], -0.15, 1.25); line(s, e[0][0], e[0][1], e[1][0], e[1][1], { color: C.amber, width: 1.5, dashType: 'dash' }, nm); });
  const le2 = [pp([-1.70, 6.7]), pp([-5.35, 9.2])];
  const tle2 = [pp([-1.95, 12.0]), pp([-3.35, 14.05])];
  [[le2, 'F1 c'], [tle2, 'F1 d']].forEach(([seg, nm]) => { const e = ext(seg[0], seg[1], -0.15, 1.25); line(s, e[0][0], e[0][1], e[1][0], e[1][1], { color: C.amber, width: 1.5, dashType: 'dash' }, nm); });
  // markers at features
  const marks = [
    [pp([4.2, 8.45]), '1'], [pp([1.75, 13.0]), '2'], [pp([0.75, 8.0]), '3'], [pp([-0.62, 9.0]), '4'], [pp([-1.3, 5.2]), '5'], [pp([3.4, 10.2]), '6'],
  ];
  // weapon-bay outlines
  [1, -1].forEach((sd, i) => { const b = G.toShape(G.bay(sd), ox, oy, k, orient); s.addShape(pres.ShapeType.custGeom, { x: b.x, y: b.y, w: b.w, h: b.h, points: b.points, fill: { color: C.mint, transparency: 75 }, line: { color: C.mint, width: 1, dashType: 'sysDash' }, objectName: 'Bay ' + i }); });
  // sawtooth hint (zig-zag on a panel)
  { const zz = []; for (let i = 0; i <= 6; i++) zz.push(pp([0.25 + (i % 2) * 0.35, 6.3 + i * 0.22])); poly(s, zz, { open: true, line: { color: C.amber, width: 1.5 } }, 'Saw'); }
  // intake hint
  { const a1 = pp([-1.38, 5.3]), a2 = pp([-0.7, 7.5]); s.addShape(pres.ShapeType.custGeom, { x: a1[0], y: Math.min(a1[1], a2[1]), w: a2[0] - a1[0], h: Math.abs(a2[1] - a1[1]) || 0.3, points: [{ x: 0, y: 0, moveTo: true }, { x: a2[0] - a1[0], y: Math.abs(a2[1] - a1[1]), curve: { type: 'quadratic', x1: (a2[0] - a1[0]) * 0.8, y1: 0 } }], line: { color: C.amber, width: 2 }, objectName: 'Intake' }); }
  marks.forEach(([[x, y], n], i) => {
    oval(s, { x: x - 0.17, y: y - 0.17, w: 0.34, h: 0.34, fill: { color: C.amber }, line: { color: C.night, width: 1 } }, `Mark ${i}`);
    T(s, n, { x: x - 0.17, y: y - 0.135, w: 0.34, h: 0.27, fontSize: 11, bold: true, color: C.night, align: 'center' }, `Mark ${i} n`);
  });
  // photo inset: weapons bays (Dubai Airshow)
  img(s, 'f35_bays.png', { x: 0.55, y: 5.05, w: 2.2, h: 2.2 * 845 / 1232, altText: 'F-35A with internal weapons bays open, Dubai Airshow 2023 (public domain)' }, 'Bays photo');
  // feature list
  const feats = [
    ['Aligned edges', 'Wings and tails share the same few angles, so echoes bunch into narrow beams aimed away.'],
    ['Twin canted tails', 'Tilted fins avoid the strong “corner” echo of a single vertical tail.'],
    ['Sawtooth panel edges', 'Doors and panels end in zig-zags that scatter radar waves.'],
    ['Internal weapons bays', 'Missiles and bombs ride inside the body, not under the wings.'],
    ['Hidden engine face', 'Curved intakes keep the spinning fan out of the radar’s sight.'],
    ['Radar-absorbing coating', 'Soaks up part of the energy that does reach the skin.'],
  ];
  feats.forEach(([h, d], i) => {
    const y = 1.85 + i * 0.8;
    oval(s, { x: 7.85, y: y + 0.02, w: 0.32, h: 0.32, fill: { color: C.amber } }, `Feat ${i} dot`);
    T(s, String(i + 1), { x: 7.85, y: y + 0.045, w: 0.32, h: 0.26, fontSize: 11, bold: true, color: C.night, align: 'center' }, `Feat ${i} n`);
    T(s, [{ text: h, options: { bold: true, color: C.white, fontSize: 14.5, breakLine: true } }, { text: d, options: { color: C.muted, fontSize: 11.5 } }], { x: 8.35, y: y - 0.03, w: 4.4, h: 0.76 }, `Feat ${i} text`);
  });
  T(s, 'Feature locations are illustrative', { x: 0.6, y: 6.66, w: 3.0, h: 0.25, fontSize: 9, color: C.dim }, 'Plan note');
  anim(s, { trig: 'auto', fx: 'fade', names: ['Plan glow', 'Plan note'], dur: 600 });
  const groups = [
    ['F1 a', 'F1 b', 'F1 c', 'F1 d', 'Mark 0', 'Mark 0 n'],
    ['Mark 1', 'Mark 1 n'],
    ['Saw', 'Mark 2', 'Mark 2 n'],
    ['Bay 0', 'Bay 1', 'Mark 3', 'Mark 3 n', 'Bays photo'],
    ['Intake', 'Mark 4', 'Mark 4 n'],
    ['Mark 5', 'Mark 5 n'],
  ];
  groups.forEach((g, i) => {
    anim(s, { trig: 'click', fx: 'fadeRight', names: [`Feat ${i} dot`, `Feat ${i} n`, `Feat ${i} text`], dur: 450 });
    anim(s, { trig: 'with', fx: i === 0 ? 'wipeLeft' : 'zoom', names: g, dur: 500 });
  });
}

// ======================================================================
// 8. GOLF BALL
// ======================================================================
{
  const s = newSlide('CONTENT_C');
  transition(s, 'fade');
  transition(s, 'morph');
  kicker(s, '07', 'HOW SMALL IS INVISIBLE?');
  title(s, 'On radar, a 15.7-metre jet looks like a golf ball');
  T(s, [
    { text: 'Radar cross-section (RCS) ', options: { bold: true, color: C.white } },
    { text: 'is how big an object looks to a radar. It is not the object’s real size.', options: { color: C.muted } },
  ], { x: 0.6, y: 1.72, w: 11, h: 0.4, fontSize: 15 }, 'RCS def');
  // comparison objects on a "radar floor"
  const base = 5.45;
  line(s, 0.6, base, 12.73, base, { color: C.line, width: 1 }, 'Floor');
  const items = [
    { x: 2.6, d: 3.0, col: C.red, t: 'Conventional fighter', v: 'several m²', sub: 'Like a car door or bigger', n: 'Big' },
    { x: 7.0, d: 0.43, col: C.green, t: 'F-35', v: '≈ golf ball', sub: 'Reported estimate', n: 'Golf' },
    { x: 10.4, d: 0.2, col: C.aqua, t: 'F-22', v: '≈ marble', sub: 'Reported estimate', n: 'Marble' },
  ];
  items.forEach(it => {
    const r = it.d / 2;
    img(s, it.n === 'Big' ? 'glow_teal.png' : 'glow_green.png', { x: it.x - r * 2.2, y: base - r - r * 2.2, w: r * 4.4, h: r * 4.4, transparency: 40 }, it.n + ' glow');
    oval(s, { x: it.x - r, y: base - it.d, w: it.d, h: it.d, fill: { color: it.col, transparency: it.n === 'Big' ? 55 : 0 }, line: { color: it.col, width: 1.5 } }, it.n + ' disc');
    T(s, [{ text: it.t, options: { bold: true, color: C.white, fontSize: 15, breakLine: true } }, { text: it.v, options: { color: it.col === C.red ? 'FF8A80' : C.mint, fontSize: 20, fontFace: F.light, breakLine: true } }, { text: it.sub, options: { color: C.dim, fontSize: 10.5 } }],
      { x: it.x - 1.4, y: base + 0.15, w: 2.8, h: 1.05, align: 'center' }, it.n + ' label');
  });
  planform(s, 7.0, 3.55, 0.06, 'up', '!!plan_', { lw: 0.75 });
  line(s, 7.0, 4.55, 7.0, 4.9, { color: C.mint, width: 1, dashType: 'dash', endArrowType: 'triangle' }, 'Golf link');
  T(s, [
    { text: '15.7 m', options: { fontSize: 36, fontFace: F.light, color: C.white } },
    { text: '  →  ', options: { fontSize: 24, color: C.mint } },
    { text: '4.3 cm', options: { fontSize: 36, fontFace: F.light, color: C.mint } },
  ], { x: 5.0, y: 2.45, w: 7.7, h: 0.75, align: 'right' }, 'Ratio');
  T(s, 'real length   vs.   apparent size on radar', { x: 5.0, y: 3.15, w: 7.7, h: 0.3, fontSize: 11, color: C.muted, align: 'right', charSpacing: 2 }, 'Ratio cap');
  T(s, 'Real RCS values are classified. Comparisons are published estimates, shown for scale only.', { x: 0.6, y: 6.62, w: 9, h: 0.25, fontSize: 9.5, color: C.dim }, 'RCS note');
  anim(s, { trig: 'auto', fx: 'fade', names: ['RCS def', 'Floor'], dur: 500, delay: 200 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['Big glow', 'Big disc'], dur: 700 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Big label'], dur: 500, delay: 300 });
  anim(s, { trig: 'click', fx: 'zoom', names: ['Golf glow', 'Golf disc'], dur: 600 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Golf label', 'Golf link'], dur: 500, delay: 200 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['Marble glow', 'Marble disc'], dur: 600 });
  anim(s, { trig: 'with', fx: 'fade', names: ['Marble label'], dur: 500, delay: 200 });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Ratio', 'Ratio cap', 'RCS note'], dur: 700 });
}

// ======================================================================
// 9. ENGINE CUTAWAY
// ======================================================================
{
  const s = newSlide('CONTENT_D', 'Systems');
  transition(s, 'fade');
  kicker(s, '08', 'THE HEART');
  title(s, 'F135: the most powerful fighter engine');
  const cy = 4.05, x0 = 0.9, x1 = 12.45, R = 1.05;
  // casing (cutaway shell) – upper & lower profile
  const prof = [[x0, R * 0.95], [x0 + 0.35, R], [6.0, R * 0.98], [9.6, R * 0.92], [10.9, R * 0.85], [x1, R * 0.62]];
  const up = prof.map(([x, r]) => [x, cy - r]), dn = prof.map(([x, r]) => [x, cy + r]).reverse();
  poly(s, up.concat(dn), { fill: { color: '0E2622', transparency: 15 }, line: { color: C.aqua, width: 1.25 } }, 'Casing');
  // bypass duct inner wall
  poly(s, [[x0 + 1.75, cy - 0.78], [6.1, cy - 0.78], [9.4, cy - 0.74]], { open: true, line: { color: C.aqua, width: 0.75, dashType: 'dash', transparency: 30 } }, 'Bypass up');
  poly(s, [[x0 + 1.75, cy + 0.78], [6.1, cy + 0.78], [9.4, cy + 0.74]], { open: true, line: { color: C.aqua, width: 0.75, dashType: 'dash', transparency: 30 } }, 'Bypass dn');
  // shaft
  rect(s, { x: x0 + 0.3, y: cy - 0.05, w: 7.4, h: 0.1, fill: { color: '3A5A55' } }, 'Shaft');
  // spinner
  poly(s, [[x0 + 0.05, cy], [x0 + 0.45, cy - 0.22], [x0 + 0.45, cy + 0.22]], { fill: { color: C.pale } }, 'Spinner');
  // Fan: 3 stages
  const blade = (x, h, col, nm, w = 0.13) => rrect(s, { x, y: cy - h, w, h: 2 * h, fill: { color: col }, rectRadius: 0.04 }, nm);
  for (let i = 0; i < 3; i++) blade(x0 + 0.55 + i * 0.38, R * 0.9 - i * 0.05, C.mint, 'Fan ' + i, 0.15);
  // HPC: 6 stages
  for (let i = 0; i < 6; i++) blade(x0 + 2.0 + i * 0.3, 0.7 - i * 0.07, C.aqua, 'HPC ' + i, 0.11);
  // combustor
  const cbx = x0 + 3.95;
  [-1, 1].forEach((sd, i) => {
    poly(s, [[cbx, cy + sd * 0.25], [cbx + 0.25, cy + sd * 0.48], [cbx + 1.0, cy + sd * 0.5], [cbx + 1.15, cy + sd * 0.32], [cbx + 0.3, cy + sd * 0.2]], { fill: { color: C.amber } }, 'Comb ' + i);
    poly(s, [[cbx + 0.35, cy + sd * 0.3], [cbx + 0.95, cy + sd * 0.38], [cbx + 1.0, cy + sd * 0.3]], { fill: { color: C.red } }, 'Flame ' + i);
  });
  // turbines: 1 HP + 2 LP
  blade(x0 + 5.3, 0.42, 'FF8A50', 'HPT', 0.13);
  blade(x0 + 5.65, 0.55, 'E8B04B', 'LPT 0', 0.13);
  blade(x0 + 5.95, 0.6, 'E8B04B', 'LPT 1', 0.13);
  // afterburner: flame holders + glow
  const abx = x0 + 6.5;
  poly(s, [[abx + 0.3, cy - 0.5], [abx + 3.3, cy - 0.12], [abx + 3.6, cy], [abx + 3.3, cy + 0.12], [abx + 0.3, cy + 0.5]], { fill: { color: C.red, transparency: 55 } }, 'AB flame');
  poly(s, [[abx + 0.5, cy - 0.28], [abx + 2.8, cy - 0.05], [abx + 3.0, cy], [abx + 2.8, cy + 0.05], [abx + 0.5, cy + 0.28]], { fill: { color: C.amber, transparency: 30 } }, 'AB core');
  [-0.45, 0, 0.45].forEach((dy, i) => poly(s, [[abx + 0.1, cy + dy - 0.1], [abx + 0.28, cy + dy], [abx + 0.1, cy + dy + 0.1]], { open: true, line: { color: C.white, width: 1.5 } }, 'Holder ' + i));
  // nozzle petals
  poly(s, [[10.95, cy - R * 0.84], [x1, cy - R * 0.62], [x1, cy - R * 0.5], [11.0, cy - R * 0.7]], { fill: { color: '5E7B75' } }, 'Nozzle up');
  poly(s, [[10.95, cy + R * 0.84], [x1, cy + R * 0.62], [x1, cy + R * 0.5], [11.0, cy + R * 0.7]], { fill: { color: '5E7B75' } }, 'Nozzle dn');
  // airflow arrows
  line(s, 0.15, cy - 0.62, 0.95, cy - 0.62, { color: C.pale, width: 2, endArrowType: 'triangle', transparency: 20 }, 'Flow in');
  line(s, x1 - 0.3, cy, 13.05, cy, { color: C.amber, width: 3, endArrowType: 'triangle' }, 'Flow out');
  // labels with leaders
  const labels = [
    ['FAN', '3 stages pull air in', x0 + 0.85, 'up'],
    ['COMPRESSOR', '6 stages squeeze it', x0 + 2.75, 'dn'],
    ['COMBUSTOR', 'Fuel burns continuously', cbx + 0.55, 'up'],
    ['TURBINES', '1 high + 2 low pressure', x0 + 5.75, 'dn'],
    ['AFTERBURNER', 'Extra fuel, extra thrust', abx + 1.6, 'up'],
    ['NOZZLE', 'Shapes the exhaust jet', 11.7, 'dn'],
  ];
  labels.forEach(([h, d, x, pos], i) => {
    const yA = pos === 'up' ? cy - R - 0.12 : cy + R + 0.12, yB = pos === 'up' ? 2.6 : 5.55;
    line(s, x, yA, x, yB, { color: C.mint, width: 0.75 }, `L ${i} leader`);
    oval(s, { x: x - 0.05, y: yA - 0.05, w: 0.1, h: 0.1, fill: { color: C.mint } }, `L ${i} dot`);
    T(s, [{ text: h, options: { bold: true, color: C.white, fontSize: 13, charSpacing: 2, breakLine: true } }, { text: d, options: { color: C.muted, fontSize: 11.5 } }],
      { x: x - 1.0, y: pos === 'up' ? 1.95 : 5.6, w: 2.0, h: 0.62, align: 'center', valign: pos === 'up' ? 'bottom' : 'top' }, `L ${i} text`);
  });
  // stats
  const st = [['43,000 lbf', 'max thrust with afterburner (≈ 191 kN)'], ['28,000 lbf', 'thrust without afterburner'], ['F119', 'derived from the F-22 Raptor’s engine']];
  st.forEach(([v, d], i) => {
    const x = 0.6 + i * 4.1;
    T(s, [{ text: v, options: { fontSize: 20, fontFace: F.light, color: C.mint, breakLine: true } }, { text: d, options: { fontSize: 11, color: C.muted } }], { x, y: 6.15, w: 3.9, h: 0.75 }, `Eng stat ${i}`);
  });
  const mod = [
    ['Fan 0', 'Fan 1', 'Fan 2', 'Spinner'],
    ['HPC 0', 'HPC 1', 'HPC 2', 'HPC 3', 'HPC 4', 'HPC 5'],
    ['Comb 0', 'Comb 1', 'Flame 0', 'Flame 1'],
    ['HPT', 'LPT 0', 'LPT 1'],
    ['AB flame', 'AB core', 'Holder 0', 'Holder 1', 'Holder 2'],
    ['Nozzle up', 'Nozzle dn', 'Flow out'],
  ];
  anim(s, { trig: 'auto', fx: 'fade', names: ['Casing', 'Bypass up', 'Bypass dn', 'Shaft'], dur: 700, delay: 200 });
  anim(s, { trig: 'after', fx: 'wipeLeft', names: ['Flow in'], dur: 600 });
  mod.forEach((m, i) => {
    anim(s, { trig: 'click', fx: i === 4 ? 'wipeLeft' : 'zoom', names: m, dur: 500 });
    anim(s, { trig: 'with', fx: 'fade', names: [`L ${i} leader`, `L ${i} dot`, `L ${i} text`], dur: 400, delay: 150 });
  });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Eng stat 0', 'Eng stat 1', 'Eng stat 2'], dur: 600, delay: 300 });
}

// ======================================================================
// 10. SENSORS
// ======================================================================
{
  const s = newSlide('CONTENT_C');
  transition(s, 'fade');
  kicker(s, '09', 'EYES EVERYWHERE');
  title(s, 'Six eyes, one radar, one view of everything');
  // planform nose up, centred
  const k = 0.235, cxp = 3.6, oy = 2.85, orient = 'up';
  const ctr = [cxp, oy + 7.9 * k];
  // DAS coverage wedges (6 x 60deg)
  for (let i = 0; i < 6; i++) {
    const a0 = i * 60 + 2, a1 = i * 60 + 58, r = 2.1;
    s.addShape(pres.ShapeType.pie, { x: ctr[0] - r, y: ctr[1] - r, w: 2 * r, h: 2 * r, angleRange: [a0, a1], fill: { color: i % 2 ? C.teal : C.green, transparency: 80 }, line: { color: C.mint, width: 0.5, transparency: 50 }, objectName: 'DAS ' + i });
  }
  // radar cone forward
  s.addShape(pres.ShapeType.pie, { x: ctr[0] - 2.75, y: ctr[1] - 2.75, w: 5.5, h: 5.5, angleRange: [245, 295], fill: { color: C.mint, transparency: 65 }, line: { color: C.mint, width: 1 }, objectName: 'Radar cone' });
  planform(s, cxp, oy, k, orient, '!!plan_', { lw: 1.25 });
  // EOTS dot under nose
  const eo = P([0, 2.3], cxp, oy, k, orient);
  oval(s, { x: eo[0] - 0.08, y: eo[1] - 0.08, w: 0.16, h: 0.16, fill: { color: C.amber } }, 'EOTS dot');
  // DAS camera dots on airframe (approx.)
  [[0, 1.6], [0.7, 4.0], [-0.7, 4.0], [0, 8.5], [0.5, 10.5], [-0.5, 10.5]].forEach((p, i) => { const q = P(p, cxp, oy, k, orient); oval(s, { x: q[0] - 0.05, y: q[1] - 0.05, w: 0.1, h: 0.1, fill: { color: C.white } }, 'Cam ' + i); });
  const rows = [
    ['AN/APG-81 AESA RADAR', 'Tracks air and ground targets at once, and maps terrain in high detail.', C.mint],
    ['DISTRIBUTED APERTURE SYSTEM', 'Six infrared cameras give a 360° view, day and night, and spot missile launches.', C.green],
    ['ELECTRO-OPTICAL TARGETING', 'A camera and laser under the nose find and mark targets for weapons.', C.amber],
    ['HELMET-MOUNTED DISPLAY', 'Projects everything onto the visor, so the pilot can “see through” the floor.', C.white],
  ];
  rows.forEach(([h, d, col], i) => {
    const y = 1.95 + i * 1.18;
    rrect(s, { x: 7.0, y, w: 5.73, h: 1.0, fill: { color: C.panel, transparency: 30 }, line: { color: C.line, width: 0.75 } }, `Sensor ${i} card`);
    oval(s, { x: 7.22, y: y + 0.38, w: 0.24, h: 0.24, fill: { color: col } }, `Sensor ${i} dot`);
    T(s, [{ text: h, options: { bold: true, color: C.white, fontSize: 12.5, charSpacing: 1, breakLine: true } }, { text: d, options: { color: C.muted, fontSize: 12 } }], { x: 7.65, y: y + 0.12, w: 4.95, h: 0.8 }, `Sensor ${i} text`);
  });
  anim(s, { trig: 'auto', fx: 'zoom', names: ['Radar cone'], dur: 600, delay: 600 });
  anim(s, { trig: 'with', fx: 'fadeRight', names: ['Sensor 0 card', 'Sensor 0 dot', 'Sensor 0 text'], dur: 500, delay: 600 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['DAS 0', 'DAS 1', 'DAS 2', 'DAS 3', 'DAS 4', 'DAS 5', 'Cam 0', 'Cam 1', 'Cam 2', 'Cam 3', 'Cam 4', 'Cam 5'], dur: 800 });
  anim(s, { trig: 'with', fx: 'fadeRight', names: ['Sensor 1 card', 'Sensor 1 dot', 'Sensor 1 text'], dur: 500 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['EOTS dot'], dur: 400 });
  anim(s, { trig: 'with', fx: 'fadeRight', names: ['Sensor 2 card', 'Sensor 2 dot', 'Sensor 2 text'], dur: 500 });
  anim(s, { trig: 'after', fx: 'fadeRight', names: ['Sensor 3 card', 'Sensor 3 dot', 'Sensor 3 text'], dur: 500 });
}

// ======================================================================
// 11. SENSOR FUSION
// ======================================================================
{
  const s = newSlide('CONTENT_D');
  transition(s, 'fade');
  kicker(s, '10', 'THE BRAIN');
  title(s, 'Its real weapon is information');
  const inputs = ['Radar', 'Infrared cameras', 'Targeting pod', 'Electronic warfare'];
  inputs.forEach((t, i) => {
    const y = 2.0 + i * 0.95;
    rrect(s, { x: 0.6, y, w: 2.6, h: 0.65, fill: { color: C.panel, transparency: 20 }, line: { color: C.line, width: 0.75 } }, `In ${i} box`);
    T(s, t, { x: 0.6, y: y + 0.17, w: 2.6, h: 0.32, fontSize: 14, color: C.white, align: 'center' }, `In ${i} text`);
    line(s, 3.25, y + 0.33, 4.75, 3.75, { color: C.mint, width: 1.25, transparency: 30, endArrowType: 'triangle' }, `In ${i} arrow`);
  });
  // core
  img(s, 'glow_green.png', { x: 3.9, y: 1.95, w: 3.6, h: 3.6, transparency: 30 }, 'Core glow');
  ring(s, 5.7, 3.75, 1.25, C.mint, 1.5, 0, 'Core ring');
  ring(s, 5.7, 3.75, 1.45, C.mint, 0.75, 60, 'Core ring 2', 'dash');
  T(s, [
    { text: 'SENSOR FUSION', options: { bold: true, color: C.white, fontSize: 13, charSpacing: 2, breakLine: true } },
    { text: '8M+', options: { fontSize: 34, fontFace: F.light, color: C.mint, breakLine: true } },
    { text: 'lines of code', options: { fontSize: 11, color: C.muted } },
  ], { x: 4.55, y: 3.0, w: 2.3, h: 1.5, align: 'center', valign: 'middle' }, 'Core text');
  // outputs
  const outs = [
    ['ONE PICTURE FOR THE PILOT', 'Everything merged into a single view in the helmet.', 2.25],
    ['SHARED WITH THE TEAM', 'A hard-to-detect data link passes it to aircraft, ships and ground forces.', 4.35],
  ];
  outs.forEach(([h, d, y], i) => {
    line(s, 7.0, 3.75, 7.95, y + 0.55, { color: C.mint, width: 1.5, endArrowType: 'triangle' }, `Out ${i} arrow`);
    rrect(s, { x: 8.0, y, w: 4.73, h: 1.15, fill: { color: '0E3A2F', transparency: 20 }, line: { color: C.green, width: 0.75 } }, `Out ${i} box`);
    T(s, [{ text: h, options: { bold: true, color: C.white, fontSize: 13, charSpacing: 1, breakLine: true } }, { text: d, options: { color: C.pale, fontSize: 12 } }], { x: 8.25, y: y + 0.14, w: 4.3, h: 0.9 }, `Out ${i} text`);
  });
  // playmaker analogy
  rrect(s, { x: 0.6, y: 5.95, w: 12.13, h: 0.8, fill: { color: C.panel, transparency: 40 }, line: { color: C.line, width: 0.75 } }, 'Play card');
  T(s, [
    { text: 'Like a No. 10 playmaker:  ', options: { bold: true, color: C.mint } },
    { text: 'it reads the whole pitch, then passes the ball so a teammate can score.', options: { color: C.white } },
  ], { x: 0.9, y: 6.12, w: 11.6, h: 0.45, fontSize: 16, italic: true, valign: 'middle' }, 'Play text');
  anim(s, { trig: 'auto', fx: 'fadeRight', names: [0, 1, 2, 3].flatMap(i => [`In ${i} box`, `In ${i} text`]), dur: 600, delay: 200 });
  anim(s, { trig: 'after', fx: 'wipeRight', names: [0, 1, 2, 3].map(i => `In ${i} arrow`), dur: 600 });
  anim(s, { trig: 'after', fx: 'zoom', names: ['Core glow', 'Core ring', 'Core ring 2', 'Core text'], dur: 700 });
  anim(s, { trig: 'after', fx: 'spinLoopSlow', names: ['Core ring 2'], dur: 12000 });
  outs.forEach((_, i) => {
    anim(s, { trig: i === 0 ? 'with' : 'after', fx: 'wipeRight', names: [`Out ${i} arrow`], dur: 400, delay: i === 0 ? 200 : 0 });
    anim(s, { trig: 'after', fx: 'fadeRight', names: [`Out ${i} box`, `Out ${i} text`], dur: 500 });
  });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Play card', 'Play text'], dur: 700, delay: 300 });
}

// ======================================================================
// 12. DASHBOARD
// ======================================================================
{
  const s = newSlide('CONTENT_C');
  transition(s, 'fade');
  kicker(s, '11', 'F-35A AT A GLANCE');
  title(s, 'By the numbers');
  const tiles = [
    ['1.6', 'MACH', 'Top speed', 1.6 / 2.5],
    ['9', 'G', 'Maximum load factor', 9 / 10],
    ['50,000', 'FT', 'Service ceiling', 50 / 65],
    ['1,093', 'KM', 'Combat radius, internal fuel', 0.62],
    ['43,000', 'LBF', 'Engine thrust', 0.86],
    ['25', 'MM', '4-barrel internal cannon', 0.5],
  ];
  const tw = 3.9, th = 2.1;
  tiles.forEach(([v, u, d, f], i) => {
    const col = i % 3, row = Math.floor(i / 3);
    const x = 0.6 + col * (tw + 0.215), y = 1.95 + row * (th + 0.25);
    rrect(s, { x, y, w: tw, h: th, fill: { color: C.panel, transparency: 30 }, line: { color: C.line, width: 0.75 } }, i < 3 ? `!!card${i}` : `Tile ${i}`);
    const gx = x + 1.05, gy = y + th / 2 + 0.05, r = 0.72;
    arc(s, gx, gy, r, 135, 45, 0.13, C.line, `Tile ${i} track`);
    arc(s, gx, gy, r, 135, (135 + 270 * f) % 360, 0.13, i % 2 ? C.teal : C.green, `Tile ${i} arc`);
    T(s, u, { x: gx - 0.5, y: gy - 0.13, w: 1.0, h: 0.26, fontSize: 11, bold: true, color: C.mint, align: 'center', charSpacing: 2 }, `Tile ${i} unit`);
    T(s, [{ text: v, options: { fontSize: 32, fontFace: F.light, color: C.white, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.muted } }],
      { x: x + 2.0, y: y + 0.5, w: 1.8, h: 1.3, valign: 'middle' }, `Tile ${i} text`);
  });
  T(s, 'Sources: Lockheed Martin, US Air Force, Pratt & Whitney (published figures)', { x: 0.6, y: 6.6, w: 8, h: 0.25, fontSize: 9, color: C.dim }, 'Dash src');
  tiles.forEach((_, i) => {
    anim(s, { trig: i === 0 ? 'auto' : 'after', fx: 'fade', names: [i < 3 ? `!!card${i}` : `Tile ${i}`, `Tile ${i} track`, `Tile ${i} unit`, `Tile ${i} text`], dur: 350, delay: i === 0 ? 200 : 0 });
    anim(s, { trig: 'with', fx: 'wipeUp', names: [`Tile ${i} arc`], dur: 800, delay: 150 });
  });
  anim(s, { trig: 'with', fx: 'fade', names: ['Dash src'], dur: 400 });
}

// ======================================================================
// 13. VARIANTS
// ======================================================================
{
  const s = newSlide('CONTENT_A');
  transition(s, 'morph');
  kicker(s, '12', 'ONE DESIGN, THREE MISSIONS');
  title(s, 'A family of three');
  const vs = [
    ['F-35A', 'CONVENTIONAL TAKE-OFF', 'For air forces. Lightest and most agile, with a 25 mm gun built in.', {}],
    ['F-35B', 'SHORT TAKE-OFF / VERTICAL LANDING', 'A lift fan and a swivelling nozzle let it land like a helicopter, even on small ships.', { fan: true }],
    ['F-35C', 'AIRCRAFT CARRIER', 'Larger folding wings, stronger landing gear and a tail hook for carrier decks.', { c: true }],
  ];
  const cw = 3.9;
  const photos = ['var_a.jpg', 'var_b.jpg', fs.existsSync(A + 'var_c.jpg') ? 'var_c.jpg' : null];
  const alts = ['F-35A in flight (US Air Force, public domain)', 'F-35B hovering with lift-fan door open, Eglin AFB (US Air Force, public domain)', 'F-35C on an aircraft carrier (US Navy, public domain)'];
  vs.forEach(([n, sub, d, o], i) => {
    const x = 0.6 + i * (cw + 0.215), y = 1.9;
    rrect(s, { x, y, w: cw, h: 4.8, fill: { color: C.panel, transparency: 30 }, line: { color: C.line, width: 0.75 } }, `!!card${i}`);
    const ph = { x: x + 0.12, y: y + 0.12, w: cw - 0.24, h: (cw - 0.24) * 760 / 1080 };
    if (photos[i]) {
      img(s, photos[i], Object.assign({ altText: alts[i] }, ph), `Var ${i} photo`);
    } else {
      rect(s, Object.assign({ fill: { color: '0A1F1B' } }, ph), `Var ${i} photo`);
      planform(s, x + cw / 2 - 0.2, ph.y + 0.15, 0.145, 'up', `V${i}_`, { c: true, lw: 1.25 });
    }
    brackets(s, ph.x + 0.08, ph.y + 0.08, ph.w - 0.16, ph.h - 0.16, 0.18, C.mint, `Var ${i} br`, 1);
    if (o.fan) {
      const fx = ph.x + ph.w * 0.665, fy = ph.y + ph.h * 0.21;
      ring(s, fx, fy, 0.17, C.amber, 1.5, 0, 'Fan ring');
      T(s, 'LIFT-FAN DOOR', { x: fx - 1.75, y: fy - 0.12, w: 1.45, h: 0.24, fontSize: 9, bold: true, color: C.amber, align: 'right', charSpacing: 1 }, 'Fan label');
    }
    T(s, [{ text: n, options: { fontSize: 24, fontFace: F.light, color: C.white, breakLine: true } }, { text: sub, options: { fontSize: 10, bold: true, color: C.mint, charSpacing: 1, breakLine: true } }, { text: d, options: { fontSize: 12.5, color: C.muted } }],
      { x: x + 0.28, y: y + 2.85, w: cw - 0.5, h: 1.85, paraSpaceAfter: 4 }, `Var ${i} text`);
  });
  vs.forEach((_, i) => {
    const extra = (photos[i] ? [] : [`V${i}_body`, `V${i}_tail0`, `V${i}_tail1`, `V${i}_canopy`]).concat(i === 1 ? ['Fan ring', 'Fan label'] : []);
    anim(s, { trig: i === 0 ? 'auto' : 'after', fx: 'fade', names: [`Var ${i} photo`, `Var ${i} br_0`, `Var ${i} br_1`, `Var ${i} br_2`, `Var ${i} br_3`].concat(extra), dur: 600, delay: i === 0 ? 700 : 100 });
    anim(s, { trig: 'with', fx: 'fadeUp', names: [`Var ${i} text`], dur: 600, delay: 200 });
  });
}

// ======================================================================
// 14. PRICE & QUESTIONS
// ======================================================================
{
  const s = newSlide('CONTENT_D', 'Closing');
  transition(s, 'fade');
  kicker(s, '13', 'THE OTHER SIDE');
  title(s, 'Power comes with a price, and with questions');
  const cols = [
    ['COST', '$2T+', 'Estimated lifetime cost; expensive to buy and to maintain.', 'US GAO, 2024'],
    ['READINESS', '≈ 55%', 'Share of time the fleet was mission-capable.', 'US GAO, 2023'],
    ['CONTROL', '1', 'Only one partner, Israel (F-35I “Adir”), was allowed major national changes. The US keeps the software keys.', 'Public reporting'],
  ];
  cols.forEach(([h, v, d, src], i) => {
    const x = 0.6 + i * 4.115, y = 1.95;
    rrect(s, { x, y, w: 3.9, h: 2.25, fill: { color: C.panel, transparency: 30 }, line: { color: C.line, width: 0.75 } }, `Q ${i} card`);
    T(s, [{ text: h, options: { bold: true, color: C.pale, fontSize: 10.5, charSpacing: 2, breakLine: true } }, { text: v, options: { fontSize: 38, fontFace: F.light, color: C.white, breakLine: true } }, { text: d, options: { fontSize: 12, color: C.muted, breakLine: true } }, { text: src, options: { fontSize: 9, color: C.dim } }],
      { x: x + 0.28, y: y + 0.2, w: 3.35, h: 1.95, paraSpaceAfter: 2 }, `Q ${i} text`);
  });
  // distance visual
  const y = 5.25;
  oval(s, { x: 1.0, y: y - 0.1, w: 0.2, h: 0.2, fill: { color: C.mint } }, 'D a');
  oval(s, { x: 5.5, y: y - 0.1, w: 0.2, h: 0.2, fill: { color: C.red } }, 'D b');
  line(s, 1.25, y, 5.45, y, { color: C.muted, width: 1, dashType: 'dash', beginArrowType: 'triangle', endArrowType: 'triangle' }, 'D line');
  T(s, 'THE ONE WHO STRIKES', { x: 0.1, y: y + 0.25, w: 2.2, h: 0.25, fontSize: 9, color: C.mint, charSpacing: 1, align: 'center' }, 'D a lbl');
  T(s, 'THE ONE WHO IS STRUCK', { x: 4.5, y: y + 0.25, w: 2.2, h: 0.25, fontSize: 9, color: 'FF8A80', charSpacing: 1, align: 'center' }, 'D b lbl');
  T(s, [
    { text: 'Its greatest leap may be distance. ', options: { color: C.white, bold: true } },
    { text: 'When the enemy is a dot on a screen, war starts to feel like a game.', options: { color: C.muted } },
  ], { x: 7.2, y: 4.6, w: 5.53, h: 1.3, fontSize: 18, valign: 'middle' }, 'D text');
  cols.forEach((_, i) => anim(s, { trig: i === 0 ? 'auto' : 'after', fx: 'fadeUp', names: [`Q ${i} card`, `Q ${i} text`], dur: 500, delay: i === 0 ? 200 : 100 }));
  anim(s, { trig: 'click', fx: 'fade', names: ['D a', 'D a lbl'], dur: 400 });
  anim(s, { trig: 'after', fx: 'wipeRight', names: ['D line'], dur: 1500 });
  anim(s, { trig: 'after', fx: 'fade', names: ['D b', 'D b lbl'], dur: 400 });
  anim(s, { trig: 'after', fx: 'fade', names: ['D text'], dur: 800 });
}

// ======================================================================
// 15. CLOSE
// ======================================================================
{
  const s = newSlide('COVER');
  transition(s, 'morph');
  img(s, 'glow_green.png', { x: 5.2, y: 0.2, w: 8.4, h: 7.4, transparency: 35 }, 'Close glow');
  img(s, 'f35_hero.png', { x: 6.3, y: 1.35, w: 6.8, h: 6.8 * 906 / 1400, altText: 'F-35A Lightning II' }, '!!jet');
  T(s, 'THE NEW RULE', { x: 0.62, y: 1.85, w: 5, h: 0.3, fontSize: 11, color: C.mint, charSpacing: 4, bold: true }, 'Close kicker');
  T(s, [
    { text: 'The fastest no longer wins.', options: { color: C.muted, breakLine: true } },
    { text: 'The one that sees first does.', options: { color: C.white } },
  ], { x: 0.6, y: 2.25, w: 6.2, h: 1.6, fontSize: 30, fontFace: F.head, lineSpacingMultiple: 1.05 }, 'Close line');
  T(s, 'Thank you', { x: 0.62, y: 4.4, w: 5, h: 0.6, fontSize: 26, fontFace: F.light, color: C.pale }, 'Close thanks');
  T(s, 'Questions welcome', { x: 0.62, y: 4.95, w: 5, h: 0.35, fontSize: 14, color: C.muted }, 'Close q');
  img(s, 'logo_full_white.png', { x: 0.6, y: 6.55, w: 3.6, h: 3.6 * 174 / 1600, altText: 'For Oman and Petroleum Development Oman logos' }, 'Logo full');
  T(s, 'Images: US Air Force and US Department of Defense (public domain). Diagrams are illustrative.', { x: 5.9, y: 6.95, w: 6.9, h: 0.25, fontSize: 9, color: C.dim, align: 'right' }, 'Credits');
  anim(s, { trig: 'auto', fx: 'fade', names: ['Close glow'], dur: 800 });
  anim(s, { trig: 'with', fx: 'wipeLeft', names: ['Close kicker'], dur: 500, delay: 400 });
  anim(s, { trig: 'after', fx: 'fadeUp', names: ['Close line'], dur: 800 });
  anim(s, { trig: 'after', fx: 'fade', names: ['Close thanks', 'Close q', 'Logo full', 'Credits'], dur: 700, delay: 300 });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  await applyTheme(OUT, THEME);
  fs.writeFileSync(OUT.replace(/\.pptx$/, '.anim.json'), JSON.stringify(ANIM, null, 1));
  console.log('written', OUT, SN, 'slides');
})();
