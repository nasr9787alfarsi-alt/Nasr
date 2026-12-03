#!/usr/bin/env python3
"""ECONOMIC SYSTEMS - sage & peach art-deco town poster. A2 landscape, all-vector."""
import pathlib, math, random
HERE = pathlib.Path(__file__).parent
R = random.Random(9)
exec((HERE / 'lib' / 'icons_src.py').read_text().split('def use(')[0])  # ICONS

CREAM, CREAM2 = '#F4EEE1', '#FBF8F1'
SAGE, SAGE2, SAGEL, SAGED = '#7F9A7E', '#93AC90', '#C3D2BC', '#566F59'
PEACH, PEACHL, ROSE = '#E2BBA5', '#F0D8C9', '#A8705C'
INK, INK2 = '#3B3A36', '#6A675F'
STONE, STONE2 = '#B7AE9E', '#8F877A'

def T(x, y, t, size=4, col=INK, anchor='middle', fam='Federo', w=400, extra=''):
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{anchor}"{extra}>{t}</text>'
def use(i, x, y, s=1.0, col=INK):
    return f'<use href="#{i}" transform="translate({x:.2f} {y:.2f}) scale({s})" style="color:{col}"/>'

# ---------------------------------------------------------------- flat illustration kit
def rect(x, y, w, h, c, rx=0): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{c}"/>'
def poly(pts, c): return '<path d="M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + f'Z" fill="{c}"/>'
def circ(x, y, r, c, op=1): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity="{op}"/>'
def windows(x, y, cols, rows, w=2.2, h=2.8, gx=4, gy=5, c=CREAM2):
    return ''.join(rect(x + i * gx, y + j * gy, w, h, c) for i in range(cols) for j in range(rows))
def shop(x, y, w, h, awn, body=CREAM2):
    o = rect(x, y - h, w, h, body) + rect(x, y - h, w * .2, h, '#000" opacity=".06')
    n = 5
    for k in range(n):
        o += rect(x - 1 + k * (w + 2) / n, y - h - 3.4, (w + 2) / n, 3.4, awn if k % 2 == 0 else CREAM2)
    o += ''.join(circ(x - 1 + (k + .5) * (w + 2) / n, y - h, (w + 2) / n / 2, awn if k % 2 == 0 else CREAM2) for k in range(n))
    o += rect(x + w * .58, y - h * .62, w * .26, h * .62, ROSE) + rect(x + w * .1, y - h * .6, w * .36, h * .32, SAGEL)
    return o
def dome(x, y, s=1, c1=STONE, c2=SAGED):
    o = f'<g transform="translate({x} {y}) scale({s})">' + rect(-14, -2.4, 28, 2.4, STONE2) + rect(-12, -14, 24, 11.6, c1)
    o += ''.join(rect(-10 + k * 4.4, -13, 2.2, 10.6, CREAM2) for k in range(5))
    o += poly([(-13.5, -14), (0, -21), (13.5, -14)], c2) + f'<path d="M-7 -21 A7 7 0 0 1 7 -21Z" fill="{c2}"/>' + rect(-.4, -32, .8, 5, INK2) + poly([(.4, -32), (4.4, -30.6), (.4, -29.2)], ROSE)
    return o + '</g>'
def factory(x, y, s=1, c=STONE):
    o = f'<g transform="translate({x} {y}) scale({s})">' + rect(8, -24, 4, 24, STONE2) + poly([(-12, 0), (-12, -9), (-6, -13), (-6, -9), (0, -13), (0, -9), (6, -13), (6, 0)], c)
    o += rect(6, -9, 6, 9, c) + ''.join(rect(-10 + k * 5.5, -6, 3, 3, CREAM2) for k in range(3))
    o += circ(10, -28, 3.2, CREAM2, .95) + circ(13.6, -31.4, 4, CREAM2, .9) + circ(18.4, -33, 3.4, CREAM2, .85)
    return o + '</g>'
def tower(x, y, s=1):
    o = f'<g transform="translate({x} {y}) scale({s})">' + rect(-6, -34, 12, 34, SAGED) + rect(-8, -38, 16, 4, STONE2) + rect(-.4, -46, .8, 8, INK2) + poly([(.4, -46), (5, -44.4), (.4, -42.8)], ROSE)
    o += windows(-4, -31, 3, 6, 1.8, 2.6, 3, 4.6, PEACHL)
    return o + '</g>'
def block(x, y, w=10, h=16, c=STONE):
    return rect(x, y - h, w, h, c) + windows(x + 1.6, y - h + 2.4, 2, int((h - 4) / 4.6), 2, 2.4, 4, 4.6, CREAM2)
def tree(x, y, s=1, c=SAGE):
    return f'<g transform="translate({x} {y}) scale({s})">' + rect(-.7, -6, 1.4, 6, ROSE) + circ(0, -9.4, 4.6, c) + circ(-2.4, -7.6, 3, c) + circ(2.6, -7.8, 3.2, SAGED, .55) + '</g>'
def person(x, y, s=1, c=ROSE, bag=False):
    o = f'<g transform="translate({x} {y}) scale({s})">' + circ(0, -9.6, 1.6, '#C99A7E') + f'<path d="M-2.2 0 V-5.6 Q-2.2 -7.8 0 -7.8 Q2.2 -7.8 2.2 -5.6 V0Z" fill="{c}"/>'
    if bag: o += rect(2.2, -4.8, 2, 2.4, PEACH)
    return o + '</g>'
def tag(x, y, c=PEACH):
    return poly([(x, y - 1.3), (x + 3, y - 1.3), (x + 4.2, y), (x + 3, y + 1.3), (x, y + 1.3)], c) + circ(x + 3, y, .4, CREAM2)
def cloud(x, y, s=1, c=CREAM2):
    return f'<g transform="translate({x} {y}) scale({s})">' + circ(0, 0, 5, c) + circ(5.6, -2.4, 6.4, c) + circ(12, 0, 5, c) + rect(0, 0, 12, 5, c) + '</g>'

# ---------------------------------------------------------------- vignettes (circle-clipped scenes, 60x60)
def vignette(inner, cid):
    return (f'<clipPath id="{cid}"><circle cx="30" cy="30" r="29"/></clipPath><circle cx="30" cy="30" r="30" fill="{CREAM2}"/>'
            f'<g clip-path="url(#{cid})"><rect width="60" height="60" fill="{PEACHL}"/>{inner}</g><circle cx="30" cy="30" r="29" fill="none" stroke="{SAGED}" stroke-width=".7"/>')
V_MK = vignette(circ(46, 14, 5, PEACH) + rect(0, 44, 60, 16, SAGEL) + shop(5, 44, 14, 11, ROSE) + shop(23, 44, 14, 12, SAGED) + shop(41, 44, 14, 10, PEACH) +
                tag(10, 26, SAGED) + tag(29, 25, ROSE) + tag(46, 28, SAGED) + person(18, 52, 1.1, SAGED, True) + person(30, 53, 1.1, ROSE, True) + person(42, 52, 1.1, INK2, True), 'vm')
V_MX = vignette(circ(48, 12, 5, PEACH) + rect(0, 44, 60, 16, SAGEL) + dome(17, 44, .78) + shop(36, 44, 18, 12, ROSE) +
                person(26, 54, 1.1, SAGED) + person(31, 54, 1.1, ROSE) + f'<path d="M27.6 49 Q28.5 47.9 29.4 49" stroke="{INK}" stroke-width=".7" fill="none"/>' + tree(54, 44, .7), 'vx')
V_CM = vignette(rect(0, 44, 60, 16, SAGEL) + tower(30, 44, .82) + ''.join(block(x, 44, 7.6, 12, STONE) for x in (4, 13, 40.4, 49.4)) +
                ''.join(person(12 + k * 5.4, 55, .85, STONE2) for k in range(7)), 'vc')

# header town (flat skyline sitting on the band's edge)
TOWN = (cloud(18, 30, 1.3) + cloud(116, 22, 1) +
        factory(26, 92, 1.5) + block(48, 92, 11, 30, STONE) + block(60, 92, 9, 22, STONE2) + dome(92, 92, 1.25) +
        shop(116, 92, 18, 14, ROSE) + shop(136, 92, 16, 12, SAGED) + tree(158, 92, 1.2) + tree(8, 92, 1.1, SAGED) +
        rect(0, 92, 168, 3, SAGED) + ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.6:.1f}" fill="#C9A24A"/><ellipse cx="{x}" cy="{y-.8}" rx="{r}" ry="{r*.6:.1f}" fill="#E2C277"/>'
                                               for x, y, r in ((72, 90, 3.4), (72, 87.6, 3.4), (72, 85.2, 3.4), (80, 90, 3), (80, 87.8, 3))))

# signpost (three directions = three systems)
def board(y, txt, c, dirn):
    w = 46
    if dirn < 0: pts = [(-w + 2, y - 4.6), (-w - 3, y), (-w + 2, y + 4.6), (4, y + 4.6), (4, y - 4.6)]
    elif dirn > 0: pts = [(-4, y - 4.6), (w - 2, y - 4.6), (w + 3, y), (w - 2, y + 4.6), (-4, y + 4.6)]
    else: pts = [(-24, y - 4.6), (24, y - 4.6), (27, y), (24, y + 4.6), (-24, y + 4.6)]
    cx = (-w / 2 + 1) if dirn < 0 else ((w / 2 - 1) if dirn > 0 else 1.5)
    return (poly([(a + .8, b + 1) for a, b in pts], '#000" opacity=".15') + poly(pts, c) + T(cx, y + 1.8, txt, 5.2, CREAM2, extra=' letter-spacing=".4"'))
SIGN = (rect(-1.4, 0, 2.8, 64, ROSE) + circ(0, 0, 2.2, ROSE) + board(10, 'MARKET', SAGED, -1) + board(23, 'MIXED', ROSE, 0) + board(36, 'COMMAND', STONE2, 1) +
        poly([(-10, 64), (10, 64), (6, 60), (-6, 60)], SAGED))

# ribbon banner
def ribbon(cx, cy, w, h=11, c=PEACH):
    n = 5
    o = poly([(cx - w/2 - 8, cy - h/2 + 2.5), (cx - w/2 + 2, cy - h/2 + 2.5), (cx - w/2 + 2, cy + h/2 + 2.5), (cx - w/2 - 8, cy + h/2 + 2.5), (cx - w/2 - 4, cy + 2.5)], ROSE)
    o += poly([(cx + w/2 + 8, cy - h/2 + 2.5), (cx + w/2 - 2, cy - h/2 + 2.5), (cx + w/2 - 2, cy + h/2 + 2.5), (cx + w/2 + 8, cy + h/2 + 2.5), (cx + w/2 + 4, cy + 2.5)], ROSE)
    o += rect(cx - w/2, cy - h/2, w, h, c) + f'<rect x="{cx - w/2 + 1.2}" y="{cy - h/2 + 1.2}" width="{w - 2.4}" height="{h - 2.4}" fill="none" stroke="{CREAM2}" stroke-width=".35"/>'
    return o

# flowcharts (ink on sage panel)
def fb(x, ic, lab):
    lines = lab.split('|')
    o = f'<rect x="{x-16.5}" y="2" width="33" height="27" rx="2" fill="{CREAM2}"/>' + use(ic, x, 10.6, .9, SAGED)
    for i, ln in enumerate(lines):
        o += T(x, (21.4 + i * 5.2) if len(lines) > 1 else 23.6, ln, 4.8, INK, fam='Mulish', w=700)
    return o
def fa(x1, x2):
    return f'<path d="M{x1} 15.5 H{x2-1.8}" stroke="{ROSE}" stroke-width="1"/><path d="M{x2-3} 13.7 L{x2} 15.5 L{x2-3} 17.3Z" fill="{ROSE}"/>'
def flow(a, b, c, mid='arrow', foot=''):
    return fb(18, *a) + (T(39, 19, '+', 8.5, ROSE, fam='Mulish', w=800) if mid == 'plus' else fa(34, 44)) + fb(60, *b) + fa(76, 86) + fb(102, *c) + foot
F_MK = flow(('m-people', 'Consumers'), ('m-tag', 'Market|price'), ('m-gear', 'Producers'),
            foot=f'<path d="M102 30 V35 H18 V31" fill="none" stroke="{ROSE}" stroke-width=".6" stroke-dasharray="1.4 1"/><path d="M16.4 32.6 L18 30 L19.6 32.6Z" fill="{ROSE}"/>'
                 f'<rect x="26" y="32.6" width="68" height="5" fill="{SAGEL}"/>' + T(60, 36.6, 'goods for buyers who can pay', 4.4, SAGED, fam='Mulish', w=800))
F_MX = flow(('m-gov', 'Public|sector'), ('m-tag', 'Private|sector'), ('m-box', 'Goods &amp;|services'), 'plus', foot=T(60, 36.4, 'price mechanism + government planning', 4.4, SAGED, fam='Mulish', w=800))
F_CM = flow(('m-plan', 'Central|authority'), ('m-gear', 'State-owned|firms'), ('m-people', 'Citizens'), foot=T(60, 36.4, 'plan sets output &amp; fixed prices', 4.4, SAGED, fam='Mulish', w=800))

# Oman arch window
ARCH = 'M2 62 V24 Q2 8 18 4 Q26 2 30 -4 Q34 2 42 4 Q58 8 58 24 V62Z'
OMAN = (f'<clipPath id="oc"><path d="{ARCH}"/></clipPath><g clip-path="url(#oc)">' + rect(0, -6, 60, 70, PEACHL) + circ(44, 18, 7, PEACH) +
        rect(0, 46, 60, 18, SAGE2) + ''.join(f'<path d="M{x} {y} q2 -1 4 0 t4 0" stroke="{CREAM2}" stroke-width=".5" fill="none"/>' for x, y in ((6, 52), (24, 55), (40, 51), (12, 58))) +
        poly([(4, 46), (4, 28), (2.6, 28), (2.6, 25), (5, 25), (5, 26.4), (7.4, 26.4), (7.4, 25), (9.8, 25), (9.8, 26.4), (12.2, 26.4), (12.2, 25), (14.6, 25), (14.6, 26.4), (17, 26.4), (17, 25), (19.4, 25), (19.4, 28), (18, 28), (18, 46)], STONE) +
        rect(18, 34, 9, 12, STONE2) + f'<path d="M8.6 46 V40 Q11 37 13.4 40 V46Z" fill="{ROSE}"/>' +
        rect(30.2, 30, 1.2, 16, ROSE) + ''.join(f'<path d="M30.8 30 q{dx/2} {dy/2-2} {dx} {dy}" stroke="{SAGED}" stroke-width="1.3" fill="none" stroke-linecap="round"/>' for dx, dy in ((-7, 3), (7, 3), (-5, -3), (5, -3))) +
        poly([(36, 50), (56, 48), (53, 53), (38, 53)], ROSE) + rect(46, 34, .7, 15, INK2) + poly([(39, 36), (46.4, 34), (46.4, 47), (41, 47)], CREAM2) +
        '</g>' + f'<path d="{ARCH}" fill="none" stroke="{SAGED}" stroke-width="1.6"/>')

# backgrounds and bands
def scallop_bottom(y, h, n=22, amp=5):
    d = f'M0 0 H594 V{y}'
    for k in range(n, 0, -1):
        x0 = 594 * k / n; x1 = 594 * (k - 1) / n
        d += f' Q{(x0 + x1)/2:.1f} {y + amp * (1.5 if k % 3 == 0 else 1):.1f} {x1:.1f} {y}'
    return d + 'Z'
def scallop_top(y, n=26, amp=4):
    d = f'M0 420 V{y}'
    for k in range(n):
        x0 = 594 * k / n; x1 = 594 * (k + 1) / n
        d += f' Q{(x0 + x1)/2:.1f} {y - amp:.1f} {x1:.1f} {y}'
    return d + ' V420Z'
GRAIN = ''.join(f'<circle cx="{R.uniform(0,594):.1f}" cy="{R.uniform(0,420):.1f}" r="{R.uniform(.08,.25):.2f}" fill="{INK}" opacity="{R.uniform(.03,.1):.2f}"/>' for _ in range(1600))
BG = (rect(0, 0, 594, 420, CREAM) + GRAIN + f'<path d="{scallop_bottom(66, 0)}" fill="{SAGE}"/>' +
      cloud(500, 70, 1.6, CREAM) + cloud(536, 64, 1.2, CREAM) + f'<path d="{scallop_top(408)}" fill="{SAGE}"/>')

PANEL_X, PANEL_Y, PANEL_W, PANEL_H = 12, 168, 432, 230
PANEL = (f'<rect x="{PANEL_X + 1.4}" y="{PANEL_Y + 1.8}" width="{PANEL_W}" height="{PANEL_H}" rx="7" fill="#000" opacity=".1"/>'
         f'<rect x="{PANEL_X}" y="{PANEL_Y}" width="{PANEL_W}" height="{PANEL_H}" rx="7" fill="{SAGEL}"/>' +
         ''.join(f'<path d="M{PANEL_X + PANEL_W * k / 3:.1f} {PANEL_Y + 14} V{PANEL_Y + PANEL_H - 8}" stroke="{CREAM2}" stroke-width=".7"/>' for k in (1, 2)) +
         ribbon(PANEL_X + PANEL_W / 2, PANEL_Y, 150, 13))
def dashbox(x, y, w, h): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{CREAM2}" fill-opacity=".55" stroke="{INK2}" stroke-width=".55" stroke-dasharray="2.4 1.6"/>'
BOXES = (dashbox(12, 102, 160, 58) + ribbon(92, 102, 132, 11) + dashbox(278, 102, 166, 58) + ribbon(361, 102, 130, 11) +
         dashbox(452, 98, 130, 300) + ribbon(517, 98, 104, 11))

def svg(inner, vb, style):
    return f'<svg viewBox="{vb}" style="display:block;overflow:visible;{style}">{inner}</svg>'

COLW = PANEL_W / 3
def col(i, name, kind, vig, plain, bullets, plus, minus, fl):
    x = PANEL_X + COLW * i + 5
    return f'''<div class="a col" style="left:{x:.1f}mm;top:{PANEL_Y + 11}mm;width:{COLW - 10:.1f}mm;height:{PANEL_H - 15}mm">
  <div class="top">{svg(vig, '0 0 60 60', 'width:40mm;height:40mm;flex:none')}<div><div class="kind">{kind}</div><h2>{name}</h2></div></div>
  <p class="plain">{plain}</p>
  <ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul>
  <div class="pm"><div><i>+</i><span>{plus}</span></div><div><i>&ndash;</i><span>{minus}</span></div></div>
  {svg(fl, '0 0 120 39', 'width:100%;height:auto;flex:none;margin-top:auto')}
</div>'''

HTML = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Economic Systems: Who Decides?</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: 594mm 420mm; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:594mm;height:420mm}}
body{{font-family:'Mulish',sans-serif;font-weight:500;color:{INK};font-size:19pt;line-height:1.22;background:{CREAM};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
b{{font-weight:800}}
.page{{position:relative;width:594mm;height:420mm;overflow:hidden}}
.a{{position:absolute}}
.deco{{font-family:'Federo';font-weight:400}}
.rb{{font-family:'Federo';font-size:23pt;color:{SAGED};letter-spacing:.06em;text-align:center;white-space:nowrap;line-height:1}}
.src{{font-size:12.5pt;font-style:italic;color:{INK2};white-space:nowrap}}
.col{{display:flex;flex-direction:column}}
.col .top{{display:flex;gap:3.4mm;align-items:center}}
.col .kind{{font-family:'Josefin Sans';font-weight:700;font-size:13pt;letter-spacing:.22em;color:{ROSE}}}
.col h2{{font-family:'Federo';font-weight:400;font-size:36pt;line-height:1;color:{SAGED};margin-top:1mm}}
.plain{{margin-top:3mm;font-size:20.5pt;line-height:1.22;background:{CREAM2};border-radius:2mm;padding:2mm 3mm}}
.plain b{{color:{ROSE}}}
.col ul{{list-style:none;margin-top:2.6mm}}
.col li{{position:relative;padding-left:5mm;font-size:21pt;line-height:1.2;margin-bottom:1.8mm}}
.col li::before{{content:"";position:absolute;left:0;top:2.6mm;width:2.6mm;height:2.6mm;border-radius:50%;background:{ROSE}}}
.pm{{margin-top:3mm;padding-top:2.4mm;border-top:.35mm dashed {INK2};font-size:19pt;line-height:1.2}}
.pm div{{display:flex;gap:2mm;margin-top:.6mm}}
.pm i{{font-style:normal;font-weight:800;width:3.6mm;flex:none;color:{ROSE}}}
.oman h3{{font-family:'Josefin Sans';font-weight:700;font-size:16pt;letter-spacing:.16em;color:{ROSE};margin:3mm 0 .6mm}}
.oman li{{list-style:none;position:relative;padding-left:4.8mm;font-size:18pt;line-height:1.2;margin-bottom:1.2mm}}
.oman li::before{{content:"";position:absolute;left:0;top:2.5mm;width:2.4mm;height:2.4mm;border-radius:50%;background:{SAGE}}}
</style></head>
<body><div class="page">
<svg class="a" style="left:0;top:0" width="594mm" height="420mm" viewBox="0 0 594 420">
<defs>{ICONS}</defs>
{BG}
<g transform="translate(6 -2)">{TOWN}</g>
{PANEL}{BOXES}
<g transform="translate(222 98)">{SIGN}</g>
<g transform="translate(483 140) scale(1.13)">{OMAN}</g>
</svg>

<div class="a" style="left:186mm;top:10mm;width:396mm;text-align:right;color:{PEACHL}">
  <div class="deco" style="font-size:94pt;line-height:.9;letter-spacing:.04em">ECONOMIC SYSTEMS</div>
  <div class="deco" style="font-size:24pt;letter-spacing:.08em;margin-top:1.6mm;color:{CREAM2}">(who decides what, how and for whom?)</div>
</div>
<div class="a" style="left:186mm;top:70mm;width:300mm;font-family:'Josefin Sans';font-weight:700;font-size:15pt;letter-spacing:.18em;color:{SAGED}">BSEC1103 · PRINCIPLES OF ECONOMICS · CHAPTER 2</div>

<div class="a rb" style="left:26mm;top:98.6mm;width:132mm">What is an economic system?</div>
<div class="a" style="left:18mm;top:110mm;width:150mm;font-size:21.5pt;line-height:1.24">The <b>way a society or government organises and shares out</b> its resources, goods and services. In short: its <b>mode of production and distribution</b>. <span class="src">(Fernando, 2026)</span></div>

<div class="a rb" style="left:296mm;top:98.6mm;width:130mm">Why every society needs one</div>
<div class="a" style="left:284mm;top:110mm;width:154mm;font-size:20.5pt;line-height:1.22">Resources are <b>scarce</b> but wants are <b>unlimited</b>, so every society must make choices. Its system answers 3 questions: <span class="src">(Mankiw, 2021)</span>
  <div style="display:flex;gap:2.4mm;margin-top:2.6mm">{''.join(f'<span style="flex:{fl};text-align:center;background:{SAGE};color:{CREAM2};font-family:Josefin Sans;font-weight:700;font-size:16pt;padding:1.4mm 0 1mm;border-radius:6mm;letter-spacing:.06em">{q}</span>' for q, fl in (('WHAT?', 1), ('HOW?', 1), ('FOR WHOM?', 1.5)))}</div></div>

<div class="a rb" style="left:{PANEL_X + PANEL_W/2 - 75}mm;top:{PANEL_Y - 3.8}mm;width:150mm">How each system works</div>

{col(0, 'Capitalist', 'MARKET ECONOMY', V_MK, '<b>In simple words:</b> the <b>market</b> decides. Buyers and sellers meet through <b>prices</b>.',
     ['<b>Private</b> ownership of resources', '<b>No government</b> interference', 'Free choice, driven by <b>profit</b>', 'Firms <b>compete</b> and offer variety'],
     'Equal opportunity for all · Innovation &amp; high growth', 'Rich richer, poor poorer · No welfare &rarr; poverty', F_MK)}
{col(1, 'Mixed', 'MIXED ECONOMY', V_MX, '<b>In simple words:</b> the <b>government</b> and <b>private firms</b> share the decisions.',
     ['<b>Public &amp; private</b> sectors together', '<b>Both</b> decide what &amp; for whom', 'Planning + <b>profit &amp; welfare</b>', 'Protects <b>consumers &amp; workers</b>'],
     'Best of both systems · Efficient allocation', 'Sectors may not cooperate · Inefficient public sector', F_MX)}
{col(2, 'Socialist', 'COMMAND ECONOMY', V_CM, '<b>In simple words:</b> the <b>government</b> plans and decides <b>everything</b>.',
     ['<b>Government</b> owns resources', '<b>Central authority</b> decides all', '<b>Fixed prices</b>; aim: social welfare', 'Equal <b>jobs for all</b>'],
     'Efficient use; stability · Max welfare; no monopoly', 'Bureaucracy; no freedom · Weak tech; no competition', F_CM)}

<div class="a rb" style="left:465mm;top:94.6mm;width:104mm">Oman&rsquo;s economy</div>
<div class="a oman" style="left:458mm;top:106mm;width:118mm;height:288mm;display:flex;flex-direction:column">
  <div class="deco" style="font-size:24pt;color:{SAGED};line-height:1.05">Oman: a mixed economy</div>
  <p style="font-size:18pt;margin-top:1mm">The public and private sectors work together. <span class="src">(Vision 2040, 2019; Royal Decrees)</span></p>
  <div style="height:79mm;flex:none"></div>
  <h3>GOVERNMENT SECTOR</h3>
  <ul><li>Plans the economy with <b>Oman Vision 2040</b></li><li>Owns state companies through the <b>Oman Investment Authority</b></li><li>Protects consumers and workers by law</li></ul>
  <h3>PRIVATE SECTOR</h3>
  <ul><li>Leads growth beyond oil (diversification)</li><li>Works with the state on <b>PPP</b> projects</li><li>Takes over state firms through <b>privatisation</b></li></ul>
  <p style="margin-top:2.6mm;font-size:17.5pt;line-height:1.2;background:{PEACHL};padding:2.2mm 3mm;border-radius:2mm"><b style="color:{ROSE}">Why is Oman mixed?</b> The state plans and owns some firms; private firms grow and work with the state.</p>
  <div style="margin-top:auto;background:{SAGED};color:{CREAM2};padding:2.6mm 3.4mm;font-size:17.5pt;line-height:1.2;border-radius:2mm"><span class="deco" style="font-size:20pt;letter-spacing:.08em;color:{PEACHL}">Conclusion</span><br>The mixed economy combines market freedom with social welfare: Oman&rsquo;s recipe.</div>
</div>

<div class="a" style="left:12mm;top:410.4mm;width:570mm;display:flex;justify-content:space-between;font-family:'Federo';font-size:14pt;letter-spacing:.14em;color:{CREAM2}">
  <span>BSEC1103 · PRINCIPLES OF ECONOMICS</span><span>CHAPTER 2 · ECONOMIC SYSTEMS</span><span>MARKET · MIXED · COMMAND</span>
</div>
</div>
<script>document.fonts.ready.then(()=>{{document.body.dataset.ready='1'}});</script>
</body></html>'''
(HERE / 'poster.html').write_text(HTML)
print('ok')
