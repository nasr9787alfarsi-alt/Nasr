#!/usr/bin/env python3
"""WHO DIRECTS THE FLOW? - cut-paper collage poster on economic systems. A2 landscape, all-vector."""
import pathlib, math, random
HERE = pathlib.Path(__file__).parent
R = random.Random(21)
exec((HERE / 'lib' / 'icons_src.py').read_text().split('def use(')[0])  # ICONS

PAPER, PAPER2, WHITE = '#ECE5D6', '#F6F1E7', '#FBF8F1'
ORANGE, ORANGE2 = '#E0682A', '#C9561C'
NAVY, NAVY2, NAVY3 = '#1C3256', '#2A4A7A', '#4E6F9E'
INK = '#1A1C24'

def T(x, y, t, size=4, col=INK, anchor='middle', fam='Oswald', w=600, extra=''):
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{anchor}"{extra}>{t}</text>'
def use(i, x, y, s=1.0, col=INK):
    return f'<use href="#{i}" transform="translate({x:.2f} {y:.2f}) scale({s})" style="color:{col}"/>'
def specks(x0, y0, w, h, n, col, op=(.03, .12), r=(.08, .26)):
    return ''.join(f'<circle cx="{x0 + R.uniform(0, w):.1f}" cy="{y0 + R.uniform(0, h):.1f}" r="{R.uniform(*r):.2f}" fill="{col}" opacity="{R.uniform(*op):.2f}"/>' for _ in range(n))

# ---------------------------------------------------------------- crumpled paper (low-poly shading + creases)
def crumple(W, H, cell=16):
    pts = {}
    for j in range(int(H / cell) + 2):
        for i in range(int(W / cell) + 2):
            pts[i, j] = (i * cell + R.uniform(-5, 5), j * cell + R.uniform(-5, 5))
    o = []
    for (i, j), p in pts.items():
        if (i + 1, j + 1) not in pts: continue
        a, b, c, d = p, pts[i + 1, j], pts[i + 1, j + 1], pts[i, j + 1]
        for tri in ((a, b, c), (a, c, d)) if R.random() < .5 else ((a, b, d), (b, c, d)):
            v = R.uniform(-1, 1)
            col, op = ('#FFFFFF', .05 + .14 * v) if v > 0 else ('#3B2E1E', .03 + .07 * -v)
            o.append(f'<path d="M{tri[0][0]:.1f} {tri[0][1]:.1f} L{tri[1][0]:.1f} {tri[1][1]:.1f} L{tri[2][0]:.1f} {tri[2][1]:.1f}Z" fill="{col}" opacity="{abs(op):.3f}"/>')
    for _ in range(26):
        x, y = R.uniform(0, W), R.uniform(0, H); a = R.uniform(0, 3.14); L = R.uniform(30, 120)
        o.append(f'<path d="M{x:.0f} {y:.0f} l{L*math.cos(a):.0f} {L*math.sin(a):.0f}" stroke="#3B2E1E" stroke-width=".25" opacity=".10"/>')
    return ''.join(o)

# ---------------------------------------------------------------- stipple engine
def stipple(bbox, dark, n, col=INK, r=(.28, .42)):
    x0, y0, x1, y1 = bbox; o = []
    for _ in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1)
        v = dark(x, y)
        if v > 0 and R.random() < v:
            o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{R.uniform(*r):.2f}"/>')
    return f'<g fill="{col}">' + ''.join(o) + '</g>'

# funnel geometry (page coords)
FX = 228
RIM_Y, RIM_RX, RIM_RY = 34, 64, 12
NECK_Y, NECK_W = 96, 10
MAN_Y, MAN_H = 158, 12
DROP_X = [81, 228, 375]
DROP_END = 186

def cyl_shade(t):          # t in [-1,1] across a cylinder; light from left
    return min(1, .28 + .72 * (abs(t + .45) ** 1.2) / (1.45 ** 1.2) + .25 * (t > .8))

def funnel_dark(x, y):
    # rim lip
    ex = (x - FX) / RIM_RX; ey = (y - RIM_Y) / RIM_RY
    if ex * ex + ey * ey <= 1:
        inner = ((x - FX) / (RIM_RX - 4)) ** 2 + ((y - RIM_Y + 1) / (RIM_RY - 3)) ** 2
        if inner <= 1:
            return .92 - .45 * max(0, (y - RIM_Y + RIM_RY) / (2 * RIM_RY))   # dark mouth
        return .12
    # cone
    if RIM_Y <= y <= NECK_Y:
        t = (y - RIM_Y) / (NECK_Y - RIM_Y)
        hw = RIM_RX * (1 - t) + NECK_W * t
        if abs(x - FX) <= hw:
            return cyl_shade((x - FX) / hw)
    # neck
    if NECK_Y <= y <= MAN_Y + MAN_H and abs(x - FX) <= NECK_W:
        return cyl_shade((x - FX) / NECK_W) + (.25 if abs(y - (NECK_Y + 22)) < 1.2 else 0)
    # neck collar
    if abs(y - (NECK_Y + 2)) < 3 and abs(x - FX) <= NECK_W + 3:
        return .55 + .3 * ((x - FX) / (NECK_W + 3))
    # manifold (horizontal pipe)
    if DROP_X[0] - 2 <= x <= DROP_X[2] + 2 and MAN_Y <= y <= MAN_Y + MAN_H:
        t = (y - MAN_Y) / MAN_H * 2 - 1
        return .15 + .7 * ((t + 1) / 2) ** 1.4
    # drops
    for dx in DROP_X:
        if abs(x - dx) <= 7 and MAN_Y + MAN_H - 2 <= y <= DROP_END:
            return cyl_shade((x - dx) / 7)
        if abs(y - (DROP_END - 1.5)) < 2.6 and abs(x - dx) <= 10:     # spout flange
            return .7
        if math.hypot(x - dx, y - (MAN_Y + MAN_H + 7)) <= 6.5 and math.hypot(x - dx, y - (MAN_Y + MAN_H + 7)) >= 4.6:  # valve wheel
            return .85
    return 0

FUNNEL = stipple((FX - RIM_RX - 2, RIM_Y - RIM_RY - 2, FX + RIM_RX + 2, NECK_Y + 4), funnel_dark, 150000, INK, (.3, .46)) + \
         stipple((DROP_X[0] - 12, NECK_Y, DROP_X[2] + 12, DROP_END + 3), funnel_dark, 160000, INK, (.3, .46))
# white cut-out outline around funnel (sticker edge)
def funnel_outline():
    p = (f'M{FX - RIM_RX} {RIM_Y} A{RIM_RX} {RIM_RY} 0 0 1 {FX + RIM_RX} {RIM_Y} L{FX + NECK_W} {NECK_Y} V{MAN_Y} H{DROP_X[2] + 7} V{DROP_END} H{DROP_X[2] - 7} V{MAN_Y + MAN_H} '
         f'H{DROP_X[1] + 7} V{DROP_END} H{DROP_X[1] - 7} V{MAN_Y + MAN_H} H{DROP_X[0] + 7} V{DROP_END} H{DROP_X[0] - 7} V{MAN_Y} H{FX - NECK_W} V{NECK_Y} Z')
    return (f'<path d="{p}" fill="none" stroke="#000" stroke-opacity=".18" stroke-width="7" stroke-linejoin="round" transform="translate(1.2 1.6)"/>'
            f'<path d="{p}" fill="{WHITE}" stroke="{WHITE}" stroke-width="6" stroke-linejoin="round"/>')

# cyanotype streams (navy stipple + white ripples) from each drop into card tops
def stream(x, y0, y1, w=11):
    def d(px, py):
        if abs(px - x) <= w / 2 + 1.2 * math.sin(py * .8): return .78
        return 0
    o = f'<rect x="{x - w/2}" y="{y0}" width="{w}" height="{y1 - y0}" fill="{NAVY2}"/>' + stipple((x - w/2 - 2, y0, x + w/2 + 2, y1), d, 1400, NAVY, (.3, .5))
    for k in range(5):
        yy = y0 + 1.5 + k * (y1 - y0) / 5
        o += f'<path d="M{x - w/2 + 1.6:.1f} {yy:.1f} q{w/4:.1f} -1.2 {w/2:.1f} 0 t{w/2 - 3:.1f} 0" stroke="{WHITE}" stroke-width=".45" fill="none" opacity=".75"/>'
    return o
STREAMS = ''.join(stream(x, DROP_END + 1, 198) for x in DROP_X)

# big navy gear behind funnel (the economy as a machine)
def gear(cx, cy, r1, r2, n):
    pts = []
    for i in range(n * 4):
        a = i / (n * 4) * 2 * math.pi; r = r2 if (i % 4) in (1, 2) else r1
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'Z'
GEAR = (f'<path d="{gear(228, 92, 78, 92, 14)}" fill="{NAVY}"/>' + f'<circle cx="228" cy="92" r="40" fill="{PAPER}" opacity=".0"/>' +
        stipple((136, 0, 320, 184), lambda x, y: .22 if math.hypot(x - 228, y - 92) < 90 else 0, 9000, '#0E1C33', (.25, .4)))

# paper stickers: resources falling into the funnel
def sticker(x, y, w, h, rot, fill, inner):
    return (f'<g transform="translate({x} {y}) rotate({rot})">'
            f'<rect x="{-w/2 + 1}" y="{-h/2 + 1.4}" width="{w}" height="{h}" fill="#000" opacity=".2"/>'
            f'<rect x="{-w/2 - 1.6}" y="{-h/2 - 1.6}" width="{w + 3.2}" height="{h + 3.2}" fill="{WHITE}"/>'
            f'<rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}" fill="{fill}"/>{inner}</g>')
RES = ''.join(sticker(x, y, 34, 14, r, c, use(ic, -11, 0, .82, WHITE) + T(4, 2.1, lab, 5.2, WHITE, w=600))
              for x, y, r, c, ic, lab in ((190, 12, -9, ORANGE, 'm-what', 'LAND'), (230, 7, 4, NAVY, 'm-hat', 'LABOUR'), (268, 13, 10, ORANGE2, 'm-gear', 'CAPITAL')))
# pipe tags
def tag(x, y, txt, rot, fill=ORANGE, col=WHITE, size=4.6):
    w = len(txt) * size * .48 + 6
    return (f'<g transform="translate({x} {y}) rotate({rot})"><rect x="{-w/2 + .8}" y="-3.6" width="{w}" height="8.4" fill="#000" opacity=".22"/>'
            f'<rect x="{-w/2}" y="-4.6" width="{w}" height="8.4" fill="{fill}"/>' + T(0, 1.6, txt, size, col, w=600, extra=' letter-spacing=".15"') + '</g>')
TAGS = (tag(FX, 68, 'SCARCE RESOURCES', -2, NAVY) + tag(FX + 2, 136, 'WHO DIRECTS THE FLOW?', 2, ORANGE) +
        tag(DROP_X[0] + 30, 177, 'PRICE MECHANISM', -3, NAVY) + tag(DROP_X[1] + 32, 180, 'PRICES + PLANNING', 2, NAVY) + tag(DROP_X[2] + 27, 177, 'CENTRAL PLAN', -2, NAVY))

# flowcharts
def fb(x, ic, lab, fg, bg):
    lines = lab.split('|')
    o = f'<rect x="{x-16.5}" y="2" width="33" height="29" fill="{bg}" stroke="{fg}" stroke-width=".6"/>' + use(ic, x, 11, .95, fg)
    for i, ln in enumerate(lines):
        o += T(x, (22.6 + i * 5.4) if len(lines) > 1 else 25.2, ln, 5.3, fg, fam='Archivo', w=700, extra=' font-stretch="semi-condensed"')
    return o
def fa(x1, x2, c):
    return f'<path d="M{x1} 16.5 H{x2-1.8}" stroke="{c}" stroke-width="1"/><path d="M{x2-3} 14.7 L{x2} 16.5 L{x2-3} 18.3Z" fill="{c}"/>'
def flow(a, b, c, fg, bg, ac, mid='arrow', foot=''):
    return fb(18, *a, fg, bg) + (T(39, 20, '+', 8.5, ac, w=700) if mid == 'plus' else fa(34, 44, ac)) + fb(60, *b, fg, bg) + fa(76, 86, ac) + fb(102, *c, fg, bg) + foot
F_MK = flow(('m-people', 'Consumers'), ('m-tag', 'Market|price'), ('m-gear', 'Producers'), INK, WHITE, NAVY,
            foot=f'<path d="M102 32 V37 H18 V33" fill="none" stroke="{NAVY}" stroke-width=".7" stroke-dasharray="1.4 1"/><path d="M16.4 34.6 L18 32 L19.6 34.6Z" fill="{NAVY}"/>'
                 f'<rect x="26" y="34.4" width="68" height="5.4" fill="{ORANGE}"/>' + T(60, 38.6, 'goods for buyers who can pay', 4.7, NAVY, w=600))
F_MX = flow(('m-gov', 'Public|sector'), ('m-tag', 'Private|sector'), ('m-box', 'Goods &amp;|services'), INK, WHITE, ORANGE2, 'plus',
            foot=T(60, 38.4, 'price mechanism + government planning', 4.7, NAVY, w=600))
F_CM = flow(('m-plan', 'Central|authority'), ('m-gear', 'State-owned|firms'), ('m-people', 'Citizens'), WHITE, NAVY, ORANGE,
            foot=T(60, 38.4, 'plan sets output &amp; fixed prices', 4.7, '#F7B48C', w=600))

OMAN = (f'<rect x="0" y="0" width="76" height="52" fill="{NAVY}"/>' + stipple((0, 0, 76, 52), lambda x, y: .3, 2600, '#0E1C33', (.25, .4)) +
        f'<circle cx="58" cy="15" r="8" fill="{ORANGE}"/>' +
        f'<path d="M6 42 V22 H4.6 V18.6 H7 V20 H9.4 V18.6 H11.8 V20 H14.2 V18.6 H16.6 V20 H19 V18.6 H21.4 V22 H20 V42Z M26 42 V28 H24.8 V25.4 H27 V26.6 H29.2 V25.4 H31.4 V26.6 H33.6 V25.4 H35.8 V28 H34.6 V42Z M20 42 V31 H26 V42Z" fill="{PAPER}"/>'
        f'<path d="M11 42 V36 Q13 33 15 36 V42Z" fill="{NAVY}"/>' +
        f'<path d="M0 42 H76 V52 H0Z" fill="{NAVY2}"/>' + ''.join(f'<path d="M{x} {y} q2 -1 4 0 t4 0" stroke="{WHITE}" stroke-width=".45" fill="none"/>' for x, y in ((4, 46), (20, 49), (40, 46), (60, 49))) +
        f'<path d="M46 44.4 Q55 47 66 42.4 L64 46.6 Q55 48.6 48 46.6Z" fill="{PAPER}"/><path d="M56 44.6 V28" stroke="{PAPER}" stroke-width=".6"/><path d="M48 30 Q57 25 64 40 Q57 40 52 43Z" fill="{WHITE}"/>')

# ---------------------------------------------------------------- page assembly
W, H = 594, 420
CARD_Y, CARD_H = 198, 212
CW = 138; CX = [12, 12 + CW + 9, 12 + 2 * (CW + 9)]
OX, OW = 461, 121

BG = (f'<rect width="{W}" height="{H}" fill="{PAPER}"/>' + crumple(W, H) + specks(0, 0, W, H, 1800, '#3B2E1E') +
      f'<rect width="{W}" height="{H}" fill="url(#vig)"/>')

def shadowbox(x, y, w, h, fill, rot=0):
    return (f'<g transform="rotate({rot} {x + w/2} {y + h/2})"><rect x="{x + 1.4}" y="{y + 1.8}" width="{w}" height="{h}" fill="#000" opacity=".22"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>{specks(x, y, w, h, int(w*h/40), "#000", (.03, .08))}</g>')
CARD_FILLS = [ORANGE, PAPER2, NAVY]
BOXES = (''.join(shadowbox(CX[i], CARD_Y, CW, CARD_H, CARD_FILLS[i]) for i in range(3)) +
         shadowbox(12, 102, 142, 50, PAPER2, -.6) + shadowbox(306, 14, 146, 80, ORANGE, .5) + shadowbox(OX, 14, OW, 396, PAPER2))

def svg(inner, vb, style):
    return f'<svg viewBox="{vb}" style="display:block;overflow:visible;{style}">{inner}</svg>'

def card(i, kind, plain, bullets, plus, minus, fl):
    dark = i == 2
    return f'''<div class="a card {'dk' if dark else ''}" style="left:{CX[i]}mm;top:{CARD_Y}mm;width:{CW}mm;height:{CARD_H}mm">
  <div class="hb">{kind}</div>
  <p class="plain">{plain}</p>
  <ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul>
  <div class="pm"><div><i>+</i><span>{plus}</span></div><div><i>&ndash;</i><span>{minus}</span></div></div>
  <div class="fl">FLOWCHART</div>
  {svg(fl, '0 0 120 41', 'width:100%;height:auto;flex:none')}
</div>'''

HTML = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Who Directs the Flow?</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: 594mm 420mm; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:594mm;height:420mm}}
body{{font-family:'Archivo',sans-serif;font-stretch:semi-condensed;font-weight:500;color:{INK};font-size:21pt;line-height:1.16;background:{PAPER};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
b{{font-weight:800}}
.page{{position:relative;width:594mm;height:420mm;overflow:hidden}}
.a{{position:absolute}}
.hb{{background:{NAVY};color:#F7B48C;font-family:'Oswald';font-weight:700;font-size:25pt;letter-spacing:.02em;line-height:1;padding:2.4mm 4.6mm 2.6mm;text-transform:uppercase;white-space:nowrap}}
.src{{font-size:13.5pt;font-style:italic;opacity:.75;white-space:nowrap;font-weight:500}}

.cut{{display:inline-block;font-family:'Anton';line-height:1;padding:1.2mm 3.6mm 1.8mm;box-shadow:1.2mm 1.4mm 0 rgba(0,0,0,.22)}}
.card{{display:flex;flex-direction:column}}
.card .hb{{margin:0 0 0 0}}
.card .plain{{margin:3.6mm 4.6mm 0;font-size:22pt;line-height:1.16;padding:2mm 3mm;background:rgba(255,255,255,.45);border-left:1.4mm solid {NAVY}}}
.card ul{{list-style:none;margin:4mm 4.6mm 0}}
.card li{{position:relative;padding-left:6mm;font-size:23.5pt;line-height:1.13;margin-bottom:1.8mm}}
.card li::before{{content:"";position:absolute;left:0;top:3mm;width:3mm;height:3mm;background:{NAVY};transform:rotate(45deg)}}
.pm{{margin:4mm 4.6mm 0;padding-top:2.6mm;border-top:.4mm dashed rgba(0,0,0,.45);font-size:22pt;line-height:1.14}}
.pm div{{display:flex;gap:2mm;margin-top:.6mm}}
.pm i{{font-style:normal;font-weight:800;width:4mm;flex:none;font-size:22pt;line-height:1}}
.fl{{margin:auto 4.6mm 1.6mm;font-family:'Oswald';font-weight:700;font-size:17pt;letter-spacing:.14em;color:{NAVY}}}
.card > svg{{margin:0 3mm 3mm;width:calc(100% - 6mm) !important}}
.dk{{color:{WHITE}}} .dk b{{color:#F7B48C}} .dk .plain{{background:rgba(255,255,255,.08);border-left-color:{ORANGE}}} .dk li::before{{background:{ORANGE}}}
.dk .pm{{border-top-color:rgba(255,255,255,.45)}} .dk .fl{{color:#F7B48C}} .dk .hb{{background:{ORANGE};color:{WHITE}}}

.oman h3{{font-family:'Oswald';font-weight:700;font-size:24pt;letter-spacing:.06em;color:{ORANGE2};margin:6mm 0 1.2mm;text-transform:uppercase}}
.oman li{{list-style:none;position:relative;padding-left:5mm;font-size:22.5pt;line-height:1.15;margin-bottom:2.6mm}}
.oman li::before{{content:"";position:absolute;left:0;top:2.5mm;width:2.8mm;height:2.8mm;background:{ORANGE}}}
</style></head>
<body><div class="page">
<svg class="a" style="left:0;top:0" width="594mm" height="420mm" viewBox="0 0 594 420">
<defs>{ICONS}<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#4A3418" stop-opacity=".22"/></radialGradient></defs>
{BG}{GEAR}{BOXES}{funnel_outline()}{FUNNEL}{STREAMS}{RES}{TAGS}
<g transform="translate({OX + 15} 62) rotate(-2) scale(1.18)"><rect x="-1.8" y="-1.8" width="79.6" height="55.6" fill="{WHITE}"/>{OMAN}</g>
</svg>

<div class="a" style="left:12mm;top:12mm;width:150mm">
  <div class="cut" style="background:{ORANGE};color:{INK};font-size:52pt;transform:rotate(-2deg)">WHO</div>
  <div class="cut" style="background:{WHITE};color:{NAVY};font-size:52pt;transform:rotate(1.5deg);margin:-1mm 0 0 18mm">DIRECTS</div><br>
  <div class="cut" style="background:{NAVY};color:{WHITE};font-size:40pt;transform:rotate(-1deg);margin-top:.6mm">THE</div>
  <div class="cut" style="background:{ORANGE};color:{INK};font-size:52pt;transform:rotate(2deg);margin-left:2mm">FLOW?</div>
  <div style="font-family:'Oswald';font-weight:600;font-size:15.5pt;letter-spacing:.12em;margin-top:2.6mm;color:{NAVY};line-height:1.25">BSEC1103 · PRINCIPLES OF ECONOMICS<br>CHAPTER 2 · ECONOMIC SYSTEMS</div>
</div>

<div class="a" style="left:12mm;top:102mm;width:142mm;transform:rotate(-.6deg)">
  <div class="hb">01 · What is an economic system?</div>
  <p style="padding:2.6mm 4.6mm;font-size:21pt;line-height:1.16">The <b>way a society or government organises and shares out</b> its resources, goods and services. In short: its <b>mode of production and distribution</b>. <span class="src">(Fernando, 2026)</span></p>
</div>

<div class="a" style="left:316mm;top:116mm;transform:rotate(-2deg)"><div class="cut" style="background:{NAVY};color:{WHITE};font-size:26pt">03 · HOW EACH SYSTEM WORKS</div><div style="font-family:'Oswald';font-weight:600;font-size:17pt;color:{NAVY};margin:1.6mm 0 0 2mm">follow the pipes &darr; each system directs the flow differently</div></div>
<div class="a" style="left:306mm;top:14mm;width:146mm;transform:rotate(.5deg)">
  <div class="hb">02 · Why every society needs one</div>
  <p style="padding:3mm 4.8mm 0;font-size:22pt;line-height:1.18">Resources are <b>scarce</b> but wants are <b>unlimited</b>, so every society must make choices. Its system answers 3 questions: <span class="src">(Mankiw, 2021)</span></p>
  <div style="display:flex;gap:2.4mm;padding:3mm 4.8mm">{''.join(f'<span style="flex:{fl};text-align:center;background:{WHITE};font-family:Oswald;font-weight:700;font-size:19pt;padding:1.4mm 0;box-shadow:.8mm 1mm 0 rgba(0,0,0,.2)">{q}</span>' for q, fl in (('WHAT?', 1), ('HOW?', 1), ('FOR WHOM?', 1.5)))}</div>
</div>

{card(0, 'Capitalist economy', '<b>In simple words:</b> the <b>market</b> decides. Buyers and sellers meet through <b>prices</b>.',
      ['<b>Private</b> ownership of resources', '<b>No government</b> interference', 'Free choice, driven by <b>profit</b>', 'Firms <b>compete</b> and offer variety'],
      'Equal opportunity for all · Innovation &amp; high growth', 'Rich richer, poor poorer · No welfare &rarr; poverty', F_MK)}
{card(1, 'Mixed economy', '<b>In simple words:</b> the <b>government</b> and <b>private firms</b> share the decisions.',
      ['<b>Public &amp; private</b> sectors together', '<b>Both</b> decide what &amp; for whom', 'Planning + <b>profit &amp; welfare</b>', 'Protects <b>consumers &amp; workers</b>'],
      'Best of both systems · Efficient allocation', 'Sectors may not cooperate · Inefficient public sector', F_MX)}
{card(2, 'Socialist economy', '<b>In simple words:</b> the <b>government</b> plans and decides <b>everything</b>.',
      ['<b>Government</b> owns resources', '<b>Central authority</b> decides all', '<b>Fixed prices</b>; aim: social welfare', 'Equal <b>jobs for all</b>'],
      'Efficient use; stability · Max welfare; no monopoly', 'Bureaucracy; no freedom · Weak tech; no competition', F_CM)}

<div class="a oman" style="left:{OX}mm;top:14mm;width:{OW}mm;height:396mm;display:flex;flex-direction:column">
  <div class="hb" style="white-space:normal;font-size:24pt">04 · Oman: a mixed economy</div>
  <p style="padding:3mm 4.4mm 0;font-size:21pt">The public and private sectors work together. <span class="src">(Vision 2040, 2019; Royal Decrees)</span></p>
  <div style="height:80mm"></div>
  <div style="padding:0 4.4mm">
    <h3>Government sector</h3>
    <ul><li>Plans the economy with <b>Oman Vision 2040</b></li><li>Owns state companies through the <b>Oman Investment Authority</b></li><li>Protects consumers and workers by law</li></ul>
    <h3>Private sector</h3>
    <ul><li>Leads growth beyond oil (diversification)</li><li>Works with the state on <b>PPP</b> projects</li><li>Takes over state firms through <b>privatisation</b></li></ul>
    <p style="margin-top:6mm;background:{NAVY};color:{WHITE};padding:3.4mm 3.8mm;font-size:21.5pt;line-height:1.15"><b style="color:#F7B48C">Why is Oman mixed?</b> The state plans and owns some firms; private firms grow and work with the state.</p>
  </div>
  <div style="margin:auto 0 0;background:{ORANGE};padding:3mm 4.4mm 3.4mm;font-size:21pt;line-height:1.15">
    <div style="font-family:'Anton';font-size:22pt;color:{NAVY};line-height:1;margin-bottom:1mm">CONCLUSION</div>
    The mixed economy combines market freedom with social welfare: Oman&rsquo;s recipe.
  </div>
</div>
</div>
<script>document.fonts.ready.then(()=>{{document.body.dataset.ready='1'}});</script>
</body></html>'''
(HERE / 'poster.html').write_text(HTML)
print('ok')
