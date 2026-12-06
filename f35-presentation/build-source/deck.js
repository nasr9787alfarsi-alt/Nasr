const L = require('./lib.js');
const { pres, ANIM, SLIDE_NO, W, H, M, F, INK, MUTE, DIM, LINE, CH, ORDER, OPENER, SHARDS, PASS1,
  newSlide, anim, steps, trans, glow, tglow, grad, tilt, T, shp, rect, rrect, oval, line, poly, arc, img, pic, cover, logo, jet, arOf,
  bgImg, swoosh, midLogo, bottomBar, chrome, header, credit, card, icon, photo, hubOf } = L;
const fs = require('fs');
const OUT = process.argv[2] || 'deck.pptx';
const A = __dirname + '/assets/';
const thumb = (k) => (!PASS1 && fs.existsSync(A + `thumb_${k}.jpg`)) ? `thumb_${k}.jpg` : `bg_${CH[k].bg}.jpg`;
// chapter opener: the hub panel (same picture, same name) zooms to full screen
// the hub panel Morphs into a full-screen snapshot of this slide, which then dissolves into the live slide
function zoomTarget(s, k) { img(s, thumb(k), { x: 0, y: 0, w: W, h: H, altText: '' }, '!!z_' + k); trans(s, 'morph', 1600, 'whoosh.wav'); anim(s, { trig: 'auto', fx: 'fadeOut', names: ['!!z_' + k], dur: 600, delay: 100 }); }

// =====================================================================
// 1 · COLD OPEN: neon radar ring, contact, the jet breaks out, title shatters into place
// =====================================================================
{
  const s = newSlide('open', 'Opening');
  bgImg(s, 'hub');
  trans(s, 'fadeBlack');
  const cx = 9.45, cy = 3.55, RD = 6.3;
  img(s, 'fx_ring.png', { x: cx - RD / 2, y: cy - RD / 2, w: RD, h: RD, altText: '' }, 'Ring');
  [0.7, 1.25].forEach((r, i) => oval(s, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, line: { color: '4FD8FF', width: 0.75, transparency: 55 } }, 'rr' + i));
  line(s, cx - 1.9, cy, cx + 1.9, cy, { color: '4FD8FF', width: 0.5, transparency: 60 }, 'cxh');
  line(s, cx, cy - 1.9, cx, cy + 1.9, { color: '4FD8FF', width: 0.5, transparency: 60 }, 'cxv');
  img(s, 'fx_sweep_cyan.png', { x: cx - 1.95, y: cy - 1.95, w: 3.9, h: 3.9, altText: '' }, 'Sweep');
  oval(s, { x: cx + 0.95, y: cy - 0.85, w: 0.13, h: 0.13, fill: { color: '9FF0FF' } }, 'Blip');
  glow(s, 'Blip', '4FD8FF', 10, 80);
  T(s, 'SEARCHING…', { x: M, y: 0.58, w: 4, h: 0.25, fontFace: F.semi, fontSize: 10, charSpacing: 4, color: DIM }, 'Status0');
  T(s, 'CONTACT · 1 · LENGTH 15 M', { x: M, y: 0.58, w: 5, h: 0.25, fontFace: F.semi, fontSize: 10, charSpacing: 4, color: '4FD8FF', bold: true }, 'Status1');
  // the jet is bigger than the ring: it breaks out of its frame
  const hw = 7.3, hh = hw * arOf('r_hero.png');
  img(s, 'r_hero.png', { x: cx - hw / 2 + 0.2, y: cy - hh / 2 + 0.15, w: hw, h: hh, altText: 'F-35, 3D render' }, '!!hero');
  // title plate, shattered: every shard flies in from its own direction and spins into place
  const PX = M, PY = 2.15, PS = 5.6 / 6.0;
  const shardNames = [];
  SHARDS.forEach((sh, i) => {
    img(s, sh.file, { x: PX + sh.x * PS, y: PY + sh.y * PS, w: sh.w * PS, h: sh.h * PS, altText: i === 0 ? 'Title: THE DISTANCE' : '' }, 'Shard' + i);
    shardNames.push(['Shard' + i, sh]);
  });
  oval(s, { x: PX + 2.8 - 0.4, y: PY + 0.75 - 0.4, w: 0.8, h: 0.8, fill: { color: 'FFFFFF', transparency: 30 } }, 'Flash');
  glow(s, 'Flash', '9FF0FF', 30, 80);
  T(s, 'The F-35 and a century of air war', { x: M, y: 3.85, w: 5.8, h: 0.5, fontFace: F.light, fontSize: 24, color: INK }, 'Sub');
  T(s, 'AFTER THE AL DAHEEH DOCUMENTARY (ARABIC)', { x: M + 0.02, y: 4.45, w: 5.6, h: 0.25, fontFace: F.semi, fontSize: 9.5, charSpacing: 4, color: MUTE }, 'Src');
  logo(s, M, 5.6, 5.2, 'fb_logo');   // opening-slide logo: size and place unchanged
  steps(s, [
    { trig: 'auto', fx: 'zoom', names: ['Ring'], dur: 900 },
    { trig: 'with', fx: 'fade', names: ['rr0', 'rr1', 'cxh', 'cxv'], dur: 600, delay: 400 },
    { trig: 'with', fx: 'spinLoop', names: ['Sweep'], dur: 2600, delay: 300 },
    { trig: 'with', fx: 'fade', names: ['Status0'], dur: 300, delay: 300 },
    { trig: 'with', fx: 'zoom', names: ['Blip'], dur: 300, delay: 1900, snd: 'ping.wav' },
    { trig: 'with', fx: 'vanish', names: ['Status0'], delay: 1900 },
    { trig: 'with', fx: 'appear', names: ['Status1'], delay: 1900 },
    { trig: 'after', fx: 'fadeOut', names: ['Blip'], dur: 300, delay: 600 },
    { trig: 'with', fx: 'zoom', names: ['!!hero'], dur: 1100, delay: 600, snd: 'whoosh.wav' },
  ]);
  shardNames.forEach(([n, sh], i) => anim(s, { trig: i ? 'with' : 'after', fx: { fly: [sh.dx, sh.dy], rot: sh.rot }, names: [n], dur: 1000, delay: 200 + (i * 37) % 260 }));
  steps(s, [
    { trig: 'with', fx: 'zoom', names: ['Flash'], dur: 220, delay: 1250, snd: 'impact.wav' },
    { trig: 'with', fx: 'fadeOut', names: ['Flash'], dur: 700, delay: 1470 },
    { trig: 'after', fx: 'fadeUp', names: ['Sub', 'Src'], dur: 700 },
    { trig: 'after', fx: 'fade', names: ['fb_logo'], dur: 900, delay: 200 },
  ]);
}

// =====================================================================
// HUB: floating chapter panels (zoom links), hero jet breaking out of the gradient blob
// =====================================================================
const CW = 1.92, CHh = CW * 9 / 16;
function hub(k) {
  const sec = k === 0 ? null : ['', 'Ch 1 · The Duel', 'Ch 2 · The Bomber', 'Ch 3 · Radar', 'Ch 4 · The Ghost', 'Ch 5 · The Gamer', 'Ch 6 · The Question'][k];
  const s = newSlide('hub' + k, sec);
  const c = CH.hub, nx = CH[ORDER[k]];
  bgImg(s, 'hub'); swoosh(s, 'hub'); midLogo(s);
  trans(s, 'morph', 1500, k === 0 ? 'whoosh.wav' : 'click.wav');
  // top navigation (example: HOME · ABOUT · …)
  ORDER.forEach((key, i) => {
    const x = 0.6 + i * 1.08;
    T(s, CH[key].name.replace('THE ', ''), { x, y: 0.62, w: 1.05, h: 0.22, fontFace: F.semi, fontSize: 8.5, charSpacing: 2, color: i === k ? INK : MUTE, bold: i === k, hyperlink: { slide: SLIDE_NO[OPENER[key]], tooltip: `Zoom into ${CH[key].nice}` } }, 'nav' + i);
  });
  rect(s, { x: 0.6 + k * 1.08, y: 0.9, w: 0.5, h: 0.035, fill: { color: c.a } }, '!!navline');
  glow(s, '!!navline', c.a, 5, 70);
  // hero: gradient blob, the jet larger than the blob (frame break)
  img(s, 'blob_hub.png', { x: 7.7, y: 1.45, w: 5.6, h: 5.6, altText: '' }, '!!blob');
  const hw = 7.4, hh = hw * arOf('r_hero.png');
  img(s, 'r_hero.png', { x: 6.05, y: 2.9, w: hw, h: hh, altText: 'F-35, 3D render' }, '!!hero');
  // chapter panels: a floating, tilted stack (Slide-Zoom style thumbnails)
  ORDER.forEach((key, i) => {
    const sel = i === k;
    const w = sel ? 2.45 : CW, h = w * 9 / 16, cyy = 1.62 + i * 0.74;
    const x = sel ? 0.85 : 0.6;
    img(s, thumb(key), { x, y: cyy - h / 2 + 0.3, w, h, altText: `Chapter panel: ${CH[key].nice}`, hyperlink: { slide: SLIDE_NO[OPENER[key]], tooltip: `Zoom into ${CH[key].nice}` }}, '!!z_' + key);
    tilt(s, '!!z_' + key, 22, -4);
    if (sel) glow(s, '!!z_' + key, c.a, 14, 70);
    const lx = sel ? 3.55 : 2.85, ty = cyy + 0.3 - 0.24;
    const hl = { slide: SLIDE_NO[OPENER[key]], tooltip: `Zoom into ${CH[key].nice}` };
    T(s, [{ text: CH[key].num + '   ', options: { color: sel ? c.a : DIM, bold: true, hyperlink: hl } }, { text: CH[key].nice, options: { color: sel ? INK : (i < k ? DIM : MUTE), bold: sel, hyperlink: hl } }],
      { x: lx, y: ty, w: 2.4, h: 0.26, fontFace: F.semi, fontSize: sel ? 13 : 10.5 }, 'lab' + i);
    T(s, CH[key].dist, { x: lx + (sel ? 0.42 : 0.34), y: ty + 0.25, w: 2, h: 0.26, fontFace: F.script, fontSize: sel ? 11 : 9, color: sel ? 'FF8FD8' : DIM }, 'labd' + i);
  });
  T(s, 'MISSION MAP', { x: 5.55, y: 1.35, w: 3, h: 0.24, fontFace: F.semi, fontSize: 10.5, charSpacing: 4, color: c.a }, 'Kicker');
  T(s, 'The Distance', { x: 5.55, y: 1.62, w: 4.5, h: 0.8, fontFace: F.black, fontSize: 38, color: INK }, 'Title');
  grad(s, 'Title', 'FF6FD8', '9B7BFF');
  T(s, 'How far is the one who strikes\nfrom the one who is struck?', { x: 5.57, y: 2.45, w: 3.9, h: 0.6, fontFace: F.body, fontSize: 13, color: MUTE }, 'Lead');
  T(s, k === 0 ? 'START HERE' : 'NEXT STOP', { x: 5.55, y: 5.62, w: 3, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 4, color: DIM }, 'NextK');
  T(s, [{ text: nx.num + '  ', options: { color: c.a } }, { text: nx.nice }], { x: 5.55, y: 5.86, w: 4, h: 0.55, fontFace: F.head, bold: true, fontSize: 26, color: INK }, 'NextName');
  T(s, nx.dist, { x: 5.6, y: 6.38, w: 3, h: 0.36, fontFace: F.script, fontSize: 15, color: 'FF8FD8' }, 'NextDist');
  T(s, 'Click a panel to zoom into a chapter  ·  click anywhere else to continue', { x: 7.6, y: 6.72, w: 5.13, h: 0.2, fontFace: F.body, fontSize: 7.5, color: DIM, align: 'right' }, 'Hint');
  bottomBar(s, 'hub', SLIDE_NO['hub' + k]);
  anim(s, { trig: 'auto', fx: 'fadeUp', names: ['NextK', 'NextName', 'NextDist'], dur: 500, delay: 300 });
  return s;
}

// =====================================================================
// 3 · THE SMILE: "About" layout, isometric build on a glowing platform
// =====================================================================
hub(0);
{
  const s = newSlide('smile', 'Ch 0 · The Smile');
  bgImg(s, 'smile'); zoomTarget(s, 'smile');
  header(s, 'smile', 'Why was he smiling?', 'July 2011');
  const c = CH.smile;
  icon(s, M, 2.3, 0.62, '1', c.a, 'Ic1');
  T(s, 'The delivery flight', { x: 1.45, y: 2.28, w: 4.6, h: 0.3, fontFace: F.head, bold: true, fontSize: 14, color: INK }, 'B1h');
  T(s, 'Lt Col Eric Smith flies a new F-35 from a Lockheed Martin hangar in Texas to a base in Florida. Billions of dollars in sales depend on it.', { x: 1.45, y: 2.6, w: 4.4, h: 0.75, fontFace: F.body, fontSize: 11.5, color: MUTE }, 'B1t');
  icon(s, M, 3.6, 0.62, '2', c.a, 'Ic2');
  T(s, 'The surprise', { x: 1.45, y: 3.58, w: 4.6, h: 0.3, fontFace: F.head, bold: true, fontSize: 14, color: INK }, 'B2h');
  T(s, 'He climbs out smiling. Fighter pilots normally come back exhausted and shaking.', { x: 1.45, y: 3.9, w: 4.4, h: 0.55, fontFace: F.body, fontSize: 11.5, color: MUTE }, 'B2t');
  card(s, M, 4.75, 5.35, 1.55, c.a, 'QCard', 30);
  T(s, '“I’ve never seen a pilot come back from his first sortie without a huge smile on his face. Programs like this only come around every thirty years or so.”', { x: M + 0.25, y: 4.9, w: 4.9, h: 0.95, fontFace: F.body, italic: true, fontSize: 12, color: INK }, 'Quote');
  T(s, 'US AIR FORCE OFFICIAL, QUOTED IN AN EGLIN AFB ARTICLE SHOWN IN THE VIDEO', { x: M + 0.25, y: 5.93, w: 4.9, h: 0.2, fontFace: F.semi, fontSize: 7, charSpacing: 2, color: c.b }, 'QSrc');
  // isometric build: platform rises, route appears, the jet drops in
  img(s, 'platform_smile.png', { x: 6.35, y: 2.55, w: 6.6, h: 4.125, altText: '' }, 'Plat');
  const r = (x, y) => [x, y];
  poly(s, [r(7.25, 4.45), r(8.6, 3.0), r(10.4, 2.75), r(12.0, 4.2)], { open: true, line: { color: 'FFFFFF', width: 1.5, dashType: 'dash' } }, 'Route');
  [[7.25, 4.45, 'TEXAS'], [12.0, 4.2, 'FLORIDA']].forEach(([x, y, t], i) => {
    oval(s, { x: x - 0.11, y: y - 0.11, w: 0.22, h: 0.22, fill: { color: 'FFFFFF' }, line: { color: c.a, width: 3 } }, 'Pin' + i);
    glow(s, 'Pin' + i, c.a, 8, 70);
    T(s, t, { x: x - 0.8, y: y + 0.16, w: 1.6, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 3, bold: true, color: INK, align: 'center' }, 'PinL' + i);
  });
  const jw = 5.2, jh = jw * arOf('r_iso.png');
  img(s, 'r_iso.png', { x: 7.05, y: 1.75, w: jw, h: jh, altText: 'F-35, 3D render' }, '!!iso');
  credit(s, '3D model: “F-35B Lightning II” by shangus930 (Sketchfab, via Objaverse), CC BY-SA; renders made for this deck.');
  chrome(s, 'smile', SLIDE_NO.hub1);
  steps(s, [
    { trig: 'auto', fx: { fly: [0, 1.4] }, names: ['Plat'], dur: 900, delay: 900, snd: 'mech.wav' },
    { trig: 'with', fx: 'fade', names: ['Kicker', 'Title', 'Slogan'], dur: 500, delay: 700 },
    { trig: 'after', fx: 'zoom', names: ['Pin0', 'PinL0'], dur: 300 },
    { trig: 'after', fx: 'wipeRight', names: ['Route'], dur: 900 },
    { trig: 'after', fx: 'zoom', names: ['Pin1', 'PinL1'], dur: 300 },
    { trig: 'with', fx: { fly: [0, -2.6] }, names: ['!!iso'], dur: 1000, delay: 100 },
    { trig: 'with', fx: 'fadeUp', names: ['Ic1', 'Ic1G', 'B1h', 'B1t'], dur: 500, delay: 300 },
    { trig: 'click', fx: 'fadeUp', names: ['Ic2', 'Ic2G', 'B2h', 'B2t'], dur: 500 },
    { trig: 'click', fx: 'fadeUp', names: ['QCard', 'Quote', 'QSrc'], dur: 600 },
  ]);
}

// =====================================================================
// 5 · THE DUEL: archive in neon frames on a lighting timeline
// =====================================================================
hub(1);
{
  const s = newSlide('duel');
  bgImg(s, 'duel'); zoomTarget(s, 'duel');
  header(s, 'duel', 'You could see your enemy', 'distance: metres');
  const c = CH.duel;
  const items = [
    ['p_wright.jpg', '1903', 'The Wright brothers fly for the first time.'],
    ['p_taube.jpg', '1907', 'The US Army creates a division for “air machines”.'],
    ['p_gavotti.jpg', '1911', 'Libya: Giulio Gavotti drops four small bombs from an Etrich Taube. By hand.'],
    ['p_wwi.jpg', '1914–18', 'Dogfights. Pilots are called “the knights of the sky”.'],
  ];
  const TY = 2.55, x0 = 1.05, dx = 3.12;
  line(s, M, TY, 12.73, TY, { color: c.a, width: 1.5, transparency: 40 }, 'TL');
  glow(s, 'TL', c.a, 4, 40);
  items.forEach(([f, yr, t], i) => {
    const x = x0 + i * dx;
    oval(s, { x: x - 0.12, y: TY - 0.12, w: 0.24, h: 0.24, fill: { color: 'FFFFFF' }, line: { color: c.a, width: 2.5 } }, 'N' + i);
    glow(s, 'N' + i, c.a, 10, 75);
    T(s, yr, { x: x - 0.3, y: TY - 0.62, w: 2.4, h: 0.4, fontFace: F.head, bold: true, fontSize: 20, color: INK }, 'Y' + i);
    grad(s, 'Y' + i, 'FFFFFF', c.a);
    photo(s, f, x - 0.3, TY + 0.4, 2.75, 1.72, c.a, 'P' + i, { altText: t });
    T(s, t, { x: x - 0.3, y: TY + 2.3, w: 2.75, h: 0.75, fontFace: F.body, fontSize: 11, color: MUTE }, 'C' + i);
  });
  card(s, M, 5.75, 12.13, 0.85, c.a, 'Coffee', 25);
  T(s, [{ text: 'The knights of the sky:  ', options: { bold: true, color: c.a } }, { text: 'a German pilot landed beside the British pilot he had shot down, and shared a coffee with him.', options: { color: INK } }],
    { x: M + 0.3, y: 5.97, w: 11.6, h: 0.4, fontFace: F.body, fontSize: 13.5 }, 'CoffeeT');
  credit(s, 'Photos: Wright brothers 1903 (public domain) · Etrich Taube replica, Noop1958, CC BY-SA 3.0 · Giulio Gavotti (public domain) · First World War aircraft, Imperial War Museums (public domain). Via Wikimedia Commons.');
  chrome(s, 'duel', SLIDE_NO.hub2);
  steps(s, [{ trig: 'auto', fx: 'wipeRight', names: ['TL'], dur: 1200, delay: 900 }]);
  items.forEach((_, i) => steps(s, [
    { trig: i ? 'click' : 'with', fx: 'zoom', names: ['N' + i], dur: 300, delay: i ? 0 : 1100 },
    { trig: 'with', fx: 'fadeUp', names: ['Y' + i, 'P' + i, 'P' + i + 'F', 'C' + i], dur: 600, delay: i ? 100 : 1200 },
  ]));
  steps(s, [{ trig: 'click', fx: 'fadeUp', names: ['Coffee', 'CoffeeT'], dur: 600 }]);
}

// =====================================================================
// 6–10 · THE EVOLUTION: device-frame carousel (Morph, items parked off-frame)
// =====================================================================
{
  const c = CH.duel;
  const SX = (W - 7.0) / 2, SY = 1.45, SW = 7.0, SH = 3.94;
  const EV = [
    { id: 'evo0', f: 'p_wwi.jpg', name: 'The first fighters', yr: '1914–1918', chip: 'The rule: be faster and more agile than the other pilot.' },
    { id: 'evo1', f: 'p_spitfire.jpg', name: 'Supermarine Spitfire', yr: 'Britain · Second World War', chip: 'A powerful engine and elliptical wings that turned beautifully.' },
    { id: 'evo2', f: 'p_zero.jpg', name: 'Mitsubishi Zero', yr: 'Japan · Second World War', chip: 'Light, almost impossible turns, and a long time in the air.' },
    { id: 'evo3', f: 'p_phantom.jpg', name: 'F-4 Phantom', yr: 'United States', chip: '14 October 1973, in Egypt’s account: about 120 aircraft attack Mansoura and Tanta. Egypt’s MiG-21s, flown with skill, fight for 53 minutes: the longest air battle in history, says the documentary.' },
    { id: 'evo4', f: null, name: 'F-35 Lightning II', yr: 'United States · today', chip: 'So, by those rules, how does the F-35 score?' },
  ];
  // masks: crops of the background, above the parked items, so items appear only inside the frame
  const mask = (s) => {
    img(s, 'mask_L.jpg', { x: 0, y: 0, w: SX - 0.02, h: H, altText: '' }, 'maskL');
    img(s, 'mask_R.jpg', { x: SX + SW + 0.02, y: 0, w: W - SX - SW - 0.02, h: H, altText: '' }, 'maskR');
  };
  EV.forEach((e, j) => {
    const s = newSlide(e.id);
    bgImg(s, 'duel');
    trans(s, 'morph', 1100, 'whoosh.wav');
    rrect(s, { x: SX - 0.12, y: SY - 0.12, w: SW + 0.24, h: SH + 0.24, rectRadius: 0.16, fill: { color: '0A0920' }, line: { color: '3C3A7A', width: 1.5 } }, 'Bezel');
    glow(s, 'Bezel', c.a, 10, 30);
    EV.forEach((it, i) => {
      const off = i < j ? -(SW + 0.6) : (i > j ? SW + 0.6 : 0);
      if (it.f) cover(s, it.f, SX + off, SY, SW, SH, { altText: it.name }, '!!ph' + i);
      else rect(s, { x: SX + off, y: SY, w: SW, h: SH, fill: { color: '120F3A' } }, '!!ph' + i);
      T(s, it.name, { x: SX + off, y: 0.98, w: SW, h: 0.45, fontFace: F.script, fontSize: 20, color: 'FF8FD8', align: 'center' }, '!!nm' + i);
    });
    if (j === 4) {
      // frame break: the F-35 is larger than the screen and crosses its edges
      img(s, 'blob_smile.png', { x: SX + 1.3, y: SY - 0.6, w: 4.4, h: 4.4, altText: '' }, 'Glow35');
    }
    mask(s);
    if (j === 3) { photo(s, 'p_mig21.jpg', SX + SW - 2.25, SY + SH - 1.55, 2.0, 1.25, 'FF8FD8', 'Mig', { altText: 'Egyptian MiG-21' }); T(s, 'EGYPT’S MIG-21', { x: SX + SW - 2.25, y: SY + SH - 0.3, w: 2.0, h: 0.2, fontFace: F.semi, fontSize: 7.5, charSpacing: 2, color: INK, align: 'center' }, 'MigL'); }
    if (j === 4) { const sw = 9.6, sh = sw * arOf('r_side.png'); img(s, 'r_side.png', { x: (W - sw) / 2, y: SY + SH / 2 - sh / 2 + 0.25, w: sw, h: sh, altText: 'F-35, side view, 3D render' }, '!!side'); }
    T(s, 'THE EVOLUTION', { x: SX, y: 5.62, w: SW, h: 0.4, fontFace: F.head, bold: true, fontSize: 19, charSpacing: 8, color: INK, align: 'center' }, 'Gal');
    T(s, e.yr.toUpperCase(), { x: SX, y: 6.02, w: SW, h: 0.2, fontFace: F.semi, fontSize: 8.5, charSpacing: 3, color: c.a, align: 'center' }, 'Yr');
    T(s, e.chip, { x: SX - 0.6, y: 6.25, w: SW + 1.2, h: 0.5, fontFace: F.body, fontSize: j === 3 ? 10.5 : (j === 4 ? 15 : 12.5), bold: j === 4, color: j === 4 ? INK : MUTE, align: 'center' }, 'Chip');
    // carousel position indicator
    line(s, SX + 1.5, 6.86, SX + SW - 1.5, 6.86, { color: LINE, width: 1 }, 'ctrk');
    rect(s, { x: SX + 1.5 + j * (SW - 3) / 5, y: 6.84, w: (SW - 3) / 5, h: 0.04, fill: { color: 'FF8FD8' } }, '!!cpos');
    glow(s, '!!cpos', 'FF4FD8', 5, 70);
    const prev = j === 0 ? SLIDE_NO.duel : SLIDE_NO[EV[j - 1].id], next = j === 4 ? SLIDE_NO.paradox : SLIDE_NO[EV[j + 1].id];
    T(s, '«', { x: 1.25, y: 2.95, w: 0.6, h: 0.8, fontFace: F.head, bold: true, fontSize: 40, color: 'FF4FD8', align: 'center', hyperlink: { slide: prev, tooltip: 'Previous' } }, 'Prev');
    T(s, 'Previous', { x: 1.0, y: 3.72, w: 1.1, h: 0.2, fontFace: F.semi, fontSize: 8.5, color: INK, align: 'center', hyperlink: { slide: prev, tooltip: 'Previous' } }, 'PrevL');
    T(s, '»', { x: W - 1.85, y: 2.95, w: 0.6, h: 0.8, fontFace: F.head, bold: true, fontSize: 40, color: 'FF4FD8', align: 'center', hyperlink: { slide: next, tooltip: 'Next' } }, 'Next');
    T(s, 'Next', { x: W - 2.1, y: 3.72, w: 1.1, h: 0.2, fontFace: F.semi, fontSize: 8.5, color: INK, align: 'center', hyperlink: { slide: next, tooltip: 'Next' } }, 'NextL');
    tglow(s, 'Prev', 'FF4FD8', 8, 60); tglow(s, 'Next', 'FF4FD8', 8, 60);
    T(s, '01  ·  THE DUEL', { x: M, y: 0.58, w: 4, h: 0.24, fontFace: F.semi, fontSize: 10.5, charSpacing: 4, color: c.a }, 'Kicker');
    if (j === 3 || j === 0) credit(s, j === 0 ? 'Photo: First World War aircraft, Imperial War Museums (public domain).' : 'Photos: F-4 Phantom II, US Air Force (public domain) · Egyptian MiG-21, US DoD (public domain).', 6.86 - 0.02 + 0.0);
    if (j === 1 || j === 2) credit(s, j === 1 ? 'Photo: Spitfire, Imperial War Museums CH12752 (public domain).' : 'Photo: A6M Zero, Wikimedia Commons, CC BY-SA 3.0.', 6.84);
    chrome(s, 'duel', SLIDE_NO.hub2);
    if (j === 3) steps(s, [{ trig: 'click', fx: 'zoom', names: ['Mig', 'MigF', 'MigL'], dur: 500 }]);
    if (j === 4) steps(s, [{ trig: 'auto', fx: 'fadeUp', names: ['Chip'], dur: 600, delay: 400 }]);
  });
}

// =====================================================================
// 11 · THE PARADOX: living data, sweeping neon ring gauges
// =====================================================================
{
  const s = newSlide('paradox');
  bgImg(s, 'duel');
  header(s, 'duel', 'On paper, it should lose', 'by the old rules');
  const c = CH.duel;
  const P = 'FF4FD8', V = '8A5CFF', C2 = '31E1F7';
  const rows = [['Speed', 'The old Phantom is about 1.5× faster.'], ['Turning', 'Its wings carry more weight: less agile.'], ['Weapons', 'Fewer missiles, a smaller gun.'], ['Cost', 'Operating costs could reach $1 trillion (Bloomberg, 2011).']];
  rows.forEach(([h, t], i) => {
    const y = 2.25 + i * 0.98;
    T(s, String(i + 1).padStart(2, '0'), { x: M, y, w: 0.6, h: 0.4, fontFace: F.head, bold: true, fontSize: 20, color: c.a }, 'Rn' + i);
    T(s, h, { x: M + 0.7, y: y - 0.02, w: 3.5, h: 0.3, fontFace: F.head, bold: true, fontSize: 14, color: INK }, 'Rh' + i);
    T(s, t, { x: M + 0.7, y: y + 0.3, w: 3.6, h: 0.5, fontFace: F.body, fontSize: 11, color: MUTE }, 'Rt' + i);
  });
  // three gauges
  const G = [[6.0, 3.25], [8.55, 3.25], [11.1, 3.25]];
  const gauge = (gi, title, sub, arcs, chips) => {
    const [cx, cy] = G[gi];
    oval(s, { x: cx - 1.18, y: cy - 1.18, w: 2.36, h: 2.36, fill: { color: '12104A', transparency: 30 }, line: { color: LINE, width: 1 } }, `G${gi}bg`);
    arcs.forEach(([r, sweep, col], k) => { arc(s, cx, cy, r, 0.1, 0, 359.5, { fill: { color: LINE } }, `G${gi}t${k}`); arc(s, cx, cy, r, 0.1, 0, sweep, { fill: { color: col } }, `G${gi}a${k}`); glow(s, `G${gi}a${k}`, col, 6, 65); });
    T(s, title, { x: cx - 1.3, y: cy + 1.32, w: 2.6, h: 0.26, fontFace: F.semi, fontSize: 9.5, charSpacing: 3, bold: true, color: INK, align: 'center' }, `G${gi}T`);
    T(s, sub, { x: cx - 1.3, y: cy + 1.58, w: 2.6, h: 0.22, fontFace: F.body, fontSize: 8.5, color: DIM, align: 'center' }, `G${gi}S`);
    chips.forEach(([t, col], k) => {
      T(s, t, { x: cx - 1.25, y: cy + 1.88 + k * 0.3, w: 2.5, h: 0.26, fontFace: F.semi, fontSize: 9, color: col, align: 'center', line: { color: col, width: 0.75 }, rectRadius: 0.1 }, `G${gi}c${k}`);
    });
  };
  gauge(0, 'SPEED', 'top speed, Mach', [[1.0, 2.2 / 2.5 * 360, V], [0.78, 1.6 / 2.5 * 360, P]], [['PHANTOM  ·  MACH 2.2', 'B89BFF'], ['F-35  ·  MACH 1.6', 'FF8FD8']]);
  gauge(1, 'WING LOADING', 'kg per m² · lower = more agile', [[1.0, 300 / 600 * 360, C2], [0.8, 400 / 600 * 360, V], [0.6, 500 / 600 * 360, P]], [['RAFALE ~300 · SU-35 ~400', 'B8F4FF'], ['F-35  ·  ~500', 'FF8FD8']]);
  gauge(2, 'WEAPONS', 'air-to-air missiles', [[1.0, 359, V], [0.78, 10 / 14 * 360, P], [0.6, 4 / 14 * 360, 'FFFFFF']], [['RUSSIAN  ·  10–14 · 30 MM GUN', 'B89BFF'], ['F-35  ·  4 INSIDE, UP TO 10 · 25 MM', 'FF8FD8']]);
  T(s, '$1 trillion', { x: 5.0, y: 5.72, w: 3.6, h: 0.6, fontFace: F.black, fontSize: 30, color: INK }, 'Cost');
  grad(s, 'Cost', 'FFB547', 'FF4FD8');
  T(s, 'possible operating cost, reported by Bloomberg in 2011', { x: 5.02, y: 6.3, w: 3.8, h: 0.22, fontFace: F.body, fontSize: 9, color: MUTE }, 'CostS');
  T(s, 'Slower, less agile, fewer weapons, more expensive.\nYet most NATO countries are buying it.', { x: 8.75, y: 5.75, w: 4.0, h: 0.7, fontFace: F.head, bold: true, fontSize: 13, color: INK }, 'Yet');
  chrome(s, 'duel', SLIDE_NO.hub2);
  const g = (gi, n) => { const a = []; for (let k = 0; k < n; k++) a.push(`G${gi}a${k}`); return a; };
  const tr = (gi, n) => { const a = []; for (let k = 0; k < n; k++) a.push(`G${gi}t${k}`); return a; };
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['G0bg', 'G1bg', 'G2bg', ...tr(0, 2), ...tr(1, 3), ...tr(2, 3), 'G0T', 'G1T', 'G2T', 'G0S', 'G1S', 'G2S'], dur: 700, delay: 300 },
  ]);
  [[0, 2, 2], [1, 3, 2], [2, 3, 2]].forEach(([gi, n, nc]) => {
    steps(s, [
      { trig: 'click', fx: 'fadeRight', names: ['Rn' + gi, 'Rh' + gi, 'Rt' + gi], dur: 400 },
      ...g(gi, n).map((a, k) => ({ trig: 'with', fx: 'wheel', names: [a], dur: 1200, delay: 150 + k * 250 })),
      { trig: 'with', fx: 'fadeUp', names: [`G${gi}c0`, `G${gi}c1`], dur: 400, delay: 1300 },
    ]);
  });
  steps(s, [
    { trig: 'click', fx: 'fadeRight', names: ['Rn3', 'Rh3', 'Rt3'], dur: 400 },
    { trig: 'with', fx: 'zoom', names: ['Cost'], dur: 600, delay: 200 },
    { trig: 'with', fx: 'fade', names: ['CostS'], dur: 400, delay: 600 },
    { trig: 'after', fx: 'fadeUp', names: ['Yet'], dur: 600, delay: 1200 },
  ]);
}

module.exports = { hub, zoomTarget, thumb };
require('./deck2.js');
pres.writeFile({ fileName: OUT }).then(() => {
  fs.writeFileSync(OUT.replace(/\.pptx$/, '.anim.json'), JSON.stringify(ANIM));
  console.log('wrote', OUT);
});
