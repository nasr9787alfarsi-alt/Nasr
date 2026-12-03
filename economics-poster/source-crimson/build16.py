#!/usr/bin/env python3
"""WHO DECIDES? - crimson editorial collage on economic systems. A2 landscape, all-vector."""
import pathlib, math, random
HERE = pathlib.Path(__file__).parent
R = random.Random(5)
exec((HERE / 'lib' / 'icons_src.py').read_text().split('def use(')[0])  # ICONS

PAPER, PAPER2 = '#ECEAE5', '#F6F5F2'
RED, RED2, REDD = '#A8141E', '#C21F27', '#7E0E16'
INK = '#16161A'; G1, G2, G3, G4 = '#2B2B2F', '#55555B', '#8A8A90', '#C4C4C8'
WHITE = '#FFFFFF'

def T(x, y, t, size=4, col=INK, anchor='middle', w=700, extra=''):
    return f'<text x="{x}" y="{y}" font-family="Montserrat" font-size="{size}" font-weight="{w}" fill="{col}" text-anchor="{anchor}"{extra}>{t}</text>'
def use(i, x, y, s=1.0, col=WHITE):
    return f'<use href="#{i}" transform="translate({x:.2f} {y:.2f}) scale({s})" style="color:{col}"/>'
def specks(x0, y0, w, h, n, col, op=(.03, .1), r=(.08, .25)):
    return ''.join(f'<circle cx="{x0 + R.uniform(0, w):.1f}" cy="{y0 + R.uniform(0, h):.1f}" r="{R.uniform(*r):.2f}" fill="{col}" opacity="{R.uniform(*op):.2f}"/>' for _ in range(n))

# ---------------------------------------------------------------- grayscale vintage figures (with halftone grain)
def walker(x, y, s=1.0, coat=G1, hat=True, bag=False, stride=1, face=1):
    """y = feet. ~ 26 units tall at s=1."""
    st = 2.2 * stride
    o = [f'<g transform="translate({x:.1f} {y:.1f}) scale({s * face:.3f} {s:.3f})">',
         f'<ellipse cx="0" cy=".3" rx="6" ry="1.1" fill="#000" opacity=".18"/>',
         f'<path d="M-.9 -10 L{-st:.1f} -.4 L{-st + 1.6:.1f} -.4 L.4 -8 Z" fill="{G1}"/>',
         f'<path d="M.9 -10 L{st:.1f} -.4 L{st + 1.6:.1f} -.4 L1.4 -9Z" fill="{G2}"/>',
         f'<path d="M-3 -9.6 Q-3.4 -18 -2 -19.6 Q0 -20.6 2 -19.6 Q3.4 -18 3 -9.6 Q0 -8.6 -3 -9.6Z" fill="{coat}"/>',
         f'<path d="M-.4 -19.6 L.4 -15 L1.2 -19.6Z" fill="{G4}"/>',
         f'<path d="M2.6 -18.6 Q4 -15 3.4 -11.8" stroke="{coat}" stroke-width="1.3" fill="none" stroke-linecap="round"/>',
         f'<circle cx="0" cy="-22" r="2.1" fill="{G3}"/>', f'<path d="M-1.4 -21.2 Q0 -19.8 1.6 -21" stroke="{G2}" stroke-width=".4" fill="none"/>']
    if hat:
        o.append(f'<path d="M-3.2 -23.4 H3.4 L2.4 -24 V-26 Q0 -26.8 -1.8 -26 V-24Z" fill="{INK}"/>')
    else:
        o.append(f'<path d="M-2.1 -22.4 Q-1.8 -24.6 0 -24.4 Q2 -24.6 2.1 -22.2 Q.6 -23.4 -2.1 -22.4Z" fill="{INK}"/>')
    if bag:
        o.append(f'<rect x="3" y="-11.6" width="3.4" height="4" fill="{G3}" stroke="{INK}" stroke-width=".3"/><path d="M3.6 -11.6 Q4.7 -13.4 5.8 -11.6" stroke="{INK}" stroke-width=".35" fill="none"/>')
    o.append('</g>')
    return ''.join(o)

def halftone_overlay(x, y, w, h, step=1.1, op=.22):
    return ''.join(f'<circle cx="{x + i*step + (step/2 if j % 2 else 0):.1f}" cy="{y + j*step:.1f}" r=".22" fill="#fff" opacity="{op}"/>'
                   for j in range(int(h / step)) for i in range(int(w / step)))

# ---------------------------------------------------------------- page geometry
W, H = 594, 420
WAVE = [(0, 182), (60, 168), (130, 186), (205, 170), (280, 184), (350, 166), (420, 178), (452, 172)]
def smooth(pts):
    d = f'M{pts[0][0]} {pts[0][1]}'
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]; x1, y1 = pts[i]; mx = (x0 + x1) / 2
        d += f' C{mx} {y0} {mx} {y1} {x1} {y1}'
    return d
RIGHT = [(452, 172), (446, 230), (458, 300), (448, 360), (456, 420)]
def vwave(pts):
    d = ''
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]; x1, y1 = pts[i]; my = (y0 + y1) / 2
        d += f' C{x0} {my} {x1} {my} {x1} {y1}'
    return d
RED_REGION = smooth(WAVE) + vwave(RIGHT) + f' L0 420 Z'
# paper separators between the three systems (wavy vertical strips)
def sep(x):
    pts = [(x, 172), (x - 5, 240), (x + 5, 310), (x - 4, 370), (x + 2, 420)]
    return f'<path d="M{pts[0][0]} {pts[0][1]}{vwave(pts)}" stroke="{PAPER}" stroke-width="3.2" fill="none"/>'

# second, higher ribbon: a red path snaking across the top area (paper) - the route of decisions
RIB = f'<path d="M262 12 C330 30, 250 70, 312 98 S 420 120, 452 150" stroke="{RED}" stroke-width="16" fill="none" stroke-linecap="round" opacity=".95"/>'

BG = (f'<rect width="{W}" height="{H}" fill="{PAPER}"/>' + specks(0, 0, W, H, 2400, INK) +
      ''.join(f'<path d="M{R.uniform(0,594):.0f} {R.uniform(0,420):.0f} l{R.uniform(-80,80):.0f} {R.uniform(-30,30):.0f}" stroke="{INK}" stroke-width=".2" opacity=".07"/>' for _ in range(30)))

REDS = (f'<path d="{RED_REGION}" fill="{RED}"/>' + f'<path d="{RED_REGION}" fill="url(#redsh)"/>' + specks(0, 160, 455, 260, 900, '#000', (.04, .12)) +
        sep(152) + sep(302))

# crowd along the red wave (walkers), and figures per system
def wave_y(x):
    for (x0, y0), (x1, y1) in zip(WAVE, WAVE[1:]):
        if x0 <= x <= x1:
            t = (x - x0) / (x1 - x0); t = t * t * (3 - 2 * t)
            return y0 + (y1 - y0) * t
    return WAVE[-1][1]
CROWD = ''
for x, s, kw in ((126, .78, dict(bag=True, coat=G2)), (139, .72, dict(hat=False, coat=G1, face=-1)), (150, .7, dict(bag=True, coat=G3)),
                 (262, .8, dict(coat=G1)), (271, .8, dict(coat=G2, hat=False, face=-1)),
                 ) + tuple((350 + k * 9.2, 1.0, dict(coat=G2, stride=.3)) for k in range(8)):
    CROWD += walker(x, wave_y(x) + .6, s, **kw)
# handshake between the two mixed figures
CROWD += f'<path d="M264.6 {wave_y(266) - 9.4:.1f} Q266.5 {wave_y(266) - 10.6:.1f} 268.4 {wave_y(266) - 9.4:.1f}" stroke="{G3}" stroke-width="1.2" stroke-linecap="round" fill="none"/>'
# scattered small walkers on paper (top area & right)
SCATTER = ''.join(walker(x, y, s, coat=c, hat=h, face=f, stride=st) for x, y, s, c, h, f, st in (
    (282, 64, .55, G1, True, 1, 1), (296, 40, .45, G2, False, -1, 1), (436, 102, .5, G1, True, -1, 1), (268, 150, .6, G2, True, 1, .8),
    (512, 104, .5, G1, True, 1, 1), (560, 98, .45, G2, False, -1, 1), (472, 404, .5, G1, True, 1, 1), (575, 412, .48, G2, True, -1, 1)))

# official with megaphone on the socialist edge
OFF = (walker(330, wave_y(330) + .6, 1.25, coat=INK) +
       f'<g transform="translate(334 {wave_y(330) - 16:.1f})"><path d="M0 -1 L6 -3.6 V3.6 L0 1Z" fill="{G3}" stroke="{INK}" stroke-width=".3"/></g>')

# resource tokens on the top ribbon
def token(x, y, ic, lab):
    return (f'<circle cx="{x}" cy="{y}" r="8.6" fill="{PAPER2}" stroke="{INK}" stroke-width=".5"/>' + use(ic, x, y - 1.4, .82, INK) +
            T(x, y + 6.2, lab, 2.5, INK, w=800, extra=' letter-spacing=".2"'))
TOKENS = token(290, 18, 'm-what', 'LAND') + token(326, 72, 'm-hat', 'LABOUR') + token(380, 110, 'm-gear', 'CAPITAL')

# flowcharts (white on red)
def fb(x, ic, lab):
    lines = lab.split('|')
    o = f'<rect x="{x-16.5}" y="2" width="33" height="27" fill="none" stroke="{WHITE}" stroke-width=".6"/>' + use(ic, x, 10.6, .9, WHITE)
    for i, ln in enumerate(lines):
        o += T(x, (21.4 + i * 5.2) if len(lines) > 1 else 23.6, ln, 4.9, WHITE, w=700)
    return o
def fa(x1, x2):
    return f'<path d="M{x1} 15.5 H{x2-1.8}" stroke="{WHITE}" stroke-width=".9"/><path d="M{x2-3} 13.7 L{x2} 15.5 L{x2-3} 17.3Z" fill="{WHITE}"/>'
def flow(a, b, c, mid='arrow', foot=''):
    return fb(18, *a) + (T(39, 19, '+', 8.5, WHITE, w=800) if mid == 'plus' else fa(34, 44)) + fb(60, *b) + fa(76, 86) + fb(102, *c) + foot
LIGHT = '#F6C9C4'
F_MK = flow(('m-people', 'Consumers'), ('m-tag', 'Market|price'), ('m-gear', 'Producers'),
            foot=f'<path d="M102 30 V35 H18 V31" fill="none" stroke="{LIGHT}" stroke-width=".6" stroke-dasharray="1.4 1"/><path d="M16.4 32.6 L18 30 L19.6 32.6Z" fill="{LIGHT}"/>'
                 f'<rect x="26" y="32.6" width="68" height="5" fill="{RED}"/>' + T(60, 36.6, 'goods for buyers who can pay', 4.4, LIGHT, w=700))
F_MX = flow(('m-gov', 'Public|sector'), ('m-tag', 'Private|sector'), ('m-box', 'Goods &amp;|services'), 'plus', foot=T(60, 36.4, 'price mechanism + government planning', 4.4, LIGHT, w=700))
F_CM = flow(('m-plan', 'Central|authority'), ('m-gear', 'State-owned|firms'), ('m-people', 'Citizens'), foot=T(60, 36.4, 'plan sets output &amp; fixed prices', 4.4, LIGHT, w=700))

# Oman monochrome cut-out
OMAN = (f'<rect x="0" y="0" width="80" height="50" fill="{G4}"/>' + f'<circle cx="62" cy="14" r="8" fill="{RED}"/>' +
        f'<path d="M6 40 V20 H4.6 V16.6 H7 V18 H9.4 V16.6 H11.8 V18 H14.2 V16.6 H16.6 V18 H19 V16.6 H21.4 V20 H20 V40Z M26 40 V26 H24.8 V23.4 H27 V24.6 H29.2 V23.4 H31.4 V24.6 H33.6 V23.4 H35.8 V26 H34.6 V40Z M20 40 V29 H26 V40Z" fill="{G2}"/>'
        f'<path d="M11 40 V34 Q13 31 15 34 V40Z" fill="{INK}"/>' + f'<path d="M0 40 H80 V50 H0Z" fill="{G3}"/>' +
        f'<path d="M46 42.4 Q55 45 66 40.4 L64 44.6 Q55 46.6 48 44.6Z" fill="{INK}"/><path d="M56 42.6 V26" stroke="{INK}" stroke-width=".6"/><path d="M48 28 Q57 23 64 38 Q57 38 52 41Z" fill="{PAPER2}"/>'
        + walker(40, 44, .55, coat=INK) + halftone_overlay(0, 0, 80, 50, 1.3, .18))

def svg(inner, vb, style):
    return f'<svg viewBox="{vb}" style="display:block;overflow:visible;{style}">{inner}</svg>'

COLS = [(14, 134), (162, 134), (312, 132)]
CARD_Y = 196

def card(i, name, kind, plain, bullets, plus, minus, fl):
    x, w = COLS[i]
    return f'''<div class="a card" style="left:{x}mm;top:{CARD_Y}mm;width:{w}mm;height:{420 - CARD_Y - 8}mm">
  <div class="ck">{kind}</div>
  <h2>{name}</h2>
  <p class="plain">{plain}</p>
  <ul>{''.join(f'<li>{b}</li>' for b in bullets)}</ul>
  <div class="pm"><div><i>+</i><span>{plus}</span></div><div><i>&ndash;</i><span>{minus}</span></div></div>
  <div class="fl">FLOWCHART</div>
  {svg(fl, '0 0 120 39', 'width:100%;height:auto;flex:none')}
</div>'''

HTML = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Who Decides? Economic Systems</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: 594mm 420mm; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:594mm;height:420mm}}
body{{font-family:'Montserrat',sans-serif;font-weight:500;color:{INK};font-size:19pt;line-height:1.22;background:{PAPER};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
b{{font-weight:800}}
.page{{position:relative;width:594mm;height:420mm;overflow:hidden}}
.a{{position:absolute}}
.src{{font-size:12.5pt;font-style:italic;opacity:.7;white-space:nowrap}}
.u{{text-decoration:underline;text-decoration-thickness:.35mm;text-underline-offset:1mm}}
h1{{font-weight:900;font-size:76pt;line-height:.86;letter-spacing:-.02em;color:{RED}}}
h1 span{{color:{INK}}}
.sh{{font-weight:900;font-size:26pt;line-height:1;letter-spacing:-.005em;text-transform:uppercase;margin-bottom:2.6mm}}
.card{{color:{WHITE};display:flex;flex-direction:column;padding:0 2mm 4mm}}
.card .ck{{font-weight:700;font-size:14pt;letter-spacing:.22em;color:{LIGHT}}}
.card h2{{font-weight:900;font-size:31pt;line-height:.98;text-transform:uppercase;margin:1mm 0 2.8mm}}
.card .plain{{font-size:20.5pt;line-height:1.22;font-weight:600}}
.card .plain b, .card li b{{text-decoration:underline;text-decoration-thickness:.3mm;text-underline-offset:.9mm}}
.card ul{{list-style:none;margin-top:3mm}}
.card li{{position:relative;padding-left:5mm;font-size:21pt;line-height:1.2;margin-bottom:2mm}}
.card li::before{{content:"";position:absolute;left:0;top:2.8mm;width:2.4mm;height:2.4mm;border-radius:50%;background:{WHITE}}}
.pm{{margin-top:4mm;padding-top:2.8mm;border-top:.35mm solid rgba(255,255,255,.45);font-size:19.5pt;line-height:1.2}}
.pm div{{display:flex;gap:2mm;margin-top:.8mm}}
.pm i{{font-style:normal;font-weight:900;width:3.6mm;flex:none;color:{LIGHT}}}
.fl{{margin:auto 0 1.4mm;font-weight:800;font-size:13pt;letter-spacing:.24em;color:{LIGHT}}}
.oman h3{{font-weight:800;font-size:16pt;letter-spacing:.14em;color:{RED};margin:3.4mm 0 .8mm}}
.oman li{{list-style:none;position:relative;padding-left:4.6mm;font-size:17pt;line-height:1.2;margin-bottom:1.2mm}}
.oman li::before{{content:"";position:absolute;left:0;top:2.6mm;width:2.2mm;height:2.2mm;background:{RED}}}
</style></head>
<body><div class="page">
<svg class="a" style="left:0;top:0" width="594mm" height="420mm" viewBox="0 0 594 420">
<defs>{ICONS}<linearGradient id="redsh" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".06"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></linearGradient></defs>
{BG}{RIB}{REDS}{TOKENS}{CROWD}{OFF}{SCATTER}
<g transform="translate(484 166) rotate(2)"><rect x="-1.6" y="-1.6" width="83.2" height="53.2" fill="{WHITE}"/>{OMAN}</g>
</svg>

<div class="a" style="left:14mm;top:12mm;width:246mm">
  <div style="font-weight:700;font-size:15pt;letter-spacing:.2em;color:{G2}">BSEC1103 · PRINCIPLES OF ECONOMICS · CHAPTER 2</div>
  <h1 style="margin-top:3mm">WHO<br><span>DECIDES?</span></h1>
  <div style="font-weight:800;font-size:21pt;letter-spacing:.05em;margin-top:2.6mm;text-transform:uppercase;white-space:nowrap">Economic systems <span style="color:{RED}">&amp;</span> the three central questions</div>
</div>

<div class="a" style="left:14mm;top:88mm;width:236mm;display:grid;grid-template-columns:1fr 1fr;column-gap:7mm">
  <div><div class="sh"><span style="color:{RED}">01</span> What is an economic system?</div>
  <p>The <b class="u">way a society or government organises and shares out</b> its resources, goods and services. In short: its <b>mode of production and distribution</b>. <span class="src">(Fernando, 2026)</span></p></div>
  <div><div class="sh"><span style="color:{RED}">02</span> Why every society needs one</div>
  <p>Resources are <b class="u">scarce</b> but wants are <b class="u">unlimited</b>, so every society must make choices. Its system answers 3 questions: <span class="src">(Mankiw, 2021)</span></p>
  <p style="font-weight:900;font-size:17pt;color:{RED};margin-top:1.6mm;letter-spacing:.04em;white-space:nowrap">WHAT? &nbsp;HOW? &nbsp;FOR WHOM?</p></div>
</div>

<div class="a" style="left:400mm;top:14mm;width:182mm">
  <div class="sh" style="font-size:28pt"><span style="color:{RED}">03</span> How each<br>system works</div>
  <p style="font-size:18pt">Scarce resources travel along one road. Who steers them? <b>Follow the red path</b> into three ways to decide: who owns, who decides, who gets the goods.</p>
</div>

{card(0, 'Capitalist', 'MARKET ECONOMY', '<b>In simple words:</b> the <b>market</b> decides. Buyers and sellers meet through <b>prices</b>.',
      ['<b>Private</b> ownership of resources', '<b>No government</b> interference', 'Free choice, driven by <b>profit</b>', 'Firms <b>compete</b> and offer variety'],
      'Equal opportunity for all · Innovation &amp; high growth', 'Rich richer, poor poorer · No welfare &rarr; poverty', F_MK)}
{card(1, 'Mixed', 'MIXED ECONOMY', '<b>In simple words:</b> the <b>government</b> and <b>private firms</b> share the decisions.',
      ['<b>Public &amp; private</b> sectors together', '<b>Both</b> decide what &amp; for whom', 'Planning + <b>profit &amp; welfare</b>', 'Protects <b>consumers &amp; workers</b>'],
      'Best of both systems · Efficient allocation', 'Sectors may not cooperate · Inefficient public sector', F_MX)}
{card(2, 'Socialist', 'COMMAND ECONOMY', '<b>In simple words:</b> the <b>government</b> plans and decides <b>everything</b>.',
      ['<b>Government</b> owns resources', '<b>Central authority</b> decides all', '<b>Fixed prices</b>; aim: social welfare', 'Equal <b>jobs for all</b>'],
      'Efficient use; stability · Max welfare; no monopoly', 'Bureaucracy; no freedom · Weak tech; no competition', F_CM)}

<div class="a oman" style="left:470mm;top:122mm;width:112mm;height:290mm;display:flex;flex-direction:column">
  <div class="sh" style="font-size:24pt"><span style="color:{RED}">04</span> Oman: a mixed economy</div>
  <p style="font-size:18pt">The public and private sectors work together. <span class="src">(Vision 2040, 2019; Royal Decrees)</span></p>
  <div style="height:59mm;flex:none"></div>
  <h3>GOVERNMENT SECTOR</h3>
  <ul><li>Plans the economy with <b>Oman Vision 2040</b></li><li>Owns state companies through the <b>Oman Investment Authority</b></li><li>Protects consumers and workers by law</li></ul>
  <h3>PRIVATE SECTOR</h3>
  <ul><li>Leads growth beyond oil (diversification)</li><li>Works with the state on <b>PPP</b> projects</li><li>Takes over state firms through <b>privatisation</b></li></ul>
  <p style="margin-top:2.6mm;font-size:17.5pt;line-height:1.2;border-left:1.4mm solid {RED};padding-left:3mm"><b style="color:{RED}">Why is Oman mixed?</b> The state plans and owns some firms; private firms grow and work with the state.</p>
  <div style="margin-top:auto;background:{RED};color:{WHITE};padding:3mm 4mm;font-size:18pt;line-height:1.2"><b style="font-weight:900;letter-spacing:.08em">CONCLUSION</b><br>The mixed economy combines market freedom with social welfare: Oman&rsquo;s recipe.</div>
</div>
</div>
<script>document.fonts.ready.then(()=>{{document.body.dataset.ready='1'}});</script>
</body></html>'''
(HERE / 'poster.html').write_text(HTML)
print('ok')
