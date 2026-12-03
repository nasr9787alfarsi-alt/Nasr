#!/usr/bin/env python3
"""ECONOMY BLUEPRINTS - A2 landscape (594 x 420 mm). Same academic text as the kitchen poster, new visual concept."""
import pathlib, math, random
HERE = pathlib.Path(__file__).parent
random.seed(3)
_src = (HERE / 'lib' / 'icons_src.py').read_text()
exec(_src.split('def use(')[0])          # gear_path, ICONS (monoline icons using currentColor)

NAVY, NAVY2, GRID = '#0D2136', '#13304D', '#1C3D60'
PAPER = '#EAF2F8'; DIM = '#9DB4CB'; LINE = '#CFE3F2'
SAF, MINT, CORAL = '#FFB648', '#4FD8B4', '#FF7A66'
GOLDN = '#FFD37A'

def T(x, y, t, size=4, w=600, col=PAPER, anchor='middle', fam='IBM Plex Mono', extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" fill="{col}" font-family="{fam}"{extra}>{t}</text>'
def use(i, x, y, s=1.0, col=PAPER):
    return f'<use href="#{i}" transform="translate({x:.2f} {y:.2f}) scale({s})" style="color:{col}"/>'
L = lambda w=.45, col=LINE: f'fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"'

PH = 92
def plan_frame(col, title):
    o = [f'<rect x="1" y="1" width="178" height="{PH-2}" fill="{NAVY}" stroke="{col}" stroke-width=".5"/>']
    for x in range(7, 179, 6): o.append(f'<path d="M{x} 1 V{PH-1}" stroke="{GRID}" stroke-width=".18"/>')
    for y in range(7, PH-1, 6): o.append(f'<path d="M1 {y} H179" stroke="{GRID}" stroke-width=".18"/>')
    for (x, y, dx, dy) in ((1, 1, 1, 1), (179, 1, -1, 1), (1, PH-1, 1, -1), (179, PH-1, -1, -1)):
        o.append(f'<path d="M{x} {y+4*dy} V{y} H{x+4*dx}" fill="none" stroke="{col}" stroke-width=".9"/>')
    o.append(T(4.5, PH-3.4, title, 3.8, 600, col, anchor='start', extra=' letter-spacing=".2"'))
    o.append(T(175.5, PH-3.4, 'TOP VIEW', 3.2, 500, DIM, anchor='end'))
    return ''.join(o)

def stall(x, y, w, h, name, col, door='b'):
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{NAVY2}" {L(.5)}/>',
         f'<rect x="{x+1.4}" y="{y+1.4}" width="{w-2.8}" height="2.6" fill="none" stroke="{col}" stroke-width=".45"/>',
         f'<circle cx="{x+w*0.3}" cy="{y+h*0.55}" r="1.3" {L(.4)}/><circle cx="{x+w*0.3+3.2}" cy="{y+h*0.55}" r="1.3" {L(.4)}/>',
         T(x+w/2, y+h-2.2, name, 3.4, 600, col)]
    o.append(f'<path d="M{x+w/2-3} {y+h} H{x+w/2+3}" stroke="{NAVY}" stroke-width="1.2"/><path d="M{x+w/2-3} {y+h} A3 3 0 0 1 {x+w/2} {y+h+3}" {L(.35)}/>')
    return ''.join(o)
def person(x, y, col=PAPER):
    return f'<circle cx="{x}" cy="{y}" r="1.25" fill="{col}"/><circle cx="{x}" cy="{y}" r="2.1" fill="none" stroke="{col}" stroke-width=".3" opacity=".6"/>'
def tag(x, y, col, s=1):
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M0 -1.6 H3.4 L4.8 0 L3.4 1.6 H0Z" fill="{col}"/><circle cx="3.4" cy="0" r=".45" fill="{NAVY}"/></g>'

# ---------- MARKET plan: many competing stalls, free movement
mk = [plan_frame(SAF, 'PLAN A · MARKET BISTRO')]
mk.append(f'<path d="M6 34 H174" stroke="{DIM}" stroke-width=".35" stroke-dasharray="2 1.4"/>' + T(150, 36.6 + 2.4, 'open street', 3.6, 500, DIM))
for (x, y, w, h, n) in ((8, 6, 30, 22, 'BURGERS'), (46, 8, 26, 20, 'FALAFEL'), (80, 5, 28, 23, 'JUICE'), (116, 7, 24, 21, 'CAFÉ')):
    mk.append(stall(x, y, w, h, n, SAF))
    mk.append(tag(x + w - 7, y + 7.5, SAF, 1.05))
mk.append(f'<path d="M20 52 C35 40, 52 44, 59 31 M60 54 C76 44, 86 40, 94 31 M98 56 C112 46, 124 40, 128 31" {L(.45, SAF)} stroke-dasharray="1.2 1"/>')
for (x, y) in ((20, 52), (60, 54), (98, 56), (34, 58), (78, 60), (120, 58)):
    mk.append(person(x, y))
mk.append(T(60, 64, 'buyers choose freely', 4.0, 600, PAPER))
mk.append(f'<rect x="150" y="10" width="20" height="13" fill="none" stroke="{DIM}" stroke-width=".35" stroke-dasharray="1 .8"/>' + use('m-gov', 160, 15.8, .55, DIM) + T(160, 21.6, "little gov’t", 3.0, 600, DIM))
mk.append(T(160, 50, 'many owners', 4.2, 600, SAF) + T(160, 55.4, 'many prices', 4.2, 600, SAF))
MARKET = mk[0] + '<g transform="translate(0 6)">' + ''.join(mk[1:]) + '</g>'

# ---------- MIXED plan: public kitchen + private stalls inside a rules boundary
mx = [plan_frame(MINT, 'PLAN B · MIXED FOOD COURT')]
mx.append(f'<rect x="6" y="5" width="168" height="56" fill="none" stroke="{MINT}" stroke-width=".55" stroke-dasharray="3 1.6"/>')
mx.append(f'<rect x="60" y="2.6" width="60" height="4.8" fill="{NAVY}"/>' + T(90, 6.2, 'PLANNING &amp; RULES', 3.8, 600, MINT, extra=' letter-spacing=".3"'))
mx.append(f'<rect x="12" y="11" width="46" height="36" fill="{NAVY2}" {L(.55)}/>' + use('m-gov', 35, 24, 1.15, PAPER) + T(35, 38, 'PUBLIC KITCHEN', 4.0, 600, MINT))
mx.append(f'<rect x="12" y="11" width="46" height="4" fill="none" stroke="{MINT}" stroke-width=".45"/>')
for (x, y, n) in ((124, 11, 'PRIVATE'), (124, 33, 'CAFÉ')):
    mx.append(stall(x, y, 44, 18, n, SAF)); mx.append(tag(x + 34, y + 8, SAF, 1.0))
for (x, y) in ((74, 22), (92, 22), (110, 22), (74, 40), (92, 40), (110, 40)):
    mx.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="none" {L(.45)}/>')
mx.append(person(83, 31) + person(101, 31) + person(92, 50))
mx.append(f'<path d="M58 29 H68 M116 22 H124" {L(.5, MINT)} marker-end="url(#arM)"/>')
mx.append(f'<g transform="translate(90 55.6)"><path d="M0 -3 L2.6 -2 V.4 Q2.6 2.4 0 3.4 Q-2.6 2.4 -2.6 .4 V-2Z" fill="{MINT}"/></g>' + T(96, 56.8, 'consumer &amp; worker rights', 3.8, 600, MINT, anchor='start'))
MIXED = mx[0] + '<g transform="translate(0 8)">' + ''.join(mx[1:]) + '</g>'

# ---------- COMMAND plan: one central kitchen, one line, identical tables
cm = [plan_frame(CORAL, 'PLAN C · STATE CANTEEN')]
cm.append(f'<rect x="8" y="8" width="54" height="48" fill="{NAVY2}" {L(.6)}/>' + f'<rect x="8" y="8" width="54" height="5" fill="none" stroke="{CORAL}" stroke-width=".5"/>')
cm.append(use('m-plan', 35, 26, 1.3, PAPER) + T(35, 41, 'CENTRAL KITCHEN', 4.0, 600, CORAL) + T(35, 45.4, 'one plan for all', 3.6, 500, DIM))
cm.append(f'<rect x="64" y="10" width="3" height="44" fill="none" stroke="{CORAL}" stroke-width=".5"/>' + T(65.5, 59.4, 'one line', 3.4, 600, CORAL))
for r in range(4):
    for c in range(6):
        x, y = 76 + c * 15.6, 11 + r * 12
        cm.append(f'<rect x="{x}" y="{y}" width="9" height="5" fill="none" {L(.4)}/>' + person(x + 4.5, y + 7.6, DIM))
cm.append(f'<path d="M67 20 H74 M67 32 H74 M67 44 H74" {L(.5, CORAL)} marker-end="url(#arC)"/>')
cm.append(tag(12, 52, CORAL, 1.1) + T(19, 53.2, 'PRICE FIXED', 3.6, 600, CORAL, anchor='start'))
COMMAND = cm[0] + '<g transform="translate(0 9)">' + ''.join(cm[1:]) + '</g>'

# ---------- flowcharts (blueprint boxes)
def fbox(x, ic, lab, col):
    lines = lab.split('|')
    o = [f'<rect x="{x-15}" y="2" width="30" height="24" rx="1.2" fill="{NAVY2}" stroke="{col}" stroke-width=".55"/>',
         f'<path d="M{x-15} 5 H{x+15}" stroke="{col}" stroke-width=".35" opacity=".6"/>', use(ic, x, 11.6, .78, col)]
    for i, ln in enumerate(lines):
        o.append(T(x, (20.4 + i * 4.4) if len(lines) > 1 else 22.4, ln, 4.1, 600, PAPER, fam='Space Grotesk'))
    return ''.join(o)
def farr(x1, x2, col):
    return f'<path d="M{x1} 14 H{x2-1.6}" stroke="{col}" stroke-width=".7"/><path d="M{x2-2.6} 12.4 L{x2} 14 L{x2-2.6} 15.6Z" fill="{col}"/>'
F_MK = (fbox(17, 'm-people', 'Consumers', SAF) + farr(33, 41, SAF) + fbox(57, 'm-tag', 'Market|price', SAF) + farr(73, 81, SAF) + fbox(97, 'm-gear', 'Producers', SAF) +
        f'<path d="M97 27 V31 H17 V28" fill="none" stroke="{SAF}" stroke-width=".55" stroke-dasharray="1.3 .9"/><path d="M15.6 29.4 L17 27 L18.4 29.4Z" fill="{SAF}"/>' +
        f'<rect x="26" y="28.6" width="62" height="4.8" fill="{NAVY}"/>' + T(57, 32, 'goods for buyers who can pay', 3.7, 600, SAF, fam='Space Grotesk'))
F_MX = (fbox(17, 'm-gov', 'Public|sector', MINT) + T(37, 16, '+', 7, 700, MINT, fam='Space Grotesk') + fbox(57, 'm-tag', 'Private|sector', MINT) + farr(73, 81, MINT) + fbox(97, 'm-box', 'Goods &amp;|services', MINT) +
        f'<rect x="6" y="28.4" width="102" height="5.4" rx="2.7" fill="none" stroke="{MINT}" stroke-width=".5"/>' + T(57, 32.3, 'price mechanism + government planning', 3.7, 600, MINT, fam='Space Grotesk'))
F_CM = (fbox(17, 'm-plan', 'Central|authority', CORAL) + farr(33, 41, CORAL) + fbox(57, 'm-gear', 'State-owned|firms', CORAL) + farr(73, 81, CORAL) + fbox(97, 'm-people', 'Citizens', CORAL) +
        f'<rect x="16" y="28.4" width="82" height="5.4" rx="2.7" fill="none" stroke="{CORAL}" stroke-width=".5"/>' + T(57, 32.3, 'plan sets output &amp; fixed prices', 3.7, 600, CORAL, fam='Space Grotesk'))

# ---------- storeroom (scarcity) mini plan
STORE = (f'<rect x="1" y="1" width="78" height="44" fill="{NAVY}" stroke="{DIM}" stroke-width=".4"/>' +
         ''.join(f'<rect x="{6+i*18}" y="8" width="13" height="13" rx="1" fill="{NAVY2}" stroke="{SAF}" stroke-width=".5"/>' + use(ic, 12.5+i*18, 14.6, .7, SAF) + T(12.5+i*18, 25.4, lab, 2.5, 600, SAF)
                 for i, (ic, lab) in enumerate((('m-what', 'LAND'), ('m-hat', 'LABOUR'), ('m-gear', 'CAPITAL')))) +
         ''.join(f'<rect x="{6+i*18}" y="29" width="13" height="10" rx="1" fill="none" stroke="{DIM}" stroke-width=".4" stroke-dasharray="1 .8"/>' for i in range(2)) +
         T(12.5, 35.4, 'empty', 3.0, 600, CORAL) + T(30.5, 35.4, 'empty', 3.0, 600, CORAL) +
         f'<rect x="60" y="6" width="15" height="33" fill="{NAVY2}" stroke="{PAPER}" stroke-width=".4"/>' + T(67.5, 10.6, 'WANTS', 2.6, 600, CORAL) +
         ''.join(f'<path d="M62.5 {14+i*3} H{72.5-(i%3)*2}" stroke="{DIM}" stroke-width=".35"/>' for i in range(8)) +
         T(40, 43.2, 'scarce resources vs. unlimited wants', 2.6, 500, DIM))

OMAN = (f'<rect x="1" y="1" width="78" height="52" fill="{NAVY}" stroke="{MINT}" stroke-width=".5"/>' +
        ''.join(f'<path d="M1 {y} H79" stroke="{GRID}" stroke-width=".18"/>' for y in range(7, 53, 6)) +
        f'<circle cx="62" cy="14" r="6" fill="none" stroke="{SAF}" stroke-width=".6"/>' +
        f'<path d="M6 40 V22 H4.6 V19 H7 V20.4 H9.4 V19 H11.8 V20.4 H14.2 V19 H16.6 V20.4 H19 V19 H21.4 V22 H20 V40Z M27 40 V27 H25.8 V24.6 H28 V25.8 H30.2 V24.6 H32.4 V25.8 H34.6 V24.6 H36.8 V27 H35.6 V40Z M20 40 V30 H27 V40Z" {L(.55)}/>' +
        f'<path d="M11 40 V35 Q13 32.6 15 35 V40" {L(.5)}/>' +
        f'<path d="M1 40 H79" stroke="{MINT}" stroke-width=".5"/>' + ''.join(f'<path d="M{x} {y} q2 -1 4 0 t4 0" {L(.35, MINT)}/>' for x, y in ((6, 45), (24, 47), (42, 44), (60, 48), (12, 50))) +
        f'<path d="M46 43.4 Q55 46 66 41.4 L64 45.6 Q55 47.6 48 45.6Z" {L(.5)}/><path d="M56 43.6 V27" {L(.45)}/><path d="M48 29 Q57 24 64 39 Q57 39 52 42Z" {L(.5)}/>' +
        T(40, 51.2, 'OMAN · ELEVATION', 2.6, 600, MINT))

def svg(inner, w, h, style=''):
    return f'<svg viewBox="0 0 {w} {h}" style="display:block;overflow:visible;{style}">{inner}</svg>'
def ic(i, col):
    return f'<svg class="ic" viewBox="-6 -6 12 12" style="color:{col}"><use href="#{i}"/></svg>'

HTML = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Who's Cooking the Economy? Blueprints</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: 594mm 420mm; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:594mm;height:420mm}}
body{{font-family:'Space Grotesk',sans-serif;color:{PAPER};font-size:23pt;line-height:1.16;background:{NAVY};-webkit-print-color-adjust:exact;print-color-adjust:exact}}
b{{font-weight:700;color:#fff}}
.page{{position:relative;width:594mm;height:420mm;overflow:hidden;padding:10mm 11mm 9mm;display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr)) 128mm;grid-template-rows:auto auto auto 1fr;column-gap:6mm;row-gap:5mm}}
.bg{{position:absolute;inset:0;z-index:0}}
.page > *:not(.bg){{position:relative;z-index:1}}
.ic{{width:8.4mm;height:8.4mm;flex:none;overflow:visible}}
.mono{{font-family:'IBM Plex Mono';font-weight:600;letter-spacing:.14em;text-transform:uppercase}}
.src{{font-size:14.5pt;color:{DIM};font-weight:500;white-space:nowrap}}
.sheet{{background:rgba(19,48,77,.92);border:.4mm solid {GRID};position:relative}}
.sheet::before,.sheet::after{{content:"";position:absolute;width:5mm;height:5mm;border:.6mm solid var(--c,{DIM})}}
.sheet::before{{left:-.9mm;top:-.9mm;border-right:none;border-bottom:none}}
.sheet::after{{right:-.9mm;bottom:-.9mm;border-left:none;border-top:none}}
.num{{font-family:'Archivo';font-stretch:condensed;font-weight:900;font-size:40pt;line-height:.8;color:var(--c);}}

/* title block */
.head{{grid-column:1 / 4;display:block;border-bottom:.5mm solid {GRID};padding-bottom:4mm}}
.toprow{{display:flex;justify-content:space-between;align-items:center;margin-bottom:2.2mm}}
.kick{{font-size:15pt;color:{GOLDN}}}
.title{{font-family:'Archivo';font-stretch:expanded;font-weight:900;font-size:54pt;line-height:.98;letter-spacing:-.01em;white-space:nowrap}}
.title .a{{color:{SAF}}} .title .b{{color:{MINT}}} .title .c{{color:{CORAL}}}
.subrow{{display:flex;align-items:center;justify-content:space-between;gap:5mm;margin-top:2.6mm}}
.summary{{font-size:25pt;line-height:1.15;color:#fff;white-space:nowrap}}
.chips{{display:flex;gap:3mm}}
.chip{{font-family:'IBM Plex Mono';font-weight:600;font-size:14pt;letter-spacing:.06em;padding:1.2mm 3.4mm;border:.4mm solid {LINE};white-space:nowrap}}
.chip.f{{background:{PAPER};color:{NAVY}}}

/* intro row */
.def{{padding:4mm 5mm 4.4mm;--c:{GOLDN}}}
.def h2,.sec h2{{display:flex;align-items:flex-start;gap:3mm;font-family:'Archivo';font-weight:800;font-stretch:semi-condensed;font-size:27pt;line-height:1.02;color:#fff;margin-bottom:2.4mm}}
.store{{grid-column:2;padding:3mm;--c:{DIM};display:flex;align-items:center}}
.qrow{{display:flex;gap:2mm;margin-top:2.6mm}}
.q{{flex:1;display:flex;gap:1.6mm;align-items:center;justify-content:center;font-family:'IBM Plex Mono';font-weight:600;font-size:16pt;border:.4mm solid {GOLDN};color:{GOLDN};padding:1.4mm .6mm;white-space:nowrap}}
.q .ic{{width:6.6mm;height:6.6mm}}

/* section 3 bar */
.sec3{{grid-column:1 / 4;display:flex;align-items:center;gap:4mm;border-top:.4mm dashed {GRID};padding-top:3mm}}
.sec3 h2{{font-family:'Archivo';font-weight:800;font-stretch:semi-condensed;font-size:29pt;color:#fff;white-space:nowrap}}
.sec3 .tag{{font-size:21pt;font-style:italic;color:{DIM}}}

/* system sheets */
.sys{{display:flex;flex-direction:column;padding:0 0 3.4mm;--c:var(--k)}}
.sys .hd{{display:flex;justify-content:space-between;align-items:baseline;padding:2.6mm 4.4mm 2.4mm;border-bottom:.4mm solid var(--k)}}
.sys .hd b{{font-family:'Archivo';font-stretch:semi-condensed;font-weight:900;font-size:28pt;color:var(--k);line-height:1}}
.sys .hd span{{font-size:15pt;color:var(--k)}}
.sys .plan{{margin:3mm 3.4mm 0}}
.plain{{margin:3mm 3.4mm 0;padding:2.2mm 3.2mm;border-left:1.4mm solid var(--k);background:rgba(255,255,255,.05);font-size:22pt;line-height:1.14;min-height:30mm}}
.plain b{{color:var(--k)}}
.sys ul{{list-style:none;margin:3.2mm 4.4mm 0;font-size:24pt}}
.sys li{{position:relative;padding-left:6.4mm;margin-bottom:2mm;line-height:1.12}}
.sys li::before{{content:"";position:absolute;left:.3mm;top:2.9mm;width:3mm;height:3mm;border:.55mm solid var(--k);transform:rotate(45deg)}}
.sys .flowlbl{{margin:auto 4.4mm 1mm;font-size:13pt;color:var(--k)}}
.sys .flow{{margin:0 3.4mm}}

/* right column */
.right{{grid-column:4;grid-row:1 / 5;display:flex;flex-direction:column;gap:5mm}}
.oman{{--c:{MINT};padding:4mm 4.6mm 4mm;flex:1;display:flex;flex-direction:column}}
.oman h2{{font-family:'Archivo';font-weight:900;font-stretch:semi-condensed;font-size:28pt;line-height:1.02;color:{MINT}}}
.oman .lead{{font-size:22pt;margin:1.6mm 0 2.6mm}}
.oman h4{{display:flex;align-items:center;gap:2mm;font-family:'IBM Plex Mono';font-weight:600;font-size:15.5pt;letter-spacing:.12em;text-transform:uppercase;margin:3.4mm 0 .4mm;padding-bottom:1mm;border-bottom:.35mm solid {GRID}}}
.oman .it{{display:flex;gap:2.4mm;align-items:center;font-size:22.5pt;line-height:1.1;margin-top:2.6mm}}
.oman .it .ic{{width:7.6mm;height:7.6mm}}
.why{{margin-top:auto;border:.45mm solid {MINT};padding:2.4mm 3.2mm;font-size:21pt;line-height:1.14}}
.why b{{color:{MINT}}}
.note{{--c:{GOLDN};background:{GOLDN};color:{NAVY};padding:3.4mm 4.6mm;font-size:22.5pt;line-height:1.14;border:none}}
.note b{{color:{NAVY};font-family:'Archivo';font-weight:900;font-stretch:semi-condensed;font-size:24pt;display:block;margin-bottom:1mm}}
.note::before,.note::after{{border-color:{GOLDN}}}
</style></head>
<body><div class="page">
<svg width="0" height="0" style="position:absolute"><defs>{ICONS}
<marker id="arM" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="{MINT}"/></marker>
<marker id="arC" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L10 5L0 10z" fill="{CORAL}"/></marker>
</defs></svg>
<svg class="bg" viewBox="0 0 594 420" width="594mm" height="420mm">
  {''.join(f'<path d="M{x} 0 V420" stroke="{GRID}" stroke-width="{.32 if x % 30 == 0 else .14}"/>' for x in range(0, 595, 10))}
  {''.join(f'<path d="M0 {y} H594" stroke="{GRID}" stroke-width="{.32 if y % 30 == 0 else .14}"/>' for y in range(0, 421, 10))}
  <rect x="4" y="4" width="586" height="412" fill="none" stroke="{LINE}" stroke-width=".35"/>
</svg>

<header class="head">
  <div>
    <div class="toprow"><div class="kick mono">Economic blueprints · three kitchens, one question</div><div class="chips"><span class="chip f">BSEC1103 &middot; Principles of Economics</span><span class="chip">Chapter 2 &middot; Economic Systems</span></div></div>
    <div class="title">Who&rsquo;s Cooking <span class="b">the</span> <span class="c">Economy?</span></div>
  </div>
  <div class="subrow">
    <p class="summary">Ingredients are <b>scarce</b>. So who decides <b>what</b> to cook, <b>how</b>, and <b>for whom</b>?</p>
  </div>
</header>

<section class="right">
  <div class="sheet oman">
    <div style="display:flex;gap:3mm;align-items:flex-start"><span class="num" style="--c:{MINT}">04</span><div><h2>Oman&rsquo;s kitchen: a mixed economy</h2></div></div>
    <p class="lead">The public and private sectors work together. <span class="src">(Vision 2040, 2019; Royal Decrees)</span></p>
    {svg(OMAN, 80, 54, 'width:100%;height:auto')}
    <h4 style="color:{CORAL}">{ic('m-gov', CORAL)}Government sector</h4>
    <div class="it">{ic('m-compass', PAPER)}<span>Plans the economy with <b>Oman Vision 2040</b></span></div>
    <div class="it">{ic('m-key', PAPER)}<span>Owns state companies through the <b>Oman Investment Authority</b></span></div>
    <div class="it">{ic('m-shield', PAPER)}<span>Protects consumers and workers by law</span></div>
    <h4 style="color:{SAF}">{ic('m-tag', SAF)}Private sector</h4>
    <div class="it">{ic('m-branch', PAPER)}<span>Leads growth beyond oil (diversification)</span></div>
    <div class="it">{ic('m-bridge', PAPER)}<span>Works with the state on <b>PPP</b> projects</span></div>
    <div class="it">{ic('m-gear', PAPER)}<span>Takes over state firms through <b>privatisation</b></span></div>
    <div class="why"><b>Why is Oman mixed?</b> The state plans and owns some firms; private firms grow and work with the state.</div>
  </div>
  <div class="sheet note"><b>Chef&rsquo;s note:</b>The mixed economy combines market freedom with social welfare: Oman&rsquo;s recipe.</div>
</section>

<div class="sheet def" style="grid-column:1">
  <h2><span class="num" style="--c:{GOLDN}">01</span>What is an economic system?</h2>
  <p>The <b>way a society or government organises and shares out</b> its resources, goods and services. In short: its <b>mode of production and distribution</b>. <span class="src">(Fernando, 2026)</span></p>
</div>
<div class="sheet store">{svg(STORE, 80, 46, 'width:100%;height:auto')}</div>
<div class="sheet def" style="grid-column:3">
  <h2><span class="num" style="--c:{GOLDN}">02</span>Why every society needs one</h2>
  <p>Resources are <b>scarce</b> but wants are <b>unlimited</b>, so every society must make choices. Its system answers 3 questions: <span class="src">(Mankiw, 2021)</span></p>
  <div class="qrow"><div class="q">{ic('m-what', GOLDN)}WHAT?</div><div class="q">{ic('m-gear', GOLDN)}HOW?</div><div class="q" style="flex:1.5">{ic('m-people', GOLDN)}FOR WHOM?</div></div>
</div>

<div class="sec3"><span class="num" style="--c:{GOLDN}">03</span><h2>How each system works</h2><span class="tag">three kitchens, three ways to decide: who owns, who decides, who gets the food?</span></div>

<div class="sheet sys" style="--k:{SAF}">
  <div class="hd"><b>Market Bistro</b><span class="mono">capitalist</span></div>
  <div class="plan">{svg(MARKET, 180, PH, 'width:100%;height:auto')}</div>
  <div class="plain"><b>In simple words:</b> the <b>market</b> decides. Buyers and sellers meet through <b>prices</b>.</div>
  <ul><li><b>Private</b> ownership of resources</li><li><b>No government</b> interference</li><li>Free choice, driven by <b>profit</b></li><li>Firms <b>compete</b> and offer variety</li></ul>
  <div class="flowlbl mono">FLOWCHART</div>
  <div class="flow">{svg(F_MK, 114, 34, 'width:100%;height:auto')}</div>
</div>
<div class="sheet sys" style="--k:{MINT}">
  <div class="hd"><b>Mixed Food Court</b><span class="mono">mixed</span></div>
  <div class="plan">{svg(MIXED, 180, PH, 'width:100%;height:auto')}</div>
  <div class="plain"><b>In simple words:</b> the <b>government</b> and <b>private firms</b> share the decisions.</div>
  <ul><li><b>Public &amp; private</b> sectors together</li><li><b>Both</b> decide what &amp; for whom</li><li>Planning + <b>profit &amp; welfare</b></li><li>Protects <b>consumers &amp; workers</b></li></ul>
  <div class="flowlbl mono">FLOWCHART</div>
  <div class="flow">{svg(F_MX, 114, 34, 'width:100%;height:auto')}</div>
</div>
<div class="sheet sys" style="--k:{CORAL}">
  <div class="hd"><b>State Canteen</b><span class="mono">socialist</span></div>
  <div class="plan">{svg(COMMAND, 180, PH, 'width:100%;height:auto')}</div>
  <div class="plain"><b>In simple words:</b> the <b>government</b> plans and decides <b>everything</b>.</div>
  <ul><li><b>Government</b> owns resources</li><li><b>Central authority</b> decides all</li><li><b>Fixed prices</b>; aim: social welfare</li><li>Equal <b>jobs for all</b></li></ul>
  <div class="flowlbl mono">FLOWCHART</div>
  <div class="flow">{svg(F_CM, 114, 34, 'width:100%;height:auto')}</div>
</div>
</div>
<script>document.fonts.ready.then(()=>{{document.body.dataset.ready='1'}});</script>
</body></html>'''
(HERE / 'poster.html').write_text(HTML)
print('ok')
