/* THE LAST LIGHT — procedural 2.5D animated short.
 * Everything is drawn from code: a perspective camera over a layered 3D world,
 * depth-of-field by depth buckets, character lighting, rain, fog and moonlight.
 * render(t) is deterministic: the same t always gives the same frame.
 */
'use strict';
const W = 1920, H = 1080, FPS = 24, DUR = 50;
const F = 1150;                       // focal length in px
const BAR = 138;                      // 2.39:1 letterbox bars
const TAU = Math.PI * 2;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');

/* ---------------------------------------------------------------- utils */
function mulberry32(a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const sstep = (a, b, t) => { t = clamp((t - a) / (b - a)); return t * t * (3 - 2 * t); };
const eio = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const eout = t => 1 - Math.pow(1 - t, 3);
const ein = t => t * t * t;
function hash(n) { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }
function vnoise(x, seed = 0) { const i = Math.floor(x), f = x - i, u = f * f * (3 - 2 * f); return lerp(hash(i + seed * 57.31), hash(i + 1 + seed * 57.31), u) * 2 - 1; }
function fbm(x, seed = 0) { return vnoise(x, seed) * .6 + vnoise(x * 2.3, seed + 3) * .3 + vnoise(x * 5.1, seed + 7) * .1; }
// keyframe track: [[t, v, ease?], ...]  ease applies to the segment ending at that key
function trk(keys, t) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const [b, vb, e] = keys[i];
    if (t <= b) {
      const [a, va] = keys[i - 1];
      if (b - a < 1e-6) return vb;
      let u = (t - a) / (b - a);
      u = e === 'lin' ? u : e === 'in' ? ein(u) : e === 'out' ? eout(u) : e === 'step' ? 0 : eio(u);
      return va + (vb - va) * u;
    }
  }
  return keys[keys.length - 1][1];
}
function ell(c, x, y, rx, ry, rot = 0) { c.beginPath(); c.ellipse(x, y, Math.max(rx, .001), Math.max(ry, .001), rot, 0, TAU); }
function circ(c, x, y, r) { c.beginPath(); c.arc(x, y, Math.max(r, .001), 0, TAU); }
const rgba = (r, g, b, a) => `rgba(${r | 0},${g | 0},${b | 0},${a.toFixed ? a.toFixed(4) : a})`;
function mk(w, h) { const c = document.createElement('canvas'); c.width = Math.max(1, Math.ceil(w)); c.height = Math.max(1, Math.ceil(h)); return c; }

/* ---------------------------------------------------------------- camera */
const cam = { x: 0, y: 0, z: -100, fz: 0, ap: 10, sh: 0 };
function P(x, y, z) { const d = z - cam.z; if (d < 4) return null; const s = F / d; return { x: W / 2 + (x - cam.x) * s, y: H / 2 + cam.sh - (y - cam.y) * s, s, d }; }
function blurAt(z) { const d = z - cam.z; if (d <= 1) return 30; const fd = cam.fz - cam.z; return Math.min(30, cam.ap * Math.abs(d - fd) / d); }

/* ---------------------------------------------------------------- dialogue / lip sync */
let DLG = [];
window.setDialogue = d => { DLG = d; };
function speech(spk, t) {
  for (const d of DLG) {
    if (d.speaker !== spk) continue;
    const i = Math.floor((t - d.start) * FPS);
    if (i >= 0 && i < d.env.length) return d.env[i];
  }
  return 0;
}

/* ================================================================ WORLD SETUP */
const NEST = { x: 1446, y: 58, z: 8.6, rimY: 65 };
const branchY = x => 52 + (1500 - x) * 0.06;
const pathZ = x => 4 + 9 * Math.sin(x / 260) + 5 * Math.sin(x / 97 + 1.3);

/* ---- tree sprite: bark, roots, moss, wet sheen ---- */
function makeTree(seed, w, h, R, fog, opts = {}) {
  const r = mulberry32(seed);
  const flare = w * (opts.flare || 0.9);
  const SW = (w * 1.2 + flare * 2.4) * R, SH = (h + 16) * R;
  const cnv = mk(SW, SH), c = cnv.getContext('2d');
  const ax = SW / 2, ay = SH - 8 * R;
  c.translate(ax, ay); c.scale(R, R);
  const edge = (y, side) => {
    const taper = 1 - 0.3 * (y / h);
    const fl = flare * Math.exp(-y / (w * 0.32));
    return w / 2 * taper + fl + fbm(y * 0.012 + side * 9.1, seed) * w * 0.07;
  };
  const col = (a, b, c2) => mixRGB(a, [62, 82, 104], fog);
  // roots (behind trunk silhouette, drawn first)
  const nr = 4 + (r() * 3 | 0);
  for (let i = 0; i < nr; i++) {
    const side = i % 2 ? 1 : -1;
    const len = w * (0.6 + r() * 0.9), th = w * (0.08 + r() * 0.08);
    const x0 = side * w * (0.2 + r() * 0.3);
    c.beginPath();
    c.moveTo(x0 - side * th * 2, -th * 4);
    c.quadraticCurveTo(x0 + side * len * 0.5, -th * 1.2, x0 + side * len, 1.5);
    c.quadraticCurveTo(x0 + side * len * 0.45, 1, x0 - side * th, 0.5);
    c.closePath();
    const g = c.createLinearGradient(0, -th * 4, 0, 2);
    g.addColorStop(0, css(col([30, 38, 44]))); g.addColorStop(1, css(col([12, 15, 17])));
    c.fillStyle = g; c.fill();
  }
  // trunk silhouette
  c.beginPath();
  for (let y = 0; y <= h; y += 3) c.lineTo(-edge(y, -1), -y);
  for (let y = h; y >= 0; y -= 3) c.lineTo(edge(y, 1), -y);
  c.closePath();
  const g = c.createLinearGradient(-w * 0.8, 0, w * 0.8, 0);
  g.addColorStop(0, css(col([9, 12, 15])));
  g.addColorStop(0.45, css(col([24, 31, 37])));
  g.addColorStop(0.8, css(col([46, 58, 68])));
  g.addColorStop(1, css(col([70, 88, 104])));
  c.fillStyle = g; c.fill();
  c.save(); c.clip();
  // bark grooves
  const n = (w * h) / 26 | 0;
  for (let i = 0; i < n; i++) {
    const y = r() * h, x = (r() * 2 - 1) * edge(y, 0) * 1.05;
    const len = 12 + r() * 60, wv = r() * 3;
    c.beginPath(); c.moveTo(x, -y);
    c.bezierCurveTo(x + wv, -y - len * .33, x - wv, -y - len * .66, x + wv * .5, -y - len);
    const lit = clamp((x / edge(y, 0) + 1) / 2);
    if (r() < .62) { c.strokeStyle = css(col([4, 6, 8]), 0.35 + r() * .35); c.lineWidth = .5 + r() * 2.2; }
    else { c.strokeStyle = css(col(mixRGB([60, 70, 78], [120, 140, 160], lit)), 0.10 + 0.18 * lit); c.lineWidth = .4 + r() * 1.1; }
    c.stroke();
  }
  // horizontal cracks
  for (let i = 0; i < n / 8; i++) {
    const y = r() * h, x = (r() * 2 - 1) * edge(y, 0);
    c.beginPath(); c.moveTo(x, -y); c.lineTo(x + 2 + r() * 6, -y + (r() - .5) * 1.5);
    c.strokeStyle = css(col([3, 4, 6]), .5); c.lineWidth = .6 + r(); c.stroke();
  }
  // knots
  for (let i = 0; i < 2 + r() * 3; i++) {
    const y = 40 + r() * (h - 80), x = (r() * 1.2 - .6) * edge(y, 0);
    ell(c, x, -y, 3 + r() * 6, 5 + r() * 9);
    c.fillStyle = css(col([6, 8, 10]), .7); c.fill();
    c.strokeStyle = css(col([70, 84, 96]), .25); c.lineWidth = 1.2; c.stroke();
  }
  // moss near base
  for (let i = 0; i < w * 4; i++) {
    const y = Math.pow(r(), 2.2) * h * .35, x = (r() * 2 - 1) * edge(y, 0);
    circ(c, x, -y, .8 + r() * 3.5);
    c.fillStyle = css(col(mixRGB([18, 44, 30], [52, 92, 64], r())), .18 + r() * .3); c.fill();
  }
  // wet sheen on the moonlit edge
  for (let i = 0; i < h / 6; i++) {
    const y = r() * h, e = edge(y, 1), x = e - 1 - r() * w * .18, len = 10 + r() * 40;
    c.beginPath(); c.moveTo(x, -y); c.lineTo(x + (r() - .5) * 2, -y - len);
    c.strokeStyle = css(col([170, 200, 230]), .06 + r() * .16); c.lineWidth = .4 + r() * 1.2; c.stroke();
  }
  // ground contact darkening
  const gg = c.createLinearGradient(0, 0, 0, -w * .5);
  gg.addColorStop(0, 'rgba(0,0,0,.55)'); gg.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = gg; c.fillRect(-w * 3, -w * .5, w * 6, w * .5 + 2);
  c.restore();
  // a few branch stubs / branches
  const nb = opts.branches ?? (1 + (r() * 3 | 0));
  for (let i = 0; i < nb; i++) {
    const y = h * (.35 + r() * .55), side = r() < .5 ? -1 : 1, x0 = side * edge(y, side) * .9;
    const len = w * (.6 + r() * 1.4);
    c.beginPath(); c.moveTo(x0, -y + 6); c.quadraticCurveTo(x0 + side * len * .6, -y - len * .1, x0 + side * len, -y - len * .45);
    c.lineTo(x0 + side * len, -y - len * .45 - 2);
    c.quadraticCurveTo(x0 + side * len * .5, -y - len * .2 - 6, x0, -y - 6);
    c.fillStyle = css(col([16, 20, 24])); c.fill();
  }
  return { cnv, SW, SH, ax, ay, R };
}
function mixRGB(a, b, t) { return [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)]; }
function css(c, a = 1) { return rgba(c[0], c[1], c[2], a); }

/* ---- foliage cluster sprite ---- */
function makeFoliage(seed, size, R, fog, opts = {}) {
  const r = mulberry32(seed);
  const S = size * R * 2.2, cnv = mk(S, S), c = cnv.getContext('2d');
  c.translate(S / 2, S / 2); c.scale(R, R);
  const n = opts.n || 140;
  for (let i = 0; i < n; i++) {
    const a = r() * TAU, rr = Math.sqrt(r()) * size * .85;
    const x = Math.cos(a) * rr, y = Math.sin(a) * rr * .7;
    const lit = clamp(.5 + (x - y) / (size * 2.4));
    const L = size * (.10 + r() * .09), rot = r() * TAU;
    c.save(); c.translate(x, y); c.rotate(rot);
    c.beginPath(); c.moveTo(-L, 0); c.quadraticCurveTo(0, -L * .42, L, 0); c.quadraticCurveTo(0, L * .42, -L, 0);
    const base = mixRGB(opts.dark || [10, 26, 18], opts.light || [44, 82, 62], lit * (.4 + r() * .6));
    c.fillStyle = css(mixRGB(base, [62, 82, 104], fog)); c.fill();
    if (lit > .55 && r() < .5) { c.strokeStyle = css(mixRGB([110, 150, 170], [62, 82, 104], fog), .35); c.lineWidth = L * .05; c.stroke(); }
    c.beginPath(); c.moveTo(-L * .9, 0); c.lineTo(L * .9, 0); c.strokeStyle = 'rgba(0,0,0,.25)'; c.lineWidth = L * .04; c.stroke();
    if (r() < .18) { circ(c, (r() - .5) * L, (r() - .5) * L * .3, L * .07); c.fillStyle = 'rgba(210,230,255,.75)'; c.fill(); }
    c.restore();
  }
  return { cnv, S, R };
}

/* ---- fern sprite ---- */
function makeFern(seed, size, R) {
  const r = mulberry32(seed);
  const S = size * 2.4 * R, cnv = mk(S, S), c = cnv.getContext('2d');
  c.translate(S / 2, S * .92); c.scale(R, R);
  const fronds = 6 + (r() * 4 | 0);
  for (let f = 0; f < fronds; f++) {
    const ang = -Math.PI / 2 + (f / (fronds - 1) - .5) * 2.3 + (r() - .5) * .3;
    const len = size * (.65 + r() * .4), curl = (ang + Math.PI / 2) * .6;
    const pts = [];
    for (let i = 0; i <= 20; i++) {
      const u = i / 20, a = ang + curl * u * u;
      const prev = pts[i - 1] || [0, 0];
      pts.push([prev[0] + Math.cos(a) * len / 20, prev[1] + Math.sin(a) * len / 20 + u * u * len * .02]);
    }
    c.beginPath(); c.moveTo(0, 0); pts.forEach(p => c.lineTo(p[0], p[1]));
    c.strokeStyle = 'rgb(22,44,30)'; c.lineWidth = size * .012; c.stroke();
    for (let i = 2; i < 20; i++) {
      const u = i / 20, [x, y] = pts[i], [x2, y2] = pts[i + 1];
      const a = Math.atan2(y2 - y, x2 - x), ll = size * .16 * Math.sin(u * Math.PI) * (1 - u * .4);
      for (const sd of [-1, 1]) {
        c.save(); c.translate(x, y); c.rotate(a + sd * 1.05);
        c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(ll * .5, -ll * .18, ll, 0); c.quadraticCurveTo(ll * .5, ll * .18, 0, 0);
        const lit = sd > 0 ? .7 : .35;
        c.fillStyle = css(mixRGB([12, 30, 20], [52, 96, 70], lit * (.6 + r() * .4))); c.fill();
        c.restore();
      }
    }
  }
  return { cnv, S, R, ax: S / 2, ay: S * .92 };
}

/* ---- branch silhouette sprite (for the moon) ---- */
function makeBranches(seed) {
  const r = mulberry32(seed), cnv = mk(1100, 700), c = cnv.getContext('2d');
  c.lineCap = 'round';
  function br(x, y, a, len, w, d) {
    if (d > 7 || w < .6) {
      for (let i = 0; i < 3; i++) { ell(c, x + (r() - .5) * 14, y + (r() - .5) * 14, 6 + r() * 5, 2.5 + r() * 2, r() * TAU); c.fillStyle = 'rgb(6,10,14)'; c.fill(); }
      return;
    }
    const x2 = x + Math.cos(a) * len, y2 = y + Math.sin(a) * len;
    c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo((x + x2) / 2 + (r() - .5) * len * .3, (y + y2) / 2 + (r() - .5) * len * .3, x2, y2);
    c.strokeStyle = 'rgb(6,9,13)'; c.lineWidth = w; c.stroke();
    const k = 2 + (r() < .4 ? 1 : 0);
    for (let i = 0; i < k; i++) br(x2, y2, a + (r() - .5) * 1.3, len * (.62 + r() * .2), w * .66, d + 1);
  }
  br(1100, 120, Math.PI + .25, 230, 22, 0);
  br(1100, 560, Math.PI - .35, 200, 16, 1);
  return cnv;
}

/* ---- nest sprites ---- */
function makeNest(seed, front) {
  const r = mulberry32(seed), R = 10, cnv = mk(46 * R, 26 * R), c = cnv.getContext('2d');
  c.translate(23 * R, 16 * R); c.scale(R, R); c.lineCap = 'round';
  // rim ellipse centre at (0,-7) rx 19 ry 5; bowl bottom at y=+2
  if (!front) {
    ell(c, 0, -7, 18, 4.6); c.fillStyle = 'rgb(30,22,14)'; c.fill();
    ell(c, 0, -6.6, 15.5, 3.6); c.fillStyle = 'rgb(58,44,30)'; c.fill();       // lining
    for (let i = 0; i < 40; i++) { const a = r() * TAU; ell(c, Math.cos(a) * 13 * r(), -6.6 + Math.sin(a) * 3 * r(), 1.5, .6, r() * 3); c.fillStyle = `rgba(${150 + r() * 40},${135 + r() * 30},${110 + r() * 30},.22)`; c.fill(); }
    for (let i = 0; i < 70; i++) {
      const a = Math.PI + r() * Math.PI, x = Math.cos(a) * 18, y = -7 + Math.sin(a) * 4.6;
      c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + (r() - .5) * 8, y - 1 - r() * 2, x + (r() - .5) * 12, y + (r() - .5) * 2);
      c.strokeStyle = `rgb(${50 + r() * 50},${36 + r() * 36},${22 + r() * 20})`; c.lineWidth = .3 + r() * .6; c.stroke();
    }
  } else {
    c.beginPath(); c.ellipse(0, -7, 19, 5, 0, 0, Math.PI); c.lineTo(-17, -7);
    c.bezierCurveTo(-18, 2, -8, 4, 0, 3.6); c.bezierCurveTo(8, 4, 18, 2, 19, -7); c.closePath();
    const g = c.createLinearGradient(0, -9, 0, 4); g.addColorStop(0, 'rgb(70,52,34)'); g.addColorStop(1, 'rgb(22,16,10)');
    c.fillStyle = g; c.fill();
    for (let i = 0; i < 230; i++) {
      const u = r(), x = lerp(-19, 19, u), yTop = -7 + Math.sqrt(1 - Math.pow(x / 19, 2)) * 5;
      const y = lerp(yTop, 3 - Math.pow(x / 19, 2) * 6, r());
      const L = 3 + r() * 9, a = (r() - .5) * .9;
      c.beginPath(); c.moveTo(x, y); c.quadraticCurveTo(x + Math.cos(a) * L * .5, y + Math.sin(a) * L * .5 - 1, x + Math.cos(a) * L, y + Math.sin(a) * L);
      const lt = clamp(1 - (y + 7) / 11);
      c.strokeStyle = `rgba(${52 + lt * 62 + r() * 26},${40 + lt * 44 + r() * 18},${24 + lt * 24},${.7 + r() * .3})`; c.lineWidth = .25 + r() * .7; c.stroke();
    }
    for (let i = 0; i < 10; i++) { ell(c, lerp(-16, 16, r()), lerp(-4, 2, r()), 1 + r() * 1.6, .5 + r() * .6, r()); c.fillStyle = `rgba(36,${60 + r() * 30},40,.35)`; c.fill(); }
    // stray twigs
    for (let i = 0; i < 8; i++) {
      const x = lerp(-19, 19, r()), y = -6 + r() * 4, L = 5 + r() * 6, a = (r() < .5 ? Math.PI : 0) + (r() - .5) * 1.2;
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * L, y + Math.sin(a) * L - 1);
      c.strokeStyle = 'rgb(70,52,34)'; c.lineWidth = .35; c.stroke();
    }
  }
  return { cnv, R, ax: 23 * R, ay: 16 * R };
}

/* ---- noise tiles for film grain ---- */
const GRAIN = [];
for (let k = 0; k < 4; k++) {
  const g = mk(256, 256), gc = g.getContext('2d'), id = gc.createImageData(256, 256), r = mulberry32(900 + k);
  for (let i = 0; i < id.data.length; i += 4) { const v = 128 + (r() - .5) * 255; id.data[i] = id.data[i + 1] = id.data[i + 2] = v; id.data[i + 3] = 255; }
  gc.putImageData(id, 0, 0); GRAIN.push(g);
}

/* ---- populate the world ---- */
const TREES = [];
(function () {
  const r = mulberry32(42);
  TREES.push({ x: -78, z: 72, w: 122, h: 900, spr: makeTree(7, 122, 900, 3, 0, { flare: 1.25, branches: 3 }), hero: 1 });
  TREES.push({ x: 1532, z: 58, w: 96, h: 900, spr: makeTree(19, 96, 900, 3, 0, { flare: 1.0, branches: 2 }), hero: 2 });
  const fixed = [[-330, 210, 70], [260, 260, 64], [-560, 120, 58], [520, 160, 80], [880, 240, 70], [1180, 150, 62],
                 [1820, 170, 88], [2100, 330, 76], [700, 420, 90], [-900, 330, 84], [1350, 420, 70], [-200, 520, 96],
                 [380, 640, 80], [1000, 700, 94], [1700, 560, 74], [-700, 760, 90], [-1300, 420, 100], [2400, 500, 84],
                 // trees the opening dolly glides between
                 [-1500, -1200, 84], [-560, -1300, 70], [-1250, -650, 60], [-420, -820, 66], [-1650, -300, 92], [-150, -400, 50], [-980, -150, 56],
                 [-2000, 150, 90], [-2300, 600, 110], [2700, 250, 90]];
  for (const [x, z, w] of fixed) {
    const fog = clamp((z - 150) / 1600, 0, .6);
    TREES.push({ x, z, w, h: 820 + r() * 300, spr: makeTree(1000 + x * 7 + z, w, 1100, z < 0 ? 1.6 : 2, fog) });
  }
  for (let i = 0; i < 26; i++) {
    const x = -2600 + r() * 5600, z = 800 + r() * 900, w = 50 + r() * 70;
    TREES.push({ x, z, w, h: 1000, spr: makeTree(2000 + i, w, 1100, 1.2, clamp((z - 150) / 1600, 0, .7)) });
  }
})();
const FAR = []; // distant silhouettes, drawn as simple shapes
(function () { const r = mulberry32(77); for (let i = 0; i < 170; i++) FAR.push({ x: -5200 + r() * 11000, z: 1800 + r() * 3600, w: 30 + r() * 90, lean: (r() - .5) * .05, s: r() }); FAR.sort((a, b) => b.z - a.z); })();
const FOL = [0, 1, 2, 3, 4, 5].map(i => makeFoliage(300 + i, 60, 3, 0, { n: 160 }));
const FOLD = [0, 1, 2].map(i => makeFoliage(400 + i, 60, 1.6, .5, { n: 120 }));
const FERNS = [0, 1, 2, 3].map(i => makeFern(500 + i, 40, 5));
const BRANCHES = makeBranches(11);
const NEST_B = makeNest(5, false), NEST_F = makeNest(5, true);
const CANOPY = [];
(function () { const r = mulberry32(88); for (let i = 0; i < 70; i++) CANOPY.push({ x: -3000 + r() * 6500, y: 620 + r() * 700, z: 300 + r() * 2600, size: 180 + r() * 260, k: i % 3, rot: r() * TAU }); })();
const BUSHES = [];
(function () {
  const r = mulberry32(99);
  const fixed = [[-150, 30, 26, 0], [-40, 40, 16, 1], [110, 20, 22, 2], [240, 70, 30, 3], [1260, 48, 22, 0], [1600, 30, 26, 1], [1400, 70, 18, 2]];
  for (const [x, z, s, k] of fixed) BUSHES.push({ x, z, s, k, fern: true });
  for (let i = 0; i < 70; i++) {
    const x = -1300 + r() * 3200, z = -60 + r() * 600;
    if (Math.abs(z - pathZ(x)) < 40) continue;
    if (x > -120 && x < 120 && z < 60) continue;
    if (x > 1330 && x < 1560 && z < 30) continue;
    BUSHES.push({ x, z, s: 16 + r() * 22, k: i % 4, fern: r() < .6 });
  }
  for (let i = 0; i < 60; i++) BUSHES.push({ x: -2600 + r() * 3000, z: -2300 + r() * 2200, s: 40 + r() * 50, k: i % 4, fern: r() < .7 });
  // foreground ferns that wipe past the travelling camera
  for (const [x, z] of [[560, -90], [760, -110], [900, -70], [1100, -95], [1240, -80]]) BUSHES.push({ x, z, s: 40, k: (x / 10) % 4 | 0, fern: true, fg: true });
})();
const LITTER = [], GRASS = [], FLOWERS = [], STONES = [];
(function () {
  const r = mulberry32(123);
  for (let i = 0; i < 2600; i++) LITTER.push({ x: -1400 + r() * 3300, z: -120 + Math.pow(r(), 1.6) * 700, a: r() * TAU, s: 1.5 + r() * 3.5, c: r() });
  // dense litter around the two hero spots
  for (const [cx, cz] of [[0, 10], [1360, 10]]) for (let i = 0; i < 700; i++) LITTER.push({ x: cx + (r() - .5) * 320, z: cz + (r() - .5) * 120, a: r() * TAU, s: .8 + r() * 2.2, c: r() });
  // the forest floor the opening dolly travels over
  for (let i = 0; i < 1400; i++) LITTER.push({ x: -2600 + r() * 3000, z: -2300 + r() * 2200, a: r() * TAU, s: 4 + r() * 8, c: r() });
  for (let i = 0; i < 700; i++) GRASS.push({ x: -2600 + r() * 3000, z: -2300 + r() * 2200, n: 4 + (r() * 5 | 0), h: 14 + r() * 26, ph: r() * TAU, c: r() });
  for (let i = 0; i < 1500; i++) {
    const x = -1400 + r() * 3300, z = -150 + Math.pow(r(), 1.4) * 650;
    if (Math.abs(z - pathZ(x)) < 22) continue;
    GRASS.push({ x, z, n: 3 + (r() * 5 | 0), h: 6 + r() * 14, ph: r() * TAU, c: r() });
  }
  for (let i = 0; i < 90; i++) {
    const x = -400 + r() * 2100, z = -20 + r() * 140;
    if (Math.abs(z - pathZ(x)) < 20) continue;
    FLOWERS.push({ x, z, h: 8 + r() * 9, ph: r() * TAU, c: r() });
  }
  for (const [x, z, h] of [[-46, -10, 9], [22, -14, 12], [-60, 6, 7], [-12, 24, 11], [28, 12, 8], [1370, 2, 10], [1300, -14, 9], [1415, 16, 12]]) FLOWERS.push({ x, z, h, ph: x, c: .5 });
  for (let i = 0; i < 160; i++) STONES.push({ x: -500 + r() * 2200, z: 0, s: 1 + r() * 3, c: r(), o: (r() - .5) * 30 });
})();
const PUDDLES = [{ x: -42, rx: 22, rz: 7 }, { x: 140, rx: 30, rz: 8 }, { x: 520, rx: 40, rz: 9 }, { x: 860, rx: 34, rz: 8 }, { x: 1180, rx: 46, rz: 10 }, { x: 1385, rx: 26, rz: 7 }];

/* ================================================================ TIMELINE */
// Rain, wind, moonlight
const rainAmt = t => trk([[0, 1], [8, .85], [14, .65], [22, .5], [32, .42], [37, .25], [41.5, 0]], t);
const wind = t => .55 + .45 * vnoise(t * .35, 3);
const moonClear = t => trk([[0, .3], [30, .4], [41, .55], [45, .7], [48.5, 1]], t);
const nightLift = t => trk([[0, 0], [43.5, 0], [48.5, 1]], t);

// ---- LUMI ----
const LX = [[0, -1150], [3.3, -265, 'out'], [3.31, -140], [4.75, -37, 'out'], [12.6, -37], [13.7, -23], [21.4, -23], [22.7, 40], [24.8, 60, 'out'], [27.35, 60], [27.9, 98, 'in'],
  [27.92, 700], [32, 1300, 'lin'], [34.4, 1430], [38.7, 1432], [39.75, 1463, 'out'], [50, 1463]];
const LY = [[0, 150], [3.3, 80, 'out'], [3.31, 70], [4.75, 45, 'out'], [12.6, 45], [13.7, 35], [21.4, 35], [22.7, 46], [24.8, 41], [27.35, 41], [27.9, 50],
  [27.92, 40], [32, 50], [34.4, 90], [38.7, 90], [39.75, 69.0, 'out'], [50, 69.0]];
const LZ = [[0, 520], [3.3, 150, 'out'], [3.31, 30], [4.75, -9, 'out'], [31.5, -9], [34.4, 7.8], [50, 7.8]];
const LDIR = [[0, 1], [23.9, 1], [24.25, -1], [27.3, -1], [27.6, 1], [39.75, 1], [40.1, -1], [50, -1]];
const LGLOW = [[0, 0], [.9, 0], [1.9, .85], [12.6, .85], [13.7, 1.02], [17.3, .96], [18.3, .9], [19.3, .55], [20.3, .62], [21.0, .95], [22, 1.05], [24.6, .82], [26.7, 1.3], [27.6, 1.1],
  [32, .85], [34.4, .8], [38.6, .55], [39.8, .5], [41.7, .42], [42.05, .72], [42.6, .1], [44.4, .1], [44.9, .2], [46.4, .62], [50, .62]];
function lumiState(t) {
  const s = {};
  s.x = trk(LX, t); s.y = trk(LY, t); s.z = trk(LZ, t);
  s.dir = trk(LDIR, t);
  const flying = !(t > 39.75);
  // hover bob (not during landing)
  const struggle = sstep(38.2, 38.7, t) * (1 - sstep(39.6, 39.8, t));
  if (flying) { s.y += Math.sin(t * 2.3) * 1.1 * (t > 4 ? 1 : .3) + struggle * (Math.sin(t * 7.3) * 2.2 + vnoise(t * 3, 5) * 2); s.x += Math.sin(t * 1.7) * .6; }
  // glow with flicker
  let L = trk(LGLOW, t);
  const fl1 = sstep(18.1, 18.4, t) * (1 - sstep(20.6, 21, t));
  const fl2 = sstep(38.4, 38.8, t) * (1 - sstep(42.7, 43, t));
  const fl = Math.max(fl1, fl2 * .8);
  if (fl > 0) { const n = vnoise(t * 14, 2); L *= 1 - fl * clamp((n + .2) * 1.4, 0, .75); }
  if (t > 42.05 && t < 42.6) L *= .55 + .45 * Math.abs(Math.sin((t - 42.05) * 26)); // final flicker
  s.L = Math.max(0, L);
  // wings
  s.flapF = flying ? (t < 4.75 ? 28 : t < 5.2 ? lerp(28, 16, (t - 4.75) / .45) : 16) : 0;
  if (t > 21.4 && t < 32.6) s.flapF = 26;
  if (struggle > 0) s.flapF = lerp(16, 7.5, struggle);
  s.flap = flying ? 1 : 0;
  s.blurWings = s.flapF > 12;
  // body tilt
  const vx = (trk(LX, t + .05) - trk(LX, t - .05)) * 10;
  s.tilt = flying ? clamp(vx * .0025, -.25, .3) * s.dir : 0;
  s.tilt += -.18 * sstep(17.4, 18.0, t) * (1 - sstep(20.3, 20.8, t));   // curl to look at the lantern
  // eyes / expression
  s.wide = trk([[0, 0], [3.95, 0], [4.35, 1], [5.4, .5], [6.6, .1], [22.5, .1], [22.9, .5], [23.8, .1], [32.5, .1], [33.0, .4], [34, .1]], t);
  s.ant = trk([[0, .2], [4.0, .2], [4.35, 1], [6.2, .6], [12, .5], [17.4, .4], [18.6, -.2], [20.6, -.2], [21.0, .7], [25.6, .7], [26.6, 1], [28, .6], [38.4, .4], [39.6, -.4], [42.6, -.7], [44.6, -.7], [45.8, .3], [50, .3]], t);
  s.worry = trk([[0, 0], [5.6, 0], [6.0, .35], [7.6, .35], [8.5, .5], [12.4, .5], [13.4, 0], [17.6, 0], [18.4, .9], [20.3, .9], [20.8, 0], [38.6, 0], [39.4, .3], [43, .3], [45.4, 0]], t);
  s.smile = trk([[0, .25], [5.4, 0], [6.2, -.1], [12.4, -.1], [13.6, .45], [14.4, .6], [16.4, .9], [17.4, .5], [18.2, 0], [20.3, -.25], [20.9, 1], [21.5, .7], [25.4, .55], [27.2, .9], [38.6, .3], [40.2, .7], [42.6, .55], [45.4, .9]], t);
  s.droop = trk([[0, 0], [38.4, 0], [39.6, .32], [42.7, .55], [44.7, .55], [46.0, .1], [50, .1]], t);
  s.mouth = clamp(speech('lumi', t) * .95);
  s.arm = trk([[0, 0], [12.9, 0], [13.6, .8], [16.4, .7], [17.2, 0], [26.1, 0], [26.6, .9], [27.3, 0], [40.3, 0], [40.8, .5], [42.3, .3], [43, 0]], t);
  s.headTilt = trk([[0, 0], [4.8, 0], [5.4, .22], [7.4, .18], [8.4, .05], [14.2, .05], [15.2, -.1], [16.4, .1], [18, .1], [21, -.05], [40.2, 0], [41, .2], [50, .2]], t);
  // look target
  let look = [1, 0];
  const lookAt = (x, y) => { const dx = (x - s.x) * s.dir, dy = -(y - s.y); const m = Math.hypot(dx, dy) || 1; return [dx / m, dy / m]; };
  if (t > 4.2 && t < 17.4) look = lookAt(0 - 5, 30);
  if (t >= 17.4 && t < 20.5) look = [-.55, .85];
  if (t >= 20.5 && t < 21.5) look = lookAt(-4, 30);
  if (t >= 21.5 && t < 22.6) look = [1, .1];
  if (t >= 22.6 && t < 27.4) look = lookAt(trk(NX, t), 28);
  if (t >= 32 && t < 34.5) look = lookAt(NEST.x, NEST.rimY);
  if (t >= 34.5 && t < 38.6) look = lookAt(1335, 28);
  if (t >= 38.6 && t < 39.7) look = [.3, .9];
  if (t >= 39.7 && t < 43.2) look = lookAt(1335, 30);
  if (t >= 43.2) look = lookAt(NEST.x + 3, 82);
  s.lx = look[0]; s.ly = look[1];
  s.blink = blinkAt(t, [2.0, 6.9, 11.1, 16.8, 21.25, 24.4, 29.5, 33.9, 37.6, 41.0, 46.7], t > 39 ? .3 : .16);
  s.legs = flying ? 0 : 1;
  return s;
}
function blinkAt(t, list, d) { for (const b of list) { if (t > b && t < b + d) { const u = (t - b) / d; return 1 - Math.abs(u * 2 - 1); } } return 0; }

// ---- NOAH ----
const NX = [[0, 0], [22.0, 0], [24.6, 32, 'lin'], [27.92, 32], [27.94, 610], [32, 1272, 'lin'], [33.5, 1335, 'out'], [43.0, 1335]];
function noahState(t) {
  const s = {};
  s.x = trk(NX, t); s.y = 0; s.z = 0; s.sq = 0;
  // hopping
  const hopping = (t > 22.0 && t < 24.6) || (t > 27.94 && t < 33.5);
  if (hopping) {
    const ph = (t * 2.7) % 1;
    s.y = 5.5 * Math.sin(ph * Math.PI);
    s.sq = ph < .12 ? (.12 - ph) * 1.2 : 0;
  }
  // flutter into the nest
  if (t >= 43.0) {
    const u = clamp((t - 43.0) / 1.3);
    const e = eio(u);
    s.x = lerp(1335, NEST.x - 2, e);
    s.y = lerp(0, NEST.y, eout(u)) + Math.sin(u * Math.PI) * 26;
    s.z = lerp(0, 8.4, e);
    s.sq = t > 44.3 && t < 44.6 ? Math.sin((t - 44.3) / .3 * Math.PI) * .12 : 0;
  }
  s.flutter = t > 42.95 && t < 44.35 ? 1 : 0;
  s.inNest = t >= 44.2;
  s.dir = trk([[0, -1], [21.6, -1], [21.85, 1], [50, 1]], t);
  s.breath = Math.sin(t * TAU / 2.6);
  s.shiver = trk([[0, 1], [5.2, 1], [6, .6], [8, .5], [12.4, .45], [14.5, .3], [16.5, .05], [44, 0], [50, 0]], t);
  s.headDown = trk([[0, .65], [5.15, .65], [5.5, .1, 'out'], [8.2, .1], [9.3, .2], [9.8, .55], [11.6, .5], [12.4, .25], [13.4, .2], [14.6, .45], [16.6, 0], [21.5, 0],
    [32.6, 0], [33.1, -.55], [35.6, -.6], [36.0, -.45], [43, -.4], [44.4, 0], [45.4, .1], [50, .1]], t);
  s.wing = trk([[0, 0], [8.2, 0], [8.55, .75], [8.8, .45], [9.05, .8], [9.4, -.35, 'in'], [10, -.3], [21, -.3], [21.6, -.2], [42.9, -.2], [44.4, -.1], [50, -.1]], t);
  s.wingTremble = trk([[0, .4], [5, .4], [8.4, 1], [9.4, .8], [12, .3], [16, .15], [50, .1]], t);
  s.worry = trk([[0, .8], [5.6, .9], [7.6, .7], [9.3, 1], [12.4, .85], [14.5, .6], [16.6, .15], [18.5, .2], [19.2, .75], [20.6, .8], [21.2, .4], [22.4, .9], [24.6, .9], [26.2, .4], [27.4, 0], [33, 0], [34.5, 0], [41.4, 0], [41.9, .6], [43, .4], [44.5, 0]], t);
  s.wide = trk([[0, .1], [5.2, .1], [5.45, .8], [6.4, .5], [7.6, .3], [12, .2], [32.9, .1], [33.3, .9], [35.4, .7], [36, .3], [50, .2]], t);
  s.squint = trk([[0, 0], [8.6, 0], [8.75, .7], [9.3, .4], [9.6, 0], [16.2, 0], [16.9, .35], [17.6, .2], [27.0, .2], [36.0, .1], [37.2, .55], [38.2, .35], [44.8, .4], [46.2, .75], [50, .75]], t);
  s.sad = trk([[0, .5], [9.3, .7], [12.4, .55], [14.6, .2], [16.6, 0], [50, 0]], t);
  s.mouth = clamp(speech('noah', t) * 1.0);
  s.headTilt = trk([[0, 0], [5.5, -.12], [7.5, -.15], [14.6, .1], [15.6, .18], [17.6, .12], [26.8, .1], [27.15, -.06], [27.4, .1], [36, .15], [37.6, .22], [44.6, .1], [46, .25], [50, .25]], t);
  s.eyeShine = trk([[0, 0], [12.6, 0], [13.6, .5], [17, .5], [32.8, .5], [33.4, 1], [38, 1], [43, .7], [46, 1]], t);
  // look
  let look = [-1, -.2];
  const L = lumiState(t);
  const lookAt = (x, y) => { const dx = (x - s.x) * s.dir, dy = -(y - (s.y + 28)); const m = Math.hypot(dx, dy) || 1; return [dx / m, dy / m]; };
  if (t < 5.3) look = [.4, .6];
  else if (t < 9.6) look = lookAt(L.x, L.y);
  else if (t < 12.2) look = [.5, .85];
  else if (t < 33.1) look = lookAt(L.x, L.y);
  else if (t < 35.7) look = lookAt(NEST.x, NEST.rimY + 8);
  else if (t < 43) look = lookAt(L.x, L.y);
  else if (t < 44.4) look = [1, -.3];
  else look = lookAt(L.x, L.y);
  if (t > 27.94 && t < 32.6) look = [1, -.1];
  s.lx = look[0]; s.ly = look[1];
  s.blink = blinkAt(t, [3.1, 7.45, 13.35, 17.9, 20.65, 26.25, 29.1, 34.3, 38.1, 41.6, 44.7], .17);
  s.wet = trk([[0, 1], [40, .8], [50, .3]], t);
  s.nod = t > 26.85 && t < 27.4 ? Math.sin((t - 26.85) / .55 * TAU) * .5 : 0;
  return s;
}

// ---- NEST glow / SPARK ----
const nestGlow = t => trk([[0, 0], [32.6, 0], [33.6, .9], [36, 1], [42, .9], [44.4, .75], [50, .8]], t);
const sparkAmt = t => trk([[0, 0], [44.45, 0], [44.9, 1], [50, 1]], t);

/* ================================================================ SHOTS */
// each returns camera {x,y,z,fz,ap}
const SHOTS = [
  [0, 3.38, (u, t, L) => ({ x: lerp(-1080, -700, eio(u)), y: lerp(160, 118, eio(u)), z: lerp(-2350, -1780, eio(u)), fz: L.z, ap: 7, sh: 150 })],
  [3.38, 5.1, (u, t, L) => ({ x: L.x + lerp(24, 10, u), y: L.y + 4, z: L.z - lerp(185, 150, eout(u)), fz: L.z, ap: 16 })],
  [5.1, 8.0, (u) => ({ x: lerp(-26, -14, eio(u)), y: lerp(42, 33, eio(u)), z: lerp(-178, -118, eio(u)), fz: -4, ap: 18 })],
  [8.0, 12.6, (u) => ({ x: lerp(5, 3, u), y: 26, z: lerp(-66, -58, eio(u)), fz: 0, ap: 26 })],
  [12.6, 14.1, (u) => ({ x: -13, y: 32, z: lerp(-106, -98, u), fz: -4, ap: 18 })],
  [14.1, 17.2, (u, t, L) => ({ x: -15, y: 34, z: lerp(-62, -56, eio(u)), fz: -9, ap: 26 })],
  [17.2, 21.4, (u, t, L) => ({ x: -21.5 - 1.2 * u, y: 33.5 - u, z: lerp(-50, -38, eio(u)), fz: -9, ap: 30 })],
  [21.4, 25.2, (u) => ({ x: lerp(2, 34, eio(u)), y: 37, z: lerp(-168, -150, u), fz: -2, ap: 13 })],
  [25.2, 27.9, (u, t, L) => ({ x: 53, y: 39, z: lerp(-64, -56, eio(u)), fz: -9, ap: 26 })],
  [27.9, 32.0, (u, t, L, N) => ({ x: (L.x + N.x) / 2 + 6, y: 32, z: -168, fz: -5, ap: 13 })],
  [32.0, 34.6, (u) => ({ x: lerp(1305, 1398, eio(u)), y: lerp(38, 66, eio(u)), z: lerp(-250, -292, eio(u)), fz: 4, ap: 10 })],
  [34.6, 38.2, (u) => ({ x: lerp(1338, 1336, u), y: 29, z: lerp(-66, -60, eio(u)), fz: 0, ap: 26 })],
  [38.2, 43.0, (u, t, L) => ({ x: lerp(1452, 1458, eio(u)), y: lerp(76, 71, eio(u)), z: lerp(-68, -58, eio(u)), fz: 7.8, ap: 24 })],
  [43.0, 50.01, (u, t) => {
    const p = eio(sstep(45.0, 50.0, t));
    return { x: lerp(1451, 1425, p), y: lerp(70, 150, p), z: lerp(-84, -1350, p), fz: 8, ap: lerp(20, 6, p) };
  }],
];
function setCamera(t, L, N) {
  cam.sh = 0;
  for (const [a, b, f] of SHOTS) if (t >= a && t < b) { Object.assign(cam, f((t - a) / (b - a), t, L, N)); break; }
  // subtle, slow "operator" drift (no shake)
  const k = Math.min(1, (cam.ap || 10) / 26) * .25 + .08; // drift scales with lens
  cam.x += vnoise(t * .4, 21) * k * 2.2 * Math.abs(cam.z) / 100;
  cam.y += vnoise(t * .35, 22) * k * 1.6 * Math.abs(cam.z) / 100;
}

/* ================================================================ LAYERED DRAWING (DOF) */
const buf = mk(W, H), bctx = buf.getContext('2d');
const cbuf = mk(W, H), cctx = cbuf.getContext('2d');
let curBlur = -1, dirty = false;
const LEVELS = [0, 1, 2, 3, 4.5, 6, 8, 11, 14, 18, 24, 30];
function quant(b) { let best = 0; for (const l of LEVELS) if (Math.abs(l - b) < Math.abs(best - b)) best = l; return best; }
function flush() {
  if (!dirty) return;
  ctx.save();
  if (curBlur >= 1) ctx.filter = `blur(${curBlur}px)`;
  ctx.drawImage(buf, 0, 0);
  ctx.restore();
  bctx.clearRect(0, 0, W, H); dirty = false;
}
function layer(z) { const q = quant(blurAt(z)); if (q !== curBlur) { flush(); curBlur = q; } dirty = true; return bctx; }

/* ================================================================ DRAW: ENVIRONMENT */
function drawSky(c, t) {
  const g = c.createLinearGradient(0, 0, 0, H);
  const lift = nightLift(t);
  g.addColorStop(0, css(mixRGB([5, 9, 18], [14, 26, 46], lift)));
  g.addColorStop(.45, css(mixRGB([16, 28, 46], [40, 62, 94], lift)));
  g.addColorStop(.62, css(mixRGB([30, 46, 66], [70, 96, 128], lift)));
  g.addColorStop(1, 'rgb(10,14,20)');
  c.fillStyle = g; c.fillRect(0, 0, W, H);
  // moon
  const mx = W * .74, my = BAR + 150 + cam.y * .02, mc = moonClear(t);
  let hg = c.createRadialGradient(mx, my, 10, mx, my, 520);
  hg.addColorStop(0, rgba(170, 195, 230, .30 * mc + .08)); hg.addColorStop(.25, rgba(110, 140, 185, .14 * mc + .04)); hg.addColorStop(1, 'rgba(60,80,120,0)');
  c.fillStyle = hg; c.fillRect(0, 0, W, H);
  circ(c, mx, my, 48);
  const mg = c.createRadialGradient(mx - 12, my - 14, 4, mx, my, 50);
  mg.addColorStop(0, 'rgb(250,252,255)'); mg.addColorStop(.8, 'rgb(214,224,240)'); mg.addColorStop(1, 'rgb(180,196,222)');
  c.fillStyle = mg; c.fill();
  // maria
  c.fillStyle = 'rgba(150,165,190,.35)';
  ell(c, mx - 14, my - 8, 14, 10, .4); c.fill(); ell(c, mx + 12, my + 10, 11, 8); c.fill(); ell(c, mx + 6, my - 18, 7, 5); c.fill();
  // clouds sliding over the moon
  for (let i = 0; i < 7; i++) {
    const cx = ((i * 331 + t * (14 + i * 3)) % 1700) - 300 + W * .18, cy = BAR + 70 + (i % 4) * 70;
    const a = (1 - mc) * (.55 + .3 * (i % 2));
    const cg = c.createRadialGradient(cx, cy, 10, cx, cy, 260);
    cg.addColorStop(0, rgba(28, 38, 56, a)); cg.addColorStop(.6, rgba(24, 34, 52, a * .6)); cg.addColorStop(1, 'rgba(20,30,46,0)');
    c.fillStyle = cg; ell(c, cx, cy, 300, 70); c.fill();
  }
  // branches crossing the moon
  c.drawImage(BRANCHES, mx - 760 - cam.x * .004, my - 250 - cam.y * .01, 1100, 700);
}

function drawGroundBase(c, t) {
  const hy = H / 2 + cam.sh + cam.y * F / 6000;
  const g = c.createLinearGradient(0, hy - 40, 0, H);
  const lf = nightLift(t);
  g.addColorStop(0, css(mixRGB([40, 56, 74], [78, 100, 128], lf))); g.addColorStop(.06, css(mixRGB([22, 30, 36], [40, 54, 66], lf)));
  g.addColorStop(.3, css(mixRGB([14, 19, 20], [24, 32, 38], lf))); g.addColorStop(1, 'rgb(8,11,11)');
  c.fillStyle = g; c.fillRect(0, hy - 40, W, H - hy + 40);
}

function drawFar(c, t) {
  const fogC = mixRGB([44, 60, 80], [70, 92, 120], nightLift(t));
  for (const f of FAR) {
    const p = P(f.x, 0, f.z); if (!p) continue;
    const w = f.w * p.s; if (p.x < -w * 3 || p.x > W + w * 3) continue;
    const top = P(f.x + f.lean * 1400, 1400, f.z);
    const fog = clamp((f.z - 1500) / 4200, .35, .85);
    c.beginPath(); c.moveTo(p.x - w / 2, p.y + 2); c.lineTo(top.x - w * .35, top.y); c.lineTo(top.x + w * .35, top.y); c.lineTo(p.x + w / 2, p.y + 2); c.closePath();
    c.fillStyle = css(mixRGB([12, 18, 24], fogC, fog)); c.fill();
  }
  // distant canopy band
  for (const k of CANOPY) {
    if (k.z < 1300) continue;
    drawFoliageAt(c, FOLD[k.k], k.x, k.y, k.z, k.size, k.rot * .1, .9, true);
  }
}

function drawFoliageAt(c, spr, x, y, z, size, rot, alpha = 1, moonGap = false) {
  const p = P(x, y, z); if (!p) return;
  const S = size * 2.2 * p.s;
  if (moonGap && Math.hypot(p.x - W * .74, p.y - (BAR + 150)) < S * .42 + 40) return;
  if (p.x + S < 0 || p.x - S > W || p.y + S < 0 || p.y - S > H) return;
  c.save(); c.globalAlpha = alpha; c.translate(p.x, p.y); c.rotate(rot);
  c.drawImage(spr.cnv, -S / 2, -S / 2, S, S); c.restore();
}

function drawTree(c, T, t) {
  const p = P(T.x, 0, T.z); if (!p) return;
  const sp = T.spr, k = p.s / sp.R;
  const x0 = p.x - sp.ax * k, w = sp.SW * k;
  if (x0 > W || x0 + w < 0) return;
  c.drawImage(sp.cnv, x0, p.y - sp.ay * k, w, sp.SH * k);
}

function fogLayer(c, t, z, n, a, seed) {
  const p0 = P(cam.x, 0, z); if (!p0) return;
  const half = (W / 2) / p0.s * 1.6, lift = nightLift(t);
  const col = mixRGB([70, 96, 126], [120, 150, 186], lift);
  for (let i = 0; i < n; i++) {
    const span = half * 2;
    let x = (hash(i + seed) * 9000 + t * (10 + 8 * wind(t))) % span;
    x = cam.x - half + ((x % span) + span) % span;
    const y = 10 + hash(i * 3 + seed) * 120, r = 140 + hash(i * 7 + seed) * 260;
    const p = P(x, y, z); if (!p) continue;
    const R = r * p.s;
    const g = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, R);
    const aa = a * (.6 + .4 * Math.sin(t * .3 + i)) * (1 + lift * .6);
    g.addColorStop(0, css(col, aa)); g.addColorStop(1, css(col, 0));
    c.fillStyle = g; ell(c, p.x, p.y, R, R * .45); c.fill();
  }
}

function godRays(c, t) {
  const mc = moonClear(t), lift = nightLift(t);
  const mx = W * .74, my = BAR + 150;
  c.save(); c.globalCompositeOperation = 'screen';
  for (let i = 0; i < 6; i++) {
    const a = 1.95 + i * .12 + Math.sin(t * .15 + i) * .015, spread = .025 + hash(i) * .03;
    const L = 2400;
    const g = c.createLinearGradient(mx, my, mx + Math.cos(a) * L * .32, my + Math.sin(a) * L * .32);
    const al = (.035 + .05 * hash(i + 4)) * (.4 + mc) * (1 + lift * 1.4) * (.75 + .25 * Math.sin(t * .4 + i * 2));
    g.addColorStop(0, rgba(150, 180, 220, al)); g.addColorStop(1, 'rgba(150,180,220,0)');
    c.fillStyle = g;
    c.beginPath(); c.moveTo(mx, my); c.lineTo(mx + Math.cos(a - spread) * L, my + Math.sin(a - spread) * L); c.lineTo(mx + Math.cos(a + spread) * L, my + Math.sin(a + spread) * L); c.closePath(); c.fill();
  }
  c.restore();
}

function groundProj(x, z) { const p = P(x, 0, z); if (!p) return null; p.g = clamp(cam.y / p.d, .02, 1); return p; }

function drawGroundBand(c, t, z0, z1, L) {
  const ws = wind(t);
  // path
  if (z0 <= 40 && z1 >= -30) {
    const xs = [], vh = (W / 2) / (F / Math.max(10, -30 - cam.z));
    for (let x = cam.x - vh * 2.2; x <= cam.x + vh * 2.2; x += Math.max(2, vh / 40)) xs.push(x);
    c.beginPath();
    let first = true;
    for (const x of xs) { const p = groundProj(x, Math.max(pathZ(x) + 26, cam.z + 6)); if (!p) continue; first ? c.moveTo(p.x, p.y) : c.lineTo(p.x, p.y); first = false; }
    for (let i = xs.length - 1; i >= 0; i--) { const x = xs[i]; const p = groundProj(x, Math.max(pathZ(x) - 24, cam.z + 6)); if (!p) continue; c.lineTo(p.x, p.y); }
    c.closePath();
    const pp = groundProj(cam.x, 4);
    c.save(); c.filter = `blur(${Math.min(40, 4 + (pp ? pp.s * 2.5 : 4)).toFixed(1)}px)`;
    c.fillStyle = 'rgba(46,44,38,.5)'; c.fill();
    c.restore();
    // stones on the path
    for (const s of STONES) {
      const p = groundProj(s.x, pathZ(s.x) + s.o); if (!p || p.x < -40 || p.x > W + 40) continue;
      ell(c, p.x, p.y, s.s * p.s, s.s * p.s * p.g * 1.4 + .3);
      c.fillStyle = css(mixRGB([40, 42, 44], [82, 90, 98], s.c), .8); c.fill();
      ell(c, p.x + s.s * p.s * .2, p.y - s.s * p.s * p.g * .5, s.s * p.s * .45, s.s * p.s * p.g * .4 + .2);
      c.fillStyle = 'rgba(170,195,220,.22)'; c.fill();
    }
    // puddles
    for (const q of PUDDLES) drawPuddle(c, t, q, L);
  }
  // litter
  for (const l of LITTER) {
    if (l.z < z0 || l.z >= z1) continue;
    const p = groundProj(l.x, l.z); if (!p || p.x < -20 || p.x > W + 20 || p.y > H + 10) continue;
    const r = l.s * p.s;
    ell(c, p.x, p.y, r, Math.max(.4, r * p.g * 1.6), l.a);
    c.fillStyle = css(mixRGB([34, 26, 16], [70, 52, 30], l.c), .85); c.fill();
    if (l.c > .7) { ell(c, p.x - r * .2, p.y - r * p.g * .3, r * .3, r * p.g * .3 + .2); c.fillStyle = 'rgba(160,190,220,.35)'; c.fill(); }
  }
  // grass tufts
  c.lineCap = 'round';
  for (const g of GRASS) {
    if (g.z < z0 || g.z >= z1) continue;
    const p = P(g.x, 0, g.z); if (!p || p.x < -60 || p.x > W + 60) continue;
    for (let i = 0; i < g.n; i++) {
      const off = (i - g.n / 2) * 1.3, hh = g.h * (.6 + hash(i + g.ph) * .5);
      const sway = (Math.sin(t * 1.6 + g.x * .02 + i) * .35 + vnoise(t * .8 + g.x * .01, 4) * .6) * ws * hh * .25;
      const bx = p.x + off * p.s, by = p.y;
      c.beginPath(); c.moveTo(bx, by);
      c.quadraticCurveTo(bx + (sway * .4 + off * .4) * p.s, by - hh * .6 * p.s, bx + (sway + off * .9) * p.s, by - hh * p.s);
      const lit = hash(i + g.ph * 3);
      c.strokeStyle = css(mixRGB([16, 34, 24], [60, 96, 78], lit * .7 + g.c * .3)); c.lineWidth = Math.max(.5, .7 * p.s); c.stroke();
      if (lit > .8) { circ(c, bx + (sway + off * .9) * p.s, by - hh * p.s, Math.max(.6, .45 * p.s)); c.fillStyle = 'rgba(200,225,255,.7)'; c.fill(); }
    }
  }
  // little bell flowers
  for (const f of FLOWERS) {
    if (f.z < z0 || f.z >= z1) continue;
    const p = P(f.x, 0, f.z); if (!p || p.x < -40 || p.x > W + 40) continue;
    const sway = Math.sin(t * 1.3 + f.ph) * 1.4 * ws;
    const tx = p.x + sway * p.s, ty = p.y - f.h * p.s;
    c.beginPath(); c.moveTo(p.x, p.y); c.quadraticCurveTo(p.x, ty + f.h * .3 * p.s, tx, ty);
    c.strokeStyle = 'rgb(30,58,40)'; c.lineWidth = Math.max(.6, .5 * p.s); c.stroke();
    c.save(); c.translate(tx, ty); c.rotate(.5 + sway * .1);
    const r = 1.6 * p.s;
    c.beginPath(); c.moveTo(-r, 0); c.quadraticCurveTo(-r * 1.1, r * 1.6, -r * .2, r * 1.7); c.lineTo(r * .2, r * 1.7); c.quadraticCurveTo(r * 1.1, r * 1.6, r, 0); c.closePath();
    c.fillStyle = css(mixRGB([96, 110, 168], [150, 162, 210], f.c), .85); c.fill();
    circ(c, r * .4, r * .4, r * .16); c.fillStyle = 'rgba(220,235,255,.6)'; c.fill();
    c.restore();
  }
}

function drawPuddle(c, t, q, L) {
  const z = pathZ(q.x) + 2;
  const p = groundProj(q.x, z); if (!p || p.x < -400 || p.x > W + 400) return;
  const rx = q.rx * p.s, ry = Math.max(1, q.rz * p.s * p.g * 2.2);
  c.save();
  ell(c, p.x, p.y, rx, ry); c.clip();
  const g = c.createLinearGradient(0, p.y - ry, 0, p.y + ry);
  g.addColorStop(0, 'rgb(36,52,72)'); g.addColorStop(1, 'rgb(12,18,26)');
  c.fillStyle = g; c.fillRect(p.x - rx, p.y - ry, rx * 2, ry * 2);
  // moon streak reflection
  c.fillStyle = rgba(190, 210, 240, .25 + .25 * moonClear(t));
  ell(c, p.x + rx * .3, p.y, rx * .08, ry * .9); c.fill();
  // warm reflection of Lumi
  if (L.L > .05) {
    const dx = L.x - q.x;
    if (Math.abs(dx) < q.rx * 2.5) {
      const rp = P(L.x, -L.y * .15, z);
      if (rp) { const rg = c.createRadialGradient(rp.x, p.y, 0, rp.x, p.y, rx * .5); rg.addColorStop(0, rgba(255, 200, 110, .55 * L.L)); rg.addColorStop(1, 'rgba(255,180,90,0)'); c.fillStyle = rg; c.fillRect(p.x - rx, p.y - ry, rx * 2, ry * 2); }
    }
  }
  // rain ripples
  const ra = rainAmt(t);
  if (ra > 0) {
    for (let i = 0; i < 9; i++) {
      const per = 1.1 + hash(i + q.x) * .9, ph = ((t + hash(i * 3 + q.x) * per) % per) / per;
      if (hash(Math.floor((t + hash(i * 3 + q.x) * per) / per) * 13 + i) > ra) continue;
      const cx = p.x + (hash(i * 5 + q.x) - .5) * rx * 1.6, cy = p.y + (hash(i * 7 + q.x) - .5) * ry * 1.2;
      ell(c, cx, cy, ph * rx * .25, ph * ry * .25);
      c.strokeStyle = rgba(190, 215, 245, (1 - ph) * .5); c.lineWidth = Math.max(.6, p.s * .3); c.stroke();
    }
  }
  c.restore();
  ell(c, p.x, p.y, rx, ry); c.strokeStyle = 'rgba(20,24,24,.5)'; c.lineWidth = Math.max(1, p.s * .6); c.stroke();
}

function drawBush(c, b, t) {
  const p = P(b.x, 0, b.z); if (!p) return;
  if (b.fern) {
    const spr = FERNS[b.k % FERNS.length], k = b.s * p.s / 40 / spr.R * 1.0;
    const w = spr.S * k; if (p.x + w < 0 || p.x - w > W) return;
    c.save(); c.translate(p.x, p.y); c.rotate(Math.sin(t * 1.1 + b.x) * .03 * wind(t));
    c.drawImage(spr.cnv, -spr.ax * k, -spr.ay * k, w, w); c.restore();
  } else drawFoliageAt(c, FOL[b.k % FOL.length], b.x, b.s * .6, b.z, b.s, Math.sin(t + b.x) * .03);
}

/* ---- the big wet leaf sheltering Noah ---- */
function drawBigLeaf(c, t, L) {
  const z = -6, ws = wind(t);
  const bob = Math.sin(t * 1.4) * .6 + vnoise(t * 2.2, 8) * .7 * rainAmt(t);
  const pt = (x, y) => P(x, y + (x > 0 ? bob * x / 36 : 0), z);
  const st0 = pt(-30, 0), st1 = pt(-22, 40), base = pt(-14, 47);
  if (!st0 || !base) return;
  const s = st0.s;
  c.lineCap = 'round';
  c.beginPath(); c.moveTo(st0.x, st0.y); c.quadraticCurveTo(st1.x, st1.y, base.x, base.y);
  c.strokeStyle = 'rgb(24,52,34)'; c.lineWidth = 2.6 * s; c.stroke();
  // blade: upper surface seen slightly from below/side
  const A = [pt(-14, 47), pt(-10, 58), pt(14, 60), pt(38, 44), pt(42, 33), pt(30, 38), pt(8, 44), pt(-10, 44)];
  c.beginPath(); c.moveTo(A[0].x, A[0].y);
  c.bezierCurveTo(A[1].x, A[1].y, A[2].x, A[2].y, A[3].x, A[3].y);
  c.quadraticCurveTo(A[4].x + 4 * s, A[4].y - 4 * s, A[4].x, A[4].y);
  c.bezierCurveTo(A[5].x, A[5].y, A[6].x, A[6].y, A[7].x, A[7].y);
  c.closePath();
  const g = c.createLinearGradient(A[1].x, A[1].y, A[4].x, A[4].y);
  g.addColorStop(0, 'rgb(36,78,52)'); g.addColorStop(.5, 'rgb(26,62,42)'); g.addColorStop(1, 'rgb(12,32,22)');
  c.fillStyle = g; c.fill();
  c.save(); c.clip();
  // underside shade band
  const u0 = pt(0, 40), u1 = pt(0, 49);
  const ug = c.createLinearGradient(0, u0.y, 0, u1.y); ug.addColorStop(0, 'rgba(4,12,8,.75)'); ug.addColorStop(1, 'rgba(4,12,8,0)');
  c.fillStyle = ug; c.fillRect(0, u1.y, W, u0.y - u1.y);
  // veins
  const m0 = pt(-12, 47), m1 = pt(14, 55), m2 = pt(40, 36);
  c.beginPath(); c.moveTo(m0.x, m0.y); c.quadraticCurveTo(m1.x, m1.y, m2.x, m2.y); c.strokeStyle = 'rgba(120,170,140,.35)'; c.lineWidth = .7 * s; c.stroke();
  for (let i = 1; i < 8; i++) {
    const u = i / 8, mx = lerp(-12, 40, u), my = lerp(47, 36, u) + Math.sin(u * Math.PI) * 9;
    const a = pt(mx, my), b = pt(mx + 7, my + 8 - u * 3), b2 = pt(mx + 5, my - 6);
    c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y); c.moveTo(a.x, a.y); c.lineTo(b2.x, b2.y);
    c.strokeStyle = 'rgba(110,160,130,.22)'; c.lineWidth = .4 * s; c.stroke();
  }
  // wet specular sheen
  const sp = pt(8, 56), sg = c.createRadialGradient(sp.x, sp.y, 0, sp.x, sp.y, 26 * s);
  sg.addColorStop(0, rgba(170, 205, 235, .28 + .15 * moonClear(t))); sg.addColorStop(1, 'rgba(170,205,235,0)');
  c.fillStyle = sg; c.fillRect(sp.x - 30 * s, sp.y - 30 * s, 60 * s, 60 * s);
  // beads of rain
  const r = mulberry32(3);
  for (let i = 0; i < 26; i++) {
    const x = lerp(-8, 36, r()), y = lerp(44, 57, r()) - (x > 20 ? (x - 20) * .5 : 0);
    const d = pt(x, y), rr = (.35 + r() * .55) * s;
    circ(c, d.x, d.y, rr); c.fillStyle = 'rgba(20,50,40,.6)'; c.fill();
    circ(c, d.x - rr * .3, d.y - rr * .3, rr * .45); c.fillStyle = 'rgba(225,240,255,.85)'; c.fill();
  }
  c.restore();
  // edge highlight
  c.beginPath(); c.moveTo(A[0].x, A[0].y); c.bezierCurveTo(A[1].x, A[1].y, A[2].x, A[2].y, A[3].x, A[3].y);
  c.strokeStyle = rgba(150, 190, 210, .35); c.lineWidth = .6 * s; c.stroke();
  // drips from the tip
  const tip = pt(41, 33);
  const ra = Math.max(rainAmt(t), .15);
  for (let k = 0; k < 3; k++) {
    const per = 1.3 + k * .37, ph = ((t + k * .51) % per) / per;
    if (ph < .45) { // swelling drop
      const rr = (.4 + ph * 1.6) * s * .6;
      ell(c, tip.x + k * 3 * s - 3 * s, tip.y + rr, rr * .8, rr); c.fillStyle = 'rgba(190,215,240,.55)'; c.fill();
    } else { // falling
      const fall = Math.pow((ph - .45) / .55, 2) * 40;
      const d = pt(41 + k * 3 - 3, 33 - fall);
      if (d && ra > .1) { ell(c, d.x, d.y, .5 * s, 1.3 * s); c.fillStyle = 'rgba(200,225,250,.6)'; c.fill(); }
    }
  }
}

/* ---- nest tree branch ---- */
function drawBranch(c, t) {
  const pts = [];
  for (let i = 0; i <= 24; i++) {
    const u = i / 24, x = lerp(1512, 1385, u), z = u < .35 ? lerp(50, 9.2, u / .35) : 9.2;
    pts.push([x, branchY(x) + Math.sin(u * 7) * 1.2 + (u > .8 ? (u - .8) * 30 : 0), z, lerp(7, 2, u)]);
  }
  c.lineCap = 'round';
  for (let i = 0; i < pts.length - 1; i++) {
    const a = P(pts[i][0], pts[i][1], pts[i][2]), b = P(pts[i + 1][0], pts[i + 1][1], pts[i + 1][2]); if (!a || !b) continue;
    c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(b.x, b.y);
    c.strokeStyle = 'rgb(24,24,24)'; c.lineWidth = pts[i][3] * a.s; c.stroke();
  }
  c.beginPath();
  pts.forEach((q, i) => { const a = P(q[0], q[1] + q[3] * .32, q[2]); if (a) i ? c.lineTo(a.x, a.y) : c.moveTo(a.x, a.y); });
  const a0 = P(pts[12][0], pts[12][1], pts[12][2]);
  c.strokeStyle = 'rgba(120,140,160,.22)'; c.lineWidth = a0 ? a0.s * .9 : 1; c.stroke();
  // twigs with a few leaves
  const r = mulberry32(17);
  for (let i = 0; i < 6; i++) {
    const x = lerp(1395, 1500, r()), y = branchY(x) + 2, a = P(x, y, 9.2), L = 10 + r() * 14, ang = -Math.PI / 2 + (r() - .5) * 1.6;
    if (!a) continue;
    const bx = a.x + Math.cos(ang) * L * a.s, by = a.y + Math.sin(ang) * L * a.s;
    c.beginPath(); c.moveTo(a.x, a.y); c.lineTo(bx, by); c.strokeStyle = 'rgb(24,24,22)'; c.lineWidth = .9 * a.s; c.stroke();
    for (let j = 0; j < 3; j++) {
      c.save(); c.translate(lerp(a.x, bx, .5 + j * .25), lerp(a.y, by, .5 + j * .25)); c.rotate(ang + (j % 2 ? 1 : -1) * .9 + Math.sin(t * 1.5 + i + j) * .08);
      const l = 4 * a.s;
      c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(l * .5, -l * .35, l, 0); c.quadraticCurveTo(l * .5, l * .35, 0, 0);
      c.fillStyle = 'rgb(30,64,44)'; c.fill(); c.restore();
    }
  }
  drawFoliageAt(c, FOL[2], 1392, 74, 9.6, 22, .2 + Math.sin(t * .9) * .03);
}

function drawNestPart(c, t, front) {
  const spr = front ? NEST_F : NEST_B, p = P(NEST.x, NEST.y, front ? 8.2 : 8.6); if (!p) return;
  const k = p.s / spr.R;
  c.drawImage(spr.cnv, p.x - spr.ax * k, p.y - spr.ay * k, spr.cnv.width * k, spr.cnv.height * k);
  if (!front) {
    const gA = nestGlow(t);
    if (gA > 0) {
      const q = P(NEST.x, NEST.rimY - 1, 8.6);
      const g = c.createRadialGradient(q.x, q.y, 0, q.x, q.y, 18 * q.s);
      g.addColorStop(0, rgba(255, 214, 140, .7 * gA)); g.addColorStop(.5, rgba(255, 170, 80, .28 * gA)); g.addColorStop(1, 'rgba(255,150,60,0)');
      c.save(); c.globalCompositeOperation = 'lighter'; c.fillStyle = g; ell(c, q.x, q.y, 18 * q.s, 7 * q.s); c.fill(); c.restore();
    }
  }
}

/* ================================================================ DRAW: CHARACTERS */
const GOLD = '#f3c24f', GOLD_L = '#ffe594', GOLD_D = '#a86b1a';

function lumiWing(c, ang, alpha, near) {
  c.save(); c.rotate(ang); c.globalAlpha = alpha;
  const L = near ? 7.6 : 6.6, Wd = near ? 1.55 : 1.35;
  c.beginPath(); c.moveTo(0, 0);
  c.bezierCurveTo(L * .3, -Wd * 1.4, L * .85, -Wd * 1.3, L, -Wd * .2);
  c.bezierCurveTo(L * 1.02, Wd * .6, L * .5, Wd * 1.0, 0, Wd * .35);
  c.closePath();
  const g = c.createLinearGradient(0, -Wd, L, Wd);
  g.addColorStop(0, 'rgba(220,240,255,.42)'); g.addColorStop(.5, 'rgba(190,225,255,.24)'); g.addColorStop(.8, 'rgba(230,200,255,.22)'); g.addColorStop(1, 'rgba(255,240,210,.3)');
  c.fillStyle = g; c.fill();
  c.strokeStyle = 'rgba(240,250,255,.7)'; c.lineWidth = .1; c.stroke();
  c.strokeStyle = 'rgba(235,248,255,.45)'; c.lineWidth = .065;
  c.beginPath(); c.moveTo(.2, 0); c.quadraticCurveTo(L * .5, -Wd * .6, L * .95, -Wd * .3);
  c.moveTo(.2, .1); c.quadraticCurveTo(L * .5, Wd * .1, L * .9, Wd * .3);
  c.moveTo(L * .35, -Wd * .55); c.lineTo(L * .45, Wd * .5);
  c.moveTo(L * .6, -Wd * .65); c.lineTo(L * .68, Wd * .55);
  c.moveTo(L * .8, -Wd * .5); c.lineTo(L * .84, Wd * .35);
  c.stroke();
  c.restore();
}

function drawLumi(c, s, t) {
  // local units: world units, y down, facing right
  const wingRest = Math.PI + .45;
  const wingsAt = (near) => {
    c.save(); c.translate(-.9, -2.4);
    if (s.flap && s.flapF > 0) {
      const up = Math.PI + 1.35, dn = Math.PI - .2;
      if (s.blurWings) {
        for (let i = 0; i < 7; i++) { const u = .5 - .5 * Math.cos(i / 6 * Math.PI); lumiWing(c, lerp(dn, up, u) + (near ? 0 : -.12), .22, near); }
      } else {
        const ph = Math.sin(t * TAU * s.flapF);
        lumiWing(c, lerp(dn, up, .5 + .5 * ph) + (near ? 0 : -.12), .95, near);
        lumiWing(c, lerp(dn, up, .5 + .5 * Math.sin(t * TAU * s.flapF - .5)) + (near ? 0 : -.12), .3, near);
      }
    } else lumiWing(c, wingRest + (near ? 0 : -.15) + Math.sin(t * 1.3) * .03, .95, near);
    c.restore();
  };
  wingsAt(false);
  // far legs
  const legs = (far) => {
    c.strokeStyle = far ? '#7a4a12' : GOLD_D; c.lineWidth = .42; c.lineCap = 'round';
    const base = far ? [[-.9, 1.6], [.2, 1.9]] : [[-.3, 2.0], [.9, 2.1], [1.8, 1.7]];
    base.forEach(([x, y], i) => {
      c.beginPath(); c.moveTo(x, y);
      if (s.legs) { c.lineTo(x + .5 + i * .2, y + 1.2); c.lineTo(x + .2 + i * .5 - .6, y + 3.2 - (far ? .2 : 0)); }
      else { const sw = Math.sin(t * 3 + i) * .25; c.lineTo(x - .4 + sw, y + 1.4); c.lineTo(x - 1.2 + sw, y + 2.4); }
      c.stroke();
    });
  };
  legs(true);
  // abdomen
  c.save(); c.translate(-3.0, 2.0); c.rotate(.6);
  ell(c, 0, 0, 3.0, 4.0);
  let g = c.createRadialGradient(-1, -1.6, .2, 0, 0, 4.3);
  g.addColorStop(0, GOLD_L); g.addColorStop(.5, GOLD); g.addColorStop(1, GOLD_D);
  c.fillStyle = g; c.fill();
  c.save(); ell(c, 0, 0, 3.0, 4.0); c.clip();
  // lantern segments (lower half)
  const Lw = clamp(s.L / 1.1);
  const hot = mixRGB([255, 160, 60], [255, 236, 170], Lw);
  const lg = c.createRadialGradient(0, 2.4, .2, 0, 2.0, 4.0);
  lg.addColorStop(0, css(hot, .35 + .65 * Lw)); lg.addColorStop(.6, css(mixRGB([255, 150, 50], [255, 220, 120], Lw), .25 + .6 * Lw)); lg.addColorStop(1, rgba(255, 160, 60, .05 + .3 * Lw));
  c.fillStyle = lg; c.fillRect(-4, .2, 8, 5);
  c.strokeStyle = 'rgba(120,64,14,.45)'; c.lineWidth = .16;
  for (let i = -2; i <= 2; i++) { const y = i * 1.25; c.beginPath(); c.moveTo(-3.2, y - .2); c.quadraticCurveTo(0, y + .7, 3.2, y - .2); c.stroke(); }
  c.restore();
  ell(c, 0, 0, 3.0, 4.0); c.strokeStyle = 'rgba(110,60,10,.5)'; c.lineWidth = .14; c.stroke();
  c.restore();
  // thorax
  ell(c, .3, -.1, 2.5, 2.3);
  g = c.createRadialGradient(-.3, -1, .2, .3, 0, 2.8); g.addColorStop(0, GOLD_L); g.addColorStop(.6, '#e6aa3a'); g.addColorStop(1, '#8e5612');
  c.fillStyle = g; c.fill();
  wingsAt(true);
  legs(false);
  // arms (near)
  const reach = s.arm;
  c.strokeStyle = GOLD_D; c.lineWidth = .45; c.lineCap = 'round';
  for (const k of [0, 1]) {
    const sx = 1.9 - k * .6, sy = .3 + k * .3;
    const a1 = lerp(1.25, -.15, reach) + k * .25 + Math.sin(t * 2 + k) * .06, a2 = a1 + lerp(.6, .25, reach);
    const ex = sx + Math.cos(a1) * 1.6, ey = sy + Math.sin(a1) * 1.6, hx = ex + Math.cos(a2) * 1.4, hy = ey + Math.sin(a2) * 1.4;
    c.beginPath(); c.moveTo(sx, sy); c.lineTo(ex, ey); c.lineTo(hx, hy); c.stroke();
    circ(c, hx, hy, .38); c.fillStyle = k ? '#d79a35' : GOLD_L; c.fill();
  }
  // head
  c.save(); c.translate(1.6, -4.1); c.rotate(s.headTilt); c.translate(-1.6, 4.1);
  const hx = 1.6, hy = -4.3;
  circ(c, hx, hy, 3.9);
  g = c.createRadialGradient(hx - 1.2, hy - 1.6, .4, hx, hy, 4.2);
  g.addColorStop(0, '#fff0b4'); g.addColorStop(.45, GOLD); g.addColorStop(1, '#9a5f14');
  c.fillStyle = g; c.fill();
  // amber cap
  c.save(); circ(c, hx, hy, 3.9); c.clip();
  ell(c, hx - 2.4, hy - 2.6, 3.2, 2.4, -.5); c.fillStyle = 'rgba(200,110,30,.45)'; c.fill();
  // warm under-glow from the lantern
  const ug = c.createRadialGradient(hx - 2, hy + 4.5, 0, hx - 2, hy + 4.5, 5);
  ug.addColorStop(0, rgba(255, 220, 140, .55 * Lw)); ug.addColorStop(1, 'rgba(255,200,120,0)');
  c.fillStyle = ug; c.fillRect(hx - 6, hy - 6, 12, 12);
  c.restore();
  // antennae
  for (const k of [0, 1]) {
    const bx = hx - .8 + k * 1.7, by = hy - 3.5 + k * .2;
    const sway = vnoise(t * 1.3 + k * 3, 9) * .18 + Math.sin(t * 2.1 + k) * .05;
    const base = lerp(-1.2, -1.75, clamp(s.ant)) + (s.ant < 0 ? -s.ant * .9 : 0) + sway + k * .12;
    const len = 4.4 - (k ? 0 : .3);
    const curl = lerp(.9, .15, clamp(s.ant)) + (s.ant < 0 ? -s.ant * .9 : 0);
    const mx = bx + Math.cos(base) * len * .55, my = by + Math.sin(base) * len * .55;
    const tx = bx + Math.cos(base + curl) * len, ty = by + Math.sin(base + curl) * len;
    c.beginPath(); c.moveTo(bx, by); c.quadraticCurveTo(mx, my, tx, ty);
    c.strokeStyle = k ? '#7a4a12' : '#5f380c'; c.lineWidth = .32; c.stroke();
    circ(c, tx, ty, .5); c.fillStyle = k ? '#ffd56a' : '#e7b247'; c.fill();
  }
  // eyes
  const eye = (ex, ey, rx, ry, inner) => {
    const wide = 1 + s.wide * .1;
    rx *= wide; ry *= wide;
    c.save(); ell(c, ex, ey, rx, ry);
    c.fillStyle = '#f2fbf5'; c.fill(); c.clip();
    const ix = ex + s.lx * rx * .3, iy = ey + s.ly * ry * .28, ir = rx * .8;
    circ(c, ix, iy, ir);
    const ig = c.createRadialGradient(ix - ir * .2, iy + ir * .3, 0, ix, iy, ir);
    ig.addColorStop(0, '#a8ffcb'); ig.addColorStop(.45, '#27c873'); ig.addColorStop(.85, '#0b7340'); ig.addColorStop(1, '#053d22');
    c.fillStyle = ig; c.fill();
    circ(c, ix, iy, ir * (.5 - s.wide * .14)); c.fillStyle = '#04140b'; c.fill();
    circ(c, ix + ir * .36, iy - ir * .42, ir * .3); c.fillStyle = 'rgba(255,255,255,.95)'; c.fill();
    circ(c, ix - ir * .35, iy + ir * .38, ir * .12); c.fillStyle = 'rgba(255,255,255,.8)'; c.fill();
    if (Lw > .05) { ell(c, ix - ir * .1, iy + ir * .62, ir * .35, ir * .12); c.fillStyle = rgba(255, 210, 120, .5 * Lw); c.fill(); }
    // upper lid
    const lid = clamp(Math.max(s.blink, s.droop * .55));
    const ly = ey - ry + lid * ry * 2.05;
    const tilt = s.worry * ry * .55;
    c.beginPath();
    c.moveTo(ex - rx * 1.2, ey - ry * 1.3);
    c.lineTo(ex + rx * 1.2, ey - ry * 1.3);
    c.lineTo(ex + rx * 1.2, ly + (inner > 0 ? -tilt : tilt * .4));
    c.lineTo(ex - rx * 1.2, ly + (inner > 0 ? tilt * .4 : -tilt));
    c.closePath(); c.fillStyle = '#e2a83e'; c.fill();
    if (lid > .03 || s.worry > .05) {
      c.beginPath(); c.moveTo(ex - rx * 1.2, ly + (inner > 0 ? tilt * .4 : -tilt)); c.lineTo(ex + rx * 1.2, ly + (inner > 0 ? -tilt : tilt * .4));
      c.strokeStyle = 'rgba(80,40,6,.8)'; c.lineWidth = .18; c.stroke();
    }
    // smile squint lower lid
    const sq = clamp(s.smile - .5) * .5 + (s.blink > .5 ? .5 : 0);
    if (sq > 0) { ell(c, ex, ey + ry * 1.25, rx * 1.3, ry * (.35 + sq)); c.fillStyle = '#e8b245'; c.fill(); }
    c.restore();
    ell(c, ex, ey, rx, ry); c.strokeStyle = 'rgba(70,36,6,.75)'; c.lineWidth = .17; c.stroke();
  };
  eye(hx - 1.15, hy - .2, 1.35, 1.85, 1);
  eye(hx + 1.55, hy - .1, 1.6, 2.0, -1);
  // cheek blush
  ell(c, hx + 2.9, hy + 1.6, .75, .45); c.fillStyle = 'rgba(255,120,80,.35)'; c.fill();
  // mouth
  const mx = hx + 1.2, my = hy + 2.35;
  if (s.mouth > .06) {
    const mw = .55 + s.mouth * .25, mh = .12 + s.mouth * .85;
    ell(c, mx, my + mh * .4, mw, mh); c.fillStyle = '#5a1e10'; c.fill();
    ell(c, mx, my + mh * .9, mw * .6, mh * .35); c.fillStyle = '#e06a5a'; c.fill();
  } else {
    const sm = s.smile;
    c.beginPath(); c.moveTo(mx - .75, my - sm * .2); c.quadraticCurveTo(mx, my + sm * .75, mx + .75, my - sm * .2);
    c.strokeStyle = '#5a2a08'; c.lineWidth = .2; c.lineCap = 'round'; c.stroke();
  }
  c.restore();
}

/* ---- Noah ---- */
const BLUE_D = '#2a609e', BLUE = '#5aa4e4', BLUE_L = '#9ccff4';
function featherPath(c, len, wid) { c.beginPath(); c.moveTo(0, 0); c.quadraticCurveTo(len * .45, -wid, len, 0); c.quadraticCurveTo(len * .45, wid * .7, 0, 0); c.closePath(); }
function noahWing(c, s, t, far) {
  // folded wing; pivot at shoulder
  c.save(); c.translate(-1, -19.5);
  const lift = s.wing, trem = (vnoise(t * 22, 13) * .05 + Math.sin(t * 47) * .02) * s.wingTremble;
  let ang = .38 + (lift < 0 ? -lift * .55 : -lift * 1.5) + trem;
  let spread = 1 + Math.max(0, lift) * .5;
  if (s.flutter) { const ph = Math.sin(t * TAU * 9); ang = .1 - (ph * .5 + .5) * 1.9 * (far ? 1 : .85); spread = 1.6; }
  if (far) { ang -= .15; }
  c.rotate(ang);
  const n = 6;
  for (let i = n - 1; i >= 0; i--) {
    c.save(); c.rotate((i - 2) * .07 * spread);
    featherPath(c, 15 + i * .9, 2.6);
    c.fillStyle = far ? '#244f80' : (i > 2 ? BLUE_D : '#3d7dba'); c.fill();
    c.strokeStyle = 'rgba(225,240,255,.45)'; c.lineWidth = .22; c.stroke();
    c.restore();
  }
  // injured ruffled feather
  if (!far) { c.save(); c.rotate(.32 + Math.sin(t * 3) * .04); featherPath(c, 12, 1.8); c.fillStyle = '#3b74ad'; c.fill(); c.restore(); }
  // coverts
  c.beginPath(); c.moveTo(-1, -2.5); c.bezierCurveTo(5, -5, 10, -2, 11, 1.5); c.bezierCurveTo(7, 3.4, 2, 3.4, -1, 2.5); c.closePath();
  const g = c.createLinearGradient(0, -4, 0, 3); g.addColorStop(0, far ? '#3b75ad' : BLUE_L); g.addColorStop(1, far ? '#2a5a8e' : BLUE);
  c.fillStyle = g; c.fill();
  c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = .3;
  c.beginPath(); c.moveTo(1, 1.8); c.quadraticCurveTo(6, 2.6, 10.5, 1.2); c.stroke();        // white wing-bar detail
  for (let k = 0; k < 4; k++) { c.beginPath(); c.arc(2 + k * 2.3, -.5, 1.2, .2, Math.PI - .2); c.strokeStyle = 'rgba(30,80,130,.35)'; c.lineWidth = .18; c.stroke(); }
  c.restore();
}

function drawNoah(c, s, t) {
  const br = 1 + s.breath * .018;
  const shv = s.shiver * (Math.sin(t * 61) * .12 + vnoise(t * 30, 2) * .1);
  c.translate(shv, 0);
  c.scale(1 + s.sq, 1 - s.sq);
  // tail
  c.save(); c.translate(-11, -9); c.rotate(.55 + Math.sin(t * 1.7) * .04);
  for (let i = 0; i < 3; i++) { c.save(); c.rotate((i - 1) * .16); c.scale(-1, 1); featherPath(c, 11, 2.2); c.fillStyle = i === 1 ? '#285d93' : '#336fa8'; c.fill(); c.restore(); }
  c.restore();
  if (s.flutter) noahWing(c, s, t, true);
  // feet
  const foot = (x, far) => {
    c.strokeStyle = far ? '#b8643a' : '#e88d58'; c.lineWidth = 1.1; c.lineCap = 'round';
    c.beginPath(); c.moveTo(x, -4.5); c.lineTo(x + .4, -.6); c.stroke();
    c.lineWidth = .75;
    for (const a of [-.35, 0, .4]) { c.beginPath(); c.moveTo(x + .4, -.6); c.lineTo(x + .4 + Math.cos(a) * 2.6, -.4 + Math.sin(a) * .5); c.stroke(); }
    c.beginPath(); c.moveTo(x + .4, -.6); c.lineTo(x - 1.4, -.3); c.stroke();
  };
  if (!s.inNest) { foot(-4.5, true); }
  // body
  c.save(); c.translate(-1, -13); c.scale(br, br);
  ell(c, 0, 0, 12.6, 11.6);
  let g = c.createRadialGradient(-4, -6, 1, 0, 0, 14);
  g.addColorStop(0, '#7fc0f0'); g.addColorStop(.6, BLUE); g.addColorStop(1, '#3a78b4');
  c.fillStyle = g; c.fill();
  c.save(); ell(c, 0, 0, 12.6, 11.6); c.clip();
  // belly
  const bg = c.createRadialGradient(5, 3, 1, 5, 2, 10);
  bg.addColorStop(0, '#f6fbff'); bg.addColorStop(.6, 'rgba(226,242,252,.9)'); bg.addColorStop(1, 'rgba(200,228,248,0)');
  c.fillStyle = bg; ell(c, 5, 2.5, 10, 9.5); c.fill();
  // feather scallops on back
  c.strokeStyle = 'rgba(30,80,140,.28)'; c.lineWidth = .3;
  for (let row = 0; row < 4; row++) for (let k = 0; k < 6; k++) {
    const x = -10 + k * 3 + (row % 2) * 1.5, y = -9 + row * 2.6;
    if (x > 2 + row) continue;
    c.beginPath(); c.arc(x, y, 1.5, .3, Math.PI - .3); c.stroke();
  }
  // belly fluff
  c.strokeStyle = 'rgba(160,190,215,.35)'; c.lineWidth = .25;
  for (let k = 0; k < 10; k++) { const x = 1 + (k % 5) * 2.2, y = -2 + Math.floor(k / 5) * 4 + (k % 2); c.beginPath(); c.arc(x, y, 1.1, .4, Math.PI - .4); c.stroke(); }
  c.restore();
  c.restore();
  if (!s.inNest) foot(3, false);
  noahWing(c, s, t, false);
  // head
  c.save();
  const hd = s.headDown;
  c.translate(2, -20);
  c.rotate(hd * .32 + s.headTilt + s.nod * .2 + s.mouth * .04);
  c.translate(hd * 1.2, hd * 3.8);
  c.translate(-2, 20);
  const hx = 4.5, hy = -28;
  // crest fluff
  for (let k = 0; k < 3; k++) {
    const sw = vnoise(t * 1.6 + k, 6) * .25 * wind(t);
    c.save(); c.translate(hx - 2 + k * 2.2, hy - 10); c.rotate(-.5 + k * .35 + sw);
    featherPath(c, 4 + k * .5, 1.1); c.fillStyle = '#5aa0dc'; c.fill(); c.restore();
  }
  circ(c, hx, hy, 10.8);
  g = c.createRadialGradient(hx - 3, hy - 4, 1, hx, hy, 11.5);
  g.addColorStop(0, '#86c6f2'); g.addColorStop(.6, BLUE); g.addColorStop(1, '#3b79b6');
  c.fillStyle = g; c.fill();
  c.save(); circ(c, hx, hy, 10.8); c.clip();
  // white cheek / throat
  const cg = c.createRadialGradient(hx + 5, hy + 6.5, .5, hx + 5, hy + 6, 7);
  cg.addColorStop(0, 'rgba(250,253,255,.95)'); cg.addColorStop(1, 'rgba(240,248,255,0)');
  c.fillStyle = cg; c.fillRect(hx - 4, hy - 2, 16, 14);
  c.strokeStyle = 'rgba(30,80,140,.22)'; c.lineWidth = .3;
  for (let k = 0; k < 7; k++) { c.beginPath(); c.arc(hx - 7 + (k % 4) * 3, hy - 6 + Math.floor(k / 4) * 3, 1.4, .3, Math.PI - .3); c.stroke(); }
  // rain beads on head
  if (s.wet > .1) for (let k = 0; k < 6; k++) { const x = hx - 6 + hash(k) * 9, y = hy - 9 + hash(k + 9) * 6; circ(c, x, y, .45); c.fillStyle = rgba(230, 245, 255, .7 * s.wet); c.fill(); }
  c.restore();
  // eyes
  const eye = (ex, ey, rx, ry, inner) => {
    const wide = 1 + s.wide * .1; rx *= wide; ry *= wide;
    c.save(); ell(c, ex, ey, rx, ry); c.fillStyle = '#f7fbff'; c.fill(); c.clip();
    const ix = ex + s.lx * rx * .26, iy = ey + s.ly * ry * .24, ir = rx * .84;
    circ(c, ix, iy, ir);
    const ig = c.createRadialGradient(ix + ir * .2, iy + ir * .35, 0, ix, iy, ir);
    ig.addColorStop(0, '#7a4a28'); ig.addColorStop(.5, '#4a2814'); ig.addColorStop(1, '#1a0c05');
    c.fillStyle = ig; c.fill();
    circ(c, ix, iy, ir * (.52 - s.wide * .1)); c.fillStyle = '#080302'; c.fill();
    const sh = .85 + s.eyeShine * .15;
    circ(c, ix + ir * .34, iy - ir * .4, ir * .3 * sh); c.fillStyle = 'rgba(255,255,255,.95)'; c.fill();
    circ(c, ix - ir * .3, iy + ir * .36, ir * .13); c.fillStyle = 'rgba(255,255,255,.75)'; c.fill();
    if (s.eyeShine > .05) { circ(c, ix + ir * .05, iy + ir * .45, ir * .2 * s.eyeShine); c.fillStyle = rgba(255, 200, 120, .7 * s.eyeShine); c.fill(); }
    const lid = clamp(Math.max(s.blink, s.sad * .3, s.squint * .25));
    const ly = ey - ry + lid * ry * 2.05, tilt = s.worry * ry * .5;
    c.beginPath(); c.moveTo(ex - rx * 1.3, ey - ry * 1.4); c.lineTo(ex + rx * 1.3, ey - ry * 1.4);
    c.lineTo(ex + rx * 1.3, ly + (inner > 0 ? -tilt : tilt * .4)); c.lineTo(ex - rx * 1.3, ly + (inner > 0 ? tilt * .4 : -tilt)); c.closePath();
    c.fillStyle = '#5ca2de'; c.fill();
    if (lid > .03) { c.beginPath(); c.moveTo(ex - rx * 1.3, ly + (inner > 0 ? tilt * .4 : -tilt)); c.lineTo(ex + rx * 1.3, ly + (inner > 0 ? -tilt : tilt * .4)); c.strokeStyle = 'rgba(15,40,80,.7)'; c.lineWidth = .3; c.stroke(); }
    const sq = clamp(s.squint) + (s.blink > .5 ? .5 : 0);
    if (sq > 0) { ell(c, ex, ey + ry * 1.3, rx * 1.4, ry * (.3 + sq * .6)); c.fillStyle = '#8cc8f2'; c.fill(); }
    c.restore();
    ell(c, ex, ey, rx, ry); c.strokeStyle = 'rgba(16,40,70,.8)'; c.lineWidth = .3; c.stroke();
    // feather brow
    const bx = ex, by = ey - ry - 1.2 - s.wide * .6;
    c.beginPath();
    c.moveTo(bx - rx * .9, by + (inner > 0 ? s.worry * .5 : s.worry * -1.1) + s.sad * .3);
    c.quadraticCurveTo(bx, by - .5, bx + rx * .9, by + (inner > 0 ? s.worry * -1.1 : s.worry * .5) + s.sad * .3);
    c.strokeStyle = 'rgba(30,70,120,.75)'; c.lineWidth = .7; c.lineCap = 'round'; c.stroke();
  };
  eye(hx + 4.6, hy - .8, 3.3, 3.9, -1);
  eye(hx - 2.0, hy - 1.2, 2.6, 3.6, 1);
  // beak
  const bxp = hx + 6.6, byp = hy + 3.6, open = s.mouth * .5;
  c.save(); c.translate(bxp, byp); c.rotate(open * .9);
  c.beginPath(); c.moveTo(-1, 0); c.quadraticCurveTo(2, .3, 4.4, .2); c.quadraticCurveTo(2, 1.6, -.6, 1.5); c.closePath();
  c.fillStyle = '#d96a1c'; c.fill(); c.restore();
  if (open > .02) { c.beginPath(); c.moveTo(bxp - .5, byp - .2); c.lineTo(bxp + 3.4, byp + .1 + open * 2); c.lineTo(bxp - .3, byp + 1.2 + open * 2.4); c.closePath(); c.fillStyle = '#7a2a14'; c.fill(); }
  c.beginPath(); c.moveTo(bxp - 1.2, byp - 1.9); c.quadraticCurveTo(bxp + 2.6, byp - 1.9, bxp + 5.0, byp + .1); c.quadraticCurveTo(bxp + 2, byp + .4, bxp - 1, byp + .4); c.closePath();
  g = c.createLinearGradient(bxp, byp - 2, bxp, byp + .5); g.addColorStop(0, '#ffb35a'); g.addColorStop(1, '#ec7f26');
  c.fillStyle = g; c.fill();
  circ(c, bxp + .6, byp - 1.2, .35); c.fillStyle = 'rgba(255,240,210,.8)'; c.fill();
  c.restore();
}

/* ---- character compositing with lighting ---- */
function lightsList(t, L) {
  const out = [];
  if (L.L > .01) { const lp = lanternWorld(L); out.push({ x: lp[0], y: lp[1], z: L.z, I: L.L, r: 75, col: [255, 190, 95] }); }
  const ng = nestGlow(t); if (ng > 0) out.push({ x: NEST.x, y: NEST.rimY, z: 8.6, I: ng * .8, r: 70, col: [255, 180, 100] });
  const sp = sparkAmt(t); if (sp > 0) { const q = sparkPos(t, L); out.push({ x: q[0], y: q[1], z: q[2], I: sp * .55, r: 40, col: [255, 210, 130] }); }
  return out;
}
function lanternWorld(L) {
  // lantern centre in world coords (local (-3.6,3.6) rotated by tilt, mirrored by dir)
  const lx = -3.6, ly = 3.4, ct = Math.cos(L.tilt), st = Math.sin(L.tilt);
  const rx = lx * ct - ly * st, ry = lx * st + ly * ct;
  return [L.x + rx * L.dir, L.y - ry];
}
function sparkPos(t, L) { return [L.x + 6.5 + Math.sin(t * 1.4) * 1.2, L.y + 5 + Math.sin(t * 2.1) * 1.4, L.z - .5]; }

function drawCharacter(target, who, s, t, lights) {
  const p = P(s.x, s.y, s.z); if (!p) return;
  const R = who === 'lumi' ? 16 * p.s : 46 * p.s;
  if (p.x + R < 0 || p.x - R > W || p.y + R < 0 || p.y - R * 1.4 > H) return;
  const bx = Math.max(0, p.x - R * 1.2), by = Math.max(0, p.y - R * 1.6), bw = Math.min(W, p.x + R * 1.2) - bx, bh = Math.min(H, p.y + R * .9) - by;
  if (bw <= 0 || bh <= 0) return;
  cctx.clearRect(bx, by, bw, bh);
  cctx.save();
  cctx.translate(p.x, p.y);
  const flip = who === 'lumi' ? s.dir : s.dir;
  cctx.scale(p.s * flip, p.s);
  if (who === 'lumi') { cctx.rotate(s.tilt); drawLumi(cctx, s, t); } else drawNoah(cctx, s, t);
  cctx.restore();
  // lighting: night grade, moon rim, warm lights
  cctx.save(); cctx.globalCompositeOperation = 'source-atop';
  const lift = nightLift(t);
  cctx.fillStyle = rgba(8, 26, 70, (who === 'lumi' ? .22 : .30) * (1 - lift * .35)); cctx.fillRect(bx, by, bw, bh);
  const mg = cctx.createLinearGradient(bx + bw, by, bx + bw * .4, by + bh * .6);
  mg.addColorStop(0, rgba(170, 200, 255, .22 + .12 * moonClear(t))); mg.addColorStop(1, 'rgba(170,200,255,0)');
  cctx.fillStyle = mg; cctx.fillRect(bx, by, bw, bh);
  for (const l of lights) {
    if (who === 'lumi' && l.r === 75) continue;
    const q = P(l.x, l.y, l.z); if (!q) continue;
    const rr = l.r * q.s * Math.sqrt(l.I) * 1.1;
    const g = cctx.createRadialGradient(q.x, q.y, 0, q.x, q.y, rr);
    const wa = (who === 'lumi' ? .5 : .24) / Math.max(1, lights.length * .75); g.addColorStop(0, css(l.col, wa * Math.min(1, l.I))); g.addColorStop(.45, css(l.col, wa * .4 * Math.min(1, l.I))); g.addColorStop(1, css(l.col, 0));
    cctx.fillStyle = g; cctx.fillRect(bx, by, bw, bh);
  }
  cctx.restore();
  target.save(); target.filter = who === 'lumi' ? 'saturate(1.2)' : 'saturate(1.6) contrast(1.06)'; target.drawImage(cbuf, bx, by, bw, bh, bx, by, bw, bh); target.restore();
}

/* ---- glows (additive) ---- */
function drawGlow(c, x, y, z, I, rWorld, col, minPx = 0) {
  const p = P(x, y, z); if (!p || I <= 0) return;
  c.save(); c.globalCompositeOperation = 'lighter';
  const R = Math.max(minPx * 6, rWorld * p.s);
  let g = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, R);
  g.addColorStop(0, css(col, .5 * I)); g.addColorStop(.07, css(col, .2 * I)); g.addColorStop(.25, css(col, .05 * I)); g.addColorStop(.6, css(col, .012 * I)); g.addColorStop(1, css(col, 0));
  c.fillStyle = g; c.fillRect(p.x - R, p.y - R, R * 2, R * 2);
  const bl = blurAt(z);
  const r2 = Math.max(minPx, rWorld * .035 * p.s, bl * .7);
  const ca = Math.min(1, .85 * I) * Math.min(1, (rWorld * .035 * p.s + 2) / (r2 + 2) * 1.4);
  g = c.createRadialGradient(p.x, p.y, 0, p.x, p.y, r2 * 2);
  g.addColorStop(0, rgba(255, 232, 170, ca)); g.addColorStop(.5, css(col, .4 * I)); g.addColorStop(1, css(col, 0));
  c.fillStyle = g; c.fillRect(p.x - r2 * 2, p.y - r2 * 2, r2 * 4, r2 * 4);
  c.restore();
}

/* ---- scene lighting pass (warm light over the environment) ---- */
function lightPass(t, lights) {
  for (const l of lights) {
    const p = P(l.x, l.y, l.z); if (!p) continue;
    const R = l.r * 1.6 * p.s * Math.sqrt(l.I);
    ctx.save();
    ctx.globalCompositeOperation = 'soft-light';
    let g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, R);
    g.addColorStop(0, css(l.col, Math.min(1, .62 * l.I))); g.addColorStop(.5, css(l.col, .26 * l.I)); g.addColorStop(1, css(l.col, 0));
    ctx.fillStyle = g; ctx.fillRect(p.x - R, p.y - R, R * 2, R * 2);
    ctx.globalCompositeOperation = 'lighter';
    g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, R * .8);
    g.addColorStop(0, css(l.col, .09 * l.I)); g.addColorStop(1, css(l.col, 0));
    ctx.fillStyle = g; ctx.fillRect(p.x - R, p.y - R, R * 2, R * 2);
    // pool of light on the ground below
    const gp = groundProj(l.x, l.z);
    if (gp && l.y < 140) {
      const fall = clamp(1 - l.y / 140), GR = l.r * 1.1 * gp.s * Math.sqrt(l.I);
      ctx.translate(gp.x, gp.y); ctx.scale(1, Math.max(.08, gp.g * 1.8));
      g = ctx.createRadialGradient(0, 0, 0, 0, 0, GR);
      g.addColorStop(0, css(l.col, .34 * l.I * fall)); g.addColorStop(1, css(l.col, 0));
      ctx.fillStyle = g; ctx.fillRect(-GR, -GR, GR * 2, GR * 2);
    }
    ctx.restore();
  }
}

/* ---- rain ---- */
function drawRain(t, lights) {
  const ra = rainAmt(t); if (ra <= .01) return;
  const ws = wind(t), slant = .12 + ws * .1;
  const layers = [[420, .9, 18, .10, 0], [220, 1.6, 34, .16, 1], [60, 3.0, 70, .22, 2]];
  const warm = lights.map(l => { const p = P(l.x, l.y, l.z); return p ? [p.x, p.y, l.r * p.s * Math.sqrt(l.I) * 1.3, l.I] : null; }).filter(Boolean);
  ctx.save(); ctx.lineCap = 'round';
  for (const [n, w, len, a, k] of layers) {
    const speed = 1400 + k * 600, par = .5 + k * .6, count = Math.floor(n * ra);
    if (k === 2) ctx.filter = 'blur(2px)'; else ctx.filter = 'none';
    for (let i = 0; i < count; i++) {
      const x0 = hash(i * 1.31 + k * 100) * (W + 400) - 200;
      const off = hash(i * 7.7 + k * 50) * (H + 400);
      const y = ((off + t * speed) % (H + 400)) - 200;
      const x = (((x0 - cam.x * par * 3 + y * slant) % (W + 400)) + W + 400) % (W + 400) - 200;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - slant * len, y - len);
      let lit = 0, lx = 0;
      for (const q of warm) { const d = Math.hypot(x - q[0], y - q[1]); if (d < q[2]) { lit = Math.max(lit, (1 - d / q[2]) * q[3]); } }
      ctx.strokeStyle = lit > .05 ? rgba(255, 215, 150, a + lit * .6) : rgba(185, 205, 235, a);
      ctx.lineWidth = w; ctx.stroke();
    }
  }
  ctx.filter = 'none';
  // splashes on the near ground
  for (let i = 0; i < 70 * ra; i++) {
    const per = .45, ph = ((t + hash(i) * per) % per) / per, cyc = Math.floor((t + hash(i) * per) / per);
    const x = cam.x + (hash(i * 3 + cyc * 17) - .5) * 600, z = cam.z + 30 + hash(i * 5 + cyc * 13) * 260;
    const p = groundProj(x, z); if (!p || p.y > H - BAR || p.y < H / 2) continue;
    const r = (1 + ph * 3) * p.s;
    ctx.beginPath(); ctx.ellipse(p.x, p.y, r, r * .35, 0, Math.PI, TAU);
    ctx.strokeStyle = rgba(190, 210, 240, (1 - ph) * .45); ctx.lineWidth = Math.max(.6, .35 * p.s); ctx.stroke();
  }
  ctx.restore();
}

/* ---- floating motes / glints in the final moments ---- */
function drawGlints(t) {
  const lift = nightLift(t) + sstep(32, 36, t) * .25; if (lift <= .01) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let i = 0; i < 90; i++) {
    const x = cam.x + (hash(i * 2.1) - .5) * 2600, z = 20 + hash(i * 4.3) * 700, y = 4 + hash(i * 6.7) * 90;
    const p = P(x, y, z); if (!p) continue;
    const tw = Math.pow(.5 + .5 * Math.sin(t * (1.5 + hash(i) * 3) + i * 7), 6) * lift;
    if (tw < .02) continue;
    const r = 1.2 + 2.5 * tw;
    const g = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, r * 3);
    g.addColorStop(0, rgba(225, 240, 255, .8 * tw)); g.addColorStop(1, 'rgba(200,220,255,0)');
    ctx.fillStyle = g; ctx.fillRect(p.x - r * 3, p.y - r * 3, r * 6, r * 6);
  }
  ctx.restore();
}

/* ================================================================ FRAME */
function render(t) {
  const L = lumiState(t), N = noahState(t);
  setCamera(t, L, N);
  const lights = lightsList(t, L);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalCompositeOperation = 'source-over'; ctx.filter = 'none'; ctx.globalAlpha = 1;
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  curBlur = -1; dirty = false; bctx.clearRect(0, 0, W, H);

  // ---- build draw list (back to front) ----
  const items = [];
  items.push({ z: 1e6, f: c => { drawSky(c, t); } });
  items.push({ z: 9e5, f: c => drawGroundBase(c, t) });
  items.push({ z: 3500, f: c => drawFar(c, t) });
  items.push({ z: 2600, f: c => fogLayer(c, t, 2600, 14, .10, 1) });
  items.push({ z: 1250, f: c => fogLayer(c, t, 1250, 12, .09, 2) });
  items.push({ z: 900, f: c => godRays(c, t) });
  items.push({ z: 520, f: c => fogLayer(c, t, 520, 10, .07, 3) });
  items.push({ z: 160, f: c => fogLayer(c, t, 160, 8, .05, 4) });
  for (const k of CANOPY) if (k.z < 1300) items.push({ z: k.z, f: c => drawFoliageAt(c, FOL[k.k + 2], k.x, k.y, k.z, k.size, k.rot * .1 + Math.sin(t * .4 + k.x) * .01, 1, true) });
  for (const T of TREES) if (T.z - cam.z > 8) items.push({ z: T.z, f: c => drawTree(c, T, t) });
  for (const b of BUSHES) if (b.z - cam.z > 8) items.push({ z: b.z, f: c => drawBush(c, b, t) });
  const bands = [[400, 700], [220, 400], [110, 220], [50, 110], [20, 50], [-5, 20], [-30, -5], [-70, -30], [-130, -70], [-250, -130], [-600, -250], [-1200, -600], [-2400, -1200]];
  for (const [z0, z1] of bands) if (z1 - cam.z > 6) items.push({ z: (z0 + z1) / 2, f: c => drawGroundBand(c, t, Math.max(z0, cam.z + 6), z1, L) });
  items.push({ z: -6, f: c => drawBigLeaf(c, t, L) });
  items.push({ z: 9.2, f: c => drawBranch(c, t) });
  items.push({ z: 8.6, f: c => drawNestPart(c, t, false) });
  items.push({ z: 8.2, f: c => drawNestPart(c, t, true) });
  items.push({ z: N.z + (N.inNest ? -.2 : .001), f: c => drawCharacter(c, 'noah', N, t, lights), ch: 1 });
  if (N.inNest) items.find(i => i.z === 8.2).z = 8.0; // keep nest rim in front of Noah
  items.push({ z: L.z - .01, f: c => { drawCharacter(c, 'lumi', L, t, lights); } });
  items.push({ z: L.z - .02, f: c => { const lp = lanternWorld(L); drawGlow(c, lp[0], lp[1], L.z, L.L, 70, [255, 196, 96], 3); } });
  const sp = sparkAmt(t);
  if (sp > 0) items.push({ z: L.z - .5, f: c => { const q = sparkPos(t, L); drawGlow(c, q[0], q[1], q[2], sp * (.8 + .2 * Math.sin(t * 5)), 30, [255, 214, 140], 2); } });
  items.sort((a, b) => b.z - a.z);
  for (const it of items) { const c = layer(it.z); it.f(c); }
  flush();

  // ---- lighting / atmosphere / post ----
  lightPass(t, lights);
  drawRain(t, lights);
  drawGlints(t);
  // grade
  ctx.save();
  ctx.globalCompositeOperation = 'multiply';
  ctx.fillStyle = css(mixRGB([204, 206, 220], [228, 232, 244], nightLift(t)));
  ctx.fillRect(0, 0, W, H);
  ctx.globalCompositeOperation = 'source-over';
  const vg = ctx.createRadialGradient(W / 2, H / 2, H * .35, W / 2, H / 2, H * 1.05);
  vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.62)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
  // grain
  ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .07;
  const gi = GRAIN[Math.floor(t * FPS) % 4], ox = hash(Math.floor(t * FPS)) * 256, oy = hash(Math.floor(t * FPS) + 5) * 256;
  ctx.fillStyle = ctx.createPattern(gi, 'repeat'); ctx.translate(-ox, -oy); ctx.fillRect(0, 0, W + 256, H + 256); ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.restore();
  // title card
  const ta = sstep(45.7, 46.9, t) * (1 - sstep(48.3, 49.1, t));
  if (ta > 0) {
    ctx.save();
    ctx.font = 'italic 400 58px Corm'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.letterSpacing = '1px';
    ctx.shadowColor = rgba(255, 210, 140, .55 * ta); ctx.shadowBlur = 24;
    ctx.fillStyle = rgba(255, 244, 222, ta);
    ctx.fillText('Even the smallest light can guide someone home.', W / 2, H - BAR - 92 - (1 - ta) * 6);
    ctx.restore();
  }
  // fades
  const fade = Math.max(1 - sstep(0, 1.3, t), sstep(48.9, 49.85, t));
  if (fade > 0) { ctx.fillStyle = rgba(0, 0, 0, fade); ctx.fillRect(0, 0, W, H); }
  // letterbox
  ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, BAR); ctx.fillRect(0, H - BAR, W, BAR);
}

window.render = render;
window.frameJPEG = function (i, q = .93) { render(i / FPS); return cv.toDataURL('image/jpeg', q); };
window.READY = document.fonts.load('italic 58px Corm').then(() => true);
