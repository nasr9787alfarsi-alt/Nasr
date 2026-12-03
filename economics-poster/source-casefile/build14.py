#!/usr/bin/env python3
"""WHO DECIDES THE ECONOMY? - a case-file / dossier poster on economic systems. A2 landscape, all-vector."""
import pathlib, math, random
HERE = pathlib.Path(__file__).parent
R = random.Random(7)
exec((HERE / 'lib' / 'icons_src.py').read_text().split('def use(')[0])   # ICONS (monoline, currentColor)

PAPER, PAPER2, PAPER3 = '#E4DCCD', '#F0EADF', '#D8CDBA'
INK, INK2 = '#1E1B1A', '#3A3431'
RED, RED2 = '#7D1D1F', '#A3302C'
CREAM = '#EFE7D8'; DIM = '#9C9186'

def T(x, y, t, size=4, col=INK, anchor='middle', fam='Courier Prime', w=700, extra=''):
    return f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{anchor}"{extra}>{t}</text>'
def use(i, x, y, s=1.0, col=CREAM):
    return f'<use href="#{i}" transform="translate({x:.2f} {y:.2f}) scale({s})" style="color:{col}"/>'

# ---------------------------------------------------------------- texture helpers
def specks(w, h, n, col, op=(.05, .18), r=(.08, .3)):
    return ''.join(f'<circle cx="{R.uniform(0, w):.1f}" cy="{R.uniform(0, h):.1f}" r="{R.uniform(*r):.2f}" fill="{col}" opacity="{R.uniform(*op):.2f}"/>' for _ in range(n))
def fibres(w, h, n, col, op=.08):
    o = []
    for _ in range(n):
        x, y = R.uniform(0, w), R.uniform(0, h); a = R.uniform(0, 6.28); L = R.uniform(1.5, 6)
        o.append(f'<path d="M{x:.1f} {y:.1f} q{L/2*math.cos(a)+R.uniform(-.6,.6):.1f} {L/2*math.sin(a)+R.uniform(-.6,.6):.1f} {L*math.cos(a):.1f} {L*math.sin(a):.1f}" stroke="{col}" stroke-width=".15" fill="none" opacity="{op}"/>')
    return ''.join(o)
def torn(x, y, w, h, step=2.2, a=.9, sides='tlbr'):
    pts = []
    def edge(x0, y0, x1, y1, rough):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
        for k in range(n):
            t = k / n; jx = R.uniform(-a, a) if rough else 0; jy = R.uniform(-a, a) if rough else 0
            pts.append((x0 + (x1 - x0) * t + jx, y0 + (y1 - y0) * t + jy))
    edge(x, y, x + w, y, 't' in sides); edge(x + w, y, x + w, y + h, 'r' in sides)
    edge(x + w, y + h, x, y + h, 'b' in sides); edge(x, y + h, x, y, 'l' in sides)
    return 'M' + ' L'.join(f'{px:.2f} {py:.2f}' for px, py in pts) + 'Z'

# ---------------------------------------------------------------- halftone engine
def halftone(cx, cy, w, h, dark, step=2.0, col=INK, maxr=None, rot=0):
    maxr = maxr or step * .56
    o = []
    for iy in range(int(h / step) + 1):
        for ix in range(int(w / step) + 1):
            x = ix * step + (step / 2 if iy % 2 else 0); y = iy * step
            v = dark(x - w / 2, y - h / 2)
            if v > .04:
                o.append(f'<circle cx="{cx - w/2 + x:.2f}" cy="{cy - h/2 + y:.2f}" r="{maxr * math.sqrt(min(v, 1)):.2f}"/>')
    return f'<g fill="{col}">' + ''.join(o) + '</g>'

# big coin with embossed balance scale, lit from top-left
def coin_dark(x, y, Rr=86):
    r = math.hypot(x, y)
    if r > Rr: return 0
    if r > Rr - 7:  # milled rim
        ang = math.atan2(y, x)
        return .55 + .35 * (math.sin(ang * 60) > 0) - .25 * ((-x - y) / (Rr * 1.4))
    if Rr - 11 < r <= Rr - 7: return .92
    base = .30 + .32 * ((x + y) / (Rr * 1.5)) + .12 * (r / Rr) ** 2
    def inside(px, py):
        if -2.6 <= px <= 2.6 and -36 <= py <= 30: return True            # pillar
        if -40 <= px <= 40 and -36 <= py <= -31: return True              # beam
        if -16 <= px <= 16 and 30 <= py <= 36: return True                # base
        for sx in (-31, 31):
            if abs(px - sx) <= 13 and -4 <= py <= 2 and (py - 2) >= -((13 ** 2 - (px - sx) ** 2) ** .5) * .55: return True  # pans
            if abs((px - sx) * 1.0 - (py + 31) * (0.42 if px > sx else -0.42)) < 1.1 and -31 <= py <= -2: return True        # chains
        if math.hypot(px, py + 40) < 4.5: return True                    # finial
        return False
    if inside(x, y): return .06
    if inside(x - 1.6, y - 1.6): return .95                           # emboss shadow
    return max(.06, min(.9, base))

COIN = halftone(0, 0, 176, 176, coin_dark, step=2.05, col=INK)

# emblems for each case file (in cream on black): many / two / one centres of decision
def emb_many(x, y):
    for (cx, cy, r) in ((-44, -2, 9), (-22, 6, 6.5), (-6, -6, 8), (12, 4, 6), (30, -4, 7.5), (46, 6, 5.5), (-34, 10, 4.5), (22, 12, 4)):
        d = math.hypot(x - cx, y - cy)
        if d < r: return .25 + .55 * (1 - d / r)
    return 0
def emb_two(x, y):
    a = math.hypot(x + 11, y) < 15; b = math.hypot(x - 11, y) < 15
    if a and b: return .95
    if a or b: return .35 + .25 * (math.hypot(x, y) < 25)
    return 0
def emb_one(x, y):
    if abs(x) < 15 and abs(y) < 15: return .95 - .4 * ((x + y + 30) / 60)
    for gx in (-36, 36):
        for gy in (-9, 9):
            if abs(x - gx) < 5 and abs(y - gy) < 5: return .3
    for gx in (-48, -24, 24, 48):
        if abs(x - gx) < 4.5 and abs(y) < 4.5: return .3
    return 0
EMB = {k: halftone(0, 0, 120, 30, f, step=1.6, col=CREAM) for k, f in (('many', emb_many), ('two', emb_two), ('one', emb_one))}

# ---------------------------------------------------------------- flowcharts (cream on black)
def fb(x, ic, lab):
    lines = lab.split('|')
    o = f'<rect x="{x-16}" y="2" width="32" height="24" fill="none" stroke="{CREAM}" stroke-width=".55"/>' + use(ic, x, 10.4, .75, CREAM)
    for i, ln in enumerate(lines):
        o += T(x, (19.4 + i * 4.8) if len(lines) > 1 else 21.8, ln, 4.6, CREAM, w=700)
    return o
def fa(x1, x2):
    return f'<path d="M{x1} 14 H{x2-1.8}" stroke="{RED2}" stroke-width=".9"/><path d="M{x2-3} 12.2 L{x2} 14 L{x2-3} 15.8Z" fill="{RED2}"/>'
def flow(a, b, c, mid='arrow', foot=''):
    return fb(18, *a) + (T(39, 17.2, '+', 8, RED2) if mid == 'plus' else fa(34.5, 43.5)) + fb(60, *b) + fa(76.5, 85.5) + fb(102, *c) + foot
F_MK = flow(('m-people', 'Consumers'), ('m-tag', 'Market|price'), ('m-gear', 'Producers'),
            foot=f'<path d="M102 27 V31 H18 V28" fill="none" stroke="{RED2}" stroke-width=".6" stroke-dasharray="1.4 1"/><path d="M16.4 29.6 L18 27 L19.6 29.6Z" fill="{RED2}"/>' +
                 f'<rect x="30" y="28.8" width="60" height="4.6" fill="{INK}"/>' + T(60, 32.2, 'goods for buyers who can pay', 3.8, '#E9A79B'))
F_MX = flow(('m-gov', 'Public|sector'), ('m-tag', 'Private|sector'), ('m-box', 'Goods &amp;|services'), 'plus',
            foot=T(60, 33, 'price mechanism + government planning', 3.8, '#E9A79B'))
F_CM = flow(('m-plan', 'Central|authority'), ('m-gear', 'State-owned|firms'), ('m-people', 'Citizens'),
            foot=T(60, 33, 'plan sets output &amp; fixed prices', 3.8, '#E9A79B'))

# resource icons row (like a tally): 3 resources vs endless wants
RES = (''.join(f'<rect x="{i*25}" y="0" width="20" height="20" rx="10" fill="{RED if i==0 else INK2}"/>' + use(ic, i*25+10, 10, 1.0, CREAM) +
               T(i*25+10, 25.6, lab, 3.4, INK) for i, (ic, lab) in enumerate((('m-what', 'LAND'), ('m-hat', 'LABOUR'), ('m-gear', 'CAPITAL')))))
WANTS = ''.join(f'<rect x="{(i%7)*7.4}" y="{(i//7)*7.4}" width="5.6" height="5.6" rx="2.8" fill="{RED if i%9==0 else "#8E837A"}"/>' for i in range(28))

# Oman line sketch (ink on paper)
OMAN = (f'<path d="M4 44 V24 H2.6 V20.6 H5 V22 H7.4 V20.6 H9.8 V22 H12.2 V20.6 H14.6 V22 H17 V20.6 H19.4 V24 H18 V44Z M24 44 V30 H22.8 V27.4 H25 V28.6 H27.2 V27.4 H29.4 V28.6 H31.6 V27.4 H33.8 V30 H32.6 V44Z M18 44 V33 H24 V44Z" fill="{PAPER3}" stroke="{INK}" stroke-width=".55"/>'
        f'<path d="M9 44 V38 Q11 35 13 38 V44" fill="{INK}"/>' +
        f'<path d="M40 44 Q39.4 34 41.4 25" fill="none" stroke="{INK}" stroke-width="1"/>' +
        ''.join(f'<path d="M41.4 25 q{dx/2} {dy/2-2} {dx} {dy}" fill="none" stroke="{INK}" stroke-width=".8"/>' for dx, dy in ((-8, 3), (8, 3), (-6, -4), (6, -4), (0, -7))) +
        f'<path d="M0 44 H72" stroke="{INK}" stroke-width=".6"/>' + ''.join(f'<path d="M{x} {y} q2 -1 4 0 t4 0" stroke="{INK}" stroke-width=".4" fill="none"/>' for x, y in ((4, 48), (22, 50), (46, 48))) +
        f'<path d="M50 46.4 Q58 49 69 44 L67 48.6 Q58 50.6 52 48.6Z" fill="{INK}"/><path d="M59 46.6 V31" stroke="{INK}" stroke-width=".5"/><path d="M52 33 Q60 28 67 43 Q60 43 55 45.6Z" fill="{PAPER2}" stroke="{INK}" stroke-width=".5"/>'
        f'<circle cx="62" cy="14" r="6.5" fill="{RED}" opacity=".85"/>')

def stamp(x, y, txt, rot=-8, size=9):
    w = len(txt) * size * .6 + 8
    holes = ''.join(f'<circle cx="{R.uniform(-w/2, w/2):.1f}" cy="{R.uniform(-size*.85, size*.85):.1f}" r="{R.uniform(.2, .8):.2f}" fill="{PAPER2}"/>' for _ in range(120))
    return (f'<g transform="translate({x} {y}) rotate({rot})" opacity=".85">'
            f'<rect x="{-w/2}" y="{-size*.85}" width="{w}" height="{size*1.7}" fill="none" stroke="{RED}" stroke-width="1.1"/>'
            f'<rect x="{-w/2+1.6}" y="{-size*.85+1.6}" width="{w-3.2}" height="{size*1.7-3.2}" fill="none" stroke="{RED}" stroke-width=".4"/>'
            + T(0, size * .36, txt, size, RED, fam='Special Elite', w=400, extra=' letter-spacing=".6"') + holes + '</g>')

# ---------------------------------------------------------------- layout constants (mm)
CARD_Y, CARD_H = 196, 214
CW = 130; CX = [12, 12 + CW + 8, 12 + 2 * (CW + 8)]
OX, OW = CX[2] + CW + 10, 582 - (CX[2] + CW + 10)
OY, OH = 152, 212

def blackcard(x, y, w, h, rot):
    return (f'<g transform="rotate({rot} {x + w/2} {y + h/2})">'
            f'<path d="{torn(x + 1.4, y + 1.8, w, h, 2.6, .35)}" fill="#000" opacity=".28"/>'
            f'<path d="{torn(x, y, w, h, 2.6, .35)}" fill="{INK}"/>'
            f'<g transform="translate({x} {y})">{specks(w, h, 260, CREAM, (.03, .1))}{fibres(w, h, 60, CREAM, .05)}</g></g>')
def paper(x, y, w, h, rot, fill=PAPER2):
    return (f'<g transform="rotate({rot} {x + w/2} {y + h/2})">'
            f'<path d="{torn(x + 1.2, y + 1.6, w, h)}" fill="#000" opacity=".18"/>'
            f'<path d="{torn(x, y, w, h)}" fill="{fill}"/>'
            f'<g transform="translate({x} {y})">{specks(w, h, 160, INK, (.04, .12))}</g></g>')

ROT = [-0.7, 0.5, -0.4]
BG = (f'<rect width="594" height="420" fill="{PAPER}"/>' + specks(594, 420, 2600, INK, (.03, .14)) + fibres(594, 420, 700, INK, .07) +
      ''.join(f'<rect x="{R.uniform(0, 560):.0f}" y="{R.uniform(0, 400):.0f}" width="{R.uniform(30, 90):.0f}" height="{R.uniform(10, 40):.0f}" fill="{INK}" opacity=".025"/>' for _ in range(14)) +
      f'<path d="M0 182 Q300 176 594 186" stroke="{INK}" stroke-width=".3" opacity=".12" fill="none"/>'
      f'<rect width="594" height="420" fill="url(#vig)"/>')
SHAPES = (
    blackcard(12, 76, 140, 96, -0.6) +            # 01
    paper(160, 82, 150, 92, 0.7) +                # 02
    ''.join(blackcard(CX[i], CARD_Y, CW, CARD_H, ROT[i]) for i in range(3)) +
    paper(OX, OY, OW, OH, 0.5) +
    f'<g transform="rotate(-1.2 {OX + OW/2} 389)"><path d="{torn(OX - 2, 371, OW + 4, 37, 2.4, .4)}" fill="#000" opacity=".25" transform="translate(1.2 1.6)"/><path d="{torn(OX - 2, 371, OW + 4, 37, 2.4, .4)}" fill="{RED}"/></g>'
)

HTML = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Who Decides the Economy?</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: 594mm 420mm; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:594mm;height:420mm}}
body{{font-family:'Courier Prime',monospace;color:{INK};font-size:21pt;line-height:1.16;background:{PAPER};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
b{{font-weight:700}}
.page{{position:relative;width:594mm;height:420mm;overflow:hidden}}
.a{{position:absolute}}
.typ{{font-family:'Special Elite';font-weight:400}}
.scr{{font-family:'Mrs Saint Delafield';font-weight:400;color:{RED};line-height:.8}}
.src{{font-size:13pt;font-style:italic;opacity:.75;white-space:nowrap}}
.tab{{display:inline-block;background:{RED};color:{CREAM};font-family:'Special Elite';font-size:21pt;padding:1mm 3.4mm 1.2mm;line-height:1;white-space:nowrap}}
.dark{{color:{CREAM}}}
.dark b{{color:#fff}}
.hl{{background:{RED};color:{CREAM};padding:0 2mm}}

.kick{{font-family:'Courier Prime';font-weight:700;font-size:16pt;letter-spacing:.06em;color:{INK2}}}
.title{{font-family:'Courier Prime';font-weight:700;font-size:62pt;line-height:1;letter-spacing:-.02em;word-spacing:-.35em;white-space:nowrap}}
.title .box{{background:{RED};color:{CREAM};padding:0 3mm;margin:0 .6mm}}

.card{{padding:0 5mm 4mm;display:flex;flex-direction:column}}
.card .tab{{align-self:flex-start;margin:-4.6mm 0 0 -2mm;transform:rotate(-1.2deg)}}
.card .nm{{font-family:'Special Elite';font-size:27pt;color:#fff;margin-top:2.4mm;line-height:1}}
.card svg{{flex:none}}
.emb{{margin:1.6mm 0 .4mm;width:88% !important;align-self:center}}
.plain{{font-size:19.5pt;line-height:1.16;border-left:1.2mm solid {RED2};padding-left:3mm;margin-top:1.6mm}}
.plain b{{color:#F2B8AC}}
.card ul{{list-style:none;margin-top:2.6mm}}
.card li{{position:relative;padding-left:5.4mm;font-size:19.8pt;line-height:1.12;margin-bottom:.6mm}}
.card li::before{{content:"";position:absolute;left:0;top:2.6mm;width:2.6mm;height:2.6mm;background:{RED2}}}
.pm{{margin-top:2.4mm;padding-top:2mm;border-top:.3mm dashed {DIM};font-size:19pt;line-height:1.14}}
.pm div{{display:flex;gap:2mm;margin-top:.6mm}}
.pm i{{font-style:normal;font-weight:700;width:4mm;flex:none}}
.flowlbl{{margin:auto 0 1mm;font-family:'Special Elite';font-size:16pt;color:#E9A79B;letter-spacing:.08em}}

.oman h3{{font-family:'Special Elite';font-weight:400;font-size:25pt;line-height:1.05}}
.oman h4{{font-family:'Courier Prime';font-weight:700;font-size:17pt;letter-spacing:.1em;color:{RED};margin:1.6mm 0 .4mm}}
.oman li{{list-style:none;position:relative;padding-left:4.8mm;font-size:19.5pt;line-height:1.12;margin-bottom:.8mm}}
.oman li::before{{content:"\\2014";position:absolute;left:0;color:{RED}}}
</style></head>
<body><div class="page">
<svg class="a" style="left:0;top:0" width="594mm" height="420mm" viewBox="0 0 594 420">
<defs>{ICONS}<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".55" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#3A2A1A" stop-opacity=".28"/></radialGradient></defs>
{BG}
<g transform="translate(516 56) rotate(-12)">{COIN}</g>
<g transform="rotate(-3 466 106)"><rect x="444" y="26" width="82" height="66" fill="none" stroke="{RED}" stroke-width=".9"/></g>
{SHAPES}
<g transform="translate(322 92)">{RES}</g>
<g transform="translate(322 138) scale(.95)">{WANTS}</g>
<path d="M346 384 C330 400 300 410 262 404" stroke="{RED}" stroke-width=".9" fill="none" opacity="0"/>
<g transform="translate({OX + 58} {OY + 33}) scale(.62)">{OMAN}</g>
{stamp(OX + 30, OY + 47, 'MIXED', -12, 8)}
</svg>

<div class="a" style="left:12mm;top:12mm;width:430mm">
  <div class="kick">BSEC1103 · PRINCIPLES OF ECONOMICS · CHAPTER 2 · ECONOMIC SYSTEMS</div>
  <div class="title" style="margin-top:2mm">WHO <span class="box">DECIDES</span> THE ECONOMY?</div>
  <div class="scr" style="font-size:60pt;margin:.6mm 0 0 4mm">a case file on three economic systems</div>
</div>

<div class="a dark" style="left:12mm;top:76mm;width:140mm;height:96mm;padding:7mm 5.6mm 4mm;transform:rotate(-.6deg)">
  <span class="tab" style="position:absolute;left:-2mm;top:-4.6mm;transform:rotate(-1.5deg)">01 What is an economic system?</span>
  <p style="font-size:24pt;line-height:1.2">The <b>way a society or government organises and shares out</b> its resources, goods and services. In short: its <b>mode of production and distribution</b>. <span class="src">(Fernando, 2026)</span></p>
</div>

<div class="a" style="left:160mm;top:82mm;width:150mm;height:92mm;padding:7mm 6mm 4mm;transform:rotate(.7deg)">
  <span class="tab" style="position:absolute;left:-2mm;top:-4.4mm;transform:rotate(-1deg)">02 Why every society needs one</span>
  <p style="font-size:23pt;line-height:1.2">Resources are <b>scarce</b> but wants are <b>unlimited</b>, so every society must make choices. Its system answers 3 questions: <span class="src">(Mankiw, 2021)</span></p>
  <div style="display:flex;gap:2.4mm;margin-top:3mm">{''.join(f'<span class="typ" style="flex:{fl};text-align:center;border:.5mm solid {INK};padding:1.2mm 0;font-size:19pt">{q}</span>' for q, fl in (('WHAT?', 1), ('HOW?', 1), ('FOR WHOM?', 1.6)))}</div>
</div>

<div class="a" style="left:322mm;top:82mm;width:110mm">
  <div class="typ" style="font-size:19pt;line-height:1.1">3 resources</div>
  <div class="typ" style="font-size:19pt;margin-top:39mm;line-height:1.1">unlimited wants</div>
</div>
<div class="a scr" style="left:384mm;top:118mm;font-size:80pt;transform:rotate(-6deg)">vs.</div>
<div class="a" style="left:452mm;top:120mm;width:120mm;text-align:right">
  <div class="typ" style="background:{INK};color:{CREAM};display:inline-block;padding:1mm 3mm;font-size:17pt;transform:rotate(-2deg)">scarce resources</div>
</div>
<div class="a" style="left:168mm;top:176mm;width:260mm"><span class="scr" style="font-size:50pt">who holds the power to decide?</span></div>

<div class="a" style="left:12mm;top:178mm"><span class="tab" style="font-size:24pt;background:{INK}">03 How each system works</span></div>

{''.join(f"""<div class="a card dark" style="left:{CX[i]}mm;top:{CARD_Y}mm;width:{CW}mm;height:{CARD_H}mm;transform:rotate({ROT[i]}deg)">
  <span class="tab">FILE {'ABC'[i]} · {kind}</span>
  <div class="nm">{name}</div>
  <svg class="emb" viewBox="-60 -14 120 28" style="width:100%;height:auto;display:block">{EMB[emb]}</svg>
  <p class="plain">{plain}</p>
  <ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul>
  <div class="pm"><div><i style="color:#9FD3A8">+</i><span>{plus}</span></div><div><i style="color:#F2B8AC">&ndash;</i><span>{minus}</span></div></div>
  <div class="flowlbl">FLOWCHART</div>
  <svg viewBox="0 0 120 36" style="width:100%;height:auto;display:block">{fl}</svg>
</div>""" for i, (kind, name, emb, plain, bullets, plus, minus, fl) in enumerate((
    ('CAPITALIST', 'Capitalist economy', 'many', '<b>In simple words:</b> the <b>market</b> decides. Buyers and sellers meet through <b>prices</b>.',
     ['<b>Private</b> ownership of resources', '<b>No government</b> interference', 'Free choice, driven by <b>profit</b>', 'Firms <b>compete</b> and offer variety'],
     'Equal opportunity for all · Innovation &amp; high growth', 'Rich richer, poor poorer · No welfare &rarr; poverty', F_MK),
    ('MIXED', 'Mixed economy', 'two', '<b>In simple words:</b> the <b>government</b> and <b>private firms</b> share the decisions.',
     ['<b>Public &amp; private</b> sectors together', '<b>Both</b> decide what &amp; for whom', 'Planning + <b>profit &amp; welfare</b>', 'Protects <b>consumers &amp; workers</b>'],
     'Best of both systems · Efficient allocation', 'Sectors may not cooperate · Inefficient public sector', F_MX),
    ('SOCIALIST', 'Socialist economy', 'one', '<b>In simple words:</b> the <b>government</b> plans and decides <b>everything</b>.',
     ['<b>Government</b> owns resources', '<b>Central authority</b> decides all', '<b>Fixed prices</b>; aim: social welfare', 'Equal <b>jobs for all</b>'],
     'Efficient use; stability · Max welfare; no monopoly', 'Bureaucracy; no freedom · Weak tech; no competition', F_CM))))}

<div class="a oman" style="left:{OX}mm;top:{OY}mm;width:{OW}mm;height:{OH}mm;padding:6.4mm 5mm 4mm;transform:rotate(.5deg)">
  <span class="tab" style="position:absolute;left:-2mm;top:-4.4mm;transform:rotate(-1.4deg)">04 Case: Oman</span>
  <h3>Oman: a mixed economy</h3>
  <p style="font-size:18.5pt;line-height:1.14;margin-top:1mm">The public and private sectors work together. <span class="src">(Vision 2040, 2019; Royal Decrees)</span></p>
  <div style="height:35mm"></div>
  <h4>GOVERNMENT SECTOR</h4>
  <ul><li>Plans the economy with <b>Oman Vision 2040</b></li><li>Owns state companies through the <b>Oman Investment Authority</b></li><li>Protects consumers and workers by law</li></ul>
  <h4>PRIVATE SECTOR</h4>
  <ul><li>Leads growth beyond oil (diversification)</li><li>Works with the state on <b>PPP</b> projects</li><li>Takes over state firms through <b>privatisation</b></li></ul>
  <p style="font-size:18pt;line-height:1.14;margin-top:2mm;border-top:.3mm dashed {INK2};padding-top:1.6mm"><b style="color:{RED}">Why is Oman mixed?</b> The state plans and owns some firms; private firms grow and work with the state.</p>
</div>

<div class="a dark" style="left:{OX + 1}mm;top:373mm;width:{OW - 2}mm;padding:2.4mm 4mm;transform:rotate(-1.2deg);font-size:18.5pt;line-height:1.14">
  <b class="typ" style="font-size:20pt">Conclusion:</b> The mixed economy combines market freedom with social welfare: Oman&rsquo;s recipe.
</div>
</div>
<script>document.fonts.ready.then(()=>{{document.body.dataset.ready='1'}});</script>
</body></html>'''
(HERE / 'poster.html').write_text(HTML)
print('ok')
