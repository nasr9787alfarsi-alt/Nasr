// THE DISTANCE: F-35 presentation built on the Al Daheeh documentary.
// Generator: pptxgenjs + post-processing (animations/transitions) in postprocess.py
const pptxgen = require('pptxgenjs');
const fs = require('fs');
const SCRIPT = require('./script.js');
const A = __dirname + '/assets/';
const OUT = process.argv[2] || 'deck.pptx';
const INFO = JSON.parse(fs.readFileSync(A + 'info.json'));
const PLAN = JSON.parse(fs.readFileSync(A + 'planform.json'));

const W = 13.333, H = 7.5, M = 0.6;
const F = { head: 'Georgia', mono: 'Consolas', type: 'Courier New', body: 'Segoe UI' };
const LOGO_DARKTEXT = A + 'logo_image9.png', LOGO_WHITETEXT = A + 'logo_image10.png', LOGO_AR = 886 / 4481;

const TH = {
  dusk: { bg: 'tex_dusk.jpg', ink: 'F3EFE8', mute: 'A3ACB6', acc: 'F2A541', line: '46505C', dark: true },
  paper: { bg: 'tex_paper.jpg', ink: '2B2118', mute: '6F5F4A', acc: 'B3261E', line: 'A8987C', dark: false },
  blue: { bg: 'tex_blueprint.jpg', ink: 'F4F8FC', mute: 'A9C6E2', acc: 'FF6B5B', line: '7FAAD3', dark: true },
  scope: { bg: 'tex_scope.jpg', ink: 'D9FFE8', mute: '5DB383', acc: '39FF88', line: '1E5A36', dark: true },
  studio: { bg: 'tex_studio.jpg', ink: 'EEF1F3', mute: '949DA4', acc: '39FF88', line: '3C4248', dark: true, silver: 'C9CED2' },
  visor: { bg: 'tex_visor.jpg', ink: 'E6F3FF', mute: '86A0BC', acc: 'FF4D2E', hud: '8FE9FF', line: '2A4566', dark: true },
  black: { solid: '000000', ink: 'FFFFFF', mute: '8C8C8C', acc: 'FFFFFF', line: '3A3A3A', dark: true },
  hub: { bg: 'tex_hub.jpg', ink: 'EDEBE6', mute: '9A9FA4', acc: 'F2A541', line: '565C62', dark: true },
};

// chapters / stations
const ST = [
  { key: 'smile', name: 'THE SMILE', num: '00', dist: '2011', open: 'smile', cov: 'cov_smile.jpg', th: 'dusk' },
  { key: 'duel', name: 'THE DUEL', num: '01', dist: 'METRES', open: 'duel', cov: 'cov_duel.jpg', th: 'paper' },
  { key: 'bomber', name: 'THE BOMBER', num: '02', dist: '~10 KM', open: 'doctrine', cov: 'cov_bomber.jpg', th: 'blue' },
  { key: 'radar', name: 'RADAR', num: '03', dist: 'BEYOND SIGHT', open: 'radar', cov: 'cov_radar.jpg', th: 'scope' },
  { key: 'ghost', name: 'THE GHOST', num: '04', dist: 'INVISIBLE', open: 'ghost', cov: 'cov_ghost.jpg', th: 'studio' },
  { key: 'gamer', name: 'THE GAMER', num: '05', dist: 'A SCREEN', open: 'helmet', cov: 'cov_gamer.jpg', th: 'visor' },
  { key: 'question', name: 'THE QUESTION', num: '06', dist: '?', open: 'distance', cov: 'cov_question.jpg', th: 'black' },
];
const SLIDE_NO = {}; SCRIPT.forEach((s, i) => { SLIDE_NO[s.id] = i + 1; });
const hubSlide = (k) => SLIDE_NO['hub' + k];

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.author = 'PDO';
pres.company = 'Petroleum Development Oman';
pres.title = 'The Distance: the F-35 and a century of air war';
pres.theme = { headFontFace: F.head, bodyFontFace: F.body };
pres.defineSlideMaster({ title: 'CANVAS', background: { color: '000000' }, objects: [] });

// ---------------- helpers ----------------
const ANIM = {};
let SN = 0, K = 0;
const nm = (n) => n || ('o' + (++K));
function newSlide(id, section) {
  SN++;
  if (SCRIPT[SN - 1].id !== id) throw new Error(`slide order mismatch at ${SN}: ${id} vs ${SCRIPT[SN - 1].id}`);
  if (section) pres.addSection({ title: section });
  const s = pres.addSlide({ masterName: 'CANVAS', sectionTitle: curSec(section) });
  s._no = SN; s._id = id;
  ANIM[SN] = { steps: [], transition: 'fade' };
  s.addNotes(SCRIPT[SN - 1].text.replace(/\[CLICK\]/g, '▶ CLICK'));
  return s;
}
let _sec = null; function curSec(x) { if (x) _sec = x; return _sec; }
const anim = (s, st) => ANIM[s._no].steps.push(st);
const trans = (s, t) => { ANIM[s._no].transition = t; };
function T(s, text, o, name) {
  if (name === 'Title' && !o.align) o = Object.assign({ align: 'left' }, o);
  s.addText(text, Object.assign({ isTextBox: true, fontFace: F.body, color: s._th ? s._th.ink : 'FFFFFF', margin: 0, valign: 'top', fit: 'none' }, o, { objectName: nm(name) }));
}
const shp = (s, type, o, name) => s.addShape(type, Object.assign({ line: { type: 'none' } }, o, { objectName: nm(name) }));
const rect = (s, o, n) => shp(s, pres.ShapeType.rect, o, n);
const oval = (s, o, n) => shp(s, pres.ShapeType.ellipse, o, n);
function line(s, x1, y1, x2, y2, o, name) {
  s.addShape(pres.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001), flipH: x2 < x1, flipV: y2 < y1, line: Object.assign({ color: 'FFFFFF', width: 0.75 }, o), objectName: nm(name) });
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
const ar = (key) => INFO[key][1] / INFO[key][0];        // height / width
function pic(s, key, x, y, w, o = {}, name) { img(s, key + (key.startsWith('r_') ? '.png' : '.jpg'), Object.assign({ x, y, w, h: w * ar(key) }, o), name); return w * ar(key); }
function logo(s, x, y, w, white, name) {
  s.addImage({ path: white ? LOGO_WHITETEXT : LOGO_DARKTEXT, x, y, w, h: w * LOGO_AR, altText: 'Petroleum Development Oman logo', objectName: nm(name) });
}
function background(s, th, file) {
  s._th = th;
  if (file || th.bg) img(s, file || th.bg, { x: 0, y: 0, w: W, h: H, altText: '' }, 'bg');
  else rect(s, { x: 0, y: 0, w: W, h: H, fill: { color: th.solid } }, 'bg');
}
// jet silhouette (top view) from the render's own outline. dir: 'right' (nose right) or 'up'
function jet(s, cx, cy, len, dir, o, name) {
  const asp = PLAN.aspect, span = len * asp;
  const pts = PLAN.outline.map(([u, v]) => dir === 'up' ? [cx - span / 2 + u * span, cy - len / 2 + v * len] : [cx + len / 2 - v * len, cy - span / 2 + u * span]);
  poly(s, pts, o, name);
}
// standard header
function header(s, kick, title, tag, o = {}) {
  const th = s._th;
  T(s, kick, { x: M, y: 0.42, w: 7, h: 0.25, fontFace: F.mono, fontSize: 10.5, charSpacing: 3, color: th.acc, bold: true }, 'Kicker');
  T(s, title, Object.assign({ x: M, y: 0.72, w: 8.3, h: 0.85, fontFace: F.head, fontSize: 38, color: th.ink }, o), 'Title');
  if (tag) {
    T(s, [{ text: 'DISTANCE  ', options: { color: th.mute } }, { text: tag, options: { color: th.acc, bold: true } }],
      { x: 10.25, y: 7.1, w: 2.63, h: 0.22, fontFace: F.mono, fontSize: 9, charSpacing: 2, align: 'right' }, 'DistTag');
    line(s, 11.7, 7.37, 12.88, 7.37, { color: th.acc, width: 1 }, 'DistTagRule');
  }
}
// persistent frame bar: map link, distance scale with jet marker, logo
// main-slide logo: large, top right, same place on every slide between the opening and the closing
const LOGO_TOP = { w: 3.6, x: W - 0.6 - 3.6, y: 0.3 };
const FB_X = (i) => 3.55 + i * 1.08;
function frameBar(s, station, linkHub) {
  const th = s._th;
  line(s, 0.45, 7.0, 12.88, 7.0, { color: th.line, width: 0.5 }, 'fb_rule');
  T(s, '◂ THE DISTANCE · MAP', { x: 0.45, y: 7.12, w: 2.4, h: 0.24, fontFace: F.mono, fontSize: 8, charSpacing: 2, color: th.mute, hyperlink: { slide: linkHub, tooltip: 'Back to the mission map' } }, 'fb_map');
  line(s, FB_X(0) - 0.25, 7.27, FB_X(6) + 0.25, 7.27, { color: th.line, width: 0.75 }, 'fb_scale');
  ST.forEach((c, i) => {
    line(s, FB_X(i), 7.24, FB_X(i), 7.30, { color: i <= station ? th.mute : th.line, width: 0.75 }, 'fb_t' + i);
    T(s, c.key === 'question' ? '?' : c.key.toUpperCase(), { x: FB_X(i) - 0.5, y: 7.31, w: 1.0, h: 0.15, fontFace: F.mono, fontSize: 6, charSpacing: 1, align: 'center', color: i === station ? th.acc : th.mute, bold: i === station }, 'fb_l' + i);
  });
  jet(s, FB_X(station), 7.13, 0.34, 'right', { fill: { color: th.acc } }, '!!marker');
  logo(s, LOGO_TOP.x, LOGO_TOP.y, LOGO_TOP.w, th.dark, 'fb_logo');
}
function credit(s, text) { T(s, text, { x: M, y: 6.66, w: 12.1, h: 0.3, valign: 'bottom', fontFace: F.mono, fontSize: 6, color: s._th.mute }, 'Credit'); }
// stacked counter: values[] in identical boxes; returns step list
function counter(s, values, o, prefix) {
  values.forEach((v, i) => T(s, String(v), o, prefix + i));
  return (trig, step = 110) => {
    const steps = [{ trig, fx: 'appear', names: [prefix + 0] }];
    for (let i = 1; i < values.length; i++) {
      steps.push({ trig: 'with', fx: 'vanish', names: [prefix + (i - 1)], delay: i * step });
      steps.push({ trig: 'with', fx: 'appear', names: [prefix + i], delay: i * step });
    }
    return steps;
  };
}
const steps = (s, arr) => arr.forEach(st => anim(s, st));
// photo print with typed caption
function print(s, key, x, y, w, rot, name, cap, capO = {}) {
  const h = pic(s, key, x, y, w, { rotate: rot || 0, shadow: { type: 'outer', color: '000000', opacity: 0.35, blur: 6, offset: 3, angle: 60 } }, name);
  if (cap) T(s, cap, Object.assign({ x, y: y + h + 0.16, w, h: 0.62, fontFace: F.type, fontSize: 10.5, color: s._th.ink }, capO), name + 'Cap');
  return h;
}
function stamp(s, text, x, y, w, h, rot, name, color) {
  const c = color || s._th.acc;
  T(s, text, { x, y, w, h, fontFace: F.mono, fontSize: 15, bold: true, charSpacing: 4, color: c, align: 'center', valign: 'middle', rotate: rot, line: { color: c, width: 2.25 } }, name);
}
function missileIcon(s, x, y, solid, color, name) {
  shp(s, pres.ShapeType.roundRect, { x, y, w: 0.075, h: 0.34, rectRadius: 0.035, fill: solid ? { color } : { color, transparency: 100 }, line: { color, width: 0.75 } }, name);
}

// =====================================================================
// 1 · COLD OPEN
// =====================================================================
{
  const s = newSlide('open', 'Opening');
  const th = TH.scope; background(s, th);
  trans(s, 'fadeBlack');
  const cx = 8.85, cy = 3.5, R = 3.25;
  [0.8, 1.6, 2.4, 3.25].forEach((r, i) => oval(s, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, line: { color: th.line, width: i === 3 ? 1.25 : 0.75 } }, 'Ring' + i));
  line(s, cx - R, cy, cx + R, cy, { color: th.line, width: 0.5 }, 'CrossH');
  line(s, cx, cy - R, cx, cy + R, { color: th.line, width: 0.5 }, 'CrossV');
  [['000', cx - 0.3, cy - R - 0.3], ['090', cx + R + 0.05, cy - 0.1], ['180', cx - 0.3, cy + R + 0.04], ['270', cx - R - 0.5, cy - 0.1]].forEach(([t, x, y], i) =>
    T(s, t, { x, y, w: 0.6, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.mute, align: i === 3 ? 'right' : (i === 1 ? 'left' : 'center') }, 'Brg' + i));
  shp(s, pres.ShapeType.pie, { x: cx - R, y: cy - R, w: 2 * R, h: 2 * R, angleRange: [270, 320], fill: { color: th.acc, transparency: 80 } }, 'Sweep');
  T(s, 'SEARCHING…', { x: M, y: 0.5, w: 3, h: 0.25, fontFace: F.mono, fontSize: 10, charSpacing: 3, color: th.mute }, 'Status0');
  T(s, 'CONTACT · 1', { x: M, y: 0.8, w: 3, h: 0.25, fontFace: F.mono, fontSize: 10, charSpacing: 3, color: th.acc, bold: true }, 'Status1');
  // blip, then facets assemble into the F-35 (outline taken from the 3D render)
  const len = 4.6, span = len * PLAN.aspect, x0 = cx - span / 2, y0 = cy - len / 2;
  oval(s, { x: cx - 0.07, y: cy - 0.07, w: 0.14, h: 0.14, fill: { color: th.acc } }, 'Blip');
  oval(s, { x: cx - 0.3, y: cy - 0.3, w: 0.6, h: 0.6, line: { color: th.acc, width: 1 } }, 'BlipRing');
  const pal = ['0F3D25', '16532F', '1E6E3E', '0B2C1B', '2A8A50', '134A2B'];
  const facetNames = [];
  PLAN.tris.forEach((t, i) => {
    const pts = t.map(([u, v]) => [x0 + u * span, y0 + v * len]);
    const shade = pal[(i * 7 + Math.floor(i / 4)) % pal.length];
    poly(s, pts, { fill: { color: shade }, line: { color: '39FF88', width: 0.35, transparency: 55 } }, 'Fc' + i);
    facetNames.push('Fc' + i);
  });
  img(s, 'r_plan.png', { x: x0, y: y0, w: span, h: len, altText: 'F-35, 3D render seen from above' }, 'JetRender');
  jet(s, cx, cy, len, 'up', { line: { color: th.acc, width: 0.75 }, fill: { color: th.acc, transparency: 100 } }, '!!marker');
  T(s, 'THE', { x: M, y: 2.05, w: 5, h: 0.6, fontFace: F.head, fontSize: 30, color: th.mute, charSpacing: 8 }, 'T1');
  T(s, 'DISTANCE', { x: M - 0.04, y: 2.6, w: 5.6, h: 1.0, fontFace: F.head, fontSize: 64, color: 'FFFFFF', charSpacing: 2 }, 'Title');
  T(s, 'The F-35 and a century of air war', { x: M, y: 3.72, w: 5, h: 0.4, fontFace: F.body, fontSize: 17, color: 'D9FFE8' }, 'Sub');
  T(s, 'AFTER THE AL DAHEEH DOCUMENTARY (ARABIC)', { x: M, y: 4.2, w: 5, h: 0.25, fontFace: F.mono, fontSize: 9, charSpacing: 2, color: th.mute }, 'Src');
  logo(s, M, 5.6, 5.2, true, 'Logo');
  steps(s, [
    { trig: 'auto', fx: 'spinLoop', names: ['Sweep'], dur: 3600 },
    { trig: 'with', fx: 'fade', names: ['Status0'], dur: 300 },
    { trig: 'with', fx: 'zoom', names: ['Blip'], dur: 250, delay: 2600 },
    { trig: 'with', fx: 'zoom', names: ['BlipRing'], dur: 500, delay: 2600 },
    { trig: 'with', fx: 'fadeOut', names: ['BlipRing'], dur: 400, delay: 3150 },
    { trig: 'with', fx: 'appear', names: ['Status1'], delay: 2600 },
  ]);
  facetNames.forEach((f, i) => anim(s, { trig: i ? 'with' : 'after', fx: 'zoom', names: [f], dur: 350, delay: 400 + i * 32 }));
  steps(s, [
    { trig: 'with', fx: 'fadeOut', names: ['Blip'], dur: 300, delay: 400 },
    { trig: 'after', fx: 'fade', names: ['JetRender'], dur: 1400, delay: 200 },
    { trig: 'with', fx: 'fade', names: ['!!marker'], dur: 800, delay: 900 },
    { trig: 'after', fx: 'wipeRight', names: ['T1', 'Title'], dur: 900 },
    { trig: 'after', fx: 'fade', names: ['Sub', 'Src'], dur: 600 },
    { trig: 'after', fx: 'fade', names: ['Logo'], dur: 900, delay: 200 },
  ]);
}

// =====================================================================
// HUB (mission map), 7 instances
// =====================================================================
const CW = 1.62, CH = CW * 9 / 16, CG = 0.17, CX0 = (W - (7 * CW + 6 * CG)) / 2, CY = 2.15;
const cardX = (i) => CX0 + i * (CW + CG);
const AXY = 4.72;
function hub(k) {
  const sec = k === 0 ? null : (k === 0 ? null : ['', 'Ch 1 · The Duel', 'Ch 2 · The Bomber', 'Ch 3 · Radar', 'Ch 4 · The Ghost', 'Ch 5 · The Gamer', 'Ch 6 · The Question'][k]);
  const s = newSlide('hub' + k, k === 0 ? null : sec);
  const th = TH.hub; background(s, th);
  trans(s, 'morph');
  T(s, 'MISSION MAP', { x: M, y: 0.42, w: 5, h: 0.25, fontFace: F.mono, fontSize: 10.5, charSpacing: 3, color: th.acc, bold: true }, 'Kicker');
  T(s, 'The Distance', { x: M, y: 0.72, w: 8, h: 0.85, fontFace: F.head, fontSize: 38, color: th.ink }, 'Title');
  T(s, 'How far is the one who strikes from the one who is struck?', { x: M, y: 1.45, w: 9, h: 0.35, fontFace: F.body, fontSize: 15, color: th.mute }, 'Lead');
  ST.forEach((c, i) => {
    const x = cardX(i);
    img(s, c.cov, { x, y: CY, w: CW, h: CH, altText: `Chapter card: ${c.name}`, hyperlink: { slide: SLIDE_NO[c.open], tooltip: `Go to ${c.name}` } }, '!!z_' + c.key);
    rect(s, { x, y: CY, w: CW, h: CH, line: { color: th.line, width: 0.75 }, fill: { color: '000000', transparency: i === k ? 100 : (i < k ? 55 : 35) } }, 'cardDim' + i);
    T(s, c.num, { x, y: CY + CH + 0.14, w: 0.5, h: 0.22, fontFace: F.mono, fontSize: 9, bold: true, color: i === k ? th.acc : th.mute }, 'cNum' + i);
    T(s, c.name, { x, y: CY + CH + 0.36, w: CW + 0.1, h: 0.3, fontFace: F.head, fontSize: 13, color: i === k ? 'FFFFFF' : th.ink }, 'cName' + i);
    T(s, c.dist, { x, y: CY + CH + 0.68, w: CW, h: 0.2, fontFace: F.mono, fontSize: 8, charSpacing: 1, color: th.mute }, 'cDist' + i);
    line(s, x + CW / 2, AXY - 0.07, x + CW / 2, AXY + 0.07, { color: i <= k ? th.ink : th.line, width: 1 }, 'axT' + i);
  });
  rect(s, { x: cardX(k) - 0.06, y: CY - 0.06, w: CW + 0.12, h: CH + 0.12, line: { color: th.acc, width: 2.25 } }, '!!sel');
  line(s, CX0, AXY, cardX(6) + CW, AXY, { color: th.line, width: 1 }, 'Axis');
  line(s, CX0, AXY, cardX(k) + CW / 2, AXY, { color: th.acc, width: 2.25 }, '!!progress');
  T(s, 'DISTANCE BETWEEN ATTACKER AND TARGET  ▸', { x: cardX(6) + CW - 5, y: AXY + 0.14, w: 5, h: 0.2, fontFace: F.mono, fontSize: 8, charSpacing: 2, color: th.mute, align: 'right' }, 'AxLab');
  jet(s, cardX(k) + CW / 2, AXY - 0.33, 0.6, 'right', { fill: { color: th.acc } }, '!!marker');
  const c = ST[k];
  T(s, k === 0 ? 'START HERE' : 'NEXT STOP', { x: M, y: 5.35, w: 4, h: 0.22, fontFace: F.mono, fontSize: 9, charSpacing: 3, color: th.mute }, 'NextK');
  T(s, [{ text: c.num + '  ', options: { color: th.acc } }, { text: c.name.replace('THE ', 'The ').replace('SMILE', 'Smile').replace('DUEL', 'Duel').replace('BOMBER', 'Bomber').replace('RADAR', 'Radar').replace('GHOST', 'Ghost').replace('GAMER', 'Gamer').replace('QUESTION', 'Question') }],
    { x: M, y: 5.6, w: 8, h: 0.6, fontFace: F.head, fontSize: 28, color: 'FFFFFF' }, 'NextName');
  T(s, 'Click a card to jump to a chapter  ·  click anywhere else to continue', { x: M, y: 6.3, w: 7, h: 0.2, fontFace: F.mono, fontSize: 7.5, color: th.mute }, 'Hint');
  logo(s, LOGO_TOP.x, LOGO_TOP.y, LOGO_TOP.w, true, 'fb_logo');
  anim(s, { trig: 'auto', fx: 'fadeUp', names: ['NextK', 'NextName'], dur: 500, delay: 300 });
  return s;
}

// =====================================================================
// chapter opener: the hub card (same image, same name) fills the slide = Morph zoom
// =====================================================================
function opener(id, k, section) {
  const s = newSlide(id, section);
  const c = ST[k], th = TH[c.th];
  s._th = th;
  img(s, c.cov, { x: 0, y: 0, w: W, h: H, altText: '' }, '!!z_' + c.key);
  trans(s, 'morph');
  return s;
}
function chapterSlide(id, k) {
  const s = newSlide(id);
  background(s, TH[ST[k].th]);
  return s;
}

hub(0);

// =====================================================================
// PROLOGUE · THE SMILE
// =====================================================================
{
  const s = opener('smile', 0, 'Prologue · The Smile');
  const th = s._th;
  header(s, 'PROLOGUE · JULY 2011', 'The smile', null, { w: 5 });
  const ax = 0.85, bx = 4.55, ry = 2.2;
  oval(s, { x: ax - 0.08, y: ry - 0.08, w: 0.16, h: 0.16, fill: { color: th.acc } }, 'DotA');
  oval(s, { x: bx - 0.08, y: ry - 0.08, w: 0.16, h: 0.16, line: { color: th.acc, width: 1.5 } }, 'DotB');
  line(s, ax + 0.12, ry, bx - 0.12, ry, { color: th.acc, width: 1, dashType: 'dash' }, 'Route');
  jet(s, ax + 0.1, ry, 0.36, 'right', { fill: { color: 'FFFFFF' } }, 'RouteJet');
  T(s, 'TEXAS\nLockheed Martin hangar', { x: ax - 0.25, y: ry + 0.18, w: 2.0, h: 0.5, fontFace: F.mono, fontSize: 8.5, color: th.mute }, 'LabA');
  T(s, 'FLORIDA\nair base', { x: bx - 0.5, y: ry + 0.18, w: 1.4, h: 0.5, fontFace: F.mono, fontSize: 8.5, color: th.mute, align: 'left' }, 'LabB');
  T(s, 'A nervous pilot · billions of dollars in sales at stake', { x: ax - 0.25, y: ry + 0.78, w: 5, h: 0.3, fontFace: F.body, fontSize: 13, color: th.ink }, 'Stake');
  line(s, M, 3.62, M + 0.05, 3.62, { color: th.acc, width: 0.1 }, 'QTick');
  rect(s, { x: M, y: 3.6, w: 0.05, h: 1.55, fill: { color: th.acc } }, 'QBar');
  T(s, '“I’ve never seen a pilot come back from his first sortie without a huge smile on his face.”', { x: M + 0.25, y: 3.55, w: 5.2, h: 1.1, fontFace: F.head, fontSize: 19, italic: true, color: 'FFFFFF' }, 'Quote');
  T(s, '“…programs like this only come around every 30 years or so.”', { x: M + 0.25, y: 4.68, w: 5.2, h: 0.3, fontFace: F.head, fontSize: 13, italic: true, color: th.mute }, 'Quote2');
  T(s, 'RENBARGER, QUOTED BY THE US AIR FORCE (EGLIN AFB) · AS SHOWN IN THE VIDEO', { x: M + 0.25, y: 5.0, w: 5.4, h: 0.2, fontFace: F.mono, fontSize: 7, color: th.mute }, 'QSrc');
  T(s, 'Why was he smiling?', { x: M, y: 5.75, w: 6, h: 0.6, fontFace: F.head, fontSize: 28, color: th.acc }, 'Why');
  credit(s, '3D model: “F-35B Lightning II” by shangus930 (Sketchfab, via Objaverse), CC BY-SA; renders adapted for this deck.');
  frameBar(s, 0, hubSlide(1));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title'], dur: 600, delay: 400 },
    { trig: 'after', fx: 'fade', names: ['DotA', 'LabA'], dur: 300 },
    { trig: 'after', fx: 'wipeRight', names: ['Route'], dur: 1500 },
    { trig: 'with', fx: { path: [[3.45, 0]] }, names: ['RouteJet'], dur: 1500 },
    { trig: 'after', fx: 'fade', names: ['DotB', 'LabB', 'Stake'], dur: 400 },
    { trig: 'after', fx: 'fade', names: ['QTick', 'QBar', 'Quote', 'Quote2', 'QSrc'], dur: 800, delay: 1500 },
    { trig: 'after', fx: 'fadeUp', names: ['Why'], dur: 700, delay: 2500 },
  ]);
}

// =====================================================================
// CHAPTER 1 · THE DUEL (archive)
// =====================================================================
hub(1);
{
  const s = opener('duel', 1, null);
  const th = s._th;
  header(s, 'CHAPTER 1 · THE DUEL', 'The duel', 'METRES');
  // the Wright print is part of the cover image (0.55, 1.75, w 3.9, rotated 2.5°)
  T(s, '17 DEC 1903 — The Wright brothers fly.\n1907 — the US Army gets a division for “air machines”.', { x: 0.7, y: 4.62, w: 3.8, h: 0.75, fontFace: F.type, fontSize: 10.5, color: th.ink }, 'WrCap');
  const th1 = print(s, 'p_taube', 4.85, 1.95, 3.55, -2, 'Taube');
  print(s, 'p_gavotti', 7.95, 1.55, 1.05, 4, 'Gav');
  T(s, '1911 · LIBYA — Giulio Gavotti, in an Etrich Taube: four small bombs, dropped by hand.', { x: 4.9, y: 4.25, w: 3.2, h: 0.75, fontFace: F.type, fontSize: 10.5, color: th.ink }, 'TaCap');
  [0, 1, 2, 3].forEach(i => shp(s, pres.ShapeType.ellipse, { x: 8.32 + i * 0.17, y: 3.05, w: 0.09, h: 0.2, fill: { color: th.ink } }, 'Bomb' + i));
  T(s, '× 4 · BY HAND', { x: 8.2, y: 4.25, w: 1.3, h: 0.25, fontFace: F.mono, fontSize: 9, bold: true, color: th.acc }, 'BombLab');
  print(s, 'p_wwi', 9.6, 1.95, 3.15, 2, 'Wwi');
  T(s, '1914–18 — Aircraft bomb, support troops and fight each other: dogfights.', { x: 9.6, y: 4.0, w: 3.15, h: 0.75, fontFace: F.type, fontSize: 10.5, color: th.ink }, 'WwCap');
  stamp(s, 'KNIGHTS OF THE SKY', 0.75, 5.62, 4.1, 0.62, -3, 'Stamp');
  rect(s, { x: 5.35, y: 5.32, w: 7.35, h: 1.2, fill: { color: 'FBF6EA' }, line: { color: th.line, width: 0.5 }, rotate: -0.6, shadow: { type: 'outer', color: '000000', opacity: 0.18, blur: 4, offset: 2, angle: 60 } }, 'Note');
  T(s, [{ text: 'FIELD NOTE  ', options: { bold: true, color: th.acc } }, { text: 'A German pilot lands beside the British pilot he has just shot down, and they share a coffee.' }],
    { x: 5.6, y: 5.48, w: 6.9, h: 0.6, fontFace: F.type, fontSize: 12, color: th.ink, rotate: -0.6 }, 'NoteT');
  T(s, 'An anecdote told in the documentary.', { x: 5.6, y: 6.12, w: 6.9, h: 0.22, fontFace: F.type, fontSize: 8.5, color: th.mute, rotate: -0.6 }, 'NoteS');
  credit(s, 'Photos: Wright brothers 1903 (public domain) · Etrich Taube replica, Noop1958, CC BY-SA 3.0 · Giulio Gavotti (public domain) · First World War aircraft, Imperial War Museums (public domain). Via Wikimedia Commons.');
  frameBar(s, 1, hubSlide(2));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['WrCap'], dur: 500 },
    { trig: 'after', fx: 'fadeUp', names: ['Taube'], dur: 600, delay: 700 },
    { trig: 'after', fx: 'fadeUp', names: ['Gav', 'TaCap'], dur: 500 },
    { trig: 'after', fx: 'appear', names: ['Bomb0', 'Bomb1', 'Bomb2', 'Bomb3'] },
    ...[0, 1, 2, 3].map(i => ({ trig: 'with', fx: { path: [[0, 0.85]] }, names: ['Bomb' + i], dur: 700, delay: i * 180 })),
    { trig: 'after', fx: 'fade', names: ['BombLab'], dur: 300 },
    { trig: 'after', fx: 'fadeUp', names: ['Wwi', 'WwCap'], dur: 600, delay: 800 },
    { trig: 'after', fx: 'zoom', names: ['Stamp'], dur: 350, delay: 600 },
    { trig: 'after', fx: 'fadeUp', names: ['Note', 'NoteT', 'NoteS'], dur: 600, delay: 600 },
  ]);
}
{
  const s = chapterSlide('evolution', 1);
  const th = s._th;
  header(s, 'CHAPTER 1 · THE DUEL', 'Faster. Tighter. Braver.', 'METRES');
  const caps = [
    ['p_spitfire', 0.65, -1.4, 'SPITFIRE · UK — powerful engine, elliptical wings, beautiful turns.'],
    ['p_zero', 4.85, 1.2, 'ZERO · JAPAN — light, near-impossible turns, long endurance.'],
    ['p_phantom', 9.05, -1.0, 'F-4 PHANTOM II · USA — Mach 2.2.'],
  ];
  caps.forEach(([k, x, r, cap], i) => {
    const w = 3.6, h = w * ar(k), hh = Math.min(h, 2.2), ww = hh / ar(k);
    pic(s, k, x + (w - ww) / 2, 1.75 + (2.2 - hh), ww, { rotate: r, shadow: { type: 'outer', color: '000000', opacity: 0.3, blur: 6, offset: 3, angle: 60 } }, 'Pr' + i);
    T(s, cap, { x, y: 4.1, w, h: 0.55, fontFace: F.type, fontSize: 10.5, color: th.ink }, 'PrCap' + i);
  });
  rect(s, { x: M, y: 4.82, w: W - 2 * M, h: 1.88, fill: { color: '2B2118' } }, 'Band');
  pic(s, 'p_mig21', 0.78, 4.98, 2.95, {}, 'Mig');
  T(s, '14 OCTOBER 1973 · MANSOURA & TANTA', { x: 3.98, y: 5.0, w: 6, h: 0.25, fontFace: F.mono, fontSize: 11, bold: true, charSpacing: 2, color: 'F2C46B' }, 'MaHead');
  T(s, 'About 120 Israeli aircraft attack. Egypt’s MiG-21s are weaker than the Phantom, but the pilots’ skill makes the difference.', { x: 3.98, y: 5.33, w: 5.9, h: 0.72, fontFace: F.body, fontSize: 13, color: 'F4ECDC' }, 'MaBody');
  T(s, 'EGYPT’S ACCOUNT, AS PRESENTED IN THE DOCUMENTARY, WHICH CALLS IT THE LONGEST AIR BATTLE IN HISTORY; IT ENDS WITH THE ATTACKERS WITHDRAWING.', { x: 3.98, y: 6.1, w: 5.9, h: 0.45, fontFace: F.mono, fontSize: 7.5, color: 'B8A88C' }, 'MaSrc');
  T(s, '53', { x: 10.0, y: 4.98, w: 2.1, h: 1.1, fontFace: F.head, fontSize: 64, color: 'F4ECDC', align: 'right' }, 'Min');
  T(s, 'MINUTES', { x: 10.0, y: 6.12, w: 2.1, h: 0.25, fontFace: F.mono, fontSize: 10, charSpacing: 3, color: 'F2C46B', align: 'right' }, 'MinLab');
  credit(s, 'Photos: Spitfire, Imperial War Museums CH12752 (public domain) · A6M Zero, Wikimedia Commons, CC BY-SA 3.0 · F-4 Phantom II, US Air Force (public domain) · Egyptian MiG-21, US DoD (public domain).');
  frameBar(s, 1, hubSlide(2));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500 },
    { trig: 'click', fx: 'flyRight', names: ['Pr0'], dur: 700 }, { trig: 'with', fx: 'fade', names: ['PrCap0'], dur: 500, delay: 400 },
    { trig: 'click', fx: 'flyRight', names: ['Pr1'], dur: 700 }, { trig: 'with', fx: 'fade', names: ['PrCap1'], dur: 500, delay: 400 },
    { trig: 'click', fx: 'flyRight', names: ['Pr2'], dur: 700 }, { trig: 'with', fx: 'fade', names: ['PrCap2'], dur: 500, delay: 400 },
    { trig: 'after', fx: 'wipeRight', names: ['Band'], dur: 600, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['Mig', 'MaHead', 'MaBody', 'MaSrc', 'MinLab'], dur: 500 },
    { trig: 'with', fx: 'zoom', names: ['Min'], dur: 600, delay: 300 },
  ]);
}
{
  const s = chapterSlide('paradox', 1);
  const th = s._th;
  header(s, 'CHAPTER 1 · THE PARADOX', 'On paper, it should lose', 'METRES');
  pic(s, 'r_side', 0.45, 2.35, 4.65, {}, 'Side');
  T(s, 'F-35', { x: 0.6, y: 3.65, w: 2, h: 0.4, fontFace: F.head, fontSize: 22, color: th.ink }, 'SideLab');
  T(s, 'Judged by the old rules: speed, agility, firepower.', { x: 0.6, y: 4.1, w: 4.3, h: 0.6, fontFace: F.body, fontSize: 13, color: th.mute }, 'SideSub');
  stamp(s, 'SO WHY BUY IT?', 0.75, 5.2, 3.9, 0.7, -4, 'Why');
  const RX = 5.55, CX = 7.05, BW = 5.0, rows = [1.72, 2.97, 4.22, 5.47];
  rows.forEach((y, i) => { line(s, RX, y - 0.1, 12.75, y - 0.1, { color: th.line, width: 0.5 }, 'RowRule' + i); });
  ['SPEED', 'TURNING', 'WEAPONS', 'COST'].forEach((t, i) => T(s, t, { x: RX, y: rows[i], w: 1.4, h: 0.25, fontFace: F.mono, fontSize: 10, bold: true, charSpacing: 2, color: th.acc }, 'RowL' + i));
  // speed
  let y = rows[0];
  rect(s, { x: CX, y: y + 0.05, w: BW, h: 0.2, fill: { color: th.ink } }, 'SpA');
  T(s, 'F-4 PHANTOM · MACH 2.2', { x: CX, y: y + 0.28, w: 3, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.ink }, 'SpAL');
  rect(s, { x: CX, y: y + 0.55, w: BW / 1.5, h: 0.2, fill: { color: th.acc } }, 'SpB');
  T(s, 'F-35 · ABOUT 1.5× SLOWER, SAYS THE DOCUMENTARY', { x: CX, y: y + 0.78, w: 5.2, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.ink }, 'SpBL');
  // turning: wing loading
  y = rows[1];
  [['RAFALE', 300], ['SU-35', 400], ['F-35', 500]].forEach(([n, v], i) => {
    rect(s, { x: CX + 0.75, y: y + 0.04 + i * 0.27, w: BW * 0.82 * v / 500, h: 0.16, fill: { color: i === 2 ? th.acc : th.ink } }, 'Wl' + i);
    T(s, n, { x: CX, y: y + 0.02 + i * 0.27, w: 0.7, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.ink }, 'WlN' + i);
    T(s, (i === 2 ? '~' : '') + v, { x: CX + 0.8 + BW * 0.82 * v / 500, y: y + 0.02 + i * 0.27, w: 0.6, h: 0.2, fontFace: F.mono, fontSize: 8, bold: true, color: th.ink }, 'WlV' + i);
  });
  T(s, 'WING LOADING, KG/M² (APPROX., AS SHOWN IN THE VIDEO) · LOWER = MORE AGILE', { x: CX, y: y + 0.86, w: 5.7, h: 0.2, fontFace: F.mono, fontSize: 7, color: th.mute }, 'WlNote');
  // weapons pictograms
  y = rows[2];
  T(s, 'F-35', { x: CX, y: y + 0.07, w: 0.7, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.ink }, 'WpA');
  for (let i = 0; i < 10; i++) missileIcon(s, CX + 0.78 + i * 0.15, y, i < 4, i < 4 ? th.acc : th.ink, 'MA' + i);
  T(s, '4 INSIDE · UP TO 10 · 25 MM GUN', { x: CX + 2.4, y: y + 0.07, w: 3.4, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.ink }, 'WpAL');
  T(s, 'RUSSIAN', { x: CX, y: y + 0.55, w: 0.75, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.ink }, 'WpB');
  for (let i = 0; i < 14; i++) missileIcon(s, CX + 0.78 + i * 0.15, y + 0.48, i < 10, th.ink, 'MB' + i);
  T(s, '10–14 · 30 MM GUN', { x: CX + 3.0, y: y + 0.55, w: 2.8, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.ink }, 'WpBL');
  // cost
  y = rows[3];
  T(s, '$1 trillion', { x: CX, y: y - 0.06, w: 3.2, h: 0.6, fontFace: F.head, fontSize: 30, color: th.ink }, 'Cost');
  T(s, 'POSSIBLE OPERATING COSTS · BLOOMBERG, 21 APRIL 2011 (HEADLINE SHOWN IN THE VIDEO)', { x: CX, y: y + 0.58, w: 5.7, h: 0.2, fontFace: F.mono, fontSize: 7, color: th.mute }, 'CostSrc');
  T(s, 'Yet most NATO countries are buying it.', { x: CX + 3.2, y: y + 0.08, w: 2.6, h: 0.5, fontFace: F.body, fontSize: 12, italic: true, color: th.ink }, 'Nato');
  frameBar(s, 1, hubSlide(2));
  const g = (p, n) => Array.from({ length: n }, (_, i) => p + i);
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500 },
    { trig: 'with', fx: 'fadeRight', names: ['Side'], dur: 900, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['SideLab', 'SideSub', 'RowRule0', 'RowRule1', 'RowRule2', 'RowRule3', 'RowL0', 'RowL1', 'RowL2', 'RowL3'], dur: 500 },
    { trig: 'click', fx: 'wipeRight', names: ['SpA'], dur: 700 }, { trig: 'with', fx: 'fade', names: ['SpAL'], dur: 300 },
    { trig: 'after', fx: 'wipeRight', names: ['SpB'], dur: 500 }, { trig: 'with', fx: 'fade', names: ['SpBL'], dur: 300 },
    { trig: 'click', fx: 'fade', names: ['WlN0', 'WlN1', 'WlN2', 'WlNote'], dur: 300 },
    { trig: 'with', fx: 'wipeRight', names: ['Wl0', 'Wl1', 'Wl2'], dur: 800 },
    { trig: 'after', fx: 'fade', names: ['WlV0', 'WlV1', 'WlV2'], dur: 300 },
    { trig: 'click', fx: 'fade', names: ['WpA', 'WpB', 'WpAL', 'WpBL'], dur: 300 },
    ...g('MA', 10).map((n, i) => ({ trig: 'with', fx: 'zoom', names: [n], dur: 200, delay: 100 + i * 50 })),
    ...g('MB', 14).map((n, i) => ({ trig: 'with', fx: 'zoom', names: [n], dur: 200, delay: 100 + i * 50 })),
    { trig: 'click', fx: 'fadeUp', names: ['Cost', 'CostSrc'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Nato'], dur: 500, delay: 1500 },
    { trig: 'after', fx: 'zoom', names: ['Why'], dur: 350, delay: 1500 },
  ]);
}

// =====================================================================
// CHAPTER 2 · THE BOMBER (planning room / blueprint)
// =====================================================================
hub(2);
{
  const s = opener('doctrine', 2, null);
  const th = s._th;
  header(s, 'CHAPTER 2 · THE BOMBER', 'Break the morale', '~10 KM');
  // Douhet print is part of the cover image (0.6, 1.85, w 2.25)
  T(s, 'GIULIO DOUHET', { x: 3.05, y: 1.9, w: 1.7, h: 0.25, fontFace: F.mono, fontSize: 9, bold: true, charSpacing: 2, color: th.acc }, 'DName');
  T(s, 'The Command of the Air', { x: 3.05, y: 2.2, w: 1.7, h: 0.75, fontFace: F.head, fontSize: 14, italic: true, color: th.ink }, 'DBook');
  T(s, '“…forcing an enemy nation to capitulate by means of a bombing campaign directed against the morale of its population.”', { x: 0.6, y: 4.95, w: 4.05, h: 1.0, fontFace: F.head, fontSize: 12, italic: true, color: th.ink }, 'DQuote');
  T(s, 'QUOTATION AS SHOWN ON SCREEN IN THE VIDEO', { x: 0.6, y: 6.0, w: 4, h: 0.2, fontFace: F.mono, fontSize: 6.5, color: th.mute }, 'DQSrc');
  line(s, 4.95, 1.75, 4.95, 6.55, { color: th.line, width: 0.75, dashType: 'dash' }, 'Div');
  T(s, 'BOMBS DROPPED · TONNES, AS STATED IN THE VIDEO', { x: 5.25, y: 1.72, w: 7.4, h: 0.22, fontFace: F.mono, fontSize: 8.5, charSpacing: 2, color: th.mute }, 'ChTitle');
  // Guernica row
  print(s, 'p_guernica', 5.25, 2.1, 1.85, 0, 'Gu');
  T(s, 'GUERNICA · 1937', { x: 7.35, y: 2.1, w: 4, h: 0.3, fontFace: F.mono, fontSize: 11, bold: true, charSpacing: 2, color: th.ink }, 'GuH');
  T(s, '~30 Italian and Nazi aircraft · ~70% of the buildings destroyed', { x: 7.35, y: 2.42, w: 5.3, h: 0.3, fontFace: F.body, fontSize: 12, color: th.ink }, 'GuB');
  const SCALE = 5.3 / 3900;
  rect(s, { x: 7.35, y: 2.98, w: Math.max(40 * SCALE, 0.04), h: 0.32, fill: { color: th.acc } }, 'GuBar');
  T(s, '~40 t', { x: 7.48, y: 2.98, w: 1.2, h: 0.32, fontFace: F.head, fontSize: 18, color: th.acc, valign: 'middle' }, 'GuV');
  // Dresden row
  print(s, 'p_dresden', 5.25, 4.2, 1.85, 0, 'Dr');
  T(s, 'DRESDEN', { x: 7.35, y: 4.2, w: 4, h: 0.3, fontFace: F.mono, fontSize: 11, bold: true, charSpacing: 2, color: th.ink }, 'DrH');
  T(s, 'More than 1,100 aircraft · “carpet bombing”', { x: 7.35, y: 4.52, w: 5.3, h: 0.3, fontFace: F.body, fontSize: 12, color: th.ink }, 'DrB');
  rect(s, { x: 7.35, y: 5.08, w: 3900 * SCALE, h: 0.32, fill: { color: th.acc } }, 'DrBar');
  T(s, '> 3,900 t', { x: 7.35 + 3900 * SCALE - 1.6, y: 5.45, w: 1.6, h: 0.4, fontFace: F.head, fontSize: 18, color: th.acc, align: 'right' }, 'DrV');
  credit(s, 'Photos: Giulio Douhet (public domain) · Guernica, Bundesarchiv Bild 183-H25224, CC BY-SA 3.0 DE · Dresden 1945, Richard Peter / Deutsche Fotothek (licence as listed on Wikimedia Commons).');
  frameBar(s, 2, hubSlide(3));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['DName', 'DBook'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['DQuote', 'DQSrc'], dur: 800, delay: 600 },
    { trig: 'with', fx: 'wipeDown', names: ['Div'], dur: 800 },
    { trig: 'with', fx: 'fade', names: ['ChTitle'], dur: 500, delay: 400 },
    { trig: 'click', fx: 'fadeUp', names: ['Gu', 'GuH', 'GuB'], dur: 500 },
    { trig: 'after', fx: 'wipeRight', names: ['GuBar'], dur: 300 }, { trig: 'with', fx: 'fade', names: ['GuV'], dur: 400 },
    { trig: 'click', fx: 'fadeUp', names: ['Dr', 'DrH', 'DrB'], dur: 500 },
    { trig: 'after', fx: 'wipeRight', names: ['DrBar'], dur: 2000 }, { trig: 'after', fx: 'fade', names: ['DrV'], dur: 400 },
  ]);
}
{
  const s = chapterSlide('b29', 2);
  const th = s._th;
  header(s, 'CHAPTER 2 · THE BOMBER', 'Ten kilometres up', '~10 KM');
  // altitude column
  const AX = 1.25, YT = 2.75, YG = 6.35;
  line(s, AX, YT, AX, YG, { color: th.ink, width: 1 }, 'Alt');
  [[10, YT], [5, (YT + YG) / 2], [0, YG]].forEach(([v, y], i) => {
    line(s, AX - 0.08, y, AX, y, { color: th.ink, width: 1 }, 'AltT' + i);
    T(s, v + ' km', { x: AX - 0.75, y: y - 0.1, w: 0.62, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.mute, align: 'right' }, 'AltL' + i);
  });
  line(s, 0.6, YG, 3.2, YG, { color: th.ink, width: 1.5 }, 'Ground');
  pic(s, 'p_b29', AX + 0.15, YT - 0.95, 1.55, { shadow: { type: 'outer', color: '000000', opacity: 0.35, blur: 5, offset: 2, angle: 60 } }, 'B29Photo');
  T(s, '> 10 KM', { x: AX - 0.65, y: YT - 1.0, w: 0.75, h: 0.25, fontFace: F.mono, fontSize: 10, bold: true, color: th.acc, align: 'right' }, 'Above');
  shp(s, pres.ShapeType.ellipse, { x: AX + 0.42, y: YT + 0.15, w: 0.13, h: 0.3, fill: { color: th.acc } }, 'Bomb');
  T(s, 'ONE BOMB\n~4.5 TONNES', { x: AX + 0.75, y: YT + 0.45, w: 1.4, h: 0.45, fontFace: F.mono, fontSize: 9, bold: true, color: th.ink }, 'BombL');
  print(s, 'p_hiroshima', 3.45, 2.05, 2.0, 0, 'Hiro');
  T(s, 'HIROSHIMA', { x: 3.45, y: 4.62, w: 2, h: 0.25, fontFace: F.mono, fontSize: 9, bold: true, charSpacing: 2, color: th.ink }, 'HiroL');
  // B-29 plan view, to scale (42 m span, 30 m length)
  const k = 6.0 / 42, bx = 9.55, by = 1.95;
  const half = [[0, 0], [0.9, 0.6], [1.45, 2.0], [1.5, 9.0], [21, 11.2], [21, 13.0], [1.5, 15.0], [1.3, 24.5], [6.6, 26.2], [6.6, 27.8], [0.9, 28.6], [0.25, 30], [0, 30]];
  const pts = [...half.map(([x, y]) => [bx + x * k, by + y * k]), ...half.slice().reverse().map(([x, y]) => [bx - x * k, by + y * k])];
  poly(s, pts, { fill: { color: 'FFFFFF', transparency: 92 }, line: { color: 'FFFFFF', width: 1.25 } }, 'Plan');
  line(s, bx, by - 0.15, bx, by + 30 * k + 0.15, { color: th.mute, width: 0.5, dashType: 'dash' }, 'CL');
  [-15.5, -8.5, 8.5, 15.5].forEach((x, i) => oval(s, { x: bx + x * k - 0.1, y: by + 9.6 * k, w: 0.2, h: 0.48, line: { color: 'FFFFFF', width: 0.75 } }, 'Eng' + i));
  line(s, bx - 21 * k, by + 19.0 * k, bx + 21 * k, by + 19.0 * k, { color: th.acc, width: 1, beginArrowType: 'triangle', endArrowType: 'triangle' }, 'DimSpan');
  T(s, '42 m', { x: bx - 21 * k + 0.4, y: by + 19.2 * k, w: 1.2, h: 0.3, fontFace: F.mono, fontSize: 12, bold: true, color: th.acc }, 'DimSpanL');
  line(s, bx - 21 * k - 0.25, by, bx - 21 * k - 0.25, by + 30 * k, { color: th.acc, width: 1, beginArrowType: 'triangle', endArrowType: 'triangle' }, 'DimLen');
  T(s, '30 m', { x: bx - 21 * k - 1.05, y: by + 3 * k, w: 0.7, h: 0.3, fontFace: F.mono, fontSize: 12, bold: true, color: th.acc, align: 'right' }, 'DimLenL');
  T(s, 'B-29 SUPERFORTRESS · PLAN VIEW, APPROXIMATE, TO SCALE', { x: 6.3, y: 6.2, w: 6.5, h: 0.2, fontFace: F.mono, fontSize: 7.5, charSpacing: 1, color: th.mute, align: 'center' }, 'PlanCap');
  T(s, 'Bomb and aircraft, developed together:\nthe Manhattan Project.', { x: 10.55, y: 1.85, w: 2.25, h: 0.9, fontFace: F.body, fontSize: 11.5, color: th.ink }, 'Manh');
  T(s, 'From ten kilometres up, a city is just a shape on a map.', { x: 3.45, y: 5.05, w: 2.6, h: 1.1, fontFace: F.head, fontSize: 15, italic: true, color: th.ink }, 'Shape');
  credit(s, 'Photos: B-29 in flight, US Air Force (public domain) · Hiroshima, 1945, US government (public domain). Plan drawing made for this deck from the 30 m × 42 m dimensions shown in the video.');
  frameBar(s, 2, hubSlide(3));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500 },
    { trig: 'with', fx: 'wipeUp', names: ['Alt'], dur: 800, delay: 300 },
    { trig: 'with', fx: 'fade', names: ['AltT0', 'AltT1', 'AltT2', 'AltL0', 'AltL1', 'AltL2', 'Ground'], dur: 500, delay: 500 },
    { trig: 'after', fx: 'fade', names: ['B29Photo', 'Above'], dur: 600 },
    { trig: 'after', fx: 'fade', names: ['Bomb', 'BombL'], dur: 300, delay: 600 },
    { trig: 'after', fx: { path: [[0, 3.35]] }, names: ['Bomb'], dur: 2200, delay: 200 },
    { trig: 'with', fx: 'fade', names: ['Hiro', 'HiroL'], dur: 900, delay: 1400 },
    { trig: 'click', fx: 'wipeDown', names: ['Plan'], dur: 1300 },
    { trig: 'with', fx: 'fade', names: ['CL', 'Eng0', 'Eng1', 'Eng2', 'Eng3'], dur: 600, delay: 600 },
    { trig: 'after', fx: 'wipeRight', names: ['DimSpan'], dur: 600 }, { trig: 'with', fx: 'fade', names: ['DimSpanL'], dur: 400, delay: 300 },
    { trig: 'after', fx: 'wipeDown', names: ['DimLen'], dur: 600 }, { trig: 'with', fx: 'fade', names: ['DimLenL', 'PlanCap', 'Manh'], dur: 400, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['Shape'], dur: 800, delay: 2500 },
  ]);
}

// =====================================================================
// CHAPTER 3 · RADAR (phosphor)
// =====================================================================
hub(3);
{
  const s = opener('radar', 3, null);
  const th = s._th;
  header(s, 'CHAPTER 3 · RADAR', 'The sky becomes a screen', 'BEYOND SIGHT');
  // rings of the cover image are centred at (3.0, 4.3)
  T(s, '102', { x: 1.6, y: 3.65, w: 2.8, h: 1.0, fontFace: F.head, fontSize: 66, color: th.acc, align: 'center', valign: 'middle' }, 'N');
  T(s, 'AIRCRAFT LOST IN 18 DAYS · OCTOBER 1973', { x: 1.0, y: 4.72, w: 4.0, h: 0.22, fontFace: F.mono, fontSize: 8.5, bold: true, charSpacing: 1, color: th.ink, align: 'center' }, 'NLab');
  T(s, 'Times of Israel, as shown in the video: Israel began the war with 326 aircraft; 102 were shot down, almost all by anti-aircraft fire, including surface-to-air missiles.', { x: 0.6, y: 6.05, w: 4.9, h: 0.6, fontFace: F.mono, fontSize: 7.5, color: th.mute }, 'NSrc');
  // diagram
  const dx = 6.75, dy = 5.55, ax = 11.75, ay = 2.35;
  line(s, 5.9, 6.0, 12.75, 6.0, { color: th.line, width: 1 }, 'Ground');
  shp(s, pres.ShapeType.chord, { x: dx - 0.35, y: dy - 0.42, w: 0.7, h: 0.7, angleRange: [135, 315], fill: { color: th.acc, transparency: 30 }, line: { color: th.acc, width: 1 } }, 'Dish');
  line(s, dx, dy, dx, 6.0, { color: th.acc, width: 1.5 }, 'DishPole');
  T(s, 'RADAR', { x: dx - 0.5, y: 6.05, w: 1, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.mute, align: 'center' }, 'DishL');
  rect(s, { x: 8.15, y: 5.82, w: 0.5, h: 0.18, fill: { color: th.line }, line: { color: th.acc, width: 0.75 } }, 'Launcher');
  T(s, 'MISSILE', { x: 7.9, y: 6.05, w: 1, h: 0.2, fontFace: F.mono, fontSize: 8, color: th.mute, align: 'center' }, 'LauL');
  jet(s, ax, ay, 0.8, 'right', { fill: { color: th.ink }, rotate: 200 }, 'Target');
  [1.4, 2.6, 3.8, 5.0].forEach((r, i) => shp(s, pres.ShapeType.arc, { x: dx - r, y: dy - r, w: 2 * r, h: 2 * r, angleRange: [300, 330], line: { color: th.acc, width: 2 } }, 'Tx' + i));
  [0.5, 0.9, 1.3].forEach((r, i) => shp(s, pres.ShapeType.arc, { x: ax - r, y: ay - r, w: 2 * r, h: 2 * r, angleRange: [120, 150], line: { color: th.ink, width: 1.5, dashType: 'dash' } }, 'Rx' + i));
  oval(s, { x: ax - 0.15, y: ay - 0.15, w: 0.3, h: 0.3, line: { color: th.ink, width: 1 } }, 'Lock');
  T(s, '1 · THE RADAR SENDS A WAVE', { x: 6.45, y: 3.55, w: 3, h: 0.22, fontFace: F.mono, fontSize: 9, bold: true, color: th.acc }, 'S1');
  T(s, '2 · IT BOUNCES BACK', { x: 10.2, y: 3.25, w: 2.6, h: 0.22, fontFace: F.mono, fontSize: 9, bold: true, color: th.ink }, 'S2');
  T(s, '3 · THE ECHO GUIDES THE MISSILE', { x: 9.0, y: 4.85, w: 3.7, h: 0.22, fontFace: F.mono, fontSize: 9, bold: true, color: th.acc }, 'S3');
  poly(s, [[8.4, 5.82], [8.47, 5.6], [8.54, 5.82]], { fill: { color: th.acc } }, 'Missile');
  line(s, 8.47, 5.75, 11.6, 2.45, { color: th.acc, width: 0.75, dashType: 'sysDot' }, 'Trail');
  T(s, 'A cheap missile · an expensive aircraft and its pilot.', { x: 5.9, y: 6.35, w: 6.9, h: 0.3, fontFace: F.body, fontSize: 13, italic: true, color: th.ink }, 'Cheap');
  frameBar(s, 3, hubSlide(4));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500, delay: 300 },
    { trig: 'after', fx: 'zoom', names: ['N'], dur: 700 },
    { trig: 'after', fx: 'fade', names: ['NLab', 'NSrc'], dur: 600 },
    { trig: 'after', fx: 'fade', names: ['Ground', 'Dish', 'DishPole', 'DishL', 'Launcher', 'LauL', 'Target'], dur: 600, delay: 1200 },
    { trig: 'click', fx: 'fade', names: ['S1'], dur: 300 },
    ...[0, 1, 2, 3].map(i => ({ trig: 'with', fx: 'fade', names: ['Tx' + i], dur: 300, delay: i * 220 })),
    { trig: 'click', fx: 'fade', names: ['Lock', 'S2'], dur: 300 },
    ...[0, 1, 2].map(i => ({ trig: 'with', fx: 'fade', names: ['Rx' + i], dur: 300, delay: 200 + i * 220 })),
    { trig: 'click', fx: 'fade', names: ['Missile', 'S3'], dur: 200 },
    { trig: 'with', fx: { path: [[3.1, -3.25]] }, names: ['Missile'], dur: 1600, delay: 200 },
    { trig: 'with', fx: 'wipeUp', names: ['Trail'], dur: 1600, delay: 200 },
    { trig: 'after', fx: 'fade', names: ['Cheap'], dur: 600, delay: 600 },
  ]);
}
{
  const s = chapterSlide('ninja', 3);
  const th = s._th;
  header(s, 'CHAPTER 3 · RADAR', 'Dogfights became rare', 'BEYOND SIGHT');
  T(s, 'THE AGE OF THE', { x: 0.6, y: 1.95, w: 5.8, h: 0.35, fontFace: F.mono, fontSize: 13, charSpacing: 6, color: th.mute, align: 'center' }, 'Age');
  T(s, 'SAMURAI', { x: 0.6, y: 2.35, w: 5.8, h: 1.2, fontFace: F.head, fontSize: 62, charSpacing: 4, color: th.mute, align: 'center', valign: 'middle' }, 'Samurai');
  T(s, 'faces the enemy, sword to sword', { x: 0.6, y: 3.65, w: 5.8, h: 0.4, fontFace: F.head, fontSize: 18, italic: true, color: th.mute, align: 'center' }, 'SamSub');
  line(s, 1.0, 2.95, 6.0, 2.95, { color: th.acc, width: 2.5 }, 'Strike');
  line(s, W / 2, 2.0, W / 2, 4.6, { color: th.line, width: 0.75 }, 'Mid');
  T(s, 'THE AGE OF THE', { x: 6.93, y: 1.95, w: 5.8, h: 0.35, fontFace: F.mono, fontSize: 13, charSpacing: 6, color: th.mute, align: 'center' }, 'Age2');
  T(s, 'NINJA', { x: 6.93, y: 2.35, w: 5.8, h: 1.2, fontFace: F.head, fontSize: 62, charSpacing: 4, color: th.acc, align: 'center', valign: 'middle' }, 'Ninja');
  T(s, 'the winner is the one who is never seen', { x: 6.93, y: 3.65, w: 5.8, h: 0.4, fontFace: F.head, fontSize: 18, italic: true, color: th.ink, align: 'center' }, 'NinSub');
  T(s, 'Today’s fighter pilot hardly ever fights a duel.', { x: 0, y: 5.05, w: W, h: 0.4, fontFace: F.body, fontSize: 15, color: th.ink, align: 'center' }, 'Rare');
  T(s, '“The age of the samurai ended; the age of the ninja began.” · the documentary’s words', { x: 0, y: 6.3, w: W, h: 0.25, fontFace: F.mono, fontSize: 8, color: th.mute, align: 'center' }, 'Src');
  frameBar(s, 3, hubSlide(4));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Age', 'Samurai', 'SamSub', 'Rare'], dur: 900, delay: 300 },
    { trig: 'click', fx: 'wipeRight', names: ['Strike'], dur: 500 },
    { trig: 'after', fx: 'wipeDown', names: ['Mid'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Age2', 'Ninja'], dur: 1000 },
    { trig: 'with', fx: 'fade', names: ['NinSub', 'Src'], dur: 900, delay: 500 },
  ]);
}

// =====================================================================
// CHAPTER 4 · THE GHOST (studio)
// =====================================================================
hub(4);
{
  const s = opener('ghost', 4, null);
  const th = s._th;
  header(s, 'CHAPTER 4 · THE GHOST', 'How to hide a building', 'INVISIBLE');
  T(s, 'As big as a building  ·  full of missiles  ·  an engine hot enough to melt its own body', { x: M, y: 1.55, w: 11, h: 0.3, fontFace: F.body, fontSize: 14, color: th.mute }, 'Lead');
  const cols = [0.6, 4.75, 8.9], CY2 = 2.3, CWd = 3.83, CHt = 4.3;
  cols.forEach((x, i) => rect(s, { x, y: CY2, w: CWd, h: CHt, fill: { color: '000000', transparency: 35 }, line: { color: th.line, width: 0.75 } }, 'Card' + i));
  ['01 · THE IDEA', '02 · THE TEST', '03 · THE F-117'].forEach((t, i) => T(s, t, { x: cols[i] + 0.22, y: CY2 + 0.18, w: 3.4, h: 0.25, fontFace: F.mono, fontSize: 10, bold: true, charSpacing: 2, color: th.acc }, 'CardH' + i));
  // 1: waves scattering from an edge
  let x = cols[0];
  poly(s, [[x + 1.6, CY2 + 1.95], [x + 2.6, CY2 + 1.25], [x + 2.6, CY2 + 2.65]], { fill: { color: th.silver } }, 'Edge');
  [0, 1, 2].forEach(i => line(s, x + 0.3, CY2 + 1.6 + i * 0.18, x + 1.5, CY2 + 1.82 + i * 0.06, { color: th.acc, width: 1.5, endArrowType: 'triangle' }, 'In' + i));
  [[-0.7, -0.65], [-0.95, 0.0], [-0.65, 0.65], [0.1, -0.9], [0.1, 0.9]].forEach(([ddx, ddy], i) => line(s, x + 1.6, CY2 + 1.95, x + 1.6 + ddx, CY2 + 1.95 + ddy, { color: th.ink, width: 1, dashType: 'dash', endArrowType: 'triangle' }, 'Sc' + i));
  T(s, [{ text: 'Pyotr Ufimtsev', options: { bold: true, breakLine: true } }, { text: 'Soviet scientist. How radar waves scatter from edges. Published openly, and read at Lockheed.' }], { x: x + 0.22, y: CY2 + 3.05, w: 3.4, h: 1.1, fontFace: F.body, fontSize: 12, color: th.ink }, 'C1T');
  // 2: faceted model on a pole
  x = cols[1];
  const mx = x + 2.55, my = CY2 + 1.55;
  line(s, mx, my + 0.35, mx, CY2 + 2.75, { color: th.mute, width: 2 }, 'Pole');
  poly(s, [[mx - 0.7, my + 0.2], [mx - 0.1, my - 0.35], [mx + 0.05, my + 0.05]], { fill: { color: '7D858C' } }, 'Fa0');
  poly(s, [[mx - 0.1, my - 0.35], [mx + 0.7, my + 0.1], [mx + 0.05, my + 0.05]], { fill: { color: 'B6BCC1' } }, 'Fa1');
  poly(s, [[mx - 0.7, my + 0.2], [mx + 0.05, my + 0.05], [mx + 0.7, my + 0.1], [mx + 0.05, my + 0.38]], { fill: { color: '4B5257' } }, 'Fa2');
  shp(s, pres.ShapeType.chord, { x: x + 0.3, y: CY2 + 1.95, w: 0.55, h: 0.55, angleRange: [225, 45], fill: { color: th.acc, transparency: 40 }, line: { color: th.acc, width: 1 } }, 'Dish2');
  line(s, x + 0.85, CY2 + 2.0, mx - 0.5, my + 0.15, { color: th.acc, width: 1.5, endArrowType: 'triangle' }, 'Wv');
  line(s, mx - 0.35, my - 0.1, mx - 0.6, my - 0.75, { color: th.ink, width: 1, dashType: 'dash', endArrowType: 'triangle' }, 'Rf0');
  line(s, mx + 0.3, my - 0.1, mx + 0.9, my - 0.6, { color: th.ink, width: 1, dashType: 'dash', endArrowType: 'triangle' }, 'Rf1');
  T(s, 'RETURN: NOTHING', { x: x + 0.22, y: CY2 + 2.55, w: 1.9, h: 0.25, fontFace: F.mono, fontSize: 9, bold: true, color: th.acc }, 'Ret');
  T(s, 'A model made of flat facets, on a test pole in front of a radar. The radar saw nothing.', { x: x + 0.22, y: CY2 + 3.05, w: 3.4, h: 1.1, fontFace: F.body, fontSize: 12, color: th.ink }, 'C2T');
  // 3: F-117
  x = cols[2];
  pic(s, 'p_f117', x + 0.2, CY2 + 0.6, 3.43, {}, 'F117');
  T(s, [{ text: 'F-117 Nighthawk', options: { bold: true, breakLine: true } }, { text: 'Slower than sound. In the Gulf War it went in first, destroying Iraq’s air defences, so the bombers could follow.' }], { x: x + 0.22, y: CY2 + 3.05, w: 3.4, h: 1.15, fontFace: F.body, fontSize: 12, color: th.ink }, 'C3T');
  credit(s, 'Photo: F-117 Nighthawk, US Air Force (public domain). Diagrams are illustrative.');
  frameBar(s, 4, hubSlide(5));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['Lead'], dur: 600 },
    { trig: 'click', fx: 'fade', names: ['Card0', 'CardH0', 'Edge'], dur: 400 },
    { trig: 'after', fx: 'wipeRight', names: ['In0', 'In1', 'In2'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Sc0', 'Sc1', 'Sc2', 'Sc3', 'Sc4'], dur: 400 },
    { trig: 'with', fx: 'fade', names: ['C1T'], dur: 500, delay: 200 },
    { trig: 'click', fx: 'fade', names: ['Card1', 'CardH1', 'Pole', 'Fa0', 'Fa1', 'Fa2', 'Dish2'], dur: 400 },
    { trig: 'after', fx: 'wipeRight', names: ['Wv'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Rf0', 'Rf1'], dur: 400 },
    { trig: 'after', fx: 'zoom', names: ['Ret'], dur: 300 }, { trig: 'with', fx: 'fade', names: ['C2T'], dur: 500 },
    { trig: 'click', fx: 'fade', names: ['Card2', 'CardH2'], dur: 400 },
    { trig: 'with', fx: 'fadeUp', names: ['F117'], dur: 700, delay: 200 },
    { trig: 'with', fx: 'fade', names: ['C3T'], dur: 500, delay: 500 },
  ]);
}
{
  const s = chapterSlide('geometry', 4);
  const th = s._th;
  header(s, 'CHAPTER 4 · THE GHOST', 'Designed to disappear', 'INVISIBLE');
  const fw = 6.3, fx0 = 0.4, fy0 = 1.9, fh = fw * ar('r_front');
  pic(s, 'r_front', fx0, fy0, fw, {}, 'Front');
  T(s, 'F-35, SEEN FROM THE FRONT', { x: fx0 + 0.2, y: fy0 + fh + 0.05, w: 4, h: 0.2, fontFace: F.mono, fontSize: 7.5, color: th.mute }, 'FrontL');
  // tail comparison diagrams
  const by = 5.35;
  T(s, 'PASSENGER JET', { x: 0.6, y: by - 0.45, w: 2.6, h: 0.2, fontFace: F.mono, fontSize: 8.5, bold: true, color: th.ink }, 'PJ');
  line(s, 0.7, by + 0.9, 2.9, by + 0.9, { color: th.silver, width: 3 }, 'PJh');
  line(s, 1.8, by - 0.15, 1.8, by + 0.9, { color: th.silver, width: 3 }, 'PJv');
  line(s, 3.15, by + 0.35, 1.9, by + 0.35, { color: th.acc, width: 1.5, endArrowType: 'triangle' }, 'PJin');
  line(s, 1.95, by + 0.55, 3.15, by + 0.55, { color: th.acc, width: 1.5, dashType: 'dash', endArrowType: 'triangle' }, 'PJout');
  T(s, 'one straight tail: waves come straight back', { x: 0.6, y: by + 1.0, w: 2.9, h: 0.4, fontFace: F.body, fontSize: 10, color: th.mute }, 'PJt');
  T(s, 'F-35', { x: 3.7, y: by - 0.45, w: 2.6, h: 0.2, fontFace: F.mono, fontSize: 8.5, bold: true, color: th.ink }, 'FJ');
  line(s, 3.8, by + 0.9, 6.0, by + 0.9, { color: th.silver, width: 3 }, 'FJh');
  line(s, 4.55, by + 0.9, 4.15, by - 0.1, { color: th.silver, width: 3 }, 'FJa');
  line(s, 5.25, by + 0.9, 5.65, by - 0.1, { color: th.silver, width: 3 }, 'FJb');
  line(s, 6.45, by + 0.35, 5.5, by + 0.35, { color: th.acc, width: 1.5, endArrowType: 'triangle' }, 'FJin');
  line(s, 5.5, by + 0.3, 6.3, by - 0.35, { color: th.acc, width: 1.5, dashType: 'dash', endArrowType: 'triangle' }, 'FJout');
  T(s, 'two tilted tails: waves glance away', { x: 3.7, y: by + 1.0, w: 2.9, h: 0.4, fontFace: F.body, fontSize: 10, color: th.mute }, 'FJt');
  // plan view with highlighted broken lines (illustrative)
  const ph = 4.85, pw = ph * PLAN.aspect, px = 8.55, py = 1.6;
  pic(s, 'r_plan', px, py, pw, {}, 'Plan');
  const P = (u, v) => [px + u * pw, py + v * ph];
  const zig = (a, b, n, amp, name) => { const pts = []; for (let i = 0; i <= n; i++) { const t = i / n; const [x1, y1] = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; const nx = -(b[1] - a[1]), ny = b[0] - a[0], L = Math.hypot(nx, ny); const o = (i % 2 ? amp : -amp); pts.push([x1 + nx / L * o, y1 + ny / L * o]); } poly(s, pts, { open: true, line: { color: 'FF8A3D', width: 1.75 } }, name); };
  zig(P(0.42, 0.34), P(0.58, 0.34), 6, 0.05, 'Zg0');           // behind cockpit
  zig(P(0.38, 0.52), P(0.38, 0.66), 6, 0.05, 'Zg1');           // panel / bay door (left)
  zig(P(0.62, 0.52), P(0.62, 0.66), 6, 0.05, 'Zg2');           // panel / bay door (right)
  zig(P(0.42, 0.955), P(0.58, 0.955), 7, 0.04, 'Zg3');         // exhaust
  T(s, 'COCKPIT', { x: 12.0, y: py + 0.34 * ph - 0.1, w: 1.2, h: 0.2, fontFace: F.mono, fontSize: 8, bold: true, color: 'FF8A3D' }, 'L0');
  T(s, 'PANELS ·\nWEAPON-BAY DOORS', { x: 12.0, y: py + 0.56 * ph - 0.1, w: 1.3, h: 0.4, fontFace: F.mono, fontSize: 8, bold: true, color: 'FF8A3D' }, 'L1');
  T(s, 'EXHAUST', { x: 12.0, y: py + 0.95 * ph - 0.12, w: 1.2, h: 0.2, fontFace: F.mono, fontSize: 8, bold: true, color: 'FF8A3D' }, 'L2');
  [0.34, 0.59, 0.955].forEach((v, i) => line(s, P(0.66, v)[0], P(0.66, v)[1], 11.95, P(0.66, v)[1], { color: 'FF8A3D', width: 0.5 }, 'Ld' + i));
  T(s, 'Broken, zigzag lines everywhere, “like a gaming PC”. Highlights illustrative.', { x: 6.75, y: 6.5, w: 6.1, h: 0.25, fontFace: F.body, fontSize: 10.5, italic: true, color: th.mute, align: 'right' }, 'Gaming');
  // RAM
  [0, 1, 2].forEach(i => line(s, 6.95, 2.2 + i * 0.5, 8.65, 2.75 + i * 0.5, { color: th.acc, width: 1.5, endArrowType: 'oval' }, 'Ram' + i));
  T(s, 'RADAR-ABSORBING COATING\nsoaks up part of the energy', { x: 6.85, y: 3.75, w: 1.8, h: 0.75, fontFace: F.mono, fontSize: 8.5, bold: true, color: th.acc }, 'RamL');
  credit(s, 'F-35 renders from the CC BY-SA 3D model by shangus930. Tail and edge diagrams are simplified illustrations of the documentary’s explanation.');
  frameBar(s, 4, hubSlide(5));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500 },
    { trig: 'with', fx: 'fadeUp', names: ['Front', 'FrontL'], dur: 900, delay: 300 },
    { trig: 'with', fx: 'fade', names: ['Plan'], dur: 900, delay: 700 },
    { trig: 'click', fx: 'fade', names: ['PJ', 'PJh', 'PJv', 'PJt'], dur: 400 },
    { trig: 'after', fx: 'wipeLeft', names: ['PJin'], dur: 400 }, { trig: 'after', fx: 'wipeRight', names: ['PJout'], dur: 400 },
    { trig: 'after', fx: 'fade', names: ['FJ', 'FJh', 'FJa', 'FJb', 'FJt'], dur: 400, delay: 300 },
    { trig: 'after', fx: 'wipeLeft', names: ['FJin'], dur: 400 }, { trig: 'after', fx: 'wipeUp', names: ['FJout'], dur: 400 },
    { trig: 'click', fx: 'wipeRight', names: ['Zg0', 'Zg1', 'Zg2', 'Zg3'], dur: 600 },
    { trig: 'after', fx: 'fade', names: ['L0', 'L1', 'L2', 'Ld0', 'Ld1', 'Ld2', 'Gaming'], dur: 400 },
    { trig: 'click', fx: 'wipeRight', names: ['Ram0', 'Ram1', 'Ram2'], dur: 700 },
    { trig: 'after', fx: 'fade', names: ['RamL'], dur: 400 },
  ]);
}
{
  const s = chapterSlide('rcs', 4);
  const th = s._th;
  header(s, 'CHAPTER 4 · THE GHOST', 'A golf ball on radar', 'INVISIBLE');
  T(s, 'Radar cross-section: how big an object looks to a radar, not how big it really is.', { x: M, y: 1.55, w: 11, h: 0.3, fontFace: F.body, fontSize: 15, color: th.mute }, 'Def');
  const X0 = 1.75, X1 = 8.55, LMIN = -3.5, LMAX = 1;
  const lx = (v) => X0 + (Math.log10(v) - LMIN) / (LMAX - LMIN) * (X1 - X0);
  const AY = 5.35;
  line(s, X0, AY, X1, AY, { color: th.mute, width: 0.75 }, 'Ax');
  [0.001, 0.01, 0.1, 1, 10].forEach((v, i) => {
    line(s, lx(v), AY, lx(v), AY + 0.08, { color: th.mute, width: 0.75 }, 'AxT' + i);
    line(s, lx(v), 2.25, lx(v), AY, { color: th.line, width: 0.5, dashType: 'dash' }, 'Grid' + i);
    T(s, String(v), { x: lx(v) - 0.5, y: AY + 0.12, w: 1, h: 0.2, fontFace: F.mono, fontSize: 8.5, color: th.mute, align: 'center' }, 'AxL' + i);
  });
  T(s, 'm² · LOG SCALE · ESTIMATES SHOWN IN THE VIDEO; REAL VALUES ARE SECRET', { x: X0, y: AY + 0.38, w: 6.8, h: 0.2, fontFace: F.mono, fontSize: 7.5, color: th.mute }, 'AxNote');
  const rows = [['SU-35', 1, 3, th.silver, '1–3 m²'], ['RAFALE', 0.1, 1, th.silver, '0.1–1 m²'], ['F-35', 0.001, 0.005, th.acc, '0.001–0.005 m²']];
  rows.forEach(([n, a, b, c, lab], i) => {
    const y = 2.5 + i * 0.9;
    T(s, n, { x: M, y: y + 0.02, w: 1.1, h: 0.3, fontFace: F.mono, fontSize: 11, bold: true, color: i === 2 ? th.acc : th.ink }, 'RN' + i);
    rect(s, { x: lx(a), y, w: lx(b) - lx(a), h: 0.34, fill: { color: c } }, 'RB' + i);
    T(s, lab, { x: lx(b) + 0.12, y: y + 0.04, w: 1.8, h: 0.3, fontFace: F.mono, fontSize: 10, color: i === 2 ? th.acc : th.ink }, 'RV' + i);
  });
  // size comparison
  pic(s, 'r_side', 9.2, 2.35, 3.55, {}, 'Side');
  line(s, 9.2, 3.35, 12.75, 3.35, { color: th.mute, width: 0.75, beginArrowType: 'triangle', endArrowType: 'triangle' }, 'Len');
  T(s, '≈ 15 m', { x: 10.4, y: 3.42, w: 1.2, h: 0.25, fontFace: F.mono, fontSize: 10, color: th.ink, align: 'center' }, 'LenL');
  oval(s, { x: 9.55, y: 4.15, w: 0.43, h: 0.43, fill: { color: 'FFFFFF' } }, 'Golf');
  [[0.1, 0.12], [0.22, 0.1], [0.3, 0.2], [0.14, 0.26], [0.26, 0.3], [0.18, 0.18]].forEach(([a, b], i) => oval(s, { x: 9.55 + a, y: 4.15 + b, w: 0.04, h: 0.04, fill: { color: 'C9CED2' } }, 'Dim' + i));
  T(s, 'F-35 ≈ A GOLF BALL\n(according to these sources)', { x: 10.15, y: 4.12, w: 2.6, h: 0.5, fontFace: F.mono, fontSize: 9, bold: true, color: th.acc }, 'GolfL');
  oval(s, { x: 9.66, y: 4.95, w: 0.2, h: 0.2, fill: { color: '9FD9FF' } }, 'Marble');
  T(s, 'F-22 ≈ A MARBLE\n(the documentary)', { x: 10.15, y: 4.85, w: 2.6, h: 0.5, fontFace: F.mono, fontSize: 9, bold: true, color: th.ink }, 'MarbleL');
  T(s, 'To a radar: a small bird. Would you start a war over a bird?', { x: M, y: 6.2, w: 12, h: 0.45, fontFace: F.head, fontSize: 20, italic: true, color: th.ink }, 'Bird');
  frameBar(s, 4, hubSlide(5));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500 },
    { trig: 'with', fx: 'fade', names: ['Def'], dur: 600, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['Ax', 'AxT0', 'AxT1', 'AxT2', 'AxT3', 'AxT4', 'Grid0', 'Grid1', 'Grid2', 'Grid3', 'Grid4', 'AxL0', 'AxL1', 'AxL2', 'AxL3', 'AxL4', 'AxNote', 'Side', 'Len', 'LenL'], dur: 600 },
    { trig: 'after', fx: 'fade', names: ['RN0'], dur: 300 }, { trig: 'with', fx: 'wipeRight', names: ['RB0'], dur: 600 }, { trig: 'after', fx: 'fade', names: ['RV0'], dur: 300 },
    { trig: 'after', fx: 'fade', names: ['RN1'], dur: 300, delay: 600 }, { trig: 'with', fx: 'wipeRight', names: ['RB1'], dur: 600, delay: 600 }, { trig: 'after', fx: 'fade', names: ['RV1'], dur: 300 },
    { trig: 'click', fx: 'fade', names: ['RN2'], dur: 300 }, { trig: 'with', fx: 'wipeRight', names: ['RB2'], dur: 600 }, { trig: 'after', fx: 'fade', names: ['RV2'], dur: 300 },
    { trig: 'after', fx: 'zoom', names: ['Golf', 'Dim0', 'Dim1', 'Dim2', 'Dim3', 'Dim4', 'Dim5'], dur: 500 }, { trig: 'with', fx: 'fade', names: ['GolfL'], dur: 500 },
    { trig: 'after', fx: 'zoom', names: ['Marble'], dur: 400, delay: 900 }, { trig: 'with', fx: 'fade', names: ['MarbleL'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Bird'], dur: 900, delay: 2500 },
  ]);
}

// =====================================================================
// CHAPTER 5 · THE GAMER (helmet interface)
// =====================================================================
hub(5);
{
  const s = opener('helmet', 5, null);
  const th = s._th;
  // plan render is part of the cover image: x 2.05, y 1.35, w 3.5
  const px = 2.05, py = 1.35, pw = 3.5, ph = pw / PLAN.aspect;
  const P = (u, v) => [px + u * pw, py + v * ph];
  T(s, 'CHAPTER 5 · THE GAMER', { x: M, y: 0.42, w: 5, h: 0.25, fontFace: F.mono, fontSize: 10.5, charSpacing: 3, color: th.acc, bold: true }, 'Kicker');
  T(s, [{ text: 'DISTANCE  ', options: { color: th.mute } }, { text: 'A SCREEN', options: { color: th.acc, bold: true } }], { x: 10.25, y: 7.1, w: 2.63, h: 0.22, fontFace: F.mono, fontSize: 9, charSpacing: 2, align: 'right' }, 'DistTag');
  line(s, 11.7, 7.37, 12.88, 7.37, { color: th.acc, width: 1 }, 'DistTagRule');
  T(s, 'Why he smiled: the helmet', { x: 6.45, y: 1.08, w: 6.4, h: 0.6, fontFace: F.head, fontSize: 30, color: th.ink }, 'Title');
  // 1 radar
  const [nx, ny] = P(0.5, 0.02);
  shp(s, pres.ShapeType.pie, { x: nx - 0.75, y: ny - 0.75, w: 1.5, h: 1.5, angleRange: [235, 305], fill: { color: th.hud, transparency: 78 }, line: { color: th.hud, width: 0.75 } }, 'Radar');
  T(s, [{ text: 'APG-81 RADAR', options: { bold: true, breakLine: true } }, { text: 'Northrop Grumman · tracks air and ground targets · maps the ground' }], { x: 0.35, y: 1.25, w: 1.75, h: 1.05, fontFace: F.mono, fontSize: 8, color: th.hud }, 'RadarL');
  // 2 six IR sensors (positions approximate), looking all around
  const ir = [[0.44, 0.17, 210], [0.56, 0.17, 330], [0.5, 0.25, 270], [0.5, 0.42, 90], [0.4, 0.78, 150], [0.6, 0.78, 30]];
  ir.forEach(([u, v, a], i) => {
    const [x, y] = P(u, v);
    shp(s, pres.ShapeType.pie, { x: x - 0.9, y: y - 0.9, w: 1.8, h: 1.8, angleRange: [a - 30, a + 30], fill: { color: th.hud, transparency: 85 } }, 'IrC' + i);
    oval(s, { x: x - 0.06, y: y - 0.06, w: 0.12, h: 0.12, fill: { color: th.hud } }, 'Ir' + i);
  });
  T(s, [{ text: 'SIX INFRARED SENSORS', options: { bold: true, breakLine: true } }, { text: 'around the aircraft (positions approximate)' }], { x: 0.35, y: 4.15, w: 1.75, h: 0.75, fontFace: F.mono, fontSize: 8, color: th.hud }, 'IrL');
  // 3 nose camera + laser
  const [cx, cy] = P(0.5, 0.2);
  line(s, 0.75, 3.15, cx, cy, { color: th.acc, width: 1.25, dashType: 'dash' }, 'Laser');
  shp(s, pres.ShapeType.diamond, { x: 0.6, y: 3.0, w: 0.3, h: 0.3, line: { color: th.acc, width: 1.5 } }, 'LzT');
  T(s, [{ text: 'NOSE CAMERA + LASER', options: { bold: true, breakLine: true } }, { text: 'guides missiles' }], { x: 0.35, y: 3.4, w: 1.75, h: 0.5, fontFace: F.mono, fontSize: 8, color: th.acc }, 'LzL');
  // 4 fusion into the helmet display
  const HX = 6.45, HY = 1.75, HW = 6.3, HH = 3.45;
  shp(s, pres.ShapeType.roundRect, { x: HX, y: HY, w: HW, h: HH, rectRadius: 0.25, line: { color: th.hud, width: 1.25 }, fill: { color: '000000', transparency: 45 } }, 'Hmd');
  [[5.6, 2.3], [5.6, 3.5], [5.6, 4.7]].forEach(([x, y], i) => line(s, x, y, HX, HY + HH / 2, { color: th.hud, width: 1, dashType: 'dash' }, 'Fuse' + i));
  T(s, 'SOFTWARE', { x: 5.6, y: HY + HH / 2 + 0.02, w: 0.9, h: 0.2, fontFace: F.mono, fontSize: 7, bold: true, color: th.hud }, 'FuseL');
  // HUD content
  const hc = HX + HW / 2, hm = HY + HH / 2;
  line(s, HX + 0.5, hm, HX + HW - 0.5, hm, { color: th.hud, width: 0.75 }, 'Hor');
  [-0.8, 0.8].forEach((d, i) => { line(s, hc - 0.9, hm + d, hc - 0.35, hm + d, { color: th.hud, width: 0.75 }, 'PlA' + i); line(s, hc + 0.35, hm + d, hc + 0.9, hm + d, { color: th.hud, width: 0.75 }, 'PlB' + i); });
  oval(s, { x: hc - 0.14, y: hm - 0.14, w: 0.28, h: 0.28, line: { color: th.hud, width: 1 } }, 'Bore');
  const tg = [[HX + 1.2, HY + 0.7, 'AIR'], [HX + 4.9, HY + 0.95, 'AIR'], [HX + 1.7, HY + 2.65, 'GROUND'], [HX + 4.6, HY + 2.85, 'GROUND']];
  tg.forEach(([x, y, l], i) => {
    shp(s, pres.ShapeType.diamond, { x: x - 0.15, y: y - 0.15, w: 0.3, h: 0.3, line: { color: th.acc, width: 1.5 } }, 'Tg' + i);
    T(s, l, { x: x + 0.2, y: y - 0.1, w: 0.9, h: 0.2, fontFace: F.mono, fontSize: 7.5, bold: true, color: th.acc }, 'TgL' + i);
  });
  T(s, 'BEYOND HIS OWN EYESIGHT', { x: HX + 0.3, y: HY + HH - 0.38, w: 3.5, h: 0.2, fontFace: F.mono, fontSize: 7.5, charSpacing: 2, color: th.hud }, 'Beyond');
  pic(s, 'p_helmet', HX, 5.4, 0.92, {}, 'HelmetPhoto');
  T(s, 'Other fighters have sensors like these. Here, software fuses them into one picture inside the pilot’s helmet.', { x: HX + 1.15, y: 5.4, w: 5.15, h: 0.62, fontFace: F.body, fontSize: 12, color: th.ink }, 'Fusion');
  T(s, '“The eye of God”', { x: HX + 1.15, y: 6.05, w: 5.15, h: 0.5, fontFace: F.head, fontSize: 22, italic: true, color: th.acc }, 'God');
  credit(s, 'Helmet photo: US Marine Corps (public domain). Sensor positions are approximate and for illustration.');
  frameBar(s, 5, hubSlide(6));
  const tgN = [0, 1, 2, 3].flatMap(i => ['Tg' + i, 'TgL' + i]);
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule', 'Hmd'], dur: 600, delay: 300 },
    { trig: 'click', fx: 'zoom', names: ['Radar'], dur: 600 }, { trig: 'with', fx: 'fade', names: ['RadarL'], dur: 500, delay: 200 },
    { trig: 'click', fx: 'zoom', names: ['Ir0', 'Ir1', 'Ir2', 'Ir3', 'Ir4', 'Ir5'], dur: 300 },
    { trig: 'with', fx: 'fade', names: ['IrC0', 'IrC1', 'IrC2', 'IrC3', 'IrC4', 'IrC5', 'IrL'], dur: 600, delay: 250 },
    { trig: 'click', fx: 'wipeLeft', names: ['Laser'], dur: 600 }, { trig: 'after', fx: 'zoom', names: ['LzT'], dur: 300 }, { trig: 'with', fx: 'fade', names: ['LzL'], dur: 400 },
    { trig: 'after', fx: 'fade', names: ['HelmetPhoto', 'Fusion'], dur: 600, delay: 1500 },
    { trig: 'click', fx: 'wipeRight', names: ['Fuse0', 'Fuse1', 'Fuse2'], dur: 600 }, { trig: 'with', fx: 'fade', names: ['FuseL'], dur: 400 },
    { trig: 'after', fx: 'fade', names: ['Hor', 'PlA0', 'PlA1', 'PlB0', 'PlB1', 'Bore'], dur: 400 },
    ...[0, 1, 2, 3].map(i => ({ trig: 'with', fx: 'zoom', names: ['Tg' + i, 'TgL' + i], dur: 300, delay: 300 + i * 200 })),
    { trig: 'after', fx: 'fade', names: ['Beyond'], dur: 400 },
    { trig: 'after', fx: 'fadeUp', names: ['God'], dur: 700, delay: 700 },
  ]);
}
{
  const s = chapterSlide('playmaker', 5);
  const th = s._th;
  header(s, 'CHAPTER 5 · THE GAMER', 'The playmaker', 'A SCREEN');
  T(s, 'A team’s number 10, like Abou Trika: it sees the whole pitch, and passes the ball.', { x: M, y: 1.52, w: 11.5, h: 0.32, fontFace: F.body, fontSize: 15, color: th.mute }, 'Lead');
  const X = 0.6, Y = 2.15, PW = 6.9, PH = 4.35;
  rect(s, { x: X, y: Y, w: PW, h: PH, line: { color: th.line, width: 1.25 } }, 'Pitch');
  line(s, X + PW / 2, Y, X + PW / 2, Y + PH, { color: th.line, width: 1 }, 'Half');
  oval(s, { x: X + PW / 2 - 0.65, y: Y + PH / 2 - 0.65, w: 1.3, h: 1.3, line: { color: th.line, width: 1 } }, 'Circle');
  rect(s, { x: X, y: Y + PH / 2 - 1.05, w: 0.95, h: 2.1, line: { color: th.line, width: 1 } }, 'BoxL');
  rect(s, { x: X + PW - 0.95, y: Y + PH / 2 - 1.05, w: 0.95, h: 2.1, line: { color: th.line, width: 1 } }, 'BoxR');
  const c = [X + PW / 2 - 0.5, Y + PH / 2];
  const mates = [[X + 1.5, Y + 0.85], [X + 5.6, Y + 0.7], [X + 6.2, Y + 2.2], [X + 5.4, Y + 3.7], [X + 1.7, Y + 3.55]];
  mates.forEach(([x, y], i) => {
    line(s, c[0], c[1], x, y, { color: th.hud, width: 1.25, dashType: 'dash', endArrowType: 'triangle' }, 'Pass' + i);
    oval(s, { x: x - 0.17, y: y - 0.17, w: 0.34, h: 0.34, fill: { color: '0B1626' }, line: { color: th.hud, width: 1.25 } }, 'Mate' + i);
  });
  jet(s, c[0], c[1], 0.75, 'right', { fill: { color: th.acc } }, 'Ten');
  T(s, '10', { x: c[0] - 0.3, y: c[1] + 0.32, w: 0.6, h: 0.3, fontFace: F.head, fontSize: 16, bold: true, color: th.acc, align: 'center' }, 'TenL');
  T(s, 'THE EYE OF THE ARMY', { x: X + 0.15, y: Y + PH + 0.08, w: 4, h: 0.25, fontFace: F.mono, fontSize: 9, bold: true, charSpacing: 2, color: th.hud }, 'Eye');
  // right: data links
  const RX = 8.0;
  T(s, 'OLDER RADIO DATA LINKS', { x: RX, y: 2.2, w: 4.7, h: 0.25, fontFace: F.mono, fontSize: 9.5, bold: true, charSpacing: 2, color: th.mute }, 'OldH');
  jet(s, RX + 0.45, 3.05, 0.55, 'right', { fill: { color: th.mute } }, 'OldJet');
  [0.35, 0.6, 0.85].forEach((r, i) => oval(s, { x: RX + 0.45 - r, y: 3.05 - r, w: 2 * r, h: 2 * r, line: { color: th.acc, width: 1 } }, 'OldR' + i));
  T(s, 'could reveal the aircraft’s position, so stealth fighters like the F-22 stayed isolated', { x: RX + 1.45, y: 2.65, w: 3.3, h: 0.85, fontFace: F.body, fontSize: 12, color: th.ink }, 'OldT');
  line(s, RX, 4.0, 12.75, 4.0, { color: th.line, width: 0.5 }, 'Sep');
  T(s, 'THE F-35', { x: RX, y: 4.2, w: 4.7, h: 0.25, fontFace: F.mono, fontSize: 9.5, bold: true, charSpacing: 2, color: th.hud }, 'NewH');
  jet(s, RX + 0.45, 5.0, 0.55, 'right', { fill: { color: th.acc } }, 'NewJet');
  line(s, RX + 0.85, 5.0, RX + 1.3, 5.0, { color: th.hud, width: 1, dashType: 'sysDot' }, 'NewLink');
  T(s, 'uses a data link that is very hard to detect (MADL, named in a US Air Force graphic shown in the video)', { x: RX + 1.45, y: 4.6, w: 3.3, h: 0.85, fontFace: F.body, fontSize: 12, color: th.ink }, 'NewT');
  T(s, 'THE AGE OF THE GAMER', { x: RX, y: 5.72, w: 4.8, h: 0.45, fontFace: F.head, fontSize: 24, color: th.acc }, 'Gamer');
  T(s, 'A relaxed, happy pilot. That was the smile.', { x: RX, y: 6.2, w: 4.8, h: 0.3, fontFace: F.body, fontSize: 12.5, italic: true, color: th.ink }, 'Smile');
  frameBar(s, 5, hubSlide(6));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule'], dur: 500 },
    { trig: 'with', fx: 'fade', names: ['Lead', 'Pitch', 'Half', 'Circle', 'BoxL', 'BoxR'], dur: 700, delay: 300 },
    { trig: 'after', fx: 'zoom', names: ['Ten', 'TenL'], dur: 400 },
    { trig: 'with', fx: 'fade', names: ['Mate0', 'Mate1', 'Mate2', 'Mate3', 'Mate4'], dur: 400, delay: 300 },
    { trig: 'click', fx: 'wipeRight', names: ['Pass0', 'Pass1', 'Pass2', 'Pass3', 'Pass4'], dur: 700 },
    { trig: 'after', fx: 'fade', names: ['Eye'], dur: 400 },
    { trig: 'click', fx: 'fade', names: ['OldH', 'OldJet', 'OldT'], dur: 400 },
    ...[0, 1, 2].map(i => ({ trig: 'with', fx: 'zoom', names: ['OldR' + i], dur: 400, delay: 200 + i * 200 })),
    { trig: 'after', fx: 'fade', names: ['Sep', 'NewH', 'NewJet', 'NewLink', 'NewT'], dur: 500, delay: 1200 },
    { trig: 'after', fx: 'fadeUp', names: ['Gamer'], dur: 700, delay: 2500 },
    { trig: 'after', fx: 'fade', names: ['Smile'], dur: 600, delay: 400 },
  ]);
}
{
  const s = chapterSlide('keys', 5);
  const th = s._th;
  header(s, 'CHAPTER 5 · THE GAMER', 'Who holds the keys', 'A SCREEN');
  const cols = [0.6, 4.75, 8.9], Y = 1.75, CWd = 3.83;
  // col 1: the brain (key drawn from shapes)
  let x = cols[0];
  T(s, 'THE BRAIN: SOFTWARE', { x, y: Y, w: CWd, h: 0.25, fontFace: F.mono, fontSize: 10, bold: true, charSpacing: 2, color: th.hud }, 'H0');
  oval(s, { x: x + 0.1, y: Y + 0.55, w: 0.9, h: 0.9, line: { color: th.acc, width: 5 } }, 'KeyRing');
  rect(s, { x: x + 1.0, y: Y + 0.94, w: 1.9, h: 0.13, fill: { color: th.acc } }, 'KeyShaft');
  rect(s, { x: x + 2.45, y: Y + 1.07, w: 0.13, h: 0.3, fill: { color: th.acc } }, 'KeyT1');
  rect(s, { x: x + 2.75, y: Y + 1.07, w: 0.13, h: 0.42, fill: { color: th.acc } }, 'KeyT2');
  T(s, '“The secret recipe”: like KFC’s, says the documentary.', { x, y: Y + 1.7, w: CWd, h: 0.6, fontFace: F.head, fontSize: 15, italic: true, color: th.ink }, 'Recipe');
  rect(s, { x, y: Y + 2.55, w: CWd, h: 1.2, fill: { color: '000000', transparency: 40 }, line: { color: th.line, width: 0.75 } }, 'Reu');
  T(s, [{ text: 'REUTERS · HEADLINE SHOWN IN THE VIDEO', options: { breakLine: true, fontFace: F.mono, fontSize: 7.5, color: th.mute } }, { text: '“U.S. to withhold F-35 fighter software code”', options: { fontFace: F.head, fontSize: 15, italic: true } }],
    { x: x + 0.2, y: Y + 2.7, w: CWd - 0.4, h: 1.2, color: th.ink }, 'ReuT');
  T(s, 'Allies stay tied to American databases.', { x, y: Y + 3.95, w: CWd, h: 0.35, fontFace: F.body, fontSize: 13, color: th.ink }, 'Tied');
  // col 2: the exception
  x = cols[1];
  T(s, 'THE EXCEPTION', { x, y: Y, w: CWd, h: 0.25, fontFace: F.mono, fontSize: 10, bold: true, charSpacing: 2, color: th.hud }, 'H1');
  pic(s, 'p_adir', x, Y + 0.45, CWd, {}, 'Adir');
  T(s, 'F-35I “Adir”', { x, y: Y + 3.2, w: CWd, h: 0.45, fontFace: F.head, fontSize: 20, color: th.ink }, 'AdirN');
  T(s, 'Israel: Israeli components and changes to the software.', { x, y: Y + 3.68, w: CWd, h: 0.6, fontFace: F.body, fontSize: 13, color: th.ink }, 'AdirT');
  // col 3: versions
  x = cols[2];
  T(s, 'THREE VERSIONS', { x, y: Y, w: CWd, h: 0.25, fontFace: F.mono, fontSize: 10, bold: true, charSpacing: 2, color: th.hud }, 'H2');
  ['A', 'B', 'C'].forEach((l, i) => T(s, l, { x: x + i * 0.75, y: Y + 0.32, w: 0.7, h: 0.8, fontFace: F.head, fontSize: 44, color: i === 1 ? th.acc : th.mute }, 'V' + l));
  pic(s, 'p_varb', x, Y + 1.25, CWd, {}, 'VarB');
  T(s, 'F-35B: its engine turns downward, so it can take off vertically, like a helicopter, and fly from small ships.', { x, y: Y + 3.45, w: CWd, h: 0.9, fontFace: F.body, fontSize: 13, color: th.ink }, 'VarBT');
  credit(s, 'Photos: F-35I Adir, Wikimedia Commons, CC BY-SA 4.0 · F-35B, US Marine Corps (public domain).');
  frameBar(s, 5, hubSlide(6));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Kicker', 'Title', 'DistTag', 'DistTagRule', 'H0'], dur: 500 },
    { trig: 'after', fx: 'zoom', names: ['KeyRing'], dur: 400 }, { trig: 'after', fx: 'wipeRight', names: ['KeyShaft', 'KeyT1', 'KeyT2'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Recipe'], dur: 600 },
    { trig: 'click', fx: 'fadeUp', names: ['Reu', 'ReuT'], dur: 600 }, { trig: 'after', fx: 'fade', names: ['Tied'], dur: 500, delay: 1200 },
    { trig: 'click', fx: 'fade', names: ['H1'], dur: 300 }, { trig: 'with', fx: 'fadeUp', names: ['Adir'], dur: 700, delay: 150 }, { trig: 'after', fx: 'fade', names: ['AdirN', 'AdirT'], dur: 500 },
    { trig: 'click', fx: 'fade', names: ['H2', 'VA', 'VB', 'VC'], dur: 400 }, { trig: 'after', fx: 'fadeUp', names: ['VarB'], dur: 700 }, { trig: 'after', fx: 'fade', names: ['VarBT'], dur: 500 },
  ]);
}

// =====================================================================
// CHAPTER 6 · THE QUESTION
// =====================================================================
hub(6);
{
  const s = opener('distance', 6, null);
  const th = TH.black; s._th = th;
  // white dot of the cover image sits at the exact centre (6.667, 3.75)
  T(s, 'USED OVER YEMEN  ·  SYRIA  ·  IRAN  ·  GAZA', { x: 0, y: 1.2, w: W, h: 0.3, fontFace: F.mono, fontSize: 11, charSpacing: 4, color: th.mute, align: 'center' }, 'Used');
  T(s, 'the most advanced jets, over an area with no air defence', { x: 0, y: 1.55, w: W, h: 0.3, fontFace: F.head, fontSize: 15, italic: true, color: th.mute, align: 'center' }, 'NoAD');
  T(s, 'An evolution of distance: between the one who kills and the one who is killed.', { x: 1.0, y: 2.35, w: W - 2.0, h: 0.5, fontFace: F.head, fontSize: 22, color: th.ink, align: 'center' }, 'Evo');
  line(s, 0.9, 3.75, 6.55, 3.75, { color: '5A5A5A', width: 0.75 }, 'LineL');
  line(s, 6.78, 3.75, 12.43, 3.75, { color: '5A5A5A', width: 0.75 }, 'LineR');
  const stops = [['METRES', 'the duel', 1.2], ['~10 KM', 'the bomber', 3.4], ['BEYOND SIGHT', 'radar', 5.4], ['INVISIBLE', 'stealth', 7.95], ['A SCREEN', 'the gamer', 10.0], ['DOTS', '', 12.1]];
  stops.forEach(([a, b, x], i) => {
    oval(s, { x: x - 0.05, y: 3.7, w: 0.1, h: 0.1, fill: { color: i === 5 ? 'FFFFFF' : '8C8C8C' } }, 'Sd' + i);
    T(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { color: th.mute } }], { x: x - 0.8, y: 3.95, w: 1.6, h: 0.45, fontFace: F.mono, fontSize: 8.5, color: th.ink, align: 'center' }, 'Sl' + i);
  });
  T(s, 'Douhet’s theory is still applied, although international law says civilians must be protected.', { x: 1.0, y: 4.85, w: W - 2, h: 0.35, fontFace: F.body, fontSize: 14, color: th.mute, align: 'center' }, 'Law');
  T(s, '“The fighter of this era does not see the lives he takes.”', { x: 1.0, y: 5.3, w: W - 2, h: 0.45, fontFace: F.head, fontSize: 19, italic: true, color: th.ink, align: 'center' }, 'See');
  T(s, 'Can we still call this a war?', { x: 1.0, y: 5.95, w: W - 2, h: 0.65, fontFace: F.head, fontSize: 32, color: 'FFFFFF', align: 'center' }, 'War');
  frameBar(s, 6, hubSlide(6));
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Used'], dur: 900, delay: 500 },
    { trig: 'after', fx: 'fade', names: ['NoAD'], dur: 900, delay: 300 },
    { trig: 'click', fx: 'fade', names: ['Evo'], dur: 800 },
    { trig: 'after', fx: 'wipeLeft', names: ['LineL'], dur: 900 }, { trig: 'with', fx: 'wipeRight', names: ['LineR'], dur: 900 },
    ...stops.map((_, i) => ({ trig: 'with', fx: 'fade', names: ['Sd' + i, 'Sl' + i], dur: 500, delay: 900 + i * 900 })),
    { trig: 'click', fx: 'fade', names: ['Law'], dur: 700 },
    { trig: 'after', fx: 'fade', names: ['See'], dur: 900, delay: 1200 },
    { trig: 'after', fx: 'fadeUp', names: ['War'], dur: 900, delay: 1500 },
  ]);
}
{
  const s = newSlide('close');
  const th = TH.black; background(s, th);
  trans(s, 'fadeBlack');
  oval(s, { x: W / 2 - 0.07, y: 1.15, w: 0.14, h: 0.14, fill: { color: 'FFFFFF' } }, 'Dot');
  T(s, 'Flight was invented as a dream of freedom.', { x: 0.5, y: 1.6, w: W - 1, h: 0.6, fontFace: F.head, fontSize: 30, color: 'FFFFFF', align: 'center' }, 'L1');
  T(s, 'Its fastest progress came in killing.', { x: 0.5, y: 2.2, w: W - 1, h: 0.6, fontFace: F.head, fontSize: 30, color: '9A9A9A', align: 'center' }, 'L2');
  T(s, '“From the moment the pistol was invented, the brave and the coward became equal.”', { x: 1.2, y: 3.2, w: W - 2.4, h: 0.8, fontFace: F.head, fontSize: 19, italic: true, color: 'D8D8D8', align: 'center' }, 'L3');
  T(s, 'THE SAYING THAT CLOSES THE DOCUMENTARY', { x: 0, y: 4.0, w: W, h: 0.22, fontFace: F.mono, fontSize: 8, charSpacing: 3, color: '7A7A7A', align: 'center' }, 'L3s');
  logo(s, (W - 6.6) / 2, 4.55, 6.6, true, 'Logo');
  T(s, 'THANK YOU', { x: 0, y: 6.05, w: W, h: 0.3, fontFace: F.mono, fontSize: 12, charSpacing: 8, color: 'FFFFFF', align: 'center' }, 'Thanks');
  T(s, 'Source: Al Daheeh, Arabic documentary on the F-35 (the video provided). 3D model: “F-35B Lightning II” by shangus930, CC BY-SA. Archive photos: see slide credits; via Wikimedia Commons.', { x: 0.6, y: 6.95, w: W - 1.2, h: 0.3, fontFace: F.mono, fontSize: 6.5, color: '6A6A6A', align: 'center' }, 'Credits');
  steps(s, [
    { trig: 'auto', fx: 'zoom', names: ['Dot'], dur: 500, delay: 500 },
    { trig: 'after', fx: 'fade', names: ['L1'], dur: 900, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['L2'], dur: 900, delay: 1200 },
    { trig: 'after', fx: 'fade', names: ['L3', 'L3s'], dur: 1000, delay: 1800 },
    { trig: 'after', fx: 'fade', names: ['Logo', 'Thanks', 'Credits'], dur: 1200, delay: 1500 },
  ]);
}

if (SN !== SCRIPT.length) throw new Error(`built ${SN} slides but script has ${SCRIPT.length}`);
pres.writeFile({ fileName: OUT }).then(() => {
  fs.writeFileSync(OUT.replace(/\.pptx$/, '.anim.json'), JSON.stringify(ANIM, null, 1));
  console.log('written', OUT, SN, 'slides');
});
