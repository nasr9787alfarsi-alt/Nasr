// THE DISTANCE, rebuilt in the design language of the PowerPoint example:
// deep-navy neon template, cut-out heroes breaking out of gradient blobs, floating tilted chapter panels,
// isometric build-ups, a device-frame carousel, glowing ring charts, a split wheel and a segmented wheel.
const pptxgen = require('pptxgenjs');
const fs = require('fs');
const SCRIPT = require('./script.js');
const A = __dirname + '/assets/';
const INFO = JSON.parse(fs.readFileSync(A + 'info.json'));
const PLAN = JSON.parse(fs.readFileSync(A + 'planform.json'));
const XP = JSON.parse(fs.readFileSync(A + 'explode.json'));
const SHARDS = JSON.parse(fs.readFileSync(A + 'shards.json'));
const PASS1 = process.env.PASS1 === '1';

const W = 13.333, H = 7.5, M = 0.6;
const F = { head: 'Segoe UI', black: 'Segoe UI Black', body: 'Segoe UI', semi: 'Segoe UI Semibold', light: 'Segoe UI Light', script: 'Segoe UI Light' };
const INK = 'FFFFFF', MUTE = 'BFBFBF', DIM = '8C8C8C', LINE = '3F3F3F', NAVY = '1A2123';
// PDO template palette (theme1.xml): accent1 00B477, accent2 089AA2, accent3 76DFA5, accent4 59BDC2, accent5 ACEBC8, accent6 9BD7DA; dk1 3F3F3F, dk2 797979, lt2 F2F2F2
const PDO = { green: '00B477', teal: '089AA2', mint: '76DFA5', lteal: '59BDC2', pale: 'ACEBC8', pteal: '9BD7DA', dk1: '3F3F3F', dk2: '797979', lt2: 'F2F2F2' };
const LOGO_DARKTEXT = A + 'logo_image9.png', LOGO_WHITETEXT = A + 'logo_image10.png', LOGO_AR = 886 / 4481;
// logo on every slide between the opening and the closing: large, top right, same place
const LOGO_MID = { w: 4.4, x: W - 0.42 - 4.4, y: 0.3 };

const CH = {
  hub: { a: '00B477', b: '089AA2', bg: 'hub', sw: 'hub' },
  smile: { num: '00', name: 'THE SMILE', nice: 'The Smile', dist: '2011', a: '00B477', b: '59BDC2', bg: 'smile', sw: 'smile', st: 0 },
  duel: { num: '01', name: 'THE DUEL', nice: 'The Duel', dist: 'metres', a: 'D9D9D9', b: '9BD7DA', bg: 'duel', sw: 'duel', st: 1 },
  bomber: { num: '02', name: 'THE BOMBER', nice: 'The Bomber', dist: 'about 10 km', a: '59BDC2', b: '9BD7DA', bg: 'bomber', sw: 'bomber', st: 2 },
  radar: { num: '03', name: 'RADAR', nice: 'Radar', dist: 'beyond sight', a: '00B477', b: '76DFA5', bg: 'radar', sw: 'radar', st: 3 },
  ghost: { num: '04', name: 'THE GHOST', nice: 'The Ghost', dist: 'invisible', a: '59BDC2', b: '089AA2', bg: 'ghost', sw: 'ghost', st: 4 },
  gamer: { num: '05', name: 'THE GAMER', nice: 'The Gamer', dist: 'a screen', a: '00B477', b: '59BDC2', bg: 'gamer', sw: 'gamer', st: 5 },
  question: { num: '06', name: 'THE QUESTION', nice: 'The Question', dist: '?', a: 'F2F2F2', b: '797979', bg: 'question', sw: null, st: 6 },
};
const ORDER = ['smile', 'duel', 'bomber', 'radar', 'ghost', 'gamer', 'question'];
const OPENER = { smile: 'smile', duel: 'duel', bomber: 'doctrine', radar: 'radar', ghost: 'ghost', gamer: 'helm_a', question: 'distance' };
const SLIDE_NO = {}; SCRIPT.forEach((s, i) => { SLIDE_NO[s.id] = i + 1; });
const NSL = SCRIPT.length;

const pres = new pptxgen();
pres.layout = 'LAYOUT_WIDE';
pres.author = 'PDO';
pres.company = 'Petroleum Development Oman';
pres.title = 'The Distance: the F-35 and a century of air war';
pres.theme = { headFontFace: F.head, bodyFontFace: F.body };
pres.defineSlideMaster({ title: 'CANVAS', background: { color: '0B0F10' }, objects: [] });

const ANIM = {};
let SN = 0, K = 0, _sec = null;
const nm = (n) => n || ('o' + (++K));
function newSlide(id, section) {
  SN++;
  if (SCRIPT[SN - 1].id !== id) throw new Error(`slide order mismatch at ${SN}: ${id} vs ${SCRIPT[SN - 1].id}`);
  if (section) { pres.addSection({ title: section }); _sec = section; }
  const s = pres.addSlide({ masterName: 'CANVAS', sectionTitle: _sec });
  s._no = SN; s._id = id;
  ANIM[SN] = { steps: [], transition: 'morph', glow: {}, grad: {}, tilt: {}, tglow: {} };
  s.addNotes(SCRIPT[SN - 1].text.replace(/\[CLICK\]/g, '▶ CLICK').replace(/\[PAUSE\]/g, '(pause)'));
  return s;
}
const AN = (s) => ANIM[s._no];
const anim = (s, st) => AN(s).steps.push(st);
const steps = (s, arr) => arr.forEach(st => anim(s, st));
const trans = (s, t, dur, snd) => { AN(s).transition = t; if (dur) AN(s).tdur = dur; if (snd) AN(s).tsnd = snd; };
// corporate restraint: glows stay soft and low
const glow = (s, name, color, rad = 8, alpha = 60) => { AN(s).glow[name] = { color, rad: Math.min(rad, 6), alpha: Math.min(alpha, 32) }; };
const tglow = (s, name, color, rad = 6, alpha = 55) => { AN(s).tglow[name] = { color, rad: Math.min(rad, 5), alpha: Math.min(alpha, 30) }; };
const grad = (s, name, c1, c2) => { AN(s).grad[name] = [c1, c2]; };
const tilt = (s, name, y, x = 0, z = 0) => { AN(s).tilt[name] = { x, y, z }; };

function T(s, text, o, name) {
  if (name === 'Title' && !o.align) o = Object.assign({ align: 'left' }, o);
  // readable at presentation distance: 10 pt minimum for content (chrome 9 pt, credits 7 pt)
  const minSz = /^Credit|^Note/.test(name || '') ? 7 : (/^fb_|^Hint|^nav/.test(name || '') ? 9 : 10);
  if (o.fontSize && o.fontSize < minSz) o = Object.assign({}, o, { fontSize: minSz });
  s.addText(text, Object.assign({ isTextBox: true, fontFace: F.body, color: INK, margin: 0, valign: 'top', fit: 'none' }, o, { objectName: nm(name) }));
  return name;
}
const shp = (s, type, o, name) => { s.addShape(type, Object.assign({ line: { type: 'none' } }, o, { objectName: nm(name) })); return name; };
const rect = (s, o, n) => shp(s, pres.ShapeType.rect, o, n);
const rrect = (s, o, n) => shp(s, pres.ShapeType.roundRect, Object.assign({ rectRadius: 0.12 }, o), n);
const oval = (s, o, n) => shp(s, pres.ShapeType.ellipse, o, n);
function line(s, x1, y1, x2, y2, o, name) {
  s.addShape(pres.ShapeType.line, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.max(Math.abs(x2 - x1), 0.001), h: Math.max(Math.abs(y2 - y1), 0.001), flipH: x2 < x1, flipV: y2 < y1, line: Object.assign({ color: INK, width: 0.75 }, o), objectName: nm(name) });
  return name;
}
function poly(s, pts, o, name) {
  const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const minx = Math.min(...xs), miny = Math.min(...ys);
  const points = pts.map((p, i) => ({ x: p[0] - minx, y: p[1] - miny, ...(i === 0 ? { moveTo: true } : {}) }));
  if (!o.open) points.push({ close: true });
  const oo = Object.assign({}, o); delete oo.open;
  s.addShape(pres.ShapeType.custGeom, Object.assign({ x: minx, y: miny, w: Math.max(Math.max(...xs) - minx, 0.01), h: Math.max(Math.max(...ys) - miny, 0.01), points, line: { type: 'none' } }, oo, { objectName: nm(name) }));
  return name;
}
// arc segment (blockArc): centre, radius, thickness, start angle (deg, 0 = 12 o'clock, clockwise), sweep
function arc(s, cx, cy, r, th, a0, sweep, o, name) {
  const st = ((a0 - 90) % 360 + 360) % 360, en = ((a0 + sweep - 90) % 360 + 360) % 360;
  return shp(s, pres.ShapeType.blockArc, Object.assign({ x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, angleRange: [st, en], arcThicknessRatio: Math.min(th / r, 1) }, o), name);
}
function img(s, file, o, name) { s.addImage(Object.assign({ path: A + file }, o, { objectName: nm(name) })); return name; }
const PNGSZ = {};
function pngSize(file) {
  if (PNGSZ[file]) return PNGSZ[file];
  const b = fs.readFileSync(A + file);
  if (file.endsWith('.png')) PNGSZ[file] = [b.readUInt32BE(16), b.readUInt32BE(20)];
  else { // jpeg SOF scan
    let i = 2; while (i < b.length) { const m = b[i + 1], len = b.readUInt16BE(i + 2); if (m >= 0xC0 && m <= 0xC3) { PNGSZ[file] = [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)]; break; } i += 2 + len; }
  }
  return PNGSZ[file];
}
const arOf = (file) => { const [w, h] = pngSize(file); return h / w; };
// place an image by width, keeping its own proportions
function pic(s, file, x, y, w, o = {}, name) { const h = w * arOf(file); img(s, file, Object.assign({ x, y, w, h }, o), name); return h; }
// photo placed to cover a box (cropped, never stretched)
function cover(s, file, x, y, w, h, o, name) { img(s, file, Object.assign({ x, y, w, h, sizing: { type: 'cover', w, h } }, o), name); return name; }
function logo(s, x, y, w, name, full) {
  s.addImage({ path: full ? LOGO_DARKTEXT : LOGO_WHITETEXT, x, y, w, h: w * LOGO_AR, altText: 'Petroleum Development Oman logo', objectName: nm(name) });
}
// jet silhouette from the 3D render's own outline. dir: 'right' or 'up'
function jet(s, cx, cy, len, dir, o, name) {
  const asp = PLAN.aspect, span = len * asp;
  const pts = PLAN.outline.map(([u, v]) => dir === 'up' ? [cx - span / 2 + u * span, cy - len / 2 + v * len] : [cx + len / 2 - v * len, cy - span / 2 + u * span]);
  return poly(s, pts, o, name);
}

// ------------- template chrome -------------
function bgImg(s, ch, name = 'bg') { s._ch = ch; img(s, `bg_${CH[ch].bg}.jpg`, { x: 0, y: 0, w: W, h: H, altText: '' }, name); }
function swoosh(s, ch) { if (CH[ch].sw) img(s, `swoosh_${CH[ch].sw}.png`, { x: -1.55, y: -1.02, w: 3.3, h: 1.78, altText: '' }, '!!swoosh'); }
// PDO template header: the light-grey curved tab (template layout 'Freeform 41') carrying the full-colour logo
const TAB = { w: 5.45, h: 1.5 };
function midLogo(s) {
  img(s, 'tab.png', { x: W - TAB.w, y: 0, w: TAB.w, h: TAB.h, altText: '' }, 'fb_tab');
  logo(s, LOGO_MID.x, LOGO_MID.y, LOGO_MID.w, 'fb_logo', true);
}
// bottom bar: progress track with jet marker, map link, chapter label
function bottomBar(s, ch, hubNo) {
  const c = CH[ch];
  const frac = (s._no - 1) / (NSL - 1), x0 = 0.6, len = 12.13, xe = x0 + Math.max(0.06, frac * len);
  line(s, x0, 7.08, x0 + len, 7.08, { color: LINE, width: 1.25 }, 'trk');
  rect(s, { x: x0, y: 7.057, w: xe - x0, h: 0.046, fill: { color: c.a } }, '!!prog');
  glow(s, '!!prog', c.a, 5, 55);
  jet(s, xe + 0.14, 7.08, 0.28, 'right', { fill: { color: INK } }, '!!marker');
  T(s, '◂  MISSION MAP', { x: 0.6, y: 7.25, w: 2.2, h: 0.2, fontFace: F.semi, fontSize: 8, charSpacing: 3, color: DIM, hyperlink: { slide: hubNo, tooltip: 'Back to the mission map' } }, 'fb_map');
  if (c.num) T(s, [{ text: `${c.num} · ${c.name}`, options: { color: MUTE } }, { text: `     DISTANCE: ${c.dist.toUpperCase()}`, options: { color: c.a, bold: true } }],
    { x: 7.2, y: 7.25, w: 5.53, h: 0.2, fontFace: F.semi, fontSize: 8, charSpacing: 3, align: 'right' }, 'fb_ch');
}
function chrome(s, ch, hubNo) { swoosh(s, ch); midLogo(s); bottomBar(s, ch, hubNo); }
function header(s, ch, title, slogan, o = {}) {
  const c = CH[ch];
  T(s, `${c.num}  ·  ${c.name}`, { x: M, y: 0.58, w: 6.6, h: 0.24, fontFace: F.semi, fontSize: 10.5, charSpacing: 4, color: c.a }, 'Kicker');
  T(s, title, Object.assign({ x: M, y: 0.86, w: 7.1, h: 0.72, fontFace: F.semi, bold: false, fontSize: 32, color: INK }, o), 'Title');
  if (slogan) T(s, slogan, { x: M + 0.02, y: 1.58, w: 7.0, h: 0.4, fontFace: F.light, fontSize: 16, color: c.b }, 'Slogan');
}
function credit(s, text, y = 6.8) { T(s, text, { x: M, y, w: 12.1, h: 0.18, valign: 'bottom', fontFace: F.body, fontSize: 6.5, color: DIM }, 'Credit'); }
function card(s, x, y, w, h, color, name, alpha = 40) {
  rrect(s, { x, y, w, h, rectRadius: 0.14, fill: { color: '1F2729', transparency: 25 }, line: { color, width: 1.25 } }, name);
  glow(s, name, color, 7, alpha);
  return name;
}
// round icon (example's white circle with a coloured glyph)
function icon(s, x, y, d, glyph, color, name) {
  oval(s, { x, y, w: d, h: d, fill: { color: 'FFFFFF' }, line: { color, width: 2 } }, name);
  glow(s, name, color, 8, 55);
  T(s, glyph, { x, y: y + 0.005, w: d, h: d, fontFace: F.semi, fontSize: d * 22, bold: true, color, align: 'center', valign: 'middle' }, name + 'G');
}
function photo(s, file, x, y, w, h, color, name, o = {}) {
  cover(s, file, x, y, w, h, o, name);
  rect(s, { x, y, w, h, line: { color, width: 1.5 } }, name + 'F');
  glow(s, name + 'F', color, 9, 45);
  return name;
}
const hubOf = (ch) => SLIDE_NO['hub' + Math.min(ORDER.indexOf(ch) + 1, 6)];

module.exports = { pres, ANIM, SCRIPT, SLIDE_NO, NSL, W, H, M, F, INK, MUTE, DIM, LINE, NAVY, CH, ORDER, OPENER, LOGO_MID, XP, SHARDS, PLAN, PASS1,
  newSlide, anim, steps, trans, glow, tglow, grad, tilt, T, shp, rect, rrect, oval, line, poly, arc, img, pic, cover, logo, jet, arOf,
  bgImg, swoosh, midLogo, bottomBar, chrome, header, credit, card, icon, photo, hubOf, AN };
