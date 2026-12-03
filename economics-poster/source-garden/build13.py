#!/usr/bin/env python3
"""WHO TENDS THE GARDEN? - a hand-drawn naturalist's field guide to economic systems. A2 landscape, all-vector."""
import pathlib, math, random
HERE = pathlib.Path(__file__).parent
R = random.Random(11)

# ---------------------------------------------------------------- palette
PAPER, PAPER2 = '#F2E8D2', '#FAF4E6'
INK, INK2 = '#3A2A1E', '#6B5644'
TERRA, SAGE, INDIGO, OCHRE, TEAL = '#B5533A', '#5F7F4E', '#3E5878', '#C8963E', '#2F6E68'
WATER = '#6F97A8'

# ---------------------------------------------------------------- hand-drawn primitives (pure vector)
def jit(a=0.35):
    return R.uniform(-a, a)

def smooth(pts, closed=False):
    """Catmull-Rom -> cubic bezier path."""
    if closed: pts = pts + pts[:3]
    d = f'M{pts[0][0]:.2f} {pts[0][1]:.2f}'
    for i in range(1, len(pts) - 2 if closed else len(pts) - 1):
        p0 = pts[i - 1]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        if i == 1 and not closed:
            p0 = pts[0]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        if i == 1 and not closed:
            d = f'M{p1[0]:.2f} {p1[1]:.2f}' if False else d
        d += f' C{c1[0]:.2f} {c1[1]:.2f} {c2[0]:.2f} {c2[1]:.2f} {p2[0]:.2f} {p2[1]:.2f}'
    return d + ('Z' if closed else '')

def sline(pts, w=.45, col=INK, j=.3, passes=2, op=1, fill='none', curve=False):
    out = []
    for p in range(passes):
        q = [(x + jit(j), y + jit(j)) for x, y in pts]
        if curve:
            d = smooth([q[0]] + q + [q[-1]])
        else:
            d = f'M{q[0][0]:.2f} {q[0][1]:.2f}'
            for a, b in zip(q, q[1:]):
                mx, my = (a[0] + b[0]) / 2 + jit(j * .6), (a[1] + b[1]) / 2 + jit(j * .6)
                d += f' Q{mx:.2f} {my:.2f} {b[0]:.2f} {b[1]:.2f}'
        out.append(f'<path d="{d}" fill="{fill if p == 0 else "none"}" stroke="{col}" stroke-width="{w * (1 if p == 0 else .6):.2f}" stroke-linecap="round" stroke-linejoin="round" opacity="{op if p == 0 else op * .7:.2f}"/>')
    return ''.join(out)

def srect(x, y, w, h, wd=.45, col=INK, j=.35, fill='none'):
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y + .2)]
    return sline(pts, wd, col, j, 2, fill=fill)

def sellipse(cx, cy, rx, ry, w=.45, col=INK, j=.25, fill='none', passes=2, op=1):
    out = []
    for p in range(passes):
        n = 14; a0 = R.uniform(0, 6.28)
        pts = [(cx + (rx + jit(j)) * math.cos(a0 + k * 6.283 / n), cy + (ry + jit(j)) * math.sin(a0 + k * 6.283 / n)) for k in range(n)]
        out.append(f'<path d="{smooth(pts, True)}" fill="{fill if p == 0 else "none"}" stroke="{col}" stroke-width="{w * (1 if p == 0 else .6):.2f}" opacity="{op}"/>')
    return ''.join(out)

def wash(cx, cy, rx, ry, col, op=.22, layers=3, wob=.22):
    out = []
    for k in range(layers):
        n = 11
        pts = []
        for i in range(n):
            a = i * 6.283 / n
            f = 1 + R.uniform(-wob, wob)
            pts.append((cx + rx * f * math.cos(a) * (1 - k * .12) + jit(1), cy + ry * f * math.sin(a) * (1 - k * .12) + jit(1)))
        out.append(f'<path d="{smooth(pts, True)}" fill="{col}" opacity="{op}"/>')
    return ''.join(out)

def wash_poly(pts, col, op=.2, layers=2, j=1.2, curve=False):
    out = []
    for k in range(layers):
        q = [(x + jit(j), y + jit(j)) for x, y in pts]
        dd = smooth(q, True) if curve else 'M' + ' L'.join(f'{x:.2f} {y:.2f}' for x, y in q) + 'Z'
        out.append(f'<path d="{dd}" fill="{col}" opacity="{op}"/>')
    return ''.join(out)

def hatch(x, y, w, h, col=INK, step=1.3, ang=45, wd=.22, op=.55):
    out = []
    for i in range(int((w + h) / step)):
        x1 = x + i * step; y1 = y
        x2 = x1 - h; y2 = y + h
        out.append(f'<path d="M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" stroke="{col}" stroke-width="{wd}" opacity="{op}"/>')
    return f'<g clip-path="url(#c{id(out)})">' if False else ''.join(out)

def T(x, y, t, size=4, col=INK, anchor='middle', fam='Caveat', w=700, extra=''):
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{anchor}"{extra}>{t}</text>'

# ---------------------------------------------------------------- plants & things
def grass(x, y, h=3, col=SAGE):
    return ''.join(sline([(x + d, y), (x + d * 1.6 + jit(.5), y - h * R.uniform(.6, 1))], .35, col, .15, 1) for d in (-.8, 0, .8))

def flower(x, y, h, col):
    o = sline([(x, y), (x + jit(.6), y - h * .5), (x + jit(.4), y - h)], .4, SAGE, .2, 1)
    o += sline([(x, y - h * .55), (x - 2, y - h * .65)], .35, SAGE, .1, 1)
    o += wash(x, y - h, 1.6, 1.6, col, .55, 2, .3) + sellipse(x, y - h, 1.2, 1.2, .3, INK, .15, passes=1)
    return o

def tree_round(x, y, r, col, trunk=6):
    o = wash(x, y - trunk - r * .8, r * 1.05, r * .95, col, .32, 3, .18)
    o += sellipse(x, y - trunk - r * .8, r, r * .9, .4, INK, .35)
    o += sline([(x - .6, y), (x - .4, y - trunk - r * .3)], .5, INK, .1, 1) + sline([(x + .6, y), (x + .4, y - trunk - r * .3)], .5, INK, .1, 1)
    for _ in range(4):
        a = R.uniform(0, 6.28); rr = R.uniform(.2, .7) * r
        o += f'<path d="M{x + rr * math.cos(a):.1f} {y - trunk - r * .8 + rr * math.sin(a) * .9:.1f} q.8 -.6 1.6 0" stroke="{INK}" stroke-width=".25" fill="none" opacity=".7"/>'
    return o

def palm(x, y, h, col=SAGE):
    tx, ty = x + 2.2, y - h
    o = sline([(x, y), (x + .8, y - h * .5), (tx, ty)], .9, INK, .15, 1)
    for k in range(5):
        o += f'<path d="M{x + .3:.1f} {y - k * h / 5:.1f} q.8 .4 1.4 0" stroke="{INK}" stroke-width=".25" fill="none"/>'
    for a in (-160, -125, -90, -55, -20):
        ex, ey = tx + 9 * math.cos(math.radians(a)), ty + 9 * math.sin(math.radians(a)) + 4
        mx, my = tx + 6 * math.cos(math.radians(a)), ty + 6 * math.sin(math.radians(a)) - 1
        o += wash_poly([(tx, ty), (mx, my - 1), (ex, ey), (mx, my + 1)], col, .45, 1, .4)
        o += sline([(tx, ty), (mx, my - .5), (ex, ey)], .45, INK, .15, 1)
    o += wash(tx, ty + 1, 1.2, 1, OCHRE, .7, 1) + wash(tx + 1.2, ty + 1.6, 1, .9, OCHRE, .7, 1)
    return o

def person(x, y, col=INK, s=1.0, bag=False):
    o = sellipse(x, y - 9.6 * s, 1.35 * s, 1.45 * s, .4, INK, .08, fill=PAPER2, passes=1)
    body = [(x - 2.2 * s, y), (x - 2 * s, y - 5.4 * s), (x, y - 7.8 * s), (x + 2 * s, y - 5.4 * s), (x + 2.2 * s, y)]
    o += wash_poly(body, col, .5, 1, .3) + sline(body, .4, INK, .12, 1)
    if bag:
        o += srect(x + 2.2 * s, y - 4 * s, 2 * s, 2.2 * s, .3, INK, .08, fill=OCHRE)
    return o

def stall(x, y, w, h, col, name):
    o = wash_poly([(x, y), (x + w, y), (x + w, y - h), (x, y - h)], PAPER2, .9, 1, .2)
    o += srect(x, y - h, w, h, .45, INK, .25)
    n = int(w / 3)
    for k in range(n):
        px = x - 1 + k * (w + 2) / n
        o += wash_poly([(px, y - h), (px + (w + 2) / n, y - h), (px + (w + 2) / n, y - h - 3.2), (px, y - h - 3.2)], col if k % 2 == 0 else PAPER2, .75, 1, .15)
    o += sline([(x - 1, y - h - 3.2), (x + w + 1, y - h - 3.2)], .45, INK, .2, 1)
    o += sline([(x - 1, y - h), (x + w + 1, y - h)], .45, INK, .2, 1)
    o += T(x + w / 2, y - h + 4.6, name, 3.6, INK, w=700)
    return o

def tag(x, y, col):
    return wash_poly([(x, y - 1.5), (x + 3.4, y - 1.5), (x + 4.8, y), (x + 3.4, y + 1.5), (x, y + 1.5)], col, .8, 1, .1) + \
           sline([(x, y - 1.5), (x + 3.4, y - 1.5), (x + 4.8, y), (x + 3.4, y + 1.5), (x, y + 1.5), (x, y - 1.5)], .3, INK, .08, 1)

# ---------------------------------------------------------------- PANORAMA (574 x 90), x origin 0 = page x 12
PW, PH, GY = 574, 106, 84
pan = []
# sky wash + distant hills
pan.append(wash_poly([(0, 0), (PW, 0), (PW, GY), (0, GY)], '#DCE6E4', .55, 1, .5))
pan.append(wash_poly([(0, GY - 8), (60, GY - 18), (130, GY - 12), (210, GY - 22), (300, GY - 14), (380, GY - 20), (440, GY - 10), (500, GY - 24), (574, GY - 16), (574, GY), (0, GY)], '#B9C7B0', .45, 2, 1.5, curve=True))
pan.append(sline([(0, GY - 8), (60, GY - 18), (130, GY - 12), (210, GY - 22), (300, GY - 14), (380, GY - 20), (440, GY - 10), (500, GY - 24), (574, GY - 16)], .35, INK2, .6, 1, op=.6, curve=True))
# ground + river of resources
pan.append(wash_poly([(0, GY - 2), (PW, GY - 3), (PW, PH), (0, PH)], '#CFB98C', .45, 2, 1.2))
pan.append(wash(560, 36, 9, 9, OCHRE, .35, 3) + sellipse(560, 36, 7, 7, .4, INK, .3))
for (cx, cy) in ((40, 34), (250, 38), (430, 32)):
    pan.append(wash(cx, cy, 12, 3.6, '#FFFFFF', .55, 2) + sline([(cx - 11, cy + 1.6), (cx - 6, cy - 2), (cx, cy - 3), (cx + 6, cy - 1.6), (cx + 11, cy + 1.6)], .3, INK2, .3, 1, op=.6, curve=True))
for (bx, by) in ((150, 32), (156, 29), (318, 35), (324, 32), (470, 40)):
    pan.append(f'<path d="M{bx} {by} q1.4 -1.4 2.8 0 q1.4 -1.4 2.8 0" stroke="{INK}" stroke-width=".35" fill="none"/>')
river = [(x, y + 15) for x, y in [(0, 80), (60, 77), (130, 83), (200, 78), (270, 84), (340, 79), (410, 84), (470, 79), (530, 83), (574, 80)]]
pan.append(wash_poly(river + [(574, 104), (470, 103), (340, 104), (200, 103), (60, 104), (0, 103)], WATER, .5, 2, .6, curve=True))
pan.append(sline(river, .45, INK, .4, 1, op=.8, curve=True))
for k in range(18):
    xx = R.uniform(8, 560); yy = R.uniform(98, 102)
    pan.append(f'<path d="M{xx:.1f} {yy:.1f} q1.6 -.8 3.2 0 t3.2 0" stroke="{INK}" stroke-width=".25" fill="none" opacity=".6"/>')
pan.append(T(287, 104.6, 'the river of scarce resources: land · labour · capital', 4.4, INK, extra=' font-style="normal"'))

# section dividers (fence posts)
for xd in (140, 280, 420):
    pan.append(sline([(xd, GY - 26), (xd, PH - 12)], .35, INK2, .3, 1, op=.5).replace('stroke-width', 'stroke-dasharray="1.2 1.4" stroke-width'))

# -- 1. WILD MEADOW (market) x 0-140
for _ in range(36):
    pan.append(grass(R.uniform(2, 136), GY + R.uniform(-1, 6), R.uniform(2, 4)))
cols = [TERRA, OCHRE, '#C77B9B', INDIGO]
for _ in range(16):
    pan.append(flower(R.uniform(4, 134), GY + R.uniform(0, 7), R.uniform(5, 11), R.choice(cols)))
for (x, w, h, c, n) in ((8, 26, 14, TERRA, 'BREAD'), (40, 22, 17, OCHRE, 'DATES'), (68, 24, 13, INDIGO, 'TEA'), (98, 22, 15, SAGE, 'FRUIT')):
    pan.append(stall(x, GY + 2, w, h, c, n)); pan.append(tag(x + w - 5, GY + 2 - h - 6.5, OCHRE))
pan.append(person(36, GY + 7, TERRA, .9, True) + person(64, GY + 8, INDIGO, .9, True) + person(94, GY + 7, SAGE, .9, True))
pan.append(sline([(36, GY + 8), (50, GY + 10), (64, GY + 9)], .35, INK, .3, 1).replace('stroke-width', 'stroke-dasharray="1 1" stroke-width'))
pan.append(srect(122, 46, 15, 11, .3, INK2, .2) + T(129.5, 50.6, 'little', 3.4, INK2) + T(129.5, 55.2, "gov’t", 3.6, INK2))
pan.append(T(70, 17, 'The Wild Meadow', 7, TERRA, fam='IM Fell English', w=400))
pan.append(T(70, 23, 'many owners · many prices · free choice', 4.4, INK))

# -- 2. WALLED GARDEN (mixed) x 140-280
wx0, wx1 = 146, 274
pan.append(wash_poly([(wx0, GY + 4), (wx1, GY + 4), (wx1, GY - 1), (wx0, GY - 1)], '#B6A58A', .7, 1, .3))
for k in range(int((wx1 - wx0) / 4)):
    pan.append(srect(wx0 + k * 4, GY - 1 + (k % 2) * 2.5, 4, 2.5, .25, INK, .1))
pan.append(sline([(wx0, GY - 1), (wx1, GY - 1)], .5, INK, .2, 1))
# public greenhouse (left), private beds (right)
gx = 154
pan.append(wash_poly([(gx, GY - 1), (gx + 40, GY - 1), (gx + 40, GY - 20), (gx + 20, GY - 30), (gx, GY - 20)], '#DCE6E4', .8, 1, .2))
pan.append(sline([(gx, GY - 1), (gx, GY - 20), (gx + 20, GY - 30), (gx + 40, GY - 20), (gx + 40, GY - 1)], .5, INK, .25, 2))
for k in range(1, 5):
    pan.append(sline([(gx + k * 8, GY - 1), (gx + k * 8, GY - 20 - (10 - abs(20 - k * 8) / 2) * 0)], .3, INK, .15, 1))
pan.append(sline([(gx, GY - 20), (gx + 40, GY - 20)], .3, INK, .15, 1))
pan.append(T(gx + 20, GY - 22.5, 'PUBLIC', 3.6, INDIGO))
for k in range(3):
    pan.append(tree_round(gx + 8 + k * 12, GY - 2, 3.6, SAGE, 3))
for k in range(4):
    bx = 210 + k * 15
    pan.append(srect(bx, GY - 6, 12, 5, .35, INK, .2, fill='none'))
    for f in range(3):
        pan.append(flower(bx + 2.5 + f * 3.5, GY - 6, 4 + (f % 2) * 2, [TERRA, OCHRE, '#C77B9B', INDIGO][k]))
pan.append(stall(238, GY - 7, 20, 11, OCHRE, 'PRIVATE').replace('', '') if False else '')
pan.append(T(240, GY - 17.5, 'PRIVATE BEDS', 3.6, TERRA))
pan.append(person(200, GY + 3, INDIGO, .85) + person(205, GY + 3, TERRA, .85))
pan.append(f'<path d="M199.4 {GY - 4.6:.1f} q2.6 -1.6 5.2 0" stroke="{INK}" stroke-width=".55" fill="none"/>')
pan.append(srect(184, 24, 34, 8, .35, INK, .2, fill=PAPER2) + T(201, 29.6, 'planning &amp; rules', 4.2, SAGE) + sline([(201, 32), (201, GY - 2)], .35, INK, .2, 1))
pan.append(T(210, 17, 'The Walled Garden', 7, SAGE, fam='IM Fell English', w=400))
pan.append(T(210, 23, 'public and private grow side by side', 4.4, INK))

# -- 3. STATE ORCHARD (command) x 280-420
for row, (yy, sc) in enumerate(((GY - 8, .62), (GY - 3, .8), (GY + 3, 1.0))):
    for k in range(7):
        xx = 292 + k * 19 + (row % 2) * 0
        pan.append(tree_round(xx, yy, 4.6 * sc, '#7E9A63', 4 * sc))
gb = 349
pan.append(wash_poly([(gb - 10, GY - 9), (gb + 10, GY - 9), (gb + 10, GY - 30), (gb, GY - 38), (gb - 10, GY - 30)], '#C9BFAE', .85, 1, .2))
pan.append(sline([(gb - 10, GY - 9), (gb - 10, GY - 30), (gb, GY - 38), (gb + 10, GY - 30), (gb + 10, GY - 9)], .55, INK, .2, 2))
pan.append(sline([(gb, GY - 38), (gb, GY - 43)], .4, INK, .1, 1) + wash_poly([(gb, GY - 43), (gb + 6, GY - 41.5), (gb, GY - 40)], INDIGO, .9, 1, .1))
pan.append(srect(gb - 3, GY - 17, 6, 8, .4, INK, .1) + T(gb, GY - 21, 'THE PLAN', 3.4, INDIGO))
pan.append(T(350, 17, 'The State Orchard', 7, INDIGO, fam='IM Fell English', w=400))
pan.append(T(350, 23, 'one plan · identical rows · fixed prices', 4.4, INK))

# -- 4. OASIS (Oman) x 420-574
pan.append(wash_poly([(420, GY - 2), (574, GY - 3), (574, GY - 14), (530, GY - 18), (470, GY - 10), (420, GY - 6)], '#E2C48E', .7, 2, .8))
fx = 520
pan.append(wash_poly([(fx, GY - 14), (fx + 30, GY - 14), (fx + 30, GY - 34), (fx, GY - 34)], '#D9B27A', .85, 1, .3))
pan.append(sline([(fx, GY - 14), (fx, GY - 34), (fx + 30, GY - 34), (fx + 30, GY - 14)], .5, INK, .2, 2))
for k in range(6):
    pan.append(srect(fx + k * 5, GY - 37, 3, 3, .35, INK, .1, fill='#D9B27A'))
pan.append(srect(fx + 12, GY - 22, 6, 8, .4, INK, .1, fill='#8B6A4A'))
pan.append(srect(fx + 34, GY - 28, 10, 14, .45, INK, .2, fill='#D9B27A'))
for xx, hh in ((432, 26), (446, 32), (462, 24), (478, 30), (494, 22), (556, 26)):
    pan.append(palm(xx, GY + 2, hh, SAGE))
pan.append(sline([(424, GY + 3), (470, GY + 1), (512, GY + 3), (570, GY + 1)], .5, INK, .3, 1))
pan.append(wash_poly([(424, GY + 3), (470, GY + 1), (512, GY + 3), (570, GY + 1), (570, GY + 3), (424, GY + 5)], WATER, .6, 1, .2))
pan.append(T(500, GY + 9, 'falaj channel', 3.8, INK))
pan.append(person(508, GY + 6, TEAL, .85) + person(536, GY + 6, OCHRE, .85, True))
pan.append(T(497, 17, 'The Omani Oasis', 7, TEAL, fam='IM Fell English', w=400))
pan.append(T(497, 23, 'a mixed garden: state and private', 4.4, INK))
PANORAMA = ''.join(pan)

# ---------------------------------------------------------------- hand-drawn flowcharts (width 120, height 40)
def fnode(x, y, lab, col):
    lines = lab.split('|')
    o = wash(x, y, 15, 9, col, .25, 2, .12) + sellipse(x, y, 14.5, 8.6, .45, INK, .35)
    for i, ln in enumerate(lines):
        o += T(x, y + (1.6 if len(lines) == 1 else -1 + i * 5), ln, 5.2, INK, fam='EB Garamond', w=600)
    return o
def farr(x1, x2, y):
    return sline([(x1, y), (x2 - 1, y + jit(.4))], .5, INK, .2, 1) + f'<path d="M{x2 - 3:.1f} {y - 1.7:.1f} L{x2:.1f} {y:.1f} L{x2 - 3:.1f} {y + 1.7:.1f}" stroke="{INK}" stroke-width=".5" fill="none" stroke-linecap="round"/>'
def flow(nodes, col, mid='arrow', foot=''):
    o = fnode(18, 14, nodes[0], col)
    o += (T(41, 17, '+', 9, INK, fam='EB Garamond') if mid == 'plus' else farr(33.4, 46, 14))
    o += fnode(60, 14, nodes[1], col) + farr(75.4, 88, 14) + fnode(102, 14, nodes[2], col)
    return o + foot
F_MK = flow(['Consumers', 'Market|price', 'Producers'], TERRA, foot=
            sline([(102, 23.5), (100, 30), (60, 32), (20, 30), (18, 23.8)], .45, INK, .3, 1).replace('stroke-width', 'stroke-dasharray="1.4 1" stroke-width') +
            f'<path d="M16.4 26 L18 23.6 L19.8 26" stroke="{INK}" stroke-width=".45" fill="none"/>' + T(60, 37.6, 'goods for buyers who can pay', 5.2, TERRA))
F_MX = flow(['Public|sector', 'Private|sector', 'Goods &amp;|services'], SAGE, 'plus', foot=T(60, 33, 'price mechanism + government planning', 5.2, SAGE) +
            sline([(14, 35.6), (106, 35.2)], .35, SAGE, .4, 1))
F_CM = flow(['Central|authority', 'State-owned|firms', 'Citizens'], INDIGO, foot=T(60, 33, 'plan sets output &amp; fixed prices', 5.2, INDIGO) +
            sline([(24, 35.6), (96, 35.2)], .35, INDIGO, .4, 1))

# seed packets (scarcity)
def packet(x, y, lab, col):
    return (wash_poly([(x, y), (x + 15, y), (x + 15, y + 19), (x, y + 19)], col, .35, 1, .3) + srect(x, y, 15, 19, .45, INK, .25) +
            sline([(x, y + 4), (x + 15, y + 4)], .35, INK, .15, 1) + T(x + 7.5, y + 3, 'SEEDS', 2.8, INK) +
            wash(x + 7.5, y + 11, 3.4, 3.4, col, .6, 2) + T(x + 7.5, y + 17.4, lab, 3.4, INK))
SEEDS = (packet(2, 2, 'LAND', OCHRE) + packet(21, 2, 'LABOUR', TERRA) + packet(40, 2, 'CAPITAL', INDIGO) +
         srect(60, 1, 14, 26, .4, INK, .3, fill=PAPER2) + T(67, 5.6, 'WANTS', 3.2, TERRA) +
         ''.join(sline([(62, 8.4 + k * 2.6), (72 - (k % 3) * 1.6, 8.4 + k * 2.6)], .25, INK, .15, 1) for k in range(7)) +
         T(67, 30.4, '...and more', 3.2, INK) + T(38, 30.4, 'scarce resources vs. unlimited wants', 3.4, INK2))

def page_bg():
    o = [f'<rect x="0" y="0" width="594" height="420" fill="{PAPER}"/>']
    o.append(f'<rect x="0" y="0" width="594" height="420" fill="url(#vig)"/>')
    for _ in range(900):
        o.append(f'<circle cx="{R.uniform(0, 594):.1f}" cy="{R.uniform(0, 420):.1f}" r="{R.uniform(.08, .28):.2f}" fill="{INK2}" opacity="{R.uniform(.08, .25):.2f}"/>')
    for (cx, cy, r) in ((560, 30, 14), (40, 400, 11)):
        o.append(sellipse(cx, cy, r, r * .96, .9, '#C9A774', .6, passes=1, op=.35))
    o.append(srect(6, 6, 582, 408, .5, INK, .6))
    o.append(srect(8.4, 8.4, 577.2, 403.2, .3, INK, .5))
    return ''.join(o)

# ---------------------------------------------------------------- page geometry
X0, GAP = 12, 6
CW = [134, 134, 134, 150]
CX = [X0]
for w in CW[:-1]:
    CX.append(CX[-1] + w + GAP)
TOP_Y, TOP_H = 12, 80
PAN_Y = 96
CARD_Y, CARD_H = 206, 188
BAN_Y = 399

def card_frame(i, col):
    x, w = CX[i], CW[i]
    o = wash_poly([(x, CARD_Y), (x + w, CARD_Y), (x + w, CARD_Y + CARD_H), (x, CARD_Y + CARD_H)], PAPER2, .95, 1, .4)
    o += srect(x, CARD_Y, w, CARD_H, .5, INK, .45)
    o += f'<g transform="rotate({R.uniform(-4, 4):.1f} {x + w / 2} {CARD_Y})">' + wash_poly([(x + w / 2 - 14, CARD_Y - 3), (x + w / 2 + 14, CARD_Y - 3), (x + w / 2 + 14, CARD_Y + 3.4), (x + w / 2 - 14, CARD_Y + 3.4)], OCHRE, .35, 1, .3) + '</g>'
    o += wash(x + w - 12, CARD_Y + 12, 9, 7, col, .18, 2)
    return o

BG = page_bg()
FRAMES = ''.join(card_frame(i, c) for i, c in enumerate((TERRA, SAGE, INDIGO, TEAL)))
# top notes
NOTE1 = (wash_poly([(12, 13), (150, 12), (151, 92), (13, 93)], PAPER2, .95, 1, .4) + srect(12, 12, 139, 81, .5, INK, .45) +
         sellipse(81, 13.2, 2.2, 2.2, .4, INK, .1, fill=TERRA, passes=1))
NOTE2 = (wash_poly([(443, 12), (582, 13), (581, 93), (444, 92)], PAPER2, .95, 1, .4) + srect(443, 12, 139, 81, .5, INK, .45) +
         sellipse(512, 13.2, 2.2, 2.2, .4, INK, .1, fill=INDIGO, passes=1))
BANNER = (wash_poly([(60, BAN_Y), (534, BAN_Y - .6), (534, BAN_Y + 11), (60, BAN_Y + 11.4)], OCHRE, .32, 2, .4) +
          sline([(60, BAN_Y), (534, BAN_Y - .6)], .45, INK, .3, 1) + sline([(60, BAN_Y + 11.4), (534, BAN_Y + 11)], .45, INK, .3, 1) +
          sline([(60, BAN_Y), (52, BAN_Y + 5.7), (60, BAN_Y + 11.4)], .45, INK, .2, 1) + sline([(534, BAN_Y - .6), (542, BAN_Y + 5.2), (534, BAN_Y + 11)], .45, INK, .2, 1))
DIV = ''.join(sline([(x - 3, 96 + 2), (x - 3, 186)], .3, INK2, .3, 1) for x in [])

def svgbox(inner, vb, style):
    return f'<svg viewBox="{vb}" style="display:block;overflow:visible;{style}">{inner}</svg>'

def card(i, col, name, kind, plain, bullets, flowsvg, plus=(), minus=()):
    x, w = CX[i], CW[i]
    return f'''<div class="card" style="left:{x}mm;top:{CARD_Y}mm;width:{w}mm;height:{CARD_H}mm;--k:{col}">
  <div class="ch"><span class="cn">{name}</span><span class="ck">{kind}</span></div>
  <p class="plain">{plain}</p>
  <ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul>
  <div class="pm"><div><span class="pl">+</span>{' · '.join(plus)}</div><div><span class="mi">&ndash;</span>{' · '.join(minus)}</div></div>
  <div class="flowlbl">flowchart</div>
  {svgbox(flowsvg, '0 0 120 40', 'width:100%;height:auto;margin-top:auto')}
</div>'''

LEAF = "data:image/svg+xml;utf8," + "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 10 10'%3E%3Cpath d='M1 9 C1 4 4 1 9 1 C9 6 6 9 1 9Z' fill='%23{c}' fill-opacity='.75' stroke='%233A2A1E' stroke-width='.7'/%3E%3Cpath d='M1.6 8.4 L7.6 2.4' stroke='%233A2A1E' stroke-width='.5'/%3E%3C/svg%3E"

HTML = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Who Tends the Garden?</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: 594mm 420mm; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:594mm;height:420mm}}
body{{font-family:'EB Garamond',serif;color:{INK};font-size:23pt;line-height:1.14;-webkit-print-color-adjust:exact;print-color-adjust:exact;background:{PAPER}}}
b{{font-weight:700}}
.page{{position:relative;width:594mm;height:420mm;overflow:hidden}}
.abs,.card{{position:absolute}}
.hand{{font-family:'Caveat';font-weight:700}}
.src{{font-size:14pt;color:{INK2};font-style:italic;white-space:nowrap}}
h2{{font-family:'IM Fell English';font-weight:400;font-size:29pt;line-height:1.02;display:flex;align-items:baseline;gap:2.6mm}}
.no{{font-family:'IM Fell English';font-style:italic;font-size:34pt;color:{TERRA}}}

.note{{padding:4mm 5mm}}
.note p{{margin-top:1.8mm;font-size:23.5pt;line-height:1.14}}

.title{{left:156mm;top:12mm;width:282mm;text-align:center}}
.kick{{font-family:'Caveat';font-weight:700;font-size:26pt;color:{TERRA};line-height:1}}
.big{{font-family:'IM Fell English';font-size:70pt;line-height:.95;letter-spacing:-.01em;margin:.6mm 0 1.2mm}}
.big i{{color:{SAGE}}}
.sub{{font-size:23pt;font-style:italic;line-height:1.15}}
.sub b{{font-style:normal}}
.course{{font-family:'IM Fell English SC';font-size:17pt;letter-spacing:.08em;margin-top:2mm;color:{INK2}}}

.sec3{{left:16mm;top:{PAN_Y + 2}mm}}

.card{{padding:4.6mm 5mm 4mm;display:flex;flex-direction:column}}
.ch{{display:flex;justify-content:space-between;align-items:baseline;border-bottom:.35mm solid {INK};padding-bottom:1.4mm;margin-bottom:2.4mm}}
.cn{{font-family:'IM Fell English';font-size:27pt;color:var(--k);line-height:1}}
.ck{{font-family:'Caveat';font-weight:700;font-size:20pt;color:{INK2}}}
.plain{{font-size:23pt;line-height:1.14;font-style:italic;padding:1.6mm 3mm;border-left:.8mm solid var(--k);background:rgba(255,255,255,.35)}}
.plain b{{color:var(--k);font-style:normal}}
.card ul{{list-style:none;margin-top:2.6mm}}
.card li{{position:relative;padding-left:6.4mm;margin-bottom:1.2mm;font-size:24pt;line-height:1.1}}
.card li::before{{content:"";position:absolute;left:0;top:1.6mm;width:4.4mm;height:4.4mm;background-size:contain;background-repeat:no-repeat;background-image:var(--leaf)}}
.pm{{margin-top:2.6mm;padding-top:2mm;border-top:.3mm dashed {INK2};font-size:21.5pt;line-height:1.14}}
.pm > div{{display:flex;gap:2mm;margin-top:.8mm}}
.pl,.mi{{font-family:'Caveat';font-weight:700;font-size:26pt;line-height:.9;width:4.6mm;flex:none}}
.pl{{color:#3E7A44}} .mi{{color:{TERRA}}}
.flowlbl{{font-family:'Caveat';font-weight:700;font-size:19pt;color:var(--k);margin:auto 0 0;line-height:1}}

.oman h3{{font-family:'IM Fell English';font-size:27pt;color:{TEAL};line-height:1.02}}
.oman .lead{{font-size:21pt;font-style:italic;margin:1mm 0 .6mm}}
.oman h4{{font-family:'Caveat';font-weight:700;font-size:23pt;margin-top:2mm;line-height:1}}
.oman li{{font-size:20.5pt !important}}
.why{{margin-top:auto;font-size:20pt;line-height:1.12;padding:1.8mm 3mm;border:.35mm dashed {TEAL};background:rgba(255,255,255,.35)}}
.why b{{color:{TEAL}}}

.banner{{left:60mm;top:{BAN_Y}mm;width:474mm;height:11.2mm;display:flex;align-items:center;justify-content:center;gap:3mm;font-size:22pt;white-space:nowrap}}
.banner b{{font-family:'IM Fell English';font-weight:400;font-size:24pt;color:{TERRA}}}
</style></head>
<body><div class="page">
<svg class="abs" style="left:0;top:0" width="594mm" height="420mm" viewBox="0 0 594 420">
<defs><radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#6B4A20" stop-opacity=".22"/></radialGradient></defs>
{BG}{NOTE1}{NOTE2}{FRAMES}{BANNER}
<clipPath id="panclip"><rect x="0" y="0" width="{PW}" height="{PH}"/></clipPath><g transform="translate({X0} {PAN_Y})"><g clip-path="url(#panclip)">{PANORAMA}</g>{srect(0, 0, PW, PH, .4, INK, .4)}</g>
<g transform="translate(265 63.4) scale(.86)">{SEEDS}</g>
</svg>

<div class="abs note" style="left:12mm;top:12mm;width:139mm;height:81mm">
  <h2><span class="no">i.</span>What is an economic system?</h2>
  <p>The <b>way a society or government organises and shares out</b> its resources, goods and services. In short: its <b>mode of production and distribution</b>. <span class="src">(Fernando, 2026)</span></p>
</div>

<div class="abs title" style="height:46mm">
  <div class="kick">a field guide to economic systems</div>
  <div class="big">Who Tends <i>the</i> Garden?</div>
  <p class="sub">Land, water and seeds are <b>scarce</b>. So who decides <b>what</b> to grow, <b>how</b>, and <b>for whom</b>?</p>
  <div class="course">BSEC1103 · Principles of Economics &nbsp;&mdash;&nbsp; Chapter 2 · Economic Systems</div>
</div>

<div class="abs note" style="left:443mm;top:12mm;width:139mm;height:81mm">
  <h2><span class="no">ii.</span>Why every society needs one</h2>
  <p>Resources are <b>scarce</b> but wants are <b>unlimited</b>, so every society must make choices. Its system answers 3 questions: <span class="src">(Mankiw, 2021)</span></p>
</div>
<div class="abs hand" style="left:448mm;top:84.6mm;width:130mm;display:flex;justify-content:space-around;font-size:24pt;color:{TERRA}">
  <span>WHAT?</span><span>HOW?</span><span>FOR WHOM?</span>
</div>

<div class="abs sec3" style="left:12mm;width:574mm;top:{PAN_Y + 1}mm;display:flex;justify-content:center;align-items:baseline;gap:4mm"><h2 style="font-size:25pt"><span class="no" style="font-size:28pt">iii.</span>How each system works</h2>
  <div class="hand" style="font-size:20pt;color:{INK2};line-height:1">three gardens, three ways to decide: who owns, who decides, who gets the harvest?</div></div>

{card(0, TERRA, 'The Wild Meadow', 'capitalist', '<b>In simple words:</b> the <b>market</b> decides. Buyers and sellers meet through <b>prices</b>.',
      ['<b>Private</b> ownership of resources', '<b>No government</b> interference', 'Free choice, driven by <b>profit</b>', 'Firms <b>compete</b> and offer variety'], F_MK, ['Equal opportunity for all', 'Innovation &amp; high growth'], ['Rich richer, poor poorer', 'No welfare &rarr; poverty']).replace('--k:', '--leaf:url(&quot;' + LEAF.format(c=TERRA[1:]) + '&quot;);--k:')}
{card(1, SAGE, 'The Walled Garden', 'mixed', '<b>In simple words:</b> the <b>government</b> and <b>private firms</b> share the decisions.',
      ['<b>Public &amp; private</b> sectors together', '<b>Both</b> decide what &amp; for whom', 'Planning + <b>profit &amp; welfare</b>', 'Protects <b>consumers &amp; workers</b>'], F_MX, ['Best of both systems', 'Efficient allocation'], ['Sectors may not cooperate', 'Inefficient public sector']).replace('--k:', '--leaf:url(&quot;' + LEAF.format(c=SAGE[1:]) + '&quot;);--k:')}
{card(2, INDIGO, 'The State Orchard', 'socialist', '<b>In simple words:</b> the <b>government</b> plans and decides <b>everything</b>.',
      ['<b>Government</b> owns resources', '<b>Central authority</b> decides all', '<b>Fixed prices</b>; aim: social welfare', 'Equal <b>jobs for all</b>'], F_CM, ['Efficient use; stability', 'Max welfare; no monopoly'], ['Bureaucracy; no freedom', 'Weak tech; no competition']).replace('--k:', '--leaf:url(&quot;' + LEAF.format(c=INDIGO[1:]) + '&quot;);--k:')}

<div class="card oman" style="left:{CX[3]}mm;top:{CARD_Y}mm;width:{CW[3]}mm;height:{CARD_H}mm;--k:{TEAL};--leaf:url(&quot;{LEAF.format(c=TEAL[1:])}&quot;)">
  <h3><span class="no" style="font-size:28pt;color:{TEAL}">iv.</span> Oman: a mixed economy</h3>
  <p class="lead">The public and private sectors work together. <span class="src">(Vision 2040, 2019; Royal Decrees)</span></p>
  <h4 style="color:{INDIGO}">Government sector</h4>
  <ul style="margin-top:.6mm"><li>Plans the economy with <b>Oman Vision 2040</b></li><li>Owns state companies through the <b>Oman Investment Authority</b></li><li>Protects consumers and workers by law</li></ul>
  <h4 style="color:{TERRA}">Private sector</h4>
  <ul style="margin-top:.6mm"><li>Leads growth beyond oil (diversification)</li><li>Works with the state on <b>PPP</b> projects</li><li>Takes over state firms through <b>privatisation</b></li></ul>
  <div class="why"><b>Why is Oman mixed?</b> The state plans and owns some firms; private firms grow and work with the state.</div>
</div>

<div class="abs banner"><b>The gardener&rsquo;s note:</b><span>The mixed economy combines market freedom with social welfare: Oman&rsquo;s recipe.</span></div>
</div>
<script>document.fonts.ready.then(()=>{{document.body.dataset.ready='1'}});</script>
</body></html>'''
(HERE / 'poster.html').write_text(HTML)
print('ok')
