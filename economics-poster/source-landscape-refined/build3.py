#!/usr/bin/env python3
"""WHO'S COOKING THE ECONOMY? - A2 portrait poster (420 x 594 mm), Chapter 2 Economic Systems."""
import pathlib
HERE = pathlib.Path(__file__).parent
src = (HERE / 'lib' / 'islands_symbols.py').read_text()
exec(src.split('# ------------------------------------------------------------------ ISLANDS SCENE')[0])  # C, INK, SW, DEFS, use, pill, gear...

# ---------- palette for this poster
MK, MKD, MKS = '#D9503F', '#A93A2C', '#FBE3DC'      # market: tomato
MX_, MXD, MXS = '#2F8F7A', '#1F6B5B', '#DCEFE8'     # mixed: olive-teal
CM, CMD, CMS = '#2E4A86', '#22376A', '#E0E6F3'      # command: navy
MUST = '#F0B13B'
PAPER = '#FBF1E1'

EXTRA = f'''
<g id="toque"><circle cx="-2.3" cy="-16.3" r="2.1" fill="#fff" {SW}/><circle cx="2.3" cy="-16.3" r="2.1" fill="#fff" {SW}/><circle cx="0" cy="-17.6" r="2.4" fill="#fff" {SW}/>
  <rect x="-2.9" y="-15.6" width="5.8" height="3" rx=".4" fill="#fff" {SW}/></g>
<g id="tray"><rect x="-4.6" y="-6.4" width="9.2" height="1.3" rx=".5" fill="#B9BFCC" {SW}/><path d="M-2.4 -6.4 Q0 -9.6 2.4 -6.4Z" fill="{MUST}" {SW}/></g>
<g id="clip"><rect x="-1.6" y="-1" width="3.2" height="3.4" rx=".6" fill="#B9BFCC" {SW}/></g>
<g id="dallah">
  <path d="M-4.4 -7 Q-11 -9 -7.6 -17" fill="none" stroke="{INK}" stroke-width="1.1" stroke-linecap="round"/>
  <path d="M4.2 -8.6 Q10.6 -11 11.6 -21.4 Q10.2 -20.6 9.6 -14.6 Q8.2 -10 4 -6.8Z" fill="#E0AE4A" {SW}/>
  <path d="M-6.6 0 Q-9.6 -6.2 -4.8 -10.4 L-2.8 -16.6 Q-4 -18.4 -2 -19.2 H2 Q4 -18.4 2.8 -16.6 L4.8 -10.4 Q9.6 -6.2 6.6 0Z" fill="#E0AE4A" {SW}/>
  <path d="M-5.6 -6 H5.6" stroke="#B9862C" stroke-width=".6"/>
  <path d="M-2.6 -19.2 Q0 -24.4 2.6 -19.2Z" fill="#E0AE4A" {SW}/><circle cx="0" cy="-24.6" r=".9" fill="#E0AE4A" {SW}/>
  <rect x="-7.2" y="-.6" width="14.4" height="1.6" rx=".6" fill="#C9963A" {SW}/>
</g>
<g id="cup"><path d="M-2.4 -3.2 H2.4 L1.8 0 H-1.8Z" fill="#fff" {SW}/></g>
<g id="megaphone"><path d="M0 -1 L5 -3.4 V3.4 L0 1Z" fill="{MUST}" {SW}/><rect x="-1.6" y="-1.2" width="1.8" height="2.4" fill="{CMD}" {SW}/></g>
<g id="jar"><rect x="-8" y="-17" width="16" height="17" rx="3" fill="#EAF4F3" {SW}/><rect x="-6.4" y="-19.6" width="12.8" height="3" rx="1" style="fill:var(--lid,{MK})" {SW}/>
  <rect x="-7" y="-7.6" width="14" height="5" rx="1" fill="#fff" {SW}/></g>
<g id="ejar"><rect x="-8" y="-17" width="16" height="17" rx="3" fill="none" stroke="{INK}" stroke-width=".45" stroke-dasharray="1.2 1"/><rect x="-6.4" y="-19.6" width="12.8" height="3" rx="1" fill="none" stroke="{INK}" stroke-width=".45" stroke-dasharray="1.2 1"/></g>
'''

def T(x, y, txt, size=5, w=700, col=INK, anchor='middle', fam='', extra=''):
    f = f' font-family="{fam}"' if fam else ''
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" text-anchor="{anchor}" fill="{col}"{f}{extra}>{txt}</text>'

def bubble(x, y, txt, size=4.2, col=INK, tail='down', fill='#fff'):
    w = len(txt)*size*.5 + 5; h = size*1.6
    t = f'<path d="M{x-2} {y+h/2-.2} L{x-3.4} {y+h/2+3} L{x+1.4} {y+h/2-.2}Z" fill="{fill}" {SW}/>' if tail == 'down' else ''
    return (f'<rect x="{x-w/2:.1f}" y="{y-h/2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h/2:.1f}" fill="{fill}" {SW}/>' + t +
            f'<rect x="{x-2.2}" y="{y+h/2-1.2}" width="3.8" height="1.4" fill="{fill}"/>' + T(x, y+size*.36, txt, size, 700, col))

def floor(y, w=128, h=8):
    out = [f'<rect x="0" y="{y}" width="{w}" height="{h}" fill="#fff"/>']
    for i in range(int(w/4)+1):
        for j in range(int(h/4)):
            if (i+j) % 2 == 0:
                out.append(f'<rect x="{i*4}" y="{y+j*4}" width="4" height="4" fill="{INK}" opacity=".85"/>')
    out.append(f'<path d="M0 {y} H{w}" stroke="{INK}" stroke-width=".6"/>')
    return ''.join(out)

def scene_frame(bg):
    return f'<rect x="0" y="0" width="128" height="62" fill="{bg}"/>'

# ---------- MARKET BISTRO scene (128 x 62)
FL = 54
mk = [scene_frame(MKS), floor(FL)]
for i, (x, awn, name) in enumerate([(17, MK, 'BURGERS'), (45, MUST, 'FALAFEL'), (73, MX_, 'JUICE')]):
    mk.append(use('shop', x, FL, 1.08, f'--awn:{awn}'))
    mk.append(T(x, FL-21.6*1.08+3.1, name, 2.9, 800, '#fff'))
mk.append(use('tag', 4, FL-14.6, .95)); mk.append(use('tag', 34, FL-14.6, .95)); mk.append(use('tag', 62, FL-14.6, .95))
mk.append(bubble(20, 6.4, 'Best price!', 4.9, MKD))
mk.append(bubble(56, 6.4, 'New dish!', 4.9, MKD))
# chef at stall 2 & customers choosing
mk.append(use('person', 31, FL, .95, f'--shirt:#fff;--skin:{C["skin2"]}')); mk.append(use('toque', 31, FL, .95))
for x, sh, sk in [(94, MX_, C['skin1']), (104, CM, C['skin3'])]:
    mk.append(use('person', x, FL, .95, f'--shirt:{sh};--skin:{sk}')); mk.append(use('bag', x, FL, .95))
mk.append(bubble(99, 20, 'Which one?', 4.7, INK))
# tiny limited government
mk.append(use('gov', 120, FL, .34))
mk.append(f'<circle cx="120" cy="{FL-3.6}" r="5.6" fill="none" stroke="{CM}" stroke-width=".45" stroke-dasharray="1.1 .8"/>')
mk.append(T(114, 36.6, 'little', 4.3, 700, CMD) + T(114, 41.4, 'gov’t', 4.3, 700, CMD))
MARKET = ''.join(mk)

# ---------- STATE CANTEEN scene
cm = [scene_frame(CMS), floor(FL)]
cm.append(f'<rect x="6" y="17" width="74" height="{FL-17}" fill="#5A6FAE" {SW}/>')
cm.append(f'<rect x="3" y="11" width="80" height="7" rx="1.2" fill="{CMD}" {SW}/>')
cm.append(T(43, 16.4, 'STATE CANTEEN No. 1', 4.4, 800, '#fff'))
for r in range(2):
    for c in range(4):
        if not (r == 1 and c in (1, 2)):
            cm.append(f'<rect x="{10+c*7.6}" y="{22+r*11}" width="5" height="7" fill="#F4D67A" {SW}/>')
cm.append(f'<rect x="16" y="{FL-10}" width="9" height="10" fill="{CMD}" {SW}/>')
# fixed menu board
cm.append(f'<rect x="44" y="21" width="32" height="24" rx="1.2" fill="#FFF8EC" {SW}/>')
cm.append(T(60, 26.6, 'TODAY’S MENU', 3.8, 800, CMD))
cm.append(f'<path d="M47 28.6 H73" stroke="{INK}" stroke-width=".35"/>')
cm.append(T(60, 33.4, 'Meal A only', 4.2, 700, INK))
cm.append(T(60, 38.6, 'Price: FIXED', 4.2, 800, MK))
cm.append(T(60, 43.2, 'by central authority', 2.9, 600, CMD))
# planner on roof with megaphone
cm.append(use('person', 30, 11, .9, f'--shirt:{CMD};--skin:{C["skin1"]}'))
cm.append(use('megaphone', 33.4, 11-6.4, 1.0))
cm.append(bubble(56, 4.6, 'The plan decides!', 4.6, CMD, tail='none'))
# identical queue with trays
for i in range(4):
    x = 89 + i*9.4
    cm.append(use('person', x, FL, .95, f'--shirt:#9AAAD0;--skin:{C["skin1"] if i % 2 else C["skin2"]}'))
    cm.append(use('tray', x, FL-1.4, .95))
cm.append(T(103, 29.6, 'same meal', 4.6, 700, CMD) + T(103, 34.8, 'for all', 4.6, 700, CMD))
CANTEEN = ''.join(cm)

# ---------- MIXED FOOD COURT scene
mx = [scene_frame(MXS), floor(FL)]
mx.append(f'<path d="M6 {FL} V4 M122 {FL} V4" stroke="{INK}" stroke-width=".8"/>')
mx.append(f'<path d="M6 5 Q64 12 122 5 V11 Q64 18 6 11Z" fill="{MX_}" {SW}/>')
mx.append(T(64, 12.6, 'PLANNING &amp; RULES', 4.2, 800, '#fff'))
# public kitchen (left)
mx.append(use('gov', 24, FL, 1.25, f'--groof:{CM}'))
mx.append(T(24, FL-26.4, 'PUBLIC', 3.6, 800, CMD))
# private stalls (right)
mx.append(use('shop', 92, FL, 1.0, f'--awn:{MK}')); mx.append(T(92, FL-18.6, 'PRIVATE', 2.8, 800, '#fff'))
mx.append(use('shop', 114, FL, 1.0, f'--awn:{MUST}')); mx.append(T(114, FL-18.6, 'CAFÉ', 2.8, 800, '#fff'))
# inspector with shield & diners
mx.append(use('person', 58, FL, .95, f'--shirt:{MXD};--skin:{C["skin2"]}'))
mx.append(use('i-shield', 61.6, FL-5, .55))
mx.append(bubble(56, 25, 'Fair for all!', 4.7, MXD))
mx.append(use('person', 47, FL, .9, f'--shirt:{MK};--skin:{C["skin3"]}')); mx.append(use('tray', 47, FL-1.4, .9))
mx.append(use('person', 69, FL, .9, f'--shirt:{CM};--skin:{C["skin1"]}')); mx.append(use('tray', 69, FL-1.4, .9))
MIXED = ''.join(mx)

# ---------- PANTRY (intro centre) 104 x 64
p = []
p.append(f'<rect x="8" y="9" width="88" height="48" rx="2" fill="#B98552" {SW}/>')
p.append(f'<rect x="11" y="12" width="82" height="42" fill="#F3E2C6" {SW}/>')
p.append(f'<rect x="11" y="32" width="82" height="2.6" fill="#B98552" {SW}/>')
p.append(f'<rect x="20" y="1" width="64" height="9" rx="2" fill="{MK}" {SW}/>')
p.append(T(52, 7.6, 'PANTRY: LIMITED STOCK', 4.6, 800, '#fff'))
for x, ic, lab, lid in [(27, 'i-wheat', 'LAND', MUST), (52, 'i-hat', 'LABOUR', MK), (77, 'i-how', 'CAPITAL', CM)]:
    p.append(use('jar', x, 32, 1.0, f'--lid:{lid}'))
    p.append(use(ic, x, 20.6, .95))
    p.append(T(x, 28.5, lab, 2.9, 800, INK))
p.append(use('ejar', 27, 54, 1.0)); p.append(use('ejar', 52, 54, 1.0))
p.append(T(39.5, 46, 'empty!', 4.2, 800, MKD))
# unlimited wants receipt spilling out
p.append(f'<path d="M66 37 H86 V58 Q84 60 82 58 Q80 56 78 58 Q76 60 74 58 Q72 56 70 58 Q68 60 66 58Z" fill="#fff" {SW}/>')
p.append(T(76, 41.6, 'WANTS', 3.4, 800, MKD))
for i in range(5):
    p.append(f'<path d="M68 {44.6+i*2.4} H{84-(i % 3)*3}" stroke="{INK}" stroke-width=".35"/>')
p.append(f'<path d="M80 58 Q90 62 96 58 Q100 56 101 61" fill="none" stroke="{INK}" stroke-width=".35" stroke-dasharray="1 .8"/>')
p.append(T(52, 63.6, 'scarce resources vs. unlimited wants', 4.2, 700, INK))
PANTRY = ''.join(p)

# ---------- TICKET-RAIL FLOWCHARTS (118 x 44)
def ticket(x, ic, lines, col, w=34):
    zz = ''.join(f' L{x-w/2+(k+1)*w/10:.2f} {29 + (1.4 if k % 2 == 0 else 0)}' for k in range(10))
    body = f'<path d="M{x-w/2} 5 H{x+w/2} V29{zz.replace(f"L{x+w/2:.2f}", "L"+f"{x+w/2:.2f}")} L{x-w/2} 29Z" fill="#fff" {SW}/>'
    body = f'<path d="M{x-w/2} 5 H{x+w/2} V29.7' + ''.join(f' L{x+w/2-(k+1)*w/10:.2f} {29.7 + (1.4 if k % 2 == 0 else 0)}' for k in range(10)) + f'Z" fill="#fff" {SW}/>'
    out = [body, f'<rect x="{x-w/2}" y="5" width="{w}" height="2.4" fill="{col}"/>', use('clip', x, 3.4, 1.0), use(ic, x, 11.6, .8)]
    for i, ln in enumerate(lines):
        out.append(T(x, (22.2 + i*5.5) if len(lines) > 1 else 24.6, ln, 5.5, 700, INK))
    return ''.join(out)

def arr(x1, x2, y, col, lab=''):
    o = f'<path d="M{x1} {y} H{x2-1.8}" stroke="{col}" stroke-width=".9"/><path d="M{x2-2.8} {y-1.8} L{x2} {y} L{x2-2.8} {y+1.8}Z" fill="{col}"/>'
    return o

def rail():
    return (f'<path d="M1 2.4 H117" stroke="#8C93A3" stroke-width="1.3" stroke-linecap="round"/>'
            f'<rect x="-2" y="-3.2" width="27" height="5.2" rx="2.6" fill="{INK}"/>' + T(11.5, .7, 'FLOWCHART', 3.9, 800, '#FFF6E6', extra=' letter-spacing=".35"'))

FLOW_MK = (rail() + ticket(18, 'i-whom', ['Consumers'], MK) + arr(35.4, 42.6, 17, MKD) + ticket(59, 'i-tag', ['Market', 'price'], MK) +
           arr(76.4, 83.6, 17, MKD) + ticket(100, 'i-how', ['Producers'], MK) +
           f'<path d="M100 32.6 V36.6 H18 V33.4" fill="none" stroke="{MKD}" stroke-width=".8"/><path d="M16.2 34.6 L18 31.8 L19.8 34.6Z" fill="{MKD}"/>' +
           f'<rect x="21" y="33.8" width="76" height="6.4" fill="#FFFBF4"/>' + T(59, 38.9, 'goods for buyers who can pay', 5.0, 700, MKD))
FLOW_CM = (rail() + ticket(18, 'i-plan', ['Central', 'authority'], CM) + arr(35.4, 42.6, 17, CMD) + ticket(59, 'i-how', ['State-owned', 'firms'], CM) +
           arr(76.4, 83.6, 17, CMD) + ticket(100, 'i-whom', ['Citizens'], CM) +
           f'<rect x="16" y="33.8" width="86" height="6.4" rx="3.2" fill="{CM}"/>' + T(59, 38.9, 'plan sets output &amp; fixed prices', 5.0, 700, '#fff'))
FLOW_MX = (rail() + ticket(18, 'i-gov', ['Public', 'sector'], MX_) + T(38.8, 20.4, '+', 9, 800, MXD) + ticket(59, 'i-tag', ['Private', 'sector'], MX_) +
           arr(76.4, 83.6, 17, MXD) + ticket(100, 'i-what', ['Goods &amp;', 'services'], MX_) +
           f'<rect x="4" y="33.8" width="110" height="6.4" rx="3.2" fill="{MX_}"/>' + T(59, 38.9, 'price mechanism + government planning', 5.0, 700, '#fff'))

def svg(inner, w, h, cls='', style=''):
    return f'<svg class="{cls}" viewBox="0 0 {w} {h}" width="{w}mm" height="{h}mm" style="display:block;overflow:visible;{style}">{inner}</svg>'

def ic(i, s=1.0):
    return f'<svg class="ic" viewBox="-6 -6 12 12"><use href="#{i}" transform="scale({s})"/></svg>'

def plate(n, col=INK):
    return f'<span class="plate" style="--pc:{col}"><span>{n}</span></span>'

ARCH = 'M4 54 V22 Q4 8 22 4 Q34 1.6 40 -4 Q46 1.6 58 4 Q76 8 76 22 V54Z'
OMAN_ART = (f'<clipPath id="archc"><path d="{ARCH}"/></clipPath><g clip-path="url(#archc)"><rect x="0" y="-6" width="80" height="62" fill="#F4D9A8"/>'
            f'<circle cx="62" cy="13" r="7" fill="#F4A94A" opacity=".8"/>'
            f'<path d="M0 40 H80 V51 Q80 54 77 54 H3 Q0 54 0 51Z" fill="#3C93A0"/>' + waves(43, 2, 78, step=7, amp=.7, op=.5) +
            f'<path d="M2 40 Q16 31 40 32 Q54 33 64 40Z" fill="#EFD9AE" {SW}/>' +
            use('fort', 26, 37, .9) + use('palm', 10, 38, .8) + use('dhow', 62, 50, .7) + use('dallah', 54, 37.6, .62) + use('cup', 61, 37.6, .7) + '</g>' +
            f'<path d="{ARCH}" fill="none" stroke="{INK}" stroke-width=".7"/><path d="M1 54 V21 Q1 5.6 21 1.2 Q33 -1.2 40 -7.6 Q47 -1.2 59 1.2 Q79 5.6 79 21 V54" fill="none" stroke="{MX_}" stroke-width="1.6"/>')

HTML = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Who's Cooking the Economy?</title>
<link rel="stylesheet" href="fonts/fonts.css">
<style>
@page {{ size: 594mm 420mm; margin: 0; }}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:594mm;height:420mm}}
body{{font-family:'Bricolage Grotesque',sans-serif;font-stretch:semi-condensed;color:{INK};font-size:24pt;line-height:1.13;background:{PAPER};
  -webkit-print-color-adjust:exact;print-color-adjust:exact}}
svg text{{font-family:'Bricolage Grotesque';font-stretch:semi-condensed}}
b{{font-weight:700}}
.page{{position:relative;width:594mm;height:420mm;overflow:hidden;display:grid;grid-template-columns:426mm 1fr;grid-template-rows:auto 1fr;column-gap:7mm;row-gap:5mm;padding:9mm 11mm 10mm}}
.page > header{{grid-column:1 / -1}}
.left,.right{{display:flex;flex-direction:column;justify-content:space-between;gap:5mm;min-height:0}}
.page > *{{flex-shrink:0}}
.ic{{width:9mm;height:9mm;flex:none;overflow:visible}}
.plate{{width:13.5mm;height:13.5mm;border-radius:50%;background:#fff;border:.55mm solid {INK};box-shadow:inset 0 0 0 1.2mm #fff, inset 0 0 0 1.6mm var(--pc);display:inline-flex;align-items:center;justify-content:center;flex:none}}
.plate span{{font-family:'Shrikhand';font-size:25pt;color:var(--pc);line-height:1;transform:translateY(.4mm)}}
.src{{font-size:16pt;color:#6a6f7d;font-weight:500;white-space:nowrap}}
.box{{background:#FFFBF4;border:.6mm solid {INK};border-radius:4.5mm;box-shadow:1.3mm 1.3mm 0 {INK}}}
h2.sh{{display:flex;align-items:center;gap:2.6mm;font-weight:800;font-size:28pt;line-height:1;white-space:nowrap;letter-spacing:-.01em}}

/* header */
header{{display:grid;grid-template-columns:1fr 52mm;column-gap:4mm;align-items:center}}
.title{{font-family:'Shrikhand';font-size:68pt;line-height:1;color:{MK};-webkit-text-stroke:.5mm {INK};text-shadow:1.2mm 1.2mm 0 {INK};letter-spacing:.2mm;white-space:nowrap}}
.title em{{font-style:normal;color:{MX_}}} .title u{{text-decoration:none;color:{CM}}}
.subrow{{display:flex;align-items:center;gap:8mm;margin-top:2.6mm}}
.summary{{font-size:27pt;margin-top:0;line-height:1.12;white-space:nowrap}}
.summary b{{font-weight:800}}
.chips{{display:flex;gap:3.5mm;margin-top:0}}
.chip{{white-space:nowrap;font-size:22pt;font-weight:700;padding:.8mm 4mm 1.1mm;border-radius:10mm;border:.5mm solid {INK};background:#fff;line-height:1.1}}
.chip.dark{{background:{INK};color:#FFF6E6}}

/* intro */
.intro{{display:grid;grid-template-columns:minmax(0,1fr) 98mm minmax(0,1fr);column-gap:5mm;align-items:stretch}}
.recipe{{padding:4mm 5mm 4.6mm;font-size:27pt;line-height:1.12}}
.order{{padding:4mm 5mm 4.6mm;font-size:27pt;line-height:1.12}}
.qrow{{display:flex;gap:2mm;margin-top:1.8mm}}
.q{{flex:1;display:flex;gap:1.2mm;justify-content:center;align-items:center;white-space:nowrap;background:#fff;border:.45mm solid {INK};border-radius:3mm;padding:1.8mm .6mm;font-weight:800;font-size:22pt}}
.q .ic{{width:8.5mm;height:8.5mm}}

/* kitchens */
.kitchens{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));column-gap:5mm;position:relative;flex:1}}
.kitwrap{{display:flex;flex-direction:column;gap:3mm;flex:1;min-height:0}}
.sec3{{padding:0 1mm}}
.sec3 .tag{{margin-left:4mm;font-size:22pt;font-weight:500;font-style:italic;color:#4a4f5e;letter-spacing:0}}
.vtab{{position:absolute;left:-10.4mm;top:0;bottom:0;width:9.4mm;display:flex;flex-direction:column-reverse;align-items:center;justify-content:center;gap:2mm}}
.vtab span{{writing-mode:vertical-rl;transform:rotate(180deg);font-weight:800;font-size:23pt;white-space:nowrap;line-height:1}}
.vtab .plate{{width:9mm;height:9mm}} .vtab .plate span{{writing-mode:horizontal-tb;transform:none;font-family:'Shrikhand';font-size:17pt;font-weight:400}}
.kit{{overflow:hidden;display:flex;flex-direction:column}}
.kit .sign{{display:flex;justify-content:space-between;align-items:baseline;white-space:nowrap;padding:2.4mm 4mm 2.6mm;color:#fff;border-bottom:.6mm solid {INK}}}
.kit .sign b{{font-family:'Shrikhand';font-weight:400;font-size:28pt;line-height:1}}
.kit .sign span{{font-size:20pt;font-weight:700;opacity:.95}}
.kit .art{{border-bottom:.6mm solid {INK}}}
.kit .plain{{margin:3.4mm 3.6mm 0;padding:2.4mm 3.4mm;min-height:33mm;background:color-mix(in srgb,var(--k) 13%,#fff);border:.45mm solid var(--k);border-radius:3mm;font-size:23.5pt;line-height:1.14}}
.kit .plain b{{color:var(--kd)}}
.kit ul{{list-style:none;padding:0 4mm;font-size:26pt;margin:3mm 0 2mm}}
.kit li{{padding-left:7mm;position:relative;line-height:1.1;margin:1.8mm 0}}
.kit li::before{{content:"";position:absolute;left:.4mm;top:3.4mm;width:3.6mm;height:3.6mm;border-radius:50%;background:var(--k);border:.35mm solid {INK}}}
.kit .flowlbl{{margin:1.2mm 4mm .2mm;font-size:15pt;font-weight:800;letter-spacing:.12em;color:var(--kd)}}
.kit .flow{{margin:auto 2.4mm 3.5mm;width:calc(100% - 4.8mm) !important;height:auto !important}}

/* chalkboard */
.chalk{{background:#26342F;color:#F3EEE2;border:2mm solid #A9754A;border-radius:4mm;box-shadow:1.3mm 1.3mm 0 {INK};padding:2.6mm 4.4mm 2.4mm;outline:.6mm solid {INK};outline-offset:0}}
.chalk h2{{display:flex;align-items:center;gap:2.8mm;font-weight:800;font-size:28pt;line-height:1;margin-bottom:1.4mm}}
.chalk h2 .s{{margin-left:auto;font-size:16pt;font-weight:500;color:#C9CFC4}}
.cg{{display:grid;grid-template-columns:63mm repeat(3,minmax(0,1fr))}}
.cg > div{{padding:2.6mm 3mm;white-space:nowrap;font-size:24pt;border-top:.35mm dashed rgba(243,238,226,.35);display:flex;align-items:center;gap:2.2mm}}
.cg .hd{{font-family:'Shrikhand';font-size:24pt;border-top:none;justify-content:center;padding-top:0;padding-bottom:.4mm}}
.cg .lab{{font-weight:800;font-size:25pt}}
.cg .lab .ic{{width:10mm;height:10mm;background:#F3EEE2;border-radius:50%;padding:.6mm}}

/* oman */
.oman{{position:relative;background:#FFF3DC;padding:4mm 4.6mm 4.6mm;display:flex;flex-direction:column;border-color:{MXD};box-shadow:1.3mm 1.3mm 0 {MXD};flex:1}}
.oman .top{{display:flex;align-items:flex-start;gap:3mm;order:-1}}
.oman h2{{font-family:'Shrikhand';font-weight:400;font-size:25pt;color:{MXD};line-height:1;white-space:nowrap}}
.oman .lead{{font-size:23pt;line-height:1.08}}
.oman h4{{font-size:25pt;font-weight:800;margin:2.6mm 0 0;display:flex;align-items:center;gap:2mm}}
.oman .it{{display:flex;gap:2.4mm;align-items:center;line-height:1.1;margin-top:1.8mm;font-size:23pt}}
.oman .it .ic{{width:9.5mm;height:9.5mm}}
.oman .why{{margin-top:auto;background:color-mix(in srgb,{MX_} 14%,#fff);border:.45mm solid {MX_};border-radius:3mm;padding:2.4mm 3.2mm;font-size:22.5pt;line-height:1.14}}
.oman .why b{{color:{MXD}}}
.arch{{position:absolute;left:-.6mm;right:-.6mm;top:-5.4mm;height:5.4mm;overflow:visible}}

/* conclusion + refs */
.concl{{display:flex;flex-wrap:wrap;align-items:center;column-gap:3mm;row-gap:1mm;background:{MUST};border:.6mm solid {INK};border-radius:5mm;padding:3mm 4.6mm;font-size:24pt;line-height:1.12;box-shadow:1.3mm 1.3mm 0 {INK}}}
.concl b{{font-family:'Shrikhand';font-weight:400;font-size:25.5pt;white-space:nowrap}}
</style></head>
<body><div class="page">
<svg width="0" height="0" style="position:absolute"><defs>{DEFS}{EXTRA}</defs></svg>

<header>
  <div>
    <div class="title">Who&rsquo;s Cooking <em>the</em> <u>Economy?</u></div>
    <div class="subrow"><p class="summary">Ingredients are <b>scarce</b>. So who decides <b>what</b> to cook, <b>how</b>, and <b>for whom</b>?</p>
    <div class="chips"><span class="chip dark">BSEC1103 &middot; Principles of Economics</span><span class="chip">Chapter 2 &middot; Economic Systems</span></div></div>
  </div>
  {svg(use('person', 23, 46, 2.2, f'--shirt:#fff;--skin:{C["skin2"]}') + use('toque', 23, 46, 2.2) + use('i-what', 36, 30, 1.2) +
       f'<path d="M4 46 H42" stroke="{INK}" stroke-width=".8"/>' + use('tray', 9.5, 39, 1.3), 46, 48, style='width:44mm;height:45.9mm')}
</header>

<div class="left">
<section class="intro">
  <div class="box recipe">
    <h2 class="sh">{plate(1, MK)}What is an economic system?</h2>
    <p style="margin-top:1.6mm">The <b>way a society or government organises and shares out</b> its resources, goods and services. In short: its <b>mode of production and distribution</b>. <span class="src">(Fernando, 2026)</span></p>
  </div>
  {svg(PANTRY, 104, 65, style='width:98mm;height:61.3mm;align-self:center;justify-self:center')}
  <div class="box order">
    <h2 class="sh">{plate(2, MX_)}Why every society needs one</h2>
    <p style="margin-top:1.6mm">Resources are <b>scarce</b> but wants are <b>unlimited</b>, so every society must make choices. Its system answers 3 questions: <span class="src">(Mankiw, 2021)</span></p>
    <div class="qrow"><div class="q">{ic('i-what')}WHAT?</div><div class="q">{ic('i-how')}HOW?</div><div class="q" style="flex:1.6">{ic('i-whom')}FOR WHOM?</div></div>
  </div>
</section>

<div class="kitwrap">
<h2 class="sh sec3">{plate(3, CM)}How each system works<span class="tag">three kitchens, three ways to decide: who owns, who decides, who gets the food?</span></h2>
<section class="kitchens">
  <div class="box kit" style="--k:{MK};--kd:{MKD}">
    <div class="sign" style="background:{MK}"><b>Market Bistro</b><span>capitalist</span></div>
    <div class="art"><svg viewBox="0 0 128 62" style="display:block;width:100%;height:auto">{MARKET}</svg></div>
    <div class="plain"><b>In simple words:</b> the <b>market</b> decides. Buyers and sellers meet through <b>prices</b>.</div>
    <ul><li><b>Private</b> ownership of resources</li><li><b>No government</b> interference</li><li>Free choice, driven by <b>profit</b></li><li>Firms <b>compete</b> and offer variety</li></ul>
    {svg(FLOW_MK, 118, 40, 'flow')}
  </div>
  <div class="box kit" style="--k:{MX_};--kd:{MXD}">
    <div class="sign" style="background:{MX_}"><b>Mixed Food Court</b><span>mixed</span></div>
    <div class="art"><svg viewBox="0 0 128 62" style="display:block;width:100%;height:auto">{MIXED}</svg></div>
    <div class="plain"><b>In simple words:</b> the <b>government</b> and <b>private firms</b> share the decisions.</div>
    <ul><li><b>Public &amp; private</b> sectors together</li><li><b>Both</b> decide what &amp; for whom</li><li>Planning + <b>profit &amp; welfare</b></li><li>Protects <b>consumers &amp; workers</b></li></ul>
    {svg(FLOW_MX, 118, 40, 'flow')}
  </div>
  <div class="box kit" style="--k:{CM};--kd:{CMD}">
    <div class="sign" style="background:{CM}"><b>State Canteen</b><span>socialist</span></div>
    <div class="art"><svg viewBox="0 0 128 62" style="display:block;width:100%;height:auto">{CANTEEN}</svg></div>
    <div class="plain"><b>In simple words:</b> the <b>government</b> plans and decides <b>everything</b>.</div>
    <ul><li><b>Government</b> owns resources</li><li><b>Central authority</b> decides all</li><li><b>Fixed prices</b>; aim: social welfare</li><li>Equal <b>jobs for all</b></li></ul>
    {svg(FLOW_CM, 118, 40, 'flow')}
  </div>
</section>
</div>

</div>
<div class="right">
<section class="box oman">
  <svg viewBox="0 -8.5 80 63" style="grid-row:1 / 3;align-self:center;width:72mm;height:56.7mm;overflow:visible;align-self:center;margin:2mm 0 0">{OMAN_ART}</svg>
  <div class="top">{plate(4, MXD)}<div><h2>Oman&rsquo;s kitchen:<br>a mixed economy</h2><p style="font-size:24pt;margin-top:1.2mm;white-space:normal">The public and private sectors work together. <span class="src">(Vision 2040, 2019; Royal Decrees)</span></p></div></div>
  <div>
    <h4 style="color:{CMD}">{ic('i-gov')}Government sector</h4>
    <div class="it">{ic('i-compass')}<span>Plans the economy with <b>Oman Vision 2040</b></span></div>
    <div class="it">{ic('i-key')}<span>Owns state companies through the <b>Oman Investment Authority</b></span></div>
    <div class="it">{ic('i-shield')}<span>Protects consumers and workers by law</span></div>
  </div>
  <div>
    <h4 style="color:{MKD}">{ic('i-tag')}Private sector</h4>
    <div class="it">{ic('i-branch')}<span>Leads growth beyond oil (diversification)</span></div>
    <div class="it">{ic('i-bridge')}<span>Works with the state on <b>PPP</b> projects</span></div>
    <div class="it">{ic('i-how')}<span>Takes over state firms through <b>privatisation</b></span></div>
  </div>
  <div class="why"><b>Why is Oman mixed?</b> The state plans and owns some firms; private firms grow and work with the state.</div>
</section>

<div class="concl">{use('i-up', 0, 0) if False else plate('!', MKD)}<b>Chef&rsquo;s note:</b><span>The mixed economy combines market freedom with social welfare: Oman&rsquo;s recipe.</span></div>
</div>

</div>
<script>document.fonts.ready.then(()=>{{document.body.dataset.ready='1'}});</script>
</body></html>'''
(HERE / 'poster.html').write_text(HTML)
print('ok')
