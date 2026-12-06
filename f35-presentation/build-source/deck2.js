const L = require('./lib.js');
const { pres, SLIDE_NO, W, H, M, F, INK, MUTE, DIM, LINE, CH, XP,
  newSlide, anim, steps, trans, glow, tglow, grad, tilt, T, shp, rect, rrect, oval, line, poly, arc, img, pic, cover, logo, jet, arOf,
  bgImg, chrome, header, credit, card, icon, photo } = L;
const { hub, zoomTarget } = require('./deck.js');

// =====================================================================
// THE BOMBER
// =====================================================================
hub(2);
{
  const s = newSlide('doctrine');
  bgImg(s, 'bomber', '!!z_bomber'); zoomTarget(s, 'bomber');
  header(s, 'bomber', 'Break the morale', 'distance: about 10 km');
  const c = CH.bomber;
  photo(s, 'p_douhet.jpg', M, 2.25, 1.95, 2.5, c.a, 'Douhet', { altText: 'Giulio Douhet' });
  T(s, 'GIULIO DOUHET', { x: 2.8, y: 2.25, w: 3.2, h: 0.25, fontFace: F.semi, fontSize: 10, charSpacing: 3, bold: true, color: c.b }, 'DName');
  T(s, 'The Command of the Air', { x: 2.8, y: 2.5, w: 3.3, h: 0.45, fontFace: F.script, fontSize: 16, color: INK }, 'DBook');
  T(s, 'To force an enemy nation to surrender, don’t just fight its army. Bomb its population, and break its morale.', { x: 2.8, y: 3.1, w: 3.15, h: 1.5, fontFace: F.body, fontSize: 12.5, color: MUTE }, 'DThe');
  const BX = 8.3, BW = 4.4;
  const row = (i, f, place, facts, val, bw) => {
    const y = 2.2 + i * 2.0;
    photo(s, f, 6.45, y, 1.6, 1.15, c.a, 'Ph' + i, { altText: place });
    T(s, place, { x: BX, y, w: 4.4, h: 0.28, fontFace: F.semi, fontSize: 11, charSpacing: 3, bold: true, color: INK }, 'Pl' + i);
    T(s, facts, { x: BX, y: y + 0.3, w: 4.4, h: 0.3, fontFace: F.body, fontSize: 11, color: MUTE }, 'Fa' + i);
    rect(s, { x: BX, y: y + 0.75, w: BW, h: 0.16, fill: { color: LINE } }, 'Tr' + i);
    rect(s, { x: BX, y: y + 0.75, w: bw, h: 0.16, fill: { color: c.b } }, 'Bar' + i);
    glow(s, 'Bar' + i, c.b, 7, 70);
    T(s, val, { x: BX, y: y + 1.0, w: 4.4, h: 0.5, fontFace: F.black, fontSize: 22, color: INK }, 'V' + i);
    grad(s, 'V' + i, 'FFFFFF', c.b);
  };
  row(0, 'p_guernica.jpg', 'GUERNICA · 1937', '~30 Italian and Nazi aircraft · ~70% of buildings destroyed', '~40 tonnes', BW * 40 / 3900 + 0.04);
  row(1, 'p_dresden.jpg', 'DRESDEN', 'More than 1,100 aircraft · “carpet bombing”', '> 3,900 tonnes', BW);
  T(s, 'BOMBS DROPPED, AS STATED IN THE VIDEO · BARS TO SCALE', { x: 6.45, y: 6.2, w: 6.3, h: 0.2, fontFace: F.semi, fontSize: 7.5, charSpacing: 2, color: DIM }, 'Scale');
  credit(s, 'Photos: Giulio Douhet (public domain) · Guernica, Bundesarchiv Bild 183-H25224, CC BY-SA 3.0 DE · Dresden 1945, Richard Peter / Deutsche Fotothek (licence as listed on Wikimedia Commons).');
  chrome(s, 'bomber', SLIDE_NO.hub3);
  steps(s, [
    { trig: 'auto', fx: 'fadeUp', names: ['Douhet', 'DouhetF'], dur: 700, delay: 900 },
    { trig: 'after', fx: 'fadeRight', names: ['DName', 'DBook', 'DThe'], dur: 600 },
    { trig: 'click', fx: 'fadeUp', names: ['Ph0', 'Ph0F', 'Pl0', 'Fa0', 'Tr0', 'Tr1', 'Scale'], dur: 500 },
    { trig: 'after', fx: 'wipeRight', names: ['Bar0'], dur: 400 },
    { trig: 'with', fx: 'fadeUp', names: ['V0'], dur: 400, delay: 200 },
    { trig: 'click', fx: 'fadeUp', names: ['Ph1', 'Ph1F', 'Pl1', 'Fa1'], dur: 500 },
    { trig: 'after', fx: 'wipeRight', names: ['Bar1'], dur: 1800 },
    { trig: 'with', fx: 'fadeUp', names: ['V1'], dur: 500, delay: 1500 },
  ]);
}
{
  const s = newSlide('b29');
  bgImg(s, 'bomber'); trans(s, 'morph', 1400);
  header(s, 'bomber', 'Ten kilometres up', 'one bomb, one aircraft');
  const c = CH.bomber;
  const AX = 1.25, YT = 2.75, YG = 6.35;
  line(s, AX, YT, AX, YG, { color: c.b, width: 1.25 }, 'Alt'); glow(s, 'Alt', c.b, 4, 50);
  [[10, YT], [5, (YT + YG) / 2], [0, YG]].forEach(([v, y], i) => {
    line(s, AX - 0.08, y, AX, y, { color: c.b, width: 1 }, 'AltT' + i);
    T(s, v + ' km', { x: AX - 0.75, y: y - 0.1, w: 0.62, h: 0.2, fontFace: F.semi, fontSize: 8.5, color: MUTE, align: 'right' }, 'AltL' + i);
  });
  line(s, 0.6, YG, 3.1, YG, { color: c.b, width: 1.5 }, 'Ground');
  T(s, '> 10 KM', { x: AX - 0.7, y: YT - 0.42, w: 1.2, h: 0.3, fontFace: F.head, bold: true, fontSize: 13, color: c.b }, 'Above');
  shp(s, pres.ShapeType.ellipse, { x: AX + 0.42, y: YT + 0.12, w: 0.13, h: 0.3, fill: { color: 'FFFFFF' } }, 'Bomb'); glow(s, 'Bomb', c.b, 8, 80);
  T(s, 'ONE BOMB\n~4.5 TONNES', { x: AX + 0.72, y: YT + 0.1, w: 1.5, h: 0.5, fontFace: F.semi, fontSize: 9.5, bold: true, charSpacing: 2, color: INK }, 'BombL');
  photo(s, 'p_hiroshima.jpg', 3.35, 2.25, 2.3, 2.7, c.a, 'Hiro', { altText: 'Hiroshima, 1945' });
  T(s, 'HIROSHIMA', { x: 3.35, y: 5.05, w: 2.3, h: 0.25, fontFace: F.semi, fontSize: 10, bold: true, charSpacing: 3, color: INK }, 'HiroL');
  T(s, 'From ten kilometres up, a city is just a shape on a map.', { x: 3.35, y: 5.4, w: 2.9, h: 0.9, fontFace: F.script, fontSize: 14, color: c.b }, 'Shape');
  // B-29 plan view, to scale (43 m span, 30 m length): too big for the slide, it runs off the edge
  const k = 7.9 / 43, bx = 10.55, by = 1.45;
  const half = [[0, 0], [0.9, 0.6], [1.45, 2.0], [1.5, 9.0], [21.5, 11.2], [21.5, 13.0], [1.5, 15.0], [1.3, 24.5], [6.6, 26.2], [6.6, 27.8], [0.9, 28.6], [0.25, 30], [0, 30]];
  const pts = [...half.map(([x, y]) => [bx + x * k, by + y * k]), ...half.slice().reverse().map(([x, y]) => [bx - x * k, by + y * k])];
  poly(s, pts, { fill: { color: c.b, transparency: 88 }, line: { color: '9BD7DA', width: 1.5 } }, 'Plan'); glow(s, 'Plan', c.b, 8, 55);
  line(s, bx, by - 0.12, bx, by + 30 * k + 0.12, { color: MUTE, width: 0.5, dashType: 'dash' }, 'CL');
  [-15.5, -8.5, 8.5, 15.5].forEach((x, i) => oval(s, { x: bx + x * k - 0.1, y: by + 9.6 * k, w: 0.2, h: 0.5, line: { color: '9BD7DA', width: 0.75 } }, 'Eng' + i));
  line(s, bx - 21.5 * k, by + 19.5 * k, bx + 21.5 * k, by + 19.5 * k, { color: '76DFA5', width: 1.25, beginArrowType: 'triangle', endArrowType: 'triangle' }, 'DimSpan');
  T(s, '≈ 43 m', { x: 11.15, y: by + 19.5 * k - 0.42, w: 1.2, h: 0.35, fontFace: F.head, bold: true, fontSize: 16, color: '76DFA5' }, 'DimSpanL');
  line(s, 6.4, by, 6.4, by + 30 * k, { color: '76DFA5', width: 1.25, beginArrowType: 'triangle', endArrowType: 'triangle' }, 'DimLen');
  T(s, '≈ 30 m', { x: 6.5, y: by + 0.55, w: 0.9, h: 0.35, fontFace: F.head, bold: true, fontSize: 16, color: '76DFA5' }, 'DimLenL');
  T(s, 'B-29 · PLAN VIEW, APPROX. TO SCALE', { x: 6.5, y: 6.62, w: 5.5, h: 0.2, fontFace: F.semi, fontSize: 7.5, charSpacing: 2, color: DIM }, 'PlanCap');
  card(s, 6.6, 5.45, 2.55, 1.05, c.a, 'MCard', 30);
  T(s, 'The bomb: the Manhattan Project. The aircraft: B-29s specially modified to carry it.', { x: 6.75, y: 5.55, w: 2.3, h: 0.85, fontFace: F.body, fontSize: 11, color: INK }, 'Manh');
  credit(s, 'Photo: Hiroshima, 1945, US government (public domain). B-29 drawing made for this deck to its real size (≈ 30 × 43 m).', 6.84);
  chrome(s, 'bomber', SLIDE_NO.hub3);
  steps(s, [
    { trig: 'auto', fx: 'wipeUp', names: ['Alt'], dur: 800, delay: 300 },
    { trig: 'with', fx: 'fade', names: ['AltT0', 'AltT1', 'AltT2', 'AltL0', 'AltL1', 'AltL2', 'Ground', 'Above'], dur: 500, delay: 500 },
    { trig: 'after', fx: 'fade', names: ['Bomb', 'BombL'], dur: 300, delay: 400 },
    { trig: 'after', fx: { path: [[0, 3.35]] }, names: ['Bomb'], dur: 2200, delay: 200 },
    { trig: 'with', fx: 'fade', names: ['Hiro', 'HiroF', 'HiroL'], dur: 900, delay: 1400 },
    { trig: 'click', fx: 'wipeDown', names: ['Plan'], dur: 1300 },
    { trig: 'with', fx: 'fade', names: ['CL', 'Eng0', 'Eng1', 'Eng2', 'Eng3', 'PlanCap'], dur: 600, delay: 600 },
    { trig: 'after', fx: 'wipeRight', names: ['DimSpan'], dur: 600 },
    { trig: 'with', fx: 'fade', names: ['DimSpanL'], dur: 400, delay: 300 },
    { trig: 'after', fx: 'wipeDown', names: ['DimLen'], dur: 600 },
    { trig: 'with', fx: 'fade', names: ['DimLenL'], dur: 400, delay: 300 },
    { trig: 'after', fx: 'fadeUp', names: ['MCard', 'Manh'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Shape'], dur: 800, delay: 600 },
  ]);
}

// =====================================================================
// RADAR
// =====================================================================
hub(3);
{
  const s = newSlide('radar');
  bgImg(s, 'radar', '!!z_radar'); zoomTarget(s, 'radar');
  header(s, 'radar', 'The sky becomes a screen', 'distance: beyond sight');
  const c = CH.radar;
  const cx = 2.75, cy = 4.15;
  [1.85, 1.45, 1.05].forEach((r, i) => { oval(s, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, line: { color: i ? c.b : c.a, width: i ? 1 : 2.5, transparency: i ? 40 : 0 } }, 'Ring' + i); glow(s, 'Ring' + i, c.a, i ? 4 : 10, 60); });
  T(s, '102', { x: cx - 1.4, y: cy - 0.72, w: 2.8, h: 1.0, fontFace: F.black, fontSize: 60, color: INK, align: 'center' }, 'Num');
  grad(s, 'Num', 'ACEBC8', c.a);
  T(s, 'ISRAELI AIRCRAFT\nLOST · OCTOBER 1973', { x: cx - 0.95, y: cy + 0.3, w: 1.9, h: 0.45, fontFace: F.semi, fontSize: 7, charSpacing: 1, bold: true, color: INK, align: 'center' }, 'NumL');
  T(s, 'Almost all shot down from the ground, according to a Times of Israel report shown in the video.', { x: M, y: 6.15, w: 4.4, h: 0.5, fontFace: F.body, fontSize: 9.5, color: MUTE }, 'NumS');
  // radar diagram
  const dx = 7.2, dy = 5.55;
  shp(s, pres.ShapeType.pie, { x: dx - 0.42, y: dy - 0.42, w: 0.84, h: 0.84, angleRange: [180, 0], fill: { color: c.a }, rotate: 35 }, 'Dish'); glow(s, 'Dish', c.a, 8, 60);
  line(s, dx, dy, dx, dy + 0.55, { color: c.a, width: 2 }, 'Stem');
  T(s, 'RADAR', { x: dx - 0.6, y: dy + 0.6, w: 1.2, h: 0.2, fontFace: F.semi, fontSize: 8, charSpacing: 2, color: MUTE, align: 'center' }, 'DishL');
  const ang = 52, rad = (a) => a * Math.PI / 180;
  const tx = dx + 4.9 * Math.sin(rad(ang)), ty = dy - 4.9 * Math.cos(rad(ang));
  [0.9, 1.6, 2.3, 3.0].forEach((r, i) => { arc(s, dx, dy, r, 0.05, ang - 22, 44, { fill: { color: c.a } }, 'Wv' + i); glow(s, 'Wv' + i, c.a, 6, 70); });
  jet(s, tx, ty, 0.95, 'up', { fill: { color: 'FFFFFF' }, rotate: ang + 180 }, 'Plane'); glow(s, 'Plane', c.a, 8, 60);
  [0.55, 0.95].forEach((r, i) => { arc(s, tx, ty, r, 0.05, ang + 180 - 20, 40, { fill: { color: c.b } }, 'Ec' + i); glow(s, 'Ec' + i, c.b, 6, 70); });
  const mx = dx + 1.35, my = dy + 0.45;
  rect(s, { x: mx - 0.3, y: my - 0.08, w: 0.6, h: 0.2, fill: { color: LINE }, line: { color: c.a, width: 1 } }, 'Launcher');
  line(s, mx, my - 0.1, tx - 0.15, ty + 0.3, { color: '76DFA5', width: 1.5, dashType: 'dash' }, 'MPath'); glow(s, 'MPath', '00B477', 5, 70);
  T(s, 'MISSILE', { x: mx - 0.6, y: my + 0.17, w: 1.2, h: 0.2, fontFace: F.semi, fontSize: 8, charSpacing: 2, color: MUTE, align: 'center' }, 'ML');
  T(s, '1 · THE RADAR SENDS A WAVE', { x: 5.2, y: 3.25, w: 2.9, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 2, bold: true, color: c.a }, 'L1');
  T(s, '2 · IT BOUNCES BACK', { x: tx - 2.85, y: ty - 0.6, w: 2.2, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 2, bold: true, color: c.b, align: 'right' }, 'L2');
  T(s, '3 · THE ECHO GUIDES THE MISSILE', { x: 9.75, y: 4.95, w: 3.1, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 2, bold: true, color: '76DFA5' }, 'L3');
  T(s, 'A cheap missile, an expensive aircraft and its pilot. The fight moves from the sky to screens.', { x: 6.9, y: 6.35, w: 5.85, h: 0.4, fontFace: F.body, italic: true, fontSize: 12, color: INK }, 'Moral');
  chrome(s, 'radar', SLIDE_NO.hub4);
  steps(s, [
    { trig: 'auto', fx: 'zoom', names: ['Ring2'], dur: 500, delay: 900 },
    { trig: 'after', fx: 'zoom', names: ['Ring1'], dur: 500 },
    { trig: 'after', fx: 'zoom', names: ['Ring0'], dur: 500 },
    { trig: 'with', fx: 'zoom', names: ['Num'], dur: 700, delay: 100 },
    { trig: 'after', fx: 'fade', names: ['NumL', 'NumS'], dur: 500 },
    { trig: 'with', fx: 'fade', names: ['Dish', 'Stem', 'DishL', 'Plane', 'Launcher', 'ML'], dur: 600, delay: 300 },
    { trig: 'click', fx: 'zoom', names: ['Wv0'], dur: 350, snd: 'ping.wav' },
    { trig: 'after', fx: 'zoom', names: ['Wv1'], dur: 350 },
    { trig: 'after', fx: 'zoom', names: ['Wv2'], dur: 350 },
    { trig: 'after', fx: 'zoom', names: ['Wv3'], dur: 350 },
    { trig: 'with', fx: 'fade', names: ['L1'], dur: 400 },
    { trig: 'click', fx: 'zoom', names: ['Ec0'], dur: 300 },
    { trig: 'after', fx: 'zoom', names: ['Ec1'], dur: 300 },
    { trig: 'with', fx: 'fade', names: ['L2'], dur: 400 },
    { trig: 'click', fx: 'wipeUp', names: ['MPath'], dur: 1100 },
    { trig: 'with', fx: 'fade', names: ['L3'], dur: 400, delay: 500 },
    { trig: 'after', fx: 'fadeUp', names: ['Moral'], dur: 600, delay: 500 },
  ]);
}
// split wheel (example's two-part circle)
{
  const s = newSlide('ninja');
  bgImg(s, 'radar'); trans(s, 'morph', 1400);
  header(s, 'radar', 'Dogfights became rare', 'a modern Maverick hardly ever fights a duel');
  const c = CH.radar;
  const cx = W / 2, cy = 4.2, D = 3.8;
  img(s, 'wheel_L.png', { x: cx - D / 2, y: cy - D / 2, w: D, h: D, altText: '' }, 'HalfL');
  img(s, 'wheel_R.png', { x: cx - D / 2, y: cy - D / 2, w: D, h: D, altText: '' }, 'HalfR');
  img(s, 'gear.png', { x: cx - 0.95, y: cy - 0.95, w: 1.9, h: 1.9, altText: '' }, 'Gear');
  T(s, '01\nSAMURAI', { x: cx - 1.8, y: cy - 0.3, w: 0.85, h: 0.6, fontFace: F.head, bold: true, fontSize: 9, color: INK, align: 'center' }, 'HL');
  T(s, '02\nNINJA', { x: cx + 0.95, y: cy - 0.3, w: 0.85, h: 0.6, fontFace: F.head, bold: true, fontSize: 9, color: INK, align: 'center' }, 'HR');
  shp(s, pres.ShapeType.rightArrow, { x: cx + 1.55, y: cy - 2.05, w: 0.75, h: 0.5, fill: { color: '797979' }, rotate: -30 }, 'ArR');
  shp(s, pres.ShapeType.rightArrow, { x: cx - 2.3, y: cy + 1.55, w: 0.75, h: 0.5, fill: { color: '797979' }, rotate: 150 }, 'ArL');
  T(s, '⚔', { x: 1.35, y: 2.65, w: 1.2, h: 0.7, fontFace: 'Segoe UI Symbol', fontSize: 34, color: '59BDC2', align: 'center' }, 'IcL');
  T(s, 'The age of the samurai', { x: 0.6, y: 3.4, w: 3.9, h: 0.4, fontFace: F.head, bold: true, fontSize: 18, color: INK }, 'TL');
  grad(s, 'TL', '59BDC2', '089AA2');
  T(s, 'Face the enemy, sword to sword. Like the knights of the sky.', { x: 0.6, y: 3.85, w: 3.7, h: 0.8, fontFace: F.body, fontSize: 12, color: MUTE }, 'BL');
  T(s, '◐', { x: 10.25, y: 2.65, w: 1.2, h: 0.7, fontFace: 'Segoe UI Symbol', fontSize: 34, color: '00B477', align: 'center' }, 'IcR');
  T(s, 'The age of the ninja', { x: 9.0, y: 3.4, w: 3.73, h: 0.4, fontFace: F.head, bold: true, fontSize: 18, color: INK, align: 'right' }, 'TR');
  grad(s, 'TR', '089AA2', '00B477');
  T(s, 'The winner is the one who sneaks in without being seen.', { x: 9.03, y: 3.85, w: 3.7, h: 0.8, fontFace: F.body, fontSize: 12, color: MUTE, align: 'right' }, 'BR');
  T(s, '“The age of the samurai ended; the age of the ninja began.” · the documentary’s words', { x: 2.5, y: 6.55, w: 8.33, h: 0.22, fontFace: F.body, italic: true, fontSize: 9.5, color: DIM, align: 'center' }, 'Cite');
  chrome(s, 'radar', SLIDE_NO.hub4);
  steps(s, [
    { trig: 'auto', fx: { fly: [-6.5, 0], rot: -90 }, names: ['HalfL'], dur: 1100, delay: 900, snd: 'mech.wav' },
    { trig: 'with', fx: 'zoom', names: ['Gear'], dur: 700, delay: 1500 },
    { trig: 'with', fx: 'spinLoop', names: ['Gear'], dur: 9000, delay: 2200 },
    { trig: 'with', fx: 'fade', names: ['HL', 'ArL'], dur: 400, delay: 1900 },
    { trig: 'with', fx: 'fadeRight', names: ['IcL', 'TL', 'BL'], dur: 600, delay: 2000 },
    { trig: 'click', fx: { fly: [6.5, 0], rot: 90 }, names: ['HalfR'], dur: 1100, snd: 'mech.wav' },
    { trig: 'with', fx: 'fade', names: ['HR', 'ArR'], dur: 400, delay: 1000 },
    { trig: 'with', fx: 'fadeUp', names: ['IcR', 'TR', 'BR'], dur: 600, delay: 1000 },
    { trig: 'with', fx: 'fade', names: ['Cite'], dur: 600, delay: 1600 },
  ]);
}

// =====================================================================
// THE GHOST
// =====================================================================
hub(4);
{
  const s = newSlide('ghost');
  bgImg(s, 'ghost', '!!z_ghost'); zoomTarget(s, 'ghost');
  header(s, 'ghost', 'How to hide a building', 'distance: invisible');
  const c = CH.ghost;
  T(s, 'As big as a building, full of missiles, with an engine hot enough to melt its own body.', { x: M, y: 2.15, w: 5.3, h: 0.6, fontFace: F.body, fontSize: 12.5, color: INK }, 'Lead');
  const rows = [['The idea', 'Soviet scientist Pyotr Ufimtsev studies how radar waves scatter from edges, and publishes it openly. Lockheed reads it.'],
    ['The test', 'A model made of flat facets, on a pole in front of a radar. The radar sees nothing.'],
    ['The F-117 Nighthawk', 'Slower than sound. In the Gulf War it goes in first and destroys Iraq’s air defences, so the bombers can follow.']];
  rows.forEach(([h, t], i) => {
    const y = 3.0 + i * 1.18;
    icon(s, M, y, 0.55, String(i + 1), c.a, 'Ic' + i);
    T(s, h, { x: 1.35, y: y - 0.03, w: 4.5, h: 0.3, fontFace: F.head, bold: true, fontSize: 13.5, color: INK }, 'Rh' + i);
    T(s, t, { x: 1.35, y: y + 0.27, w: 4.55, h: 0.75, fontFace: F.body, fontSize: 10.5, color: MUTE }, 'Rt' + i);
  });
  img(s, 'platform_ghost.png', { x: 6.4, y: 3.05, w: 6.2, h: 3.875, altText: '' }, 'Plat');
  // 1: an edge scatters the wave
  const ex = 8.0, ey = 3.9;
  poly(s, [[ex, ey - 0.55], [ex + 0.9, ey], [ex, ey + 0.55]], { fill: { color: 'ACEBC8', transparency: 15 } }, 'Edge');
  line(s, ex - 1.4, ey, ex - 0.05, ey, { color: c.a, width: 2, endArrowType: 'triangle' }, 'In'); glow(s, 'In', c.a, 5, 70);
  [[-1.1, -0.8], [-1.0, 0.9], [-0.2, -1.0], [-0.3, 1.05], [-1.25, 0.15]].forEach(([vx, vy], i) => line(s, ex - 0.02, ey, ex + vx, ey + vy, { color: 'FFFFFF', width: 1, dashType: 'dash', endArrowType: 'triangle' }, 'Sc' + i));
  T(s, 'EDGES SCATTER THE WAVE', { x: ex - 1.5, y: ey + 1.05, w: 3, h: 0.2, fontFace: F.semi, fontSize: 8, charSpacing: 2, color: c.a, align: 'center' }, 'EdgeL');
  // 2: faceted model on a pole
  const fx = 10.55, fy = 3.65;
  line(s, fx, fy + 0.35, fx, 4.65, { color: 'BFBFBF', width: 2 }, 'Pole');
  poly(s, [[fx - 0.9, fy + 0.35], [fx, fy - 0.45], [fx + 0.9, fy + 0.35]], { fill: { color: 'BFBFBF' } }, 'Fa1');
  poly(s, [[fx, fy - 0.45], [fx + 0.9, fy + 0.35], [fx + 0.25, fy + 0.35]], { fill: { color: '3F3F3F' } }, 'Fa2');
  poly(s, [[fx - 0.9, fy + 0.35], [fx, fy - 0.45], [fx - 0.3, fy + 0.35]], { fill: { color: 'D9D9D9' } }, 'Fa3');
  line(s, fx + 2.0, fy - 0.05, fx + 1.0, fy - 0.05, { color: c.a, width: 2, endArrowType: 'triangle' }, 'In2');
  line(s, fx + 0.5, fy - 0.15, fx + 0.9, fy - 1.0, { color: 'FFFFFF', width: 1, dashType: 'dash', endArrowType: 'triangle' }, 'Out2');
  T(s, 'RETURN: NOTHING', { x: fx - 0.2, y: 4.75, w: 2.4, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 3, bold: true, color: '76DFA5', align: 'center' }, 'NoRet');
  tglow(s, 'NoRet', '00B477', 6, 60);
  // 3: the F-117, in a floating frame that breaks the platform
  photo(s, 'p_f117.jpg', 8.05, 1.65, 3.1, 2.05, c.b, 'F117', { altText: 'F-117 Nighthawk' });
  T(s, 'F-117 NIGHTHAWK', { x: 8.05, y: 3.75, w: 3.1, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 3, bold: true, color: INK, align: 'center' }, 'F117L');
  credit(s, 'Photo: F-117 Nighthawk, US Air Force (public domain). Diagrams are illustrative.');
  chrome(s, 'ghost', SLIDE_NO.hub5);
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Lead'], dur: 600, delay: 900 },
    { trig: 'with', fx: { fly: [0, 1.2] }, names: ['Plat'], dur: 900, delay: 1000 },
    { trig: 'click', fx: 'fadeRight', names: ['Ic0', 'Ic0G', 'Rh0', 'Rt0'], dur: 500 },
    { trig: 'with', fx: 'zoom', names: ['Edge'], dur: 400 },
    { trig: 'after', fx: 'wipeRight', names: ['In'], dur: 500 },
    { trig: 'after', fx: 'zoom', names: ['Sc0', 'Sc1', 'Sc2', 'Sc3', 'Sc4'], dur: 400 },
    { trig: 'with', fx: 'fade', names: ['EdgeL'], dur: 400 },
    { trig: 'click', fx: 'fadeRight', names: ['Ic1', 'Ic1G', 'Rh1', 'Rt1'], dur: 500 },
    { trig: 'with', fx: 'wipeUp', names: ['Pole'], dur: 400 },
    { trig: 'after', fx: { fly: [0, -1.6] }, names: ['Fa1', 'Fa2', 'Fa3'], dur: 700 },
    { trig: 'after', fx: 'wipeLeft', names: ['In2'], dur: 400 },
    { trig: 'after', fx: 'wipeUp', names: ['Out2'], dur: 300 },
    { trig: 'with', fx: 'zoom', names: ['NoRet'], dur: 400, delay: 300 },
    { trig: 'click', fx: 'fadeRight', names: ['Ic2', 'Ic2G', 'Rh2', 'Rt2'], dur: 500 },
    { trig: 'with', fx: { fly: [0, -1.0] }, names: ['F117', 'F117F', 'F117L'], dur: 800 },
  ]);
}
{
  const s = newSlide('geometry');
  bgImg(s, 'ghost'); trans(s, 'morph', 1400);
  header(s, 'ghost', 'Two tails, tilted outwards', 'look at it from the front');
  const c = CH.ghost;
  const fw = 7.4, fh = fw * arOf('r_front.png');
  img(s, 'r_front.png', { x: (W - fw) / 2 + 0.9, y: 1.75, w: fw, h: fh, altText: 'F-35 seen from the front, 3D render' }, '!!front');
  T(s, 'F-35, SEEN FROM THE FRONT', { x: 4.6, y: 1.5, w: 6, h: 0.2, fontFace: F.semi, fontSize: 8, charSpacing: 2, color: DIM, align: 'center' }, 'FrontL');
  const cardA = [M, 4.6, 5.75, 1.95], cardB = [6.98, 4.6, 5.75, 1.95];
  card(s, ...cardA, '76DFA5', 'CA', 25); card(s, ...cardB, c.a, 'CB', 30);
  T(s, 'PASSENGER JET', { x: cardA[0] + 0.25, y: 4.75, w: 3, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 3, bold: true, color: '76DFA5' }, 'CAh');
  T(s, 'F-35', { x: cardB[0] + 0.25, y: 4.75, w: 3, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 3, bold: true, color: c.a }, 'CBh');
  // A: one straight tail, wave comes straight back
  const ax = cardA[0] + 1.6, gy = 6.25;
  line(s, ax - 0.9, gy, ax + 0.9, gy, { color: MUTE, width: 2 }, 'Ag');
  line(s, ax, gy, ax, gy - 1.0, { color: 'FFFFFF', width: 3 }, 'At');
  line(s, ax + 2.3, gy - 0.55, ax + 0.1, gy - 0.55, { color: '76DFA5', width: 1.5, endArrowType: 'triangle' }, 'Ain');
  line(s, ax + 0.1, gy - 0.4, ax + 2.3, gy - 0.4, { color: '76DFA5', width: 1.5, dashType: 'dash', endArrowType: 'triangle' }, 'Aout');
  T(s, 'one straight tail: the wave comes straight back to the radar', { x: cardA[0] + 3.2, y: 5.3, w: 2.4, h: 0.9, fontFace: F.body, fontSize: 10.5, color: MUTE }, 'At2');
  // B: two tilted tails, the wave glances away
  const bx = cardB[0] + 1.6;
  line(s, bx - 0.9, gy, bx + 0.9, gy, { color: MUTE, width: 2 }, 'Bg');
  line(s, bx - 0.35, gy, bx - 0.7, gy - 0.95, { color: 'FFFFFF', width: 3 }, 'Bt1');
  line(s, bx + 0.35, gy, bx + 0.7, gy - 0.95, { color: 'FFFFFF', width: 3 }, 'Bt2');
  line(s, bx + 2.3, gy - 0.5, bx + 0.6, gy - 0.5, { color: c.a, width: 1.5, endArrowType: 'triangle' }, 'Bin'); glow(s, 'Bin', c.a, 4, 60);
  line(s, bx + 0.6, gy - 0.55, bx + 1.3, gy - 1.35, { color: c.a, width: 1.5, dashType: 'dash', endArrowType: 'triangle' }, 'Bout');
  T(s, 'two tails, tilted outwards: the wave glances away', { x: cardB[0] + 3.2, y: 5.3, w: 2.4, h: 0.9, fontFace: F.body, fontSize: 10.5, color: MUTE }, 'Bt3');
  credit(s, 'F-35 renders from the CC BY-SA 3D model by shangus930. Tail diagrams are simplified illustrations of the documentary’s explanation.');
  chrome(s, 'ghost', SLIDE_NO.hub5);
  steps(s, [
    { trig: 'click', fx: 'fadeUp', names: ['CA', 'CAh', 'Ag', 'At', 'At2'], dur: 500 },
    { trig: 'after', fx: 'wipeLeft', names: ['Ain'], dur: 500 },
    { trig: 'after', fx: 'wipeRight', names: ['Aout'], dur: 500 },
    { trig: 'after', fx: 'fadeUp', names: ['CB', 'CBh', 'Bg', 'Bt1', 'Bt2', 'Bt3'], dur: 500, delay: 300 },
    { trig: 'after', fx: 'wipeLeft', names: ['Bin'], dur: 500 },
    { trig: 'after', fx: 'wipeUp', names: ['Bout'], dur: 500 },
  ]);
}

// ---- progressive 3D assembly: one aircraft, ten parts, three Morph states ----
const FX = 4.25, FY = 1.25, FW = 8.6, SC = FW / XP.frame[0];
const EXP = { nose: [1.25, 0.75], cockpit: [0.45, -1.15], body: [0, 0], wingL: [-0.55, 1.0], wingR: [1.0, -0.6], stabL: [-0.85, 0.45], stabR: [-0.55, -0.7], tailL: [-0.9, -0.5], tailR: [-0.15, -0.45], nozzle: [-1.15, -0.35] };
function parts(s, exploded, alt) {
  XP.order.forEach((k, i) => {
    const [x0, y0, x1, y1] = XP.parts[k];
    const [ox, oy] = exploded ? EXP[k] : [0, 0];
    img(s, `x_${k}.png`, { x: FX + x0 * SC + ox, y: FY + y0 * SC + oy, w: (x1 - x0) * SC, h: (y1 - y0) * SC, altText: i === 0 ? alt : '' }, '!!p_' + k);
  });
}
const partCtr = (k, exploded) => { const [x0, y0, x1, y1] = XP.parts[k]; const [ox, oy] = exploded ? EXP[k] : [0, 0]; return [FX + (x0 + x1) / 2 * SC + ox, FY + (y0 + y1) / 2 * SC + oy]; };
{
  const s = newSlide('asm_a');
  bgImg(s, 'ghost'); trans(s, 'morph', 1500);
  header(s, 'ghost', 'Now the edges', 'one aircraft, ten parts');
  img(s, 'platform_ghost.png', { x: 5.0, y: 3.7, w: 6.6, h: 4.125, altText: '' }, '!!plat');
  parts(s, false, 'F-35, 3D render, assembled');
  const items = ['Cockpit', 'Panels', 'Exhaust', 'Weapon-bay doors'];
  items.forEach((t, i) => { T(s, [{ text: '⟋⟍⟋  ', options: { color: CH.ghost.a } }, { text: t, options: { color: INK } }], { x: M, y: 2.35 + i * 0.62, w: 3.6, h: 0.4, fontFace: F.head, bold: true, fontSize: 17 }, 'It' + i); });
  chrome(s, 'ghost', SLIDE_NO.hub5);
  steps(s, items.map((_, i) => ({ trig: i ? 'after' : 'auto', fx: 'fadeRight', names: ['It' + i], dur: 400, delay: i ? 150 : 1200 })));
}
{
  const s = newSlide('asm_b');
  bgImg(s, 'ghost'); trans(s, 'morph', 2000, 'mech.wav');
  header(s, 'ghost', 'Broken lines everywhere', '“like a gaming PC”, jokes the documentary');
  img(s, 'platform_ghost.png', { x: 5.0, y: 4.3, w: 6.6, h: 4.125, altText: '' }, '!!plat');
  parts(s, true, 'F-35, 3D render, exploded view');
  const c = CH.ghost;
  const call = (k, label, lx, ly, name) => {
    const [px, py] = partCtr(k, true);
    line(s, px, py, lx, ly + 0.11, { color: c.a, width: 1 }, name + 'Ln');
    oval(s, { x: px - 0.06, y: py - 0.06, w: 0.12, h: 0.12, fill: { color: 'FFFFFF' } }, name + 'Dt'); glow(s, name + 'Dt', c.a, 6, 80);
    T(s, label, { x: lx + (lx > px ? 0.05 : -2.25), y: ly, w: 2.2, h: 0.22, fontFace: F.semi, fontSize: 8.5, charSpacing: 2, bold: true, color: INK, align: lx > px ? 'left' : 'right' }, name);
  };
  call('cockpit', 'COCKPIT EDGES', 11.6, 3.0, 'K1');
  call('wingR', 'ZIGZAG PANEL LINES', 10.95, 2.0, 'K2');
  call('nozzle', 'EXHAUST', 4.6, 2.85, 'K3');
  call('body', 'WEAPON-BAY DOORS', 10.95, 5.2, 'K4');
  call('tailL', 'TWO TILTED TAILS', 4.6, 2.45, 'K5');
  T(s, 'Each broken line helps send radar waves away from the receiver.', { x: M, y: 5.55, w: 3.6, h: 0.9, fontFace: F.body, fontSize: 12.5, color: MUTE }, 'Why');
  chrome(s, 'ghost', SLIDE_NO.hub5);
  const ks = ['K1', 'K2', 'K3', 'K4', 'K5'];
  steps(s, ks.map((k, i) => ({ trig: i ? 'with' : 'auto', fx: 'fade', names: [k + 'Ln', k + 'Dt', k], dur: 400, delay: 300 + i * 250 })));
  steps(s, [{ trig: 'after', fx: 'fadeUp', names: ['Why'], dur: 500, delay: 300 }]);
}
{
  const s = newSlide('asm_c');
  bgImg(s, 'ghost'); trans(s, 'morph', 2000, 'mech.wav');
  header(s, 'ghost', 'A coating that drinks radar', 'radar-absorbing material');
  const c = CH.ghost;
  img(s, 'platform_ghost.png', { x: 5.0, y: 3.7, w: 6.6, h: 4.125, altText: '' }, '!!plat');
  parts(s, false, 'F-35, 3D render, reassembled');
  const [x0, y0, x1, y1] = [128, 80, 1632, 1040];
  img(s, 'r_iso_ram.png', { x: FX + x0 * SC, y: FY + y0 * SC, w: (x1 - x0) * SC, h: (y1 - y0) * SC, altText: '' }, 'Ram');
  [0, 1, 2].forEach(i => { line(s, M + 0.2, 2.6 + i * 0.32, 3.9, 2.6 + i * 0.32, { color: c.a, width: 2.5 - i * 0.6, endArrowType: 'triangle', transparency: i * 25 }, 'Wi' + i); glow(s, 'Wi' + i, c.a, 5, 60); });
  T(s, 'The surface soaks up part of the radar energy.', { x: M, y: 3.75, w: 3.6, h: 0.8, fontFace: F.body, fontSize: 13, color: INK }, 'Soak');
  T(s, 'SHAPE  +  EDGES  +  COATING', { x: M, y: 4.75, w: 3.6, h: 0.3, fontFace: F.semi, fontSize: 10, charSpacing: 3, bold: true, color: c.a }, 'Sum');
  chrome(s, 'ghost', SLIDE_NO.hub5);
  steps(s, [
    { trig: 'auto', fx: 'wipeRight', names: ['Ram'], dur: 1600, delay: 1200 },
    { trig: 'with', fx: 'wipeRight', names: ['Wi0', 'Wi1', 'Wi2'], dur: 900, delay: 1400 },
    { trig: 'after', fx: 'fadeUp', names: ['Soak'], dur: 500 },
    { trig: 'after', fx: 'fadeUp', names: ['Sum'], dur: 500, delay: 300 },
  ]);
}
// RCS: living data, concentric rings; the jet shrinks to a golf ball
{
  const s = newSlide('rcs');
  bgImg(s, 'ghost'); trans(s, 'morph', 1800);
  header(s, 'ghost', 'A golf ball on radar', 'radar cross-section');
  const c = CH.ghost;
  T(s, 'How big an object looks to a radar, not how big it really is.', { x: M, y: 2.15, w: 4.6, h: 0.6, fontFace: F.body, fontSize: 12.5, color: INK }, 'Def');
  const jw = 2.6, jh = jw * arOf('r_iso.png');
  img(s, 'r_iso.png', { x: M + 0.2, y: 3.05, w: jw, h: jh, altText: 'F-35, 3D render' }, '!!iso');
  T(s, '≈ 15 M LONG', { x: M + 0.2, y: 3.05 + jh + 0.05, w: jw, h: 0.2, fontFace: F.semi, fontSize: 8, charSpacing: 2, color: DIM, align: 'center' }, 'Len');
  T(s, 'To a radar: a small bird.\nWould you start a war over a bird?', { x: M, y: 5.25, w: 4.6, h: 0.8, fontFace: F.head, bold: true, fontSize: 14, color: INK }, 'Bird');
  const cx = 8.95, cy = 4.15;
  const ring = (r, col, nm, lab, val, ly) => {
    oval(s, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { color: col, transparency: 88 }, line: { color: col, width: 1.75 } }, nm); glow(s, nm, col, 8, 55);
    T(s, [{ text: lab + '  ', options: { bold: true, color: INK } }, { text: val, options: { color: col } }], { x: cx + 0.12, y: ly, w: (lab.length + val.length + 2) * 0.1 + 0.12, h: 0.26, fill: { color: '0E1314', transparency: 15 }, fontFace: F.semi, fontSize: 10.5, charSpacing: 2 }, nm + 'L');
  };
  ring(2.45, '9BD7DA', 'Su', 'SU-35', '1–3 m²', cy - 2.4);
  ring(1.5, c.a, 'Ra', 'RAFALE', '0.1–1 m²', cy - 1.45);
  oval(s, { x: cx - 0.1, y: cy - 0.1, w: 0.2, h: 0.2, fill: { color: 'FFFFFF' } }, 'F35'); glow(s, 'F35', '00B477', 14, 90);
  T(s, [{ text: 'F-35  ', options: { bold: true, color: INK } }, { text: '0.001–0.005 m²  ·  a golf ball', options: { color: '76DFA5' } }], { x: cx + 0.25, y: cy + 0.12, w: 3.75, h: 0.26, fill: { color: '0E1314', transparency: 15 }, fontFace: F.semi, fontSize: 10.5, charSpacing: 2 }, 'F35L');
  oval(s, { x: cx - 0.95, y: cy + 0.75, w: 0.11, h: 0.11, fill: { color: '9BD7DA' } }, 'F22'); glow(s, 'F22', c.a, 8, 80);
  T(s, [{ text: 'F-22  ', options: { bold: true, color: INK } }, { text: 'a marble', options: { color: c.a } }], { x: cx - 2.12, y: cy + 0.95, w: 1.32, h: 0.26, fill: { color: '0E1314', transparency: 15 }, fontFace: F.semi, fontSize: 10.5, charSpacing: 2, align: 'right' }, 'F22L');
  T(s, 'Estimates shown in the video (real values are classified). Rings not to scale.', { x: 5.8, y: 6.72, w: 6.93, h: 0.22, fontFace: F.body, fontSize: 7, charSpacing: 0, color: DIM, align: 'right' }, 'Est');
  chrome(s, 'ghost', SLIDE_NO.hub5);
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Def', 'Len', 'Est'], dur: 500, delay: 1200 },
    { trig: 'with', fx: 'zoom', names: ['Su'], dur: 700, delay: 1400, snd: 'ping.wav' },
    { trig: 'with', fx: 'fade', names: ['SuL'], dur: 400, delay: 1900 },
    { trig: 'with', fx: 'zoom', names: ['Ra'], dur: 700, delay: 2300 },
    { trig: 'with', fx: 'fade', names: ['RaL'], dur: 400, delay: 2800 },
    { trig: 'click', fx: 'zoom', names: ['F35'], dur: 500 },
    { trig: 'with', fx: 'pulse', names: ['F35'], dur: 900, delay: 500 },
    { trig: 'with', fx: 'fadeRight', names: ['F35L'], dur: 400, delay: 300 },
    { trig: 'after', fx: 'zoom', names: ['F22'], dur: 400, delay: 300 },
    { trig: 'with', fx: 'fade', names: ['F22L'], dur: 400, delay: 200 },
    { trig: 'after', fx: 'fadeUp', names: ['Bird'], dur: 600, delay: 600 },
  ]);
}

// =====================================================================
// THE GAMER: segmented sensor wheel → helmet display
// =====================================================================
hub(5);
const WC = [9.25, 4.05], WR = 2.3, SEGC = ['00B477', '089AA2', '089AA2', '59BDC2'];
{
  const s = newSlide('helm_a');
  bgImg(s, 'gamer', '!!z_gamer'); zoomTarget(s, 'gamer');
  header(s, 'gamer', 'Why he smiled: the helmet', 'distance: a screen');
  const [cx, cy] = WC;
  oval(s, { x: cx - 1.75, y: cy - 1.75, w: 3.5, h: 3.5, line: { color: '76DFA5', width: 1, dashType: 'dash', transparency: 30 } }, 'Inner');
  oval(s, { x: cx - 2.75, y: cy - 2.75, w: 5.5, h: 5.5, line: { color: LINE, width: 4, dashType: 'sysDot' } }, 'Ticks');
  const th = 2.9, tw = th / arOf('r_top.png');
  img(s, 'r_top.png', { x: cx - tw / 2, y: cy - th / 2, w: tw, h: th, rotate: 180, altText: 'F-35 seen from above, 3D render' }, '!!top');
  const segs = [['APG-81 RADAR', 'Northrop Grumman · tracks air and ground targets, maps the ground'], ['SIX INFRARED SENSORS', 'around the aircraft'], ['CAMERA + LASER', 'under the nose · guides missiles'], ['SOFTWARE', 'everything fused, inside the helmet']];
  const LP = [[11.65, 1.55, 'left'], [11.65, 3.55, 'left'], [11.65, 5.45, 'left'], [5.0, 3.55, 'right']];
  segs.forEach(([h, t], i) => {
    arc(s, cx, cy, WR, 0.36, -40 + i * 90 + 4, 82, { fill: { color: SEGC[i] } }, '!!seg' + i);
    glow(s, '!!seg' + i, SEGC[i], 9, 60);
    const [lx, ly, al] = LP[i];
    T(s, h, { x: al === 'left' ? lx : lx - 1.6, y: ly, w: 1.6, h: 0.42, fontFace: F.semi, fontSize: 9, charSpacing: 2, bold: true, color: SEGC[i], align: al, valign: 'bottom' }, 'Sh' + i);
    T(s, t, { x: al === 'left' ? lx : lx - 1.55, y: ly + 0.45, w: 1.55, h: 0.75, fontFace: F.body, fontSize: 8, color: MUTE, align: al }, 'St' + i);
  });
  // sensor markers (positions approximate)
  oval(s, { x: cx - 0.08, y: cy - th / 2 + 0.1, w: 0.16, h: 0.16, fill: { color: SEGC[0] } }, 'Mr'); glow(s, 'Mr', SEGC[0], 8, 85);
  const ir = [[-0.22, -0.65], [0.22, -0.65], [-0.45, 0.35], [0.45, 0.35], [-0.18, 0.95], [0.18, 0.95]];
  ir.forEach(([x, y], i) => { oval(s, { x: cx + x - 0.06, y: cy + y - 0.06, w: 0.12, h: 0.12, fill: { color: SEGC[1] } }, 'Mi' + i); glow(s, 'Mi' + i, SEGC[1], 7, 85); });
  oval(s, { x: cx - 0.07, y: cy - th / 2 + 0.55, w: 0.14, h: 0.14, fill: { color: SEGC[2] } }, 'Mc'); glow(s, 'Mc', SEGC[2], 7, 85);
  line(s, cx, cy - th / 2 + 0.6, cx + 1.8, cy - th / 2 - 0.2, { color: '76DFA5', width: 1, dashType: 'dash' }, 'Laser');
  T(s, 'Other fighters have sensors like these. Here, they all work together through software, and the result appears inside the pilot’s helmet.', { x: M, y: 2.35, w: 3.85, h: 1.6, fontFace: F.body, fontSize: 13, color: INK }, 'Lead');
  T(s, 'Sensor positions are approximate and for illustration.', { x: M, y: 6.45, w: 4, h: 0.2, fontFace: F.body, fontSize: 7.5, color: DIM }, 'Note');
  chrome(s, 'gamer', SLIDE_NO.hub6);
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Inner', 'Ticks', 'Note'], dur: 600, delay: 1000 },
    { trig: 'with', fx: 'spinLoop', names: ['Ticks'], dur: 24000, delay: 1000 },
    { trig: 'with', fx: 'zoom', names: ['!!top'], dur: 800, delay: 1100 },
  ]);
  const mk = [['Mr'], ir.map((_, i) => 'Mi' + i), ['Mc', 'Laser']];
  [0, 1, 2, 3].forEach(i => steps(s, [
    { trig: 'click', fx: { fly: [0, 0], rot: -120 }, names: ['!!seg' + i], dur: 900, snd: i === 3 ? 'hud.wav' : undefined },
    { trig: 'with', fx: 'fadeRight', names: ['Sh' + i, 'St' + i], dur: 500, delay: 400 },
    ...(i < 3 ? [{ trig: 'with', fx: 'zoom', names: mk[i], dur: 400, delay: 500 }] : [{ trig: 'with', fx: 'fadeUp', names: ['Lead'], dur: 600, delay: 600 }, { trig: 'with', fx: { spin: 360 }, names: ['!!seg0', '!!seg1', '!!seg2', '!!seg3'], dur: 1600, delay: 900 }]),
  ]));
}
{
  const s = newSlide('helm_b');
  bgImg(s, 'gamer'); trans(s, 'morph', 1800, 'hud.wav');
  header(s, 'gamer', 'Inside the helmet', 'he plays a game');
  const cx = 8.75, cy = 4.05;
  cover(s, 'p_helmet.jpg', cx - 1.5, cy - 1.5, 3.0, 3.0, { rounding: true, altText: 'F-35 pilot helmet' }, 'Helmet');
  oval(s, { x: cx - 1.5, y: cy - 1.5, w: 3.0, h: 3.0, line: { color: '76DFA5', width: 2 } }, 'HelmRing'); glow(s, 'HelmRing', '00B477', 12, 60);
  [0, 1, 2, 3].forEach(i => { arc(s, cx, cy, 2.15, 0.07, -40 + i * 90 + 4, 82, { fill: { color: SEGC[i] } }, '!!seg' + i); glow(s, '!!seg' + i, SEGC[i], 8, 70); });
  const th = 0.75, tw = th / arOf('r_top.png');
  img(s, 'r_top.png', { x: cx - tw / 2, y: cy + 1.95, w: tw, h: th, rotate: 180, altText: '' }, '!!top');
  // HUD targets: dots on a screen
  const tg = [[-3.3, -1.5, 'AIR'], [3.0, -1.7, 'AIR'], [-3.0, 1.4, 'GROUND'], [3.2, 1.25, 'GROUND'], [2.2, -2.45, 'AIR']];
  tg.forEach(([x, y, t], i) => {
    shp(s, pres.ShapeType.diamond, { x: cx + x - 0.15, y: cy + y - 0.15, w: 0.3, h: 0.3, line: { color: '76DFA5', width: 2 } }, 'Tg' + i); glow(s, 'Tg' + i, '00B477', 6, 70);
    T(s, t, { x: cx + x + 0.2, y: cy + y - 0.1, w: 1, h: 0.2, fontFace: F.semi, fontSize: 7.5, charSpacing: 2, color: '76DFA5' }, 'TgL' + i);
  });
  line(s, cx - 3.7, cy, cx - 2.4, cy, { color: '76DFA5', width: 1, transparency: 30 }, 'Hz1'); line(s, cx + 2.4, cy, cx + 3.7, cy, { color: '76DFA5', width: 1, transparency: 30 }, 'Hz2');
  T(s, 'He sees targets he cannot see with his own eyes. It is like playing a video game.', { x: M, y: 2.35, w: 3.9, h: 1.2, fontFace: F.body, fontSize: 13.5, color: INK }, 'Lead');
  T(s, '“The eye of God”', { x: M, y: 3.75, w: 4.2, h: 0.7, fontFace: F.script, fontSize: 28, color: '76DFA5' }, 'God');
  tglow(s, 'God', '00B477', 8, 55);
  T(s, 'TARGETS ARE DOTS ON A SCREEN', { x: M, y: 4.65, w: 4, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 3, bold: true, color: MUTE }, 'Dots');
  credit(s, 'Helmet photo: US Marine Corps (public domain). Display elements are illustrative.');
  chrome(s, 'gamer', SLIDE_NO.hub6);
  steps(s, [
    { trig: 'auto', fx: 'zoom', names: ['Helmet', 'HelmRing'], dur: 700, delay: 1300 },
    { trig: 'after', fx: 'fade', names: ['Hz1', 'Hz2'], dur: 300 },
    ...tg.map((_, i) => ({ trig: 'after', fx: 'zoom', names: ['Tg' + i, 'TgL' + i], dur: 250, delay: 80, snd: i === 0 ? 'hud.wav' : undefined })),
    { trig: 'with', fx: 'fadeUp', names: ['Lead'], dur: 600, delay: 200 },
    { trig: 'after', fx: 'zoom', names: ['God'], dur: 700, delay: 600 },
    { trig: 'after', fx: 'fade', names: ['Dots'], dur: 500 },
  ]);
}
{
  const s = newSlide('playmaker');
  bgImg(s, 'gamer'); trans(s, 'morph', 1400);
  header(s, 'gamer', 'The playmaker', 'number 10, like Abou Trika');
  const c = CH.gamer, P = '76DFA5';
  const px = M, py = 2.1, pw = 6.6, ph = 4.25;
  rect(s, { x: px, y: py, w: pw, h: ph, line: { color: '3F3F3F', width: 1.25 } }, 'Pitch');
  line(s, px + pw / 2, py, px + pw / 2, py + ph, { color: '3F3F3F', width: 1 }, 'Mid');
  oval(s, { x: px + pw / 2 - 0.6, y: py + ph / 2 - 0.6, w: 1.2, h: 1.2, line: { color: '3F3F3F', width: 1 } }, 'Circ');
  rect(s, { x: px, y: py + ph / 2 - 1.0, w: 0.9, h: 2.0, line: { color: '3F3F3F', width: 1 } }, 'BoxL');
  rect(s, { x: px + pw - 0.9, y: py + ph / 2 - 1.0, w: 0.9, h: 2.0, line: { color: '3F3F3F', width: 1 } }, 'BoxR');
  const C10 = [px + pw / 2 - 0.4, py + ph / 2];
  const mates = [[1.4, 0.9], [1.6, 3.3], [4.9, 0.7], [5.6, 2.1], [4.7, 3.6]].map(([x, y]) => [px + x, py + y]);
  mates.forEach(([x, y], i) => {
    line(s, C10[0], C10[1], x, y, { color: P, width: 1.25, dashType: 'dash' }, 'Pass' + i); glow(s, 'Pass' + i, c.a, 4, 60);
    oval(s, { x: x - 0.17, y: y - 0.17, w: 0.34, h: 0.34, fill: { color: '1A2123' }, line: { color: 'FFFFFF', width: 1.5 } }, 'Mt' + i);
  });
  jet(s, C10[0], C10[1], 0.75, 'right', { fill: { color: c.a } }, 'J10'); glow(s, 'J10', c.a, 10, 70);
  T(s, '10', { x: C10[0] - 0.3, y: C10[1] + 0.32, w: 0.6, h: 0.3, fontFace: F.black, fontSize: 14, color: INK, align: 'center' }, 'N10');
  T(s, 'THE EYE OF THE ARMY', { x: px, y: py + ph + 0.12, w: pw, h: 0.24, fontFace: F.semi, fontSize: 9.5, charSpacing: 4, bold: true, color: P, align: 'center' }, 'Eye');
  card(s, 7.65, 2.1, 5.08, 1.5, '9BD7DA', 'K1', 25);
  [0.55, 0.38, 0.22].forEach((r, i) => oval(s, { x: 8.3 - r, y: 2.85 - r, w: 2 * r, h: 2 * r, line: { color: '76DFA5', width: 1.25, transparency: i * 25 } }, 'Rr' + i));
  jet(s, 8.3, 2.85, 0.32, 'right', { fill: { color: '9BD7DA' } }, 'F22');
  T(s, 'Older radio data links could give away an aircraft’s position, so stealth fighters like the F-22 had to stay isolated.', { x: 9.05, y: 2.25, w: 3.5, h: 1.2, fontFace: F.body, fontSize: 10.5, color: MUTE }, 'K1t');
  card(s, 7.65, 3.85, 5.08, 1.5, c.a, 'K2', 30);
  jet(s, 8.3, 4.6, 0.32, 'right', { fill: { color: c.a } }, 'F35');
  line(s, 8.55, 4.6, 8.9, 4.6, { color: P, width: 1.25, dashType: 'sysDot' }, 'Link');
  T(s, 'The F-35 uses a data link that is very hard to detect (MADL, named in a US Air Force graphic shown in the video).', { x: 9.05, y: 4.0, w: 3.5, h: 1.2, fontFace: F.body, fontSize: 10.5, color: INK }, 'K2t');
  T(s, 'THE AGE OF THE GAMER', { x: 7.65, y: 5.6, w: 5.08, h: 0.5, fontFace: F.black, fontSize: 24, color: INK }, 'Age');
  grad(s, 'Age', '00B477', '089AA2');
  T(s, 'A relaxed, happy pilot. That was the smile.', { x: 7.67, y: 6.12, w: 5, h: 0.3, fontFace: F.body, italic: true, fontSize: 12, color: MUTE }, 'Smile');
  chrome(s, 'gamer', SLIDE_NO.hub6);
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Pitch', 'Mid', 'Circ', 'BoxL', 'BoxR'], dur: 600, delay: 900 },
    { trig: 'with', fx: 'zoom', names: ['Mt0', 'Mt1', 'Mt2', 'Mt3', 'Mt4'], dur: 400, delay: 1300 },
    { trig: 'with', fx: 'zoom', names: ['J10', 'N10'], dur: 600, delay: 1500 },
    { trig: 'click', fx: 'wipeRight', names: ['Pass0', 'Pass1', 'Pass2', 'Pass3', 'Pass4'], dur: 700 },
    { trig: 'with', fx: 'fadeUp', names: ['Eye'], dur: 500, delay: 500 },
    { trig: 'click', fx: 'fadeUp', names: ['K1', 'Rr0', 'Rr1', 'Rr2', 'F22', 'K1t'], dur: 500 },
    { trig: 'after', fx: 'fadeUp', names: ['K2', 'F35', 'Link', 'K2t'], dur: 500, delay: 500 },
    { trig: 'after', fx: 'zoom', names: ['Age'], dur: 700, delay: 1200 },
    { trig: 'after', fx: 'fade', names: ['Smile'], dur: 500 },
  ]);
}
{
  const s = newSlide('keys');
  bgImg(s, 'gamer'); trans(s, 'morph', 1400);
  header(s, 'gamer', 'Who holds the keys', 'the brain is the software');
  const c = CH.gamer, cw = 3.83, gap = 0.32;
  const X = (i) => M + i * (cw + gap);
  ['THE BRAIN: SOFTWARE', 'THE EXCEPTION', 'THREE VERSIONS'].forEach((t, i) => {
    card(s, X(i), 2.1, cw, 4.45, i === 0 ? c.a : (i === 1 ? '9BD7DA' : '59BDC2'), 'Cd' + i, 25);
    T(s, t, { x: X(i) + 0.25, y: 2.27, w: cw - 0.5, h: 0.22, fontFace: F.semi, fontSize: 9, charSpacing: 3, bold: true, color: i === 0 ? c.a : (i === 1 ? '9BD7DA' : '59BDC2') }, 'Ch' + i);
  });
  // key icon
  const kx = X(0) + 0.35, ky = 2.75;
  oval(s, { x: kx, y: ky, w: 0.75, h: 0.75, line: { color: c.a, width: 5 } }, 'Kring');
  rect(s, { x: kx + 0.75, y: ky + 0.31, w: 1.7, h: 0.13, fill: { color: c.a } }, 'Kbar');
  rect(s, { x: kx + 2.15, y: ky + 0.44, w: 0.12, h: 0.28, fill: { color: c.a } }, 'Kt1');
  rect(s, { x: kx + 2.35, y: ky + 0.44, w: 0.12, h: 0.2, fill: { color: c.a } }, 'Kt2');
  glow(s, 'Kring', c.a, 8, 60); glow(s, 'Kbar', c.a, 8, 60);
  T(s, '“The secret recipe”: like KFC’s, says the documentary.', { x: X(0) + 0.25, y: 3.7, w: cw - 0.5, h: 0.75, fontFace: F.body, italic: true, fontSize: 12.5, color: INK }, 'Recipe');
  rrect(s, { x: X(0) + 0.25, y: 4.55, w: cw - 0.5, h: 0.95, fill: { color: '0E1314' }, line: { color: '3F3F3F', width: 0.75 } }, 'News');
  T(s, 'REUTERS (SHOWN IN THE VIDEO)', { x: X(0) + 0.4, y: 4.6, w: cw - 0.8, h: 0.18, fontFace: F.semi, fontSize: 6.5, charSpacing: 2, color: DIM }, 'NewsK');
  T(s, '“U.S. to withhold F-35 fighter software code”', { x: X(0) + 0.4, y: 4.83, w: cw - 0.8, h: 0.6, fontFace: F.head, bold: true, fontSize: 11.5, color: INK }, 'NewsT');
  T(s, 'Allies stay tied to American databases.', { x: X(0) + 0.25, y: 5.75, w: cw - 0.5, h: 0.5, fontFace: F.body, fontSize: 11, color: MUTE }, 'Allies');
  photo(s, 'p_adir.jpg', X(1) + 0.25, 2.65, cw - 0.5, 1.95, '9BD7DA', 'Adir', { altText: 'F-35I Adir' });
  T(s, 'F-35I “Adir”', { x: X(1) + 0.25, y: 4.75, w: cw - 0.5, h: 0.4, fontFace: F.head, bold: true, fontSize: 17, color: INK }, 'AdirN');
  T(s, 'Israel’s version: Israeli components and changes to the software.', { x: X(1) + 0.25, y: 5.2, w: cw - 0.5, h: 0.7, fontFace: F.body, fontSize: 11, color: MUTE }, 'AdirT');
  T(s, [{ text: 'A  ', options: { color: '3F3F3F' } }, { text: 'B', options: { color: '59BDC2' } }, { text: '  C', options: { color: '3F3F3F' } }], { x: X(2) + 0.25, y: 2.55, w: cw - 0.5, h: 0.75, fontFace: F.black, fontSize: 40 }, 'ABC');
  tglow(s, 'ABC', '59BDC2', 6, 40);
  photo(s, 'p_varb.jpg', X(2) + 0.25, 3.4, cw - 0.5, 1.7, '59BDC2', 'VarB', { altText: 'F-35B' });
  T(s, 'The B: its engine turns downward, so it can take off vertically, like a helicopter, and fly from small ships.', { x: X(2) + 0.25, y: 5.2, w: cw - 0.5, h: 1.0, fontFace: F.body, fontSize: 11, color: MUTE }, 'VarT');
  credit(s, 'Photos: F-35I Adir, Wikimedia Commons, CC BY-SA 4.0 · F-35B, US Marine Corps (public domain).');
  chrome(s, 'gamer', SLIDE_NO.hub6);
  steps(s, [
    { trig: 'auto', fx: 'fadeUp', names: ['Cd0', 'Ch0'], dur: 500, delay: 900 },
    { trig: 'after', fx: 'zoom', names: ['Kring', 'Kbar', 'Kt1', 'Kt2'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Recipe'], dur: 500 },
    { trig: 'click', fx: 'fadeUp', names: ['News', 'NewsK', 'NewsT'], dur: 500 },
    { trig: 'after', fx: 'fade', names: ['Allies'], dur: 500, delay: 400 },
    { trig: 'click', fx: 'fadeUp', names: ['Cd1', 'Ch1', 'Adir', 'AdirF', 'AdirN', 'AdirT'], dur: 600 },
    { trig: 'click', fx: 'fadeUp', names: ['Cd2', 'Ch2', 'ABC', 'VarB', 'VarBF', 'VarT'], dur: 600 },
  ]);
}

// =====================================================================
// THE QUESTION
// =====================================================================
hub(6);
{
  const s = newSlide('distance');
  bgImg(s, 'question', '!!z_question'); zoomTarget(s, 'question');
  const c = CH.question;
  T(s, '06  ·  THE QUESTION', { x: M, y: 0.58, w: 7.6, h: 0.24, fontFace: F.semi, fontSize: 10.5, charSpacing: 4, color: c.b }, 'Kicker');
  T(s, 'USED OVER  YEMEN  ·  SYRIA  ·  IRAN  ·  GAZA', { x: 1.0, y: 1.72, w: 11.33, h: 0.32, fontFace: F.semi, fontSize: 13, charSpacing: 6, color: INK, align: 'center' }, 'Used');
  T(s, 'Gaza, in the documentary’s words: the most advanced jets in the world, over an area with no air defence', { x: 1.0, y: 2.1, w: 11.33, h: 0.36, fontFace: F.light, fontSize: 15, color: 'BFBFBF', align: 'center' }, 'NoAD');
  T(s, 'An evolution of distance: between the one who kills and the one who is killed.', { x: 1.0, y: 2.7, w: 11.33, h: 0.5, fontFace: F.semi, fontSize: 21, color: INK, align: 'center' }, 'Thesis');
  const stops = [['METRES', 'the duel'], ['~10 KM', 'the bomber'], ['BEYOND SIGHT', 'radar'], ['INVISIBLE', 'stealth'], ['A SCREEN', 'the gamer'], ['DOTS', '']];
  const x0 = 1.3, x1 = 12.0, ly = 3.7;
  line(s, x0, ly, x1, ly, { color: '3F3F3F', width: 1 }, 'Axis');
  stops.forEach(([a, b], i) => {
    const x = x0 + i * (x1 - x0) / 5;
    oval(s, { x: x - 0.07, y: ly - 0.07, w: 0.14, h: 0.14, fill: { color: i === 5 ? 'FFFFFF' : '797979' } }, 'Dt' + i);
    T(s, [{ text: a, options: { bold: true, color: INK } }, { text: b ? '\n' + b : '', options: { color: '797979' } }], { x: x - 0.95, y: ly + 0.2, w: 1.9, h: 0.55, fontFace: F.semi, fontSize: 10.5, charSpacing: 2, align: 'center' }, 'Sl' + i);
  });
  jet(s, x0, ly - 0.28, 0.3, 'right', { fill: { color: 'FFFFFF' } }, 'Mk');
  T(s, 'Douhet’s theory is still applied, although international law says civilians must be protected.', { x: 1.0, y: 4.62, w: 11.33, h: 0.3, fontFace: F.body, fontSize: 13, color: 'BFBFBF', align: 'center' }, 'Law');
  T(s, '“The fighter of this era does not see the lives he takes.”', { x: 1.0, y: 4.98, w: 11.33, h: 0.45, fontFace: F.light, italic: true, fontSize: 17, color: INK, align: 'center' }, 'Souls');
  // the finale: alone on its own click, large, with room around it
  line(s, W / 2 - 0.45, 5.72, W / 2 + 0.45, 5.72, { color: '00B477', width: 2 }, 'WarRule');
  T(s, 'Can we still call this a war?', { x: 0.8, y: 5.86, w: W - 1.6, h: 0.95, fontFace: F.semi, fontSize: 42, color: INK, align: 'center', valign: 'middle' }, 'War');
  tglow(s, 'War', '00B477', 5, 22);
  chrome(s, 'question', SLIDE_NO.hub6);
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Used'], dur: 900, delay: 1400 },
    { trig: 'after', fx: 'fade', names: ['NoAD'], dur: 900, delay: 300 },
    { trig: 'click', fx: 'fade', names: ['Thesis'], dur: 800 },
    { trig: 'after', fx: 'fade', names: ['Axis', 'Mk'], dur: 600 },
    ...stops.map((_, i) => ({ trig: 'after', fx: 'fade', names: ['Dt' + i, 'Sl' + i], dur: 350, delay: 250 })),
    { trig: 'with', fx: { path: [[x1 - x0, 0]] }, names: ['Mk'], dur: 3600, delay: 0 },
    { trig: 'click', fx: 'fade', names: ['Law'], dur: 700 },
    { trig: 'after', fx: 'fade', names: ['Souls'], dur: 900, delay: 400 },
    { trig: 'click', fx: 'fade', names: ['WarRule'], dur: 600 },
    { trig: 'after', fx: 'zoom', names: ['War'], dur: 1600, delay: 900 },
  ]);
}
{
  const s = newSlide('close', 'Closing');
  img(s, 'bg_question.jpg', { x: 0, y: 0, w: W, h: H, altText: '' }, 'bg');
  trans(s, 'fadeBlack');
  oval(s, { x: W / 2 - 0.05, y: 0.75, w: 0.1, h: 0.1, fill: { color: 'FFFFFF' } }, 'Dot');
  T(s, 'Flight was invented as a dream of freedom.', { x: 1, y: 1.15, w: W - 2, h: 0.6, fontFace: F.head, fontSize: 26, color: INK, align: 'center' }, 'L1');
  T(s, 'Its fastest progress came in killing.', { x: 1, y: 1.75, w: W - 2, h: 0.6, fontFace: F.light, fontSize: 26, color: '797979', align: 'center' }, 'L2');
  T(s, '“From the moment the pistol was invented, the brave and the coward became equal.”', { x: 1, y: 2.85, w: W - 2, h: 0.5, fontFace: F.body, italic: true, fontSize: 18, color: INK, align: 'center' }, 'Q');
  T(s, 'THE SAYING THAT CLOSES THE DOCUMENTARY', { x: 1, y: 3.5, w: W - 2, h: 0.22, fontFace: F.semi, fontSize: 8, charSpacing: 4, color: '797979', align: 'center' }, 'QS');
  logo(s, (W - 6.6) / 2, 4.55, 6.6, 'Logo');   // closing-slide logo: size and place unchanged
  T(s, 'THANK YOU', { x: 1, y: 6.0, w: W - 2, h: 0.35, fontFace: F.semi, fontSize: 13, charSpacing: 10, color: INK, align: 'center' }, 'TY');
  T(s, 'Source: Al Daheeh, Arabic documentary on the F-35 (the video provided). 3D model: “F-35B Lightning II” by shangus930, CC BY-SA. Archive photos: see slide credits; via Wikimedia Commons.', { x: 1, y: 6.95, w: W - 2, h: 0.2, fontFace: F.body, fontSize: 7, color: '797979', align: 'center' }, 'Src');
  steps(s, [
    { trig: 'auto', fx: 'fade', names: ['Dot'], dur: 800, delay: 300 },
    { trig: 'after', fx: 'fade', names: ['L1'], dur: 1200 },
    { trig: 'after', fx: 'fade', names: ['L2'], dur: 1200, delay: 600 },
    { trig: 'click', fx: 'fade', names: ['Q', 'QS'], dur: 1200 },
    { trig: 'click', fx: 'fade', names: ['Logo'], dur: 1200 },
    { trig: 'with', fx: 'fade', names: ['TY', 'Src'], dur: 1200, delay: 600 },
  ]);
}
