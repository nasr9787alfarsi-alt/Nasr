import sys, copy, os
sys.path.insert(0, os.path.dirname(__file__))
from lxml import etree
from pptx import Presentation
from lib import *
from content import SLIDES, CREDITS

R = "/tmp/claude-0/-home-user-Nasr/b44a7831-0154-5642-aaa2-07a17bac4ff8/scratchpad/"
IMG = R + "build/img/"
SFX = R + "sfx/"
OUT = sys.argv[1] if len(sys.argv) > 1 else R + "build/BYD_Build_Your_Dreams.pptx"

prs = Presentation(R + "build/base.pptx")
# ---- remove the template's sample/instruction slides (PDO rule: delete instruction slides before sharing)
sldIdLst = prs.slides._sldIdLst
for sldId in list(sldIdLst):
    prs.part.drop_rel(sldId.rId)
    sldIdLst.remove(sldId)
LAY = {l.name.strip(): l for l in prs.slide_layouts}
DARK, LIGHT = LAY["Cinematic Dark"], LAY["Short Title"]

# ---- design tokens
WHITE, MINT, BODY_D = "FFFFFF", "acc3", "E3EFEC"
F_LIGHT, F_SEMI, F_REG = "Segoe UI Light", "Segoe UI Semibold", "Segoe UI"
SND = {}
media_i = [0]


def sound(slide, name):
    """Embed each sound file once; later slides relate to the same media part."""
    if name in SND:
        return (slide.part.relate_to(SND[name], RT_AUDIO), name)
    media_i[0] += 1
    rId = add_media_part(prs, slide, SFX + name, "wav", "audio/wav", RT_AUDIO, media_i[0])
    SND[name] = slide.part.related_part(rId)
    return (rId, name)


def new_slide(layout):
    s = prs.slides.add_slide(layout)
    return s, Ctx(s)


def kill_title(s):
    t = s.shapes.title
    if t is not None:
        t._element.getparent().remove(t._element)


def set_title(s, text, size=None):
    t = s.shapes.title
    t.text_frame.text = text
    r = t.text_frame.paragraphs[0].runs[0]
    if size:
        r.font.size = Pt(size)
    # keep title on top of everything (z-order)
    el = t._element
    el.getparent().remove(el)
    s.shapes._spTree.append(el)
    return t.shape_id


from pptx.util import Pt


def kicker(c, text, dark, effects=None):
    return c.text("Kicker", 0.49, 0.47, 8.6, 0.34,
                  [para(T(text, size=12, color=MINT if dark else "acc2", font=F_SEMI, spc=300, effects=effects))])


def slide_number(c, n):
    sid = c.nid()
    c.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Slide Number"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
             f'<p:nvPr><p:ph type="sldNum" sz="quarter" idx="10"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/>'
             f'<a:lstStyle/><a:p><a:fld id="{{F4258245-48BB-4907-851C-CFC557F37E26}}" type="slidenum"><a:rPr lang="en-US"/>'
             f'<a:t>{n}</a:t></a:fld><a:endParaRPr lang="en-US"/></a:p></p:txBody></p:sp>')


YEARS = [1966, 1995, 2002, 2003, 2005, 2008, 2011, 2020, 2025]
TX0, TX1, TY = 0.75, 10.95, 6.86


def timeline(c, active, dark):
    step = (TX1 - TX0) / (len(YEARS) - 1)
    xa = TX0 + YEARS.index(active) * step
    base = (WHITE, 22) if dark else ("3F3F3F", 18)
    c.shape("!!tl_base", TX0, TY - 0.007, TX1 - TX0, 0.014, fill=solid(*base))
    c.shape("!!tl_prog", TX0, TY - 0.017, max(xa - TX0, 0.02), 0.034,
            fill=grad([(0, "acc2", None), (100, "acc1", None)], 0))
    for i, yr in enumerate(YEARS):
        x = TX0 + i * step
        on = yr == active
        past = yr < active
        dcol = ("acc1", 100) if past else ((WHITE, 45) if dark else ("797979", 55))
        c.shape(f"!!tl_dot{yr}", x - 0.045, TY - 0.045, 0.09, 0.09, geom="ellipse", fill=solid(*dcol))
        lab = T(str(yr), size=11 if on else 9, bold=on, font=F_SEMI if on else F_REG,
                color=(MINT if dark else "acc1") if on else (WHITE if dark else "797979"),
                alpha=None if on else (55 if dark else 90))
        c.text(f"!!tl_lbl{yr}", x - 0.45, TY + 0.1, 0.9, 0.28, [para(lab, align="ctr")])
    c.shape("!!tl_active", xa - 0.12, TY - 0.12, 0.24, 0.24, geom="ellipse", fill=solid("acc1"),
            ln=line(WHITE, 1.75), effects=glow("acc1", 7, 45))


def reel(c, anim_steps, x, ytop, target, size, color, colw, bg, font=F_LIGHT, dur=2.2, delay=0.2,
         spins=None, commaw=None, alpha=None):
    """Mechanical rolling counter: digit strips move up behind masks that show one window."""
    lh = size * 1.3 / 72.0
    xs, cx = [], x
    for ch in target:
        w = colw if ch.isdigit() else (commaw or colw * 0.45)
        xs.append((ch, cx, w))
        cx += w
    total_w = cx - x
    spins = spins or {}
    di = 0
    for idx, (ch, cx_, w) in enumerate(xs):
        st = T(ch, size=size, color=color, font=font, alpha=alpha)
        if ch.isdigit():
            k = spins.get(di, 1)
            seq = [str(d % 10) for d in range(10 * k + int(ch) + 1)]
            n = len(seq)
            paras = [para(T(s_, size=size, color=color, font=font, alpha=alpha), align="ctr", lnpts=size * 1.3) for s_ in seq]
            sid = c.text(f"Reel {idx}", cx_, ytop - (n - 1) * lh, w, lh * n, paras, wrap=False)
            anim_steps.append(dict(kind="fade", spid=sid, dur=0.25, delay=delay))
            anim_steps.append(dict(kind="motion", spid=sid, dur=dur + 0.12 * di, delay=delay, decel=75,
                                   path=f"M 0 {(n - 1) * lh / SH:.6f} L 0 0 E"))
            di += 1
        else:
            sp_ = c.text(f"Reel sep {idx}", cx_, ytop, w, lh, [para(st, align="ctr", lnpts=size * 1.3)], wrap=False)
            anim_steps.append(dict(kind="fade", spid=sp_, dur=0.4, delay=delay))
    # masks above and below the window
    for (y0, y1) in [(0, ytop), (ytop + lh, SH)]:
        if bg == "white":
            c.shape("Reel mask", x - 0.05, y0, total_w + 0.1, y1 - y0, fill=solid("lt"))
        else:
            X0, X1 = x - 0.05, x + total_w + 0.05
            c.picture("Reel mask", bg, X0, y0, X1 - X0, y1 - y0,
                      crop=(X0 / SW * 100, y0 / SH * 100, (1 - X1 / SW) * 100, (1 - y1 / SH) * 100))
    return lh, total_w


def add_steps(anim, steps):
    for e in steps:
        anim.add(**e)


def notes(s, d):
    txt = (f"SLIDE {d['n']}: {d['title'].upper()}\n"
           f"Main message: {d['message']}\n"
           f"Speaking time: about {d['dur']} seconds\n\n"
           "SCRIPT\n" + "\n\n".join(d["script"]) + "\n\n"
           "ON-SCREEN TEXT\n" + "\n".join("- " + t for t in d["onscreen"]) + "\n\n"
           f"MOTION & TRANSITIONS\n{d['motion']}\n\n"
           f"SOUND\n{d['sound']}")
    s.notes_slide.notes_text_frame.text = txt


# ---------------------------------------------------------------- BYD logo geometry
LOGO_D = open(R + "assets/logo.svg").read().split(' d="')[1].split('"')[0]
subs = [s_ for s_ in parse_svg_path(LOGO_D) if len(s_) > 2]
letters = {"B": [], "Y": [], "D": []}
for s_ in subs:
    x0, y0, x1, y1 = bbox(s_)
    cxm = (x0 + x1) / 2
    letters["B" if cxm < 32 else ("Y" if cxm < 71 else "D")].append(s_)
ALL = [s_ for v in letters.values() for s_ in v]
LB = (min(bbox(s_)[0] for s_ in ALL), min(bbox(s_)[1] for s_ in ALL),
      max(bbox(s_)[2] for s_ in ALL), max(bbox(s_)[3] for s_ in ALL))
LOGO_AR = (LB[2] - LB[0]) / (LB[3] - LB[1])


def byd_logo(c, cx, cy, w, color=WHITE, prefix="BYD", effects=""):
    h = w / LOGO_AR
    s = w / (LB[2] - LB[0])
    ids = {}
    for L, ss in letters.items():
        bb = (min(bbox(q)[0] for q in ss), min(bbox(q)[1] for q in ss), max(bbox(q)[2] for q in ss), max(bbox(q)[3] for q in ss))
        paths, pw, ph = to_box(ss, bb)
        geo = custgeom_from_paths(paths, pw, ph)
        x = cx - w / 2 + (bb[0] - LB[0]) * s
        y = cy - h / 2 + (bb[1] - LB[1]) * s
        ids[L] = c.shape(f"{prefix} logo {L}", x, y, (bb[2] - bb[0]) * s, (bb[3] - bb[1]) * s,
                         custgeom=geo, fill=solid(color), effects=effects, descr="BYD logo")
    return ids


def charge_ring(c, cx, cy, d, prefix="Ring", thick=0.065):
    adj = int(thick / d * 100000)
    base = c.shape(f"{prefix} base", cx - d / 2, cy - d / 2, d, d, geom="donut", adj={"adj": adj}, fill=solid(WHITE, 12))
    arc = c.shape(f"{prefix} charge", cx - d / 2, cy - d / 2, d, d, geom="blockArc",
                  adj={"adj1": 16200000, "adj2": 16199000, "adj3": adj},
                  fill=grad([(0, "acc1", None), (100, "acc2", None)], 45), effects=glow("acc1", 10, 35))
    return base, arc


def pdo_curve(w, h, mirror=False):
    """PDO's signature swoosh outline (from the template's Cover 3 layout), scaled to a w*h box.
    mirror=True puts the curved edge on the left."""
    W_, H_ = 2252972, 1051418
    pts = [("M", (2239585, 63)), ("C", (2255954, 128563, 2265587, 323358, 2217801, 552530)),
           ("C", (2171904, 772510, 2090309, 941618, 2026405, 1051419)),
           ("C", (1350978, 973034, 675490, 894588, 0, 816140)), ("L", (0, 0)), ("L", (2239522, 0)), ("Z",)]
    if mirror:
        f = lambda v, k: (W_ - v) if k % 2 == 0 else v
        pts = [(p[0], tuple(f(v, k) for k, v in enumerate(p[1]))) if p[0] != "Z" else p for p in pts]
    return custgeom_from_paths([pts], W_, H_)


# ================================================================= SLIDE 1 — cold open
d = SLIDES[0]
s, c = new_slide(DARK); kill_title(s)
set_background_image(s, IMG + "bg_plain.jpg")
a = Anim().start()
steps = []
lh, tw = reel(c, steps, 6.667 - 2.5, 1.25, "1914", 140, WHITE, 1.25, IMG + "bg_plain.jpg",
              spins={0: 1, 1: 2, 2: 1, 3: 2}, dur=2.3, delay=0.35)
add_steps(a, steps)
k = c.text("Kicker", 3.667, 0.78, 6, 0.34, [para(T("BEFORE WE BEGIN", size=12, color=MINT, font=F_SEMI, spc=600), align="ctr")])
hair = c.shape("Hairline", 6.667 - 1.6, 1.25 + lh + 0.08, 3.2, 0.02,
               fill=grad([(0, "acc1", 0), (50, "acc1", 100), (100, "acc1", 0)], 0))
l1 = c.text("Line 1", 1.0, 4.2, 11.333, 0.9, [para(T(d["onscreen"][2], size=24, color=WHITE, font=F_LIGHT), align="ctr")])
l2 = c.text("Line 2", 1.0, 5.05, 11.333, 0.55, [para(T(d["onscreen"][3], size=24, color=WHITE, alpha=72, font=F_LIGHT), align="ctr")])
l3 = c.text("Line 3", 0.8, 5.75, 11.733, 0.9, [para(T(d["onscreen"][4], size=24, color=MINT, font=F_SEMI), align="ctr")])
a.add("fade", k, 0.8, 0.0).add("wipe", hair, 0.8, 2.2, dir="left")
a.then().add("rise", l1, 0.8)
a.click().add("rise", l2, 0.8)
a.click().add("rise", l3, 0.9)
set_transition(s, transition_xml("fadeblack", 1200, sound(s, "swell.wav")))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 2 — logo reveal
d = SLIDES[1]
s, c = new_slide(DARK); kill_title(s)
set_background_image(s, IMG + "bg_center.jpg")
RC = (6.667, 2.72)
rb, ra = charge_ring(c, RC[0], RC[1], 3.6)
L = byd_logo(c, RC[0], RC[1], 2.55, effects=glow("acc1", 6, 30))
tg = c.text("Tagline", 3.167, 4.72, 7, 0.4, [para(T("BUILD YOUR DREAMS", size=14, color=MINT, font=F_SEMI, spc=900), align="ctr")])
tt = c.text("Title", 0.667, 5.25, 12, 0.6, [para(T(d["onscreen"][2], size=26, color=WHITE, font=F_LIGHT), align="ctr")])
st = c.text("Subtitle", 2.667, 5.95, 8, 0.4, [para(T(d["onscreen"][3], size=14, color=WHITE, alpha=60), align="ctr")])
a = Anim().start()
a.add("fade", rb, 0.8, 0).add("wheel", ra, 1.8, 0.2)
for i, Lr in enumerate("BYD"):
    a.add("zoom", L[Lr], 0.7, 0.55 + i * 0.16, scale=0.6)
a.then().add("fade", tg, 0.7, 0).add("rise", tt, 0.8, 0.25).add("fade", st, 0.7, 0.7)
set_transition(s, transition_xml("fadeblack", 1000, sound(s, "whoosh.wav")))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 3 — beginning (light)
d = SLIDES[2]
s, c = new_slide(LIGHT)
kicker(c, d["onscreen"][0], False)
ph = c.picture("Wang photo", IMG + "wang_fit.jpg", 7.85, 1.55, 5.0, 4.8, custgeom=pdo_curve(5.0, 4.8, mirror=True),
               descr="Portrait of Wang Chuanfu, founder of BYD")
cap = c.text("Caption", 8.85, 6.02, 4.0, 0.3, [para(T(d["onscreen"][6], size=11, color="797979", italic=True), align="r")])
rows = []
for i, txt in enumerate(d["onscreen"][2:6]):
    y = 2.1 + i * 0.95
    b = c.shape(f"Blade {i+1}", 0.55, y, 0.08, 0.62, geom="roundRect", adj={"adj": 50000},
                fill=grad([(0, "acc1", None), (100, "acc2", None)], 90))
    t_ = c.text(f"Fact {i+1}", 0.85, y, 6.6, 0.62, [para(T(txt, size=20, color="dk"))], anchor="ctr")
    rows.append((b, t_))
timeline(c, 1966, False); slide_number(c, 3)
set_title(s, "A boy without electricity")
a = Anim().start().add("zoom", ph, 1.1, 0, scale=0.92).add("fade", cap, 0.6, 0.8)
a.add("slide", rows[0][0], 0.6, 0.5, dx=-0.02).add("slide", rows[0][1], 0.6, 0.55, dx=-0.02)
for b, t_ in rows[1:]:
    a.click().add("slide", b, 0.6, 0, dx=-0.02).add("slide", t_, 0.6, 0.05, dx=-0.02)
set_transition(s, transition_xml("morph", 1400))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 4 — the leap (dark)
d = SLIDES[3]
s, c = new_slide(DARK)
set_background_image(s, IMG + "bg_right.jpg")
kicker(c, d["onscreen"][0], True)
card = c.picture("Staff card", IMG + "card_fit.jpg", 7.45, 2.0, 4.95, 3.06, rot=-3,
                 ln=line(WHITE, 7), effects=shadow(28, 10, 55), descr="Wang Chuanfu's early BYD staff card")
cap = c.text("Caption", 7.45, 5.4, 4.95, 0.3, [para(T(d["onscreen"][7], size=11, color=WHITE, alpha=60, italic=True), align="r")])
la = c.text("Line A", 0.55, 2.0, 6.5, 1.0, [para(T(d["onscreen"][2], size=21, color=BODY_D, font=F_LIGHT), lnspc=105)])
lb = c.text("Line B", 0.55, 3.15, 6.5, 0.95, [para(T("His bosses said no. So ", size=21, color=BODY_D, font=F_LIGHT),
                                                   T("he quit", size=21, color=MINT, font=F_SEMI),
                                                   T(" and started his own company.", size=21, color=BODY_D, font=F_LIGHT), lnspc=105)])
stats = []
for i, (num, lab) in enumerate([("~20", "people"), ("1", "loan from his cousin"), ("1", "small workshop in Shenzhen")]):
    x = 0.55 + i * 2.2
    n_ = c.text(f"Stat {i+1} number", x, 4.4, 2.0, 0.8, [para(T(num, size=44, color=MINT, font=F_SEMI))])
    l_ = c.text(f"Stat {i+1} label", x, 5.2, 1.95, 0.7, [para(T(lab, size=14, color=WHITE, alpha=75), lnspc=95)])
    stats.append((n_, l_))
timeline(c, 1995, True); slide_number(c, 4)
set_title(s, "He walked away from a safe job")
a = Anim().start().add("zoom", card, 1.0, 0.1, scale=0.88).add("fade", cap, 0.6, 0.9)
a.click().add("rise", la, 0.8)
a.click().add("rise", lb, 0.8)
a.click()
for i, (n_, l_) in enumerate(stats):
    a.add("rise", n_, 0.7, i * 0.18).add("fade", l_, 0.7, i * 0.18 + 0.2)
set_transition(s, transition_xml("morph", 1400))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 5 — first principles (light)
d = SLIDES[4]
s, c = new_slide(LIGHT)
steps = []
lh, tw = reel(c, steps, 0.55, 4.45, "4,000", 66, "acc1", 0.62, "white", font=F_SEMI,
              spins={0: 1, 1: 1, 2: 2, 3: 2}, commaw=0.26, dur=1.9, delay=0.0)
kicker(c, d["onscreen"][0], False)
# left card
lc = c.shape("Usual card", 0.55, 1.95, 5.55, 2.2, geom="roundRect", adj={"adj": 9000}, fill=solid("lt2"))
lg = c.shape("Usual icon", 5.0, 2.15, 0.8, 0.8, geom="gear9", fill=solid("797979", 45))
l1 = c.text("Usual label", 0.85, 2.15, 4, 0.3, [para(T(d["onscreen"][2], size=12, color="797979", font=F_SEMI, spc=200))])
l2 = c.text("Usual title", 0.85, 2.6, 4.3, 0.9, [para(T(d["onscreen"][3], size=22, color="dk", font=F_SEMI), lnspc=95)])
l3 = c.text("Usual desc", 0.85, 3.5, 4.6, 0.4, [para(T(d["onscreen"][4], size=16, color="797979"))])
chev = c.shape("Chevron", 6.18, 2.8, 0.3, 0.5, geom="chevron", fill=solid("acc1"))
# right card
rc = c.shape("BYD card", 6.6, 1.95, 5.55, 2.2, geom="roundRect", adj={"adj": 9000},
             fill=grad([(0, "acc1", None), (100, "acc2", None)], 20), effects=shadow(20, 6, 22))
ppl = []
for j in range(3):
    px = 10.75 + j * 0.42
    ppl.append(c.shape(f"Person head {j}", px + 0.08, 2.2, 0.2, 0.2, geom="ellipse", fill=solid(WHITE, 85)))
    ppl.append(c.shape(f"Person body {j}", px, 2.45, 0.36, 0.45, geom="round2SameRect", adj={"adj1": 50000, "adj2": 0}, fill=solid(WHITE, 85)))
r1 = c.text("BYD label", 6.9, 2.15, 4, 0.3, [para(T(d["onscreen"][5], size=12, color=WHITE, font=F_SEMI, spc=200))])
r2 = c.text("BYD title", 6.9, 2.6, 4.0, 0.9, [para(T(d["onscreen"][6], size=22, color=WHITE, font=F_SEMI), lnspc=95)])
r3 = c.text("BYD desc", 6.9, 3.5, 4.6, 0.4, [para(T(d["onscreen"][7], size=16, color=WHITE, alpha=90))])
cl = c.text("Counter label", 0.55 + tw + 0.25, 4.45 + lh * 0.38, 4.0, 0.5, [para(T(d["onscreen"][9], size=22, color="797979"))])
pr = c.text("Principle", 0.55, 5.85, 11.6, 0.55, [para(T(d["onscreen"][10], size=21, color="acc2", font=F_SEMI, italic=True))])
timeline(c, 1995, False); slide_number(c, 5)
set_title(s, "Rethink the factory")
a = Anim().start()
for i_, sid in enumerate([lc, lg, l1, l2, l3]):
    a.add("slide", sid, 0.7, 0.1 + 0.05 * i_, dx=-0.03)
a.click().add("fade", chev, 0.4, 0).add("wipe", rc, 0.8, 0.1, dir="left")
for i_, sid in enumerate(ppl + [r1, r2, r3]):
    a.add("fade", sid, 0.5, 0.6 + 0.04 * i_)
a.click()
for e in steps:
    a.add(**e)
a.add("fade", cl, 0.6, 1.2)
a.click().add("rise", pr, 0.8)
set_transition(s, transition_xml("morph", 1400))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 6 — battery giant (dark)
d = SLIDES[5]
s, c = new_slide(DARK)
set_background_image(s, IMG + "bg_left.jpg")
kicker(c, d["onscreen"][0], True)
body = c.shape("!!hero_body", 8.35, 1.85, 2.55, 4.25, geom="roundRect", adj={"adj": 9000},
               fill=solid(WHITE, 5), ln=line(WHITE, 2.5, 90))
cap_ = c.shape("!!hero_cap", 9.22, 1.58, 0.8, 0.3, geom="roundRect", adj={"adj": 30000}, fill=solid(WHITE, 85))
fill_ = c.shape("!!hero_fill", 8.53, 2.03, 2.19, 3.89, geom="roundRect", adj={"adj": 6000},
                fill=grad([(0, "acc1", None), (100, "acc2", None)], 90), effects=glow("acc1", 14, 30))
bolt = c.shape("Bolt", 9.33, 3.45, 0.6, 1.0, geom="lightningBolt", fill=solid(WHITE, 92))
rows = []
for i, txt in enumerate(d["onscreen"][2:6]):
    y = 2.15 + i * 0.95
    last = i == 3
    dot = c.shape(f"Dot {i+1}", 0.6, y + 0.22, 0.16, 0.16, geom="ellipse", fill=solid("acc1"),
                  effects=glow("acc1", 5, 40))
    t_ = c.text(f"Milestone {i+1}", 0.95, y, 6.6, 0.6,
                [para(T(txt, size=21 if not last else 22, color=MINT if last else BODY_D, font=F_SEMI if last else F_LIGHT))], anchor="ctr")
    rows.append((dot, t_))
timeline(c, 2002, True); slide_number(c, 6)
set_title(s, "Powering the world's phones")
a = Anim().start().add("wipe", fill_, 2.0, 0.2, dir="up").add("zoom", bolt, 0.5, 2.1, scale=0.5)
a.click().add("fade", rows[0][0], 0.4).add("slide", rows[0][1], 0.6, 0.05, dx=-0.02)
a.click().add("fade", rows[1][0], 0.4).add("slide", rows[1][1], 0.6, 0.05, dx=-0.02)
a.click().add("fade", rows[2][0], 0.4).add("slide", rows[2][1], 0.6, 0.05, dx=-0.02)
a.add("fade", rows[3][0], 0.4, 0.6).add("slide", rows[3][1], 0.7, 0.65, dx=-0.02)
set_transition(s, transition_xml("morph", 1400, sound(s, "ticks.wav")))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 7 — the bet (dark)
d = SLIDES[6]
s, c = new_slide(DARK)
set_background_image(s, IMG + "bg_right.jpg")
kicker(c, d["onscreen"][0], True)
CAR = [("M", (40, 230)), ("C", (40, 200, 60, 185, 100, 180)), ("L", (250, 165)), ("C", (300, 120, 380, 85, 470, 80)),
       ("L", (640, 80)), ("C", (720, 82, 790, 120, 850, 160)), ("L", (930, 175)), ("C", (965, 182, 980, 200, 980, 225)),
       ("L", (980, 245)), ("C", (980, 255, 970, 262, 958, 262)), ("L", (870, 262)), ("C", (868, 215, 830, 180, 785, 180)),
       ("C", (740, 180, 702, 215, 700, 262)), ("L", (330, 262)), ("C", (328, 215, 290, 180, 245, 180)),
       ("C", (200, 180, 162, 215, 160, 262)), ("L", (60, 262)), ("C", (48, 262, 40, 255, 40, 245)), ("Z",)]
GH = [("M", (0, 70)), ("C", (40, 32, 100, 4, 180, 0)), ("L", (335, 0)), ("C", (400, 2, 455, 32, 500, 67)), ("Z",)]
CX, CY, SC = 5.95, 2.95, 0.0066
body = c.shape("!!hero_body", CX, CY, 1000 * SC, 262 * SC, custgeom=custgeom_from_paths([CAR], 1000, 262),
               fill=solid(WHITE, 5), ln=line(WHITE, 2.5, 90))
fill_ = c.shape("!!hero_fill", CX + 290 * SC, CY + 98 * SC, 500 * SC, 70 * SC, custgeom=custgeom_from_paths([GH], 500, 70),
                fill=grad([(0, "acc1", None), (100, "acc2", None)], 0), effects=glow("acc1", 10, 30))
R_W = 60 * SC
cap_ = c.shape("!!hero_cap", CX + 785 * SC - R_W, CY + 262 * SC - R_W, 2 * R_W, 2 * R_W, geom="ellipse",
               fill=solid("061A17"), ln=line(WHITE, 2.5, 90))
w2 = c.shape("!!hero_w2", CX + 245 * SC - R_W, CY + 262 * SC - R_W, 2 * R_W, 2 * R_W, geom="ellipse",
             fill=solid("061A17"), ln=line(WHITE, 2.5, 90))
road = c.shape("Road", CX - 0.3, CY + 262 * SC + R_W + 0.04, 1000 * SC + 0.6, 0.02,
               fill=grad([(0, WHITE, 0), (50, WHITE, 40), (100, WHITE, 0)], 0))
la = c.text("Line A", 0.55, 1.95, 6.0, 0.6, [para(T(d["onscreen"][2], size=21, color=BODY_D, font=F_LIGHT))])
qt = c.text("Quote", 0.55, 2.7, 5.2, 1.3, [para(T(d["onscreen"][3], size=26, color=MINT, font=F_SEMI, italic=True), lnspc=100)])
# falling share price (open polyline, drawn with a wipe)
pts = [(0, 30), (60, 22), (110, 34), (170, 18), (230, 28), (280, 20), (330, 26), (360, 120), (395, 150), (430, 172)]
STK = [("M", pts[0])] + [("L", p) for p in pts[1:]]
geo = custgeom_from_paths([STK], 440, 180).replace("<a:path ", '<a:path fill="none" ')
chart = c.shape("Share price", 0.6, 4.3, 4.6, 1.5, custgeom=geo, ln=line(WHITE, 2.75, 90))
arrow = c.shape("Drop arrow", 5.05, 5.45, 0.3, 0.4, geom="downArrow", fill=solid("acc3"))
cl = c.text("Chart label", 0.55, 5.95, 6.0, 0.4, [para(T(d["onscreen"][4], size=15, color=WHITE, alpha=72))])
timeline(c, 2003, True); slide_number(c, 7)
set_title(s, "The bet everyone hated")
a = Anim().start().add("rise", la, 0.8, 1.2)
a.click().add("rise", qt, 0.8)
a.click().add("wipe", chart, 1.4, 0, dir="left").add("fade", arrow, 0.4, 1.3).add("fade", cl, 0.6, 1.4)
set_transition(s, transition_xml("morph", 1600, sound(s, "impact.wav")))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 8 — learn then lead (light)
d = SLIDES[7]
s, c = new_slide(LIGHT)
kicker(c, d["onscreen"][0], False)
ph = c.picture("F3 photo", IMG + "f3_fit.jpg", 0.0, 1.95, 6.05, 4.55, custgeom=pdo_curve(6.05, 4.55),
               descr="BYD F3 sedan, launched in 2005")
cap = c.text("Caption", 0.49, 6.22, 4.0, 0.3, [para(T(d["onscreen"][8], size=11, color="797979", italic=True))])
cards = []
for i in range(3):
    y = 2.0 + i * 1.42
    yr, txt = d["onscreen"][2 + 2 * i], d["onscreen"][3 + 2 * i]
    bx = c.shape(f"Milestone card {i+1}", 6.6, y, 6.25, 1.22, geom="roundRect", adj={"adj": 12000}, fill=solid("lt2"))
    bl = c.shape(f"Milestone blade {i+1}", 6.75, y + 0.2, 0.07, 0.82, geom="roundRect", adj={"adj": 50000},
                 fill=grad([(0, "acc1", None), (100, "acc2", None)], 90))
    yt = c.text(f"Milestone year {i+1}", 7.0, y, 1.3, 1.22, [para(T(yr, size=28, color="acc1", bold=True))], anchor="ctr")
    tx = c.text(f"Milestone text {i+1}", 8.35, y, 4.3, 1.22, [para(T(txt, size=15, color="dk"), lnspc=100)], anchor="ctr")
    cards.append([bx, bl, yt, tx])
timeline(c, 2008, False); slide_number(c, 8)
set_title(s, "Learn first. Then lead.")
a = Anim().start().add("zoom", ph, 1.0, 0, scale=0.94).add("fade", cap, 0.6, 0.6)
for cd in cards:
    a.click()
    for j, sid in enumerate(cd):
        a.add("slide", sid, 0.6, 0.04 * j, dx=0.03)
set_transition(s, transition_xml("morph", 1400))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 9 — hard years (dark, quiet)
d = SLIDES[8]
s, c = new_slide(DARK)
set_background_image(s, IMG + "bg_center.jpg")
kicker(c, d["onscreen"][0], True)
q = c.text("Quote", 0.9, 2.05, 11.5, 1.3, [para(T(d["onscreen"][2], size=54, color=WHITE, font=F_LIGHT, italic=True), align="ctr")], anchor="ctr")
at = c.text("Attribution", 1.67, 3.4, 10, 0.4, [para(T(d["onscreen"][3], size=14, color=WHITE, alpha=55), align="ctr")])
hl = c.shape("Divider", 6.667 - 0.6, 4.08, 1.2, 0.015, fill=solid(WHITE, 30))
f1 = c.text("Facts", 1.67, 4.3, 10, 0.5, [para(T(d["onscreen"][4], size=21, color=BODY_D, font=F_LIGHT), align="ctr")])
an = c.text("Answer", 1.67, 5.0, 10, 0.95, [para(T(d["onscreen"][5], size=23, color=MINT, font=F_SEMI), align="ctr", lnspc=100)])
timeline(c, 2011, True); slide_number(c, 9)
set_title(s, "The hard years")
a = Anim().start().add("fade", q, 1.4, 0.3).add("fade", at, 1.0, 1.2)
a.click().add("fade", hl, 0.8).add("fade", f1, 1.0, 0.2)
a.click().add("rise", an, 1.2, 0, dy=0.02)
set_transition(s, transition_xml("morph", 1600))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 10 — Blade (dark + 3D video)
d = SLIDES[9]
s, c = new_slide(DARK)
mv = s.shapes.add_movie(IMG + "blade.mp4", E(2.31), E(1.3), E(11.02), E(6.2),
                        poster_frame_image=IMG + "blade_first.png", mime_type="video/mp4")
mv._element.find(f".//{{{P_NS}}}cNvPr").set("name", "Blade Battery 3D animation")
mv._element.find(f".//{{{P_NS}}}cNvPr").set("descr", "3D animation: blade cells slide into a battery pack")
c.next_id = max(int(x) for x in c.tree.xpath(".//p:cNvPr/@id")) + 1
mvid = mv.shape_id
kicker(c, d["onscreen"][0], True)
beats = []
for i, txt in enumerate(d["onscreen"][2:5]):
    y = 2.15 + i * 1.1
    bl = c.shape(f"Beat blade {i+1}", 0.55, y + 0.05, 0.07, 0.75, geom="roundRect", adj={"adj": 50000},
                 fill=grad([(0, "acc1", None), (100, "acc2", None)], 90))
    t_ = c.text(f"Beat {i+1}", 0.82, y, 4.4, 0.85, [para(T(txt, size=19, color=BODY_D, font=F_LIGHT), lnspc=100)], anchor="ctr")
    beats.append((bl, t_))
timeline(c, 2020, True); slide_number(c, 10)
set_title(s, "The Blade Battery")
a = Anim().start().add("media", mvid, 9.0, 0)
a.add("slide", beats[0][0], 0.6, 1.0, dx=-0.02).add("slide", beats[0][1], 0.7, 1.05, dx=-0.02)
for bl, t_ in beats[1:]:
    a.click().add("slide", bl, 0.6, 0, dx=-0.02).add("slide", t_, 0.7, 0.05, dx=-0.02)
set_transition(s, transition_xml("morph", 1400, sound(s, "shimmer.wav")))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 11 — the curve (light)
d = SLIDES[10]
s, c = new_slide(LIGHT)
kicker(c, d["onscreen"][0], False)
DATA = [("2020", 0.43), ("2021", 0.74), ("2022", 1.86), ("2023", 3.02), ("2024", 4.27), ("2025", 4.60)]
BASE_Y, TOPH, X0, GAP, BW = 5.95, 3.35, 0.95, 1.28, 0.6
unit = c.text("Unit", 0.55, 1.95, 7, 0.35, [para(T(d["onscreen"][2], size=13, color="797979"))])
axis = c.shape("Axis", 0.55, BASE_Y, 7.75, 0.015, fill=solid("3F3F3F", 35))
bars, vals, yrs = [], [], []
for i, (yr, v) in enumerate(DATA):
    h = v / 4.6 * TOPH
    x = X0 + i * GAP
    last = i == len(DATA) - 1
    bars.append(c.shape(f"Bar {yr}", x, BASE_Y - h, BW, h, geom="roundRect", adj={"adj": 50000},
                        fill=grad([(0, "acc1", None), (100, "acc2", None)], 90),
                        effects=glow("acc1", 10, 40) if last else ""))
    vals.append(c.text(f"Value {yr}", x - 0.4, BASE_Y - h - 0.48, BW + 0.8, 0.42,
                       [para(T(f"{v:.2f}", size=20 if last else 16, color="acc1" if last else "dk", font=F_SEMI), align="ctr")]))
    yrs.append(c.text(f"Year {yr}", x - 0.3, BASE_Y + 0.06, BW + 0.6, 0.3, [para(T(yr, size=13, color="797979"), align="ctr")]))
call = []
for i, (lab, txt) in enumerate([("MAR 2022", d["onscreen"][4]), ("2025", d["onscreen"][5])]):
    y = 2.05 + i * 1.45
    bx = c.shape(f"Callout {i+1}", 8.85, y, 4.0, 1.25, geom="roundRect", adj={"adj": 12000}, fill=solid("lt2"))
    lb_ = c.text(f"Callout label {i+1}", 9.1, y + 0.14, 3.6, 0.3, [para(T(lab, size=12, color="acc2", font=F_SEMI, spc=200))])
    tx = c.text(f"Callout text {i+1}", 9.1, y + 0.45, 3.6, 0.7, [para(T(txt.split(": ", 1)[1][:1].upper() + txt.split(": ", 1)[1][1:], size=16, color="dk", font=F_SEMI), lnspc=95)])
    call.append([bx, lb_, tx])
badge = c.text("Badge", 8.85, 5.0, 2.0, 0.95, [para(T("×10", size=54, color="acc1", bold=True))], anchor="ctr")
badge2 = c.text("Badge label", 10.75, 5.0, 2.1, 0.95, [para(T("in five years", size=18, color="797979"))], anchor="ctr")
timeline(c, 2025, False); slide_number(c, 11)
set_title(s, "Then the curve turned")
a = Anim().start().add("fade", unit, 0.6).add("wipe", axis, 0.6, 0, dir="left")
for i in range(len(DATA)):
    a.add("fade", yrs[i], 0.4, 0.3 + i * 0.32).add("wipe", bars[i], 0.7, 0.3 + i * 0.32, dir="up")
    a.add("fade", vals[i], 0.4, 0.85 + i * 0.32)
for cd in call:
    a.click()
    for j, sid in enumerate(cd):
        a.add("slide", sid, 0.6, 0.05 * j, dx=0.03)
a.add("pulse", bars[-1], 0.5, 0.5, scale=1.06)
a.click().add("zoom", badge, 0.6, 0, scale=0.6).add("fade", badge2, 0.6, 0.3)
set_transition(s, transition_xml("morph", 1400))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 12 — the world (dark photo)
d = SLIDES[11]
s, c = new_slide(DARK)
set_background_image(s, IMG + "ship_duo.jpg")
kicker(c, d["onscreen"][0], True, effects=shadow(10, 1, 80, 90, "000000"))
rows = []
for i, (num, lab, col) in enumerate([("100+", "countries and regions", WHITE), ("8", "car-carrier ships of its own", WHITE),
                                      ("1M+", "cars sold outside China in 2025", WHITE),
                                      ("Muscat", "first BYD showrooms opened in December 2024", MINT)]):
    y = 1.95 + i * 1.05
    n_ = c.text(f"Stat {i+1} number", 7.35, y, 2.35, 0.9, [para(T(num, size=40 if i < 3 else 30, color=col, font=F_SEMI), align="r")], anchor="ctr")
    l_ = c.text(f"Stat {i+1} label", 9.9, y, 3.0, 0.9, [para(T(lab, size=16, color=WHITE, alpha=85), lnspc=95)], anchor="ctr")
    rows.append((n_, l_))
sep = c.shape("Separator", 9.8, 2.05, 0.015, 4.05, fill=solid(WHITE, 30))
cap = c.text("Caption", 0.55, 6.2, 4, 0.3, [para(T(d["onscreen"][6], size=11, color=WHITE, alpha=60, italic=True))])
timeline(c, 2025, True); slide_number(c, 12)
tid = set_title(s, "Next stop: the world")
for r_ in s.shapes.title.text_frame.paragraphs[0].runs:
    r_._r.get_or_add_rPr().append(etree.fromstring(f'<a:effectLst {NSDECL}>{shadow(14, 2, 75, 90, "000000")}</a:effectLst>'))
a = Anim().start().add("wipe", sep, 0.8, 0.4, dir="down").add("fade", cap, 0.6, 0.6)
for n_, l_ in rows:
    a.click().add("rise", n_, 0.7).add("fade", l_, 0.7, 0.15)
set_transition(s, transition_xml("morph", 1400))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 13 — lessons (light)
d = SLIDES[12]
s, c = new_slide(LIGHT)
kicker(c, d["onscreen"][0], False)
LESS = [("01", "Start small, but start", "Twenty people and a borrowed loan were enough."),
        ("02", "Ask “why?”", "When robots were too expensive, he changed the question."),
        ("03", "Make the brave bet", "And stay with it, even when people laugh."),
        ("04", "Learn, then lead", "BYD started by copying. Now others copy BYD.")]
groups = []
for i, (num, head, sub) in enumerate(LESS):
    x = 0.55 + i * 3.08
    c.shape(f"Lesson base {i+1}", x, 2.0, 2.8, 4.45, geom="roundRect", adj={"adj": 9000}, fill=solid("lt2"))
    c.text(f"Lesson ghost {i+1}", x + 0.3, 2.2, 2.2, 0.8, [para(T(num, size=40, color="797979", alpha=35, bold=True))])
    fl = c.shape(f"Lesson charge {i+1}", x, 2.0, 2.8, 4.45, geom="roundRect", adj={"adj": 9000},
                 fill=grad([(0, "acc1", None), (100, "acc2", None)], 70), effects=shadow(22, 8, 25))
    n_ = c.text(f"Lesson number {i+1}", x + 0.3, 2.2, 2.2, 0.8, [para(T(num, size=40, color=WHITE, bold=True))])
    h_ = c.text(f"Lesson title {i+1}", x + 0.3, 3.75, 2.3, 1.2, [para(T(head, size=22, color=WHITE, font=F_SEMI), lnspc=95)], anchor="b")
    s_ = c.text(f"Lesson text {i+1}", x + 0.3, 5.05, 2.3, 1.2, [para(T(sub, size=14, color=WHITE, alpha=90), lnspc=100)])
    groups.append((fl, n_, h_, s_))
slide_number(c, 13)
set_title(s, "What BYD's journey teaches us")
a = Anim()
for fl, n_, h_, s_ in groups:
    a.click().add("wipe", fl, 0.8, 0, dir="up").add("fade", n_, 0.5, 0.5).add("rise", h_, 0.6, 0.6).add("fade", s_, 0.6, 0.8)
set_transition(s, transition_xml("morph", 1400))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 14 — closing (dark)
d = SLIDES[13]
s, c = new_slide(DARK); kill_title(s)
set_background_image(s, IMG + "bg_right.jpg")
l1 = c.text("Close line 1", 0.8, 1.75, 5.9, 1.3, [para(T(d["onscreen"][0], size=26, color=WHITE, alpha=88, font=F_LIGHT), lnspc=100)])
l2 = c.text("Close line 2", 0.8, 3.25, 5.9, 1.9, [para(T(d["onscreen"][1], size=26, color=MINT, font=F_SEMI), lnspc=100)])
RC = (9.75, 3.55)
rb, ra = charge_ring(c, RC[0], RC[1], 3.3, prefix="End ring", thick=0.06)
L = byd_logo(c, RC[0], RC[1], 2.3, prefix="End", effects=glow("acc1", 6, 30))
tg = c.text("End tagline", 6.75, 5.4, 6, 0.4, [para(T("BUILD YOUR DREAMS", size=14, color=MINT, font=F_SEMI, spc=900), align="ctr")])
ty = c.text("Thank you", 0.8, 5.55, 5.0, 0.8, [para(T("Thank you", size=36, color=WHITE, font=F_LIGHT))])
a = Anim().start().add("rise", l1, 1.0, 0.4)
a.click().add("rise", l2, 1.0)
a.click().add("fade", rb, 0.6).add("wheel", ra, 1.6, 0.1)
for i, Lr in enumerate("BYD"):
    a.add("zoom", L[Lr], 0.7, 0.4 + i * 0.15, scale=0.6)
a.add("fade", tg, 0.8, 1.2).add("rise", ty, 1.0, 1.7)
set_transition(s, transition_xml("fadeblack", 1400, sound(s, "swell.wav")))
set_timing(s, a); notes(s, d)

# ================================================================= SLIDE 15 — sources & credits (light)
s, c = new_slide(LIGHT)
kicker(c, "APPENDIX", False)
c.text("Credits", 0.55, 1.95, 12.2, 4.7,
       [para(T(x, size=12, color="dk"), after=5, lnspc=100) for x in CREDITS])
slide_number(c, 15)
set_title(s, "Sources and image credits")
set_transition(s, transition_xml("fade"))
s.notes_slide.notes_text_frame.text = "Reference slide. Not presented. Keep it in the file for attribution."

prs.core_properties.title = "BYD: Build Your Dreams"
prs.core_properties.subject = "The story of BYD, a cinematic case study for a PDO audience"
prs.core_properties.author = "PDO"
prs.save(OUT)
print("saved", OUT)
