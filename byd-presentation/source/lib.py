"""Helpers: native shapes, text, pictures, BYD vector logo, rolling-counter reels,
transitions (Morph / fade / sounds) and a PowerPoint animation-timing builder."""
import re
from xml.sax.saxutils import escape
from lxml import etree
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NSDECL = f'xmlns:p="{P_NS}" xmlns:a="{A_NS}" xmlns:r="{R_NS}"'
RT_AUDIO = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/audio"
EMU = 914400
SW, SH = 13.333333, 7.5


def E(v):
    return int(round(v * EMU))


# ---------------------------------------------------------------- colours
SCHEME = {"acc1": "accent1", "acc2": "accent2", "acc3": "accent3", "acc4": "accent4",
          "acc5": "accent5", "acc6": "accent6", "dk": "tx1", "lt": "bg1", "dk2": "tx2", "lt2": "bg2"}


def clr(c, alpha=None):
    """c: scheme token ('acc1') or hex. alpha: 0-100 opacity."""
    a = f'<a:alpha val="{int(alpha * 1000)}"/>' if alpha is not None and alpha < 100 else ""
    if c in SCHEME:
        return f'<a:schemeClr val="{SCHEME[c]}">{a}</a:schemeClr>'
    return f'<a:srgbClr val="{c}">{a}</a:srgbClr>'


def solid(c, alpha=None):
    return f"<a:solidFill>{clr(c, alpha)}</a:solidFill>"


def grad(stops, ang=0, path=None):
    """stops: [(pos 0-100, colour, alpha)], ang in degrees (linear) or path='circle'."""
    gs = "".join(f'<a:gs pos="{int(p * 1000)}">{clr(c, a)}</a:gs>' for p, c, a in stops)
    if path:
        sh = f'<a:path path="{path}"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path>'
    else:
        sh = f'<a:lin ang="{int(ang * 60000)}" scaled="0"/>'
    return f'<a:gradFill rotWithShape="1"><a:gsLst>{gs}</a:gsLst>{sh}</a:gradFill>'


def line(c=None, w=1.0, alpha=None, dash=None):
    if c is None:
        return "<a:ln><a:noFill/></a:ln>"
    d = f'<a:prstDash val="{dash}"/>' if dash else ""
    return f'<a:ln w="{int(w * 12700)}">{solid(c, alpha)}{d}</a:ln>'


def glow(c, rad_pt=8, alpha=40):
    return f'<a:glow rad="{int(rad_pt * 12700)}">{clr(c, alpha)}</a:glow>'


def shadow(blur_pt=18, dist_pt=6, alpha=35, ang=90, c="000000"):
    return (f'<a:outerShdw blurRad="{int(blur_pt * 12700)}" dist="{int(dist_pt * 12700)}" dir="{int(ang * 60000)}" '
            f'algn="ctr" rotWithShape="0">{clr(c, alpha)}</a:outerShdw>')


# ---------------------------------------------------------------- slide context
class Ctx:
    """Wraps a python-pptx slide; appends raw XML shapes with unique ids and names."""

    def __init__(self, slide):
        self.slide = slide
        self.tree = slide.shapes._spTree
        ids = [int(x) for x in self.tree.xpath(".//p:cNvPr/@id")]
        self.next_id = max(ids + [1]) + 1
        self.names = {}

    def nid(self):
        i = self.next_id
        self.next_id += 1
        return i

    def append(self, xml):
        el = etree.fromstring(xml.replace("<p:sp>", f"<p:sp {NSDECL}>", 1)
                              .replace("<p:cxnSp>", f"<p:cxnSp {NSDECL}>", 1))
        self.tree.append(el)
        return el

    # --- generic shape
    def shape(self, name, x, y, w, h, geom="rect", adj=None, fill="", ln=None, effects="",
              rot=0, text=None, flipH=False, flipV=False, custgeom=None, descr=""):
        sid = self.nid()
        r = f' rot="{int(rot * 60000)}"' if rot else ""
        f = (' flipH="1"' if flipH else "") + (' flipV="1"' if flipV else "")
        if custgeom:
            g = custgeom
        else:
            av = "".join(f'<a:gd name="{k}" fmla="val {v}"/>' for k, v in (adj or {}).items())
            g = f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>'
        eff = f"<a:effectLst>{effects}</a:effectLst>" if effects else "<a:effectLst/>"
        tb = text if text else ('<p:txBody><a:bodyPr rtlCol="0" anchor="ctr"/><a:lstStyle/>'
                                '<a:p><a:endParaRPr lang="en-US" dirty="0"/></a:p></p:txBody>')
        d = f' descr="{escape(descr, {chr(34): "&quot;"})}"' if descr else ""
        xml = (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"{d}/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
               f'<p:spPr><a:xfrm{r}{f}><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
               f'{g}{fill or "<a:noFill/>"}{ln if ln is not None else line()}{eff}</p:spPr>{tb}</p:sp>')
        self.append(xml)
        self.names[name] = sid
        return sid

    # --- text box
    def text(self, name, x, y, w, h, paras, anchor="t", inset=(0, 0, 0, 0), autofit=False, rot=0, wrap=True):
        """paras: list of dicts {runs:[(text, style)], align, lnspc(pct), lnpts, before(pt), after(pt)}
        style: dict(size, color, alpha, font, bold, italic, spc)"""
        sid = self.nid()
        l, t, rr, b = [E(v) for v in inset]
        ps = ""
        for p in paras:
            ppr = f'<a:pPr algn="{p.get("align", "l")}">'
            if "lnpts" in p:
                ppr += f'<a:lnSpc><a:spcPts val="{int(p["lnpts"] * 100)}"/></a:lnSpc>'
            elif "lnspc" in p:
                ppr += f'<a:lnSpc><a:spcPct val="{int(p["lnspc"] * 1000)}"/></a:lnSpc>'
            ppr += f'<a:spcBef><a:spcPts val="{int(p.get("before", 0) * 100)}"/></a:spcBef>'
            ppr += f'<a:spcAft><a:spcPts val="{int(p.get("after", 0) * 100)}"/></a:spcAft><a:buNone/></a:pPr>'
            runs = ""
            last = {}
            for txt, st in p["runs"]:
                last = st
                runs += f'<a:r>{rpr(st)}<a:t>{escape(txt)}</a:t></a:r>'
            ps += f"<a:p>{ppr}{runs}<a:endParaRPr lang=\"en-US\" sz=\"{int(last.get('size', 18) * 100)}\" dirty=\"0\"/></a:p>"
        fit = "<a:spAutoFit/>" if autofit else "<a:noAutofit/>"
        r = f' rot="{int(rot * 60000)}"' if rot else ""
        xml = (f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="{escape(name)}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
               f'<p:spPr><a:xfrm{r}><a:off x="{E(x)}" y="{E(y)}"/><a:ext cx="{E(w)}" cy="{E(h)}"/></a:xfrm>'
               f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
               f'<p:txBody><a:bodyPr wrap="{"square" if wrap else "none"}" lIns="{l}" tIns="{t}" rIns="{rr}" bIns="{b}" '
               f'anchor="{anchor}" rtlCol="0">{fit}</a:bodyPr><a:lstStyle/>{ps}</p:txBody></p:sp>')
        self.append(xml)
        self.names[name] = sid
        return sid

    # --- picture via python-pptx, then patch XML
    def picture(self, name, path, x, y, w, h, custgeom=None, alpha=None, crop=None, effects="", ln=None, rot=0, descr=""):
        pic = self.slide.shapes.add_picture(path, E(x), E(y), E(w), E(h))
        el = pic._element
        cnv = el.find(f".//{{{P_NS}}}cNvPr")
        cnv.set("name", name)
        cnv.set("id", str(self.nid()))
        if descr:
            cnv.set("descr", descr)
        blip = el.find(f".//{{{A_NS}}}blip")
        if alpha is not None:
            blip.append(etree.fromstring(f'<a:alphaModFix {NSDECL} amt="{int(alpha * 1000)}"/>'))
        if crop:
            l, t, r_, b = crop
            sr = el.find(f".//{{{A_NS}}}srcRect")
            new = etree.fromstring(f'<a:srcRect {NSDECL} l="{int(l * 1000)}" t="{int(t * 1000)}" r="{int(r_ * 1000)}" b="{int(b * 1000)}"/>')
            if sr is not None:
                sr.getparent().replace(sr, new)
            else:
                blip.addnext(new)
        sppr = el.find(f"{{{P_NS}}}spPr")
        if rot:
            sppr.find(f"{{{A_NS}}}xfrm").set("rot", str(int(rot * 60000)))
        if custgeom:
            pg = sppr.find(f"{{{A_NS}}}prstGeom")
            sppr.replace(pg, etree.fromstring(custgeom.replace("<a:custGeom>", f"<a:custGeom {NSDECL}>", 1)))
        if ln:
            sppr.append(etree.fromstring(ln.replace("<a:ln", f"<a:ln {NSDECL}", 1)))
        if effects:
            sppr.append(etree.fromstring(f"<a:effectLst {NSDECL}>{effects}</a:effectLst>"))
        # move to end of tree (z-order follows call order)
        self.tree.remove(el)
        self.tree.append(el)
        self.names[name] = int(cnv.get("id"))
        return int(cnv.get("id"))


def rpr(st):
    sz = int(st.get("size", 18) * 100)
    b = ' b="1"' if st.get("bold") else ' b="0"'
    i = ' i="1"' if st.get("italic") else ""
    spc = f' spc="{int(st["spc"])}"' if st.get("spc") else ""
    font = st.get("font", "Segoe UI")
    fill = solid(st.get("color", "dk"), st.get("alpha"))
    eff = f"<a:effectLst>{st['effects']}</a:effectLst>" if st.get("effects") else ""
    return (f'<a:rPr lang="en-US" sz="{sz}"{b}{i}{spc} dirty="0">{fill}{eff}'
            f'<a:latin typeface="{font}"/><a:cs typeface="{font}"/></a:rPr>')


def T(text, **st):
    return (text, st)


def para(*runs, **kw):
    d = dict(kw)
    d["runs"] = list(runs)
    return d


# ---------------------------------------------------------------- custom geometry
def custgeom_from_paths(paths, w, h):
    """paths: list of list of commands [('M',(x,y)), ('L',(x,y)), ('C',(x1,y1,x2,y2,x,y)), ('Z',)] in a w*h box."""
    out = ""
    for cmds in paths:
        s = ""
        for c in cmds:
            if c[0] == "M":
                s += f'<a:moveTo><a:pt x="{int(c[1][0])}" y="{int(c[1][1])}"/></a:moveTo>'
            elif c[0] == "L":
                s += f'<a:lnTo><a:pt x="{int(c[1][0])}" y="{int(c[1][1])}"/></a:lnTo>'
            elif c[0] == "C":
                p = c[1]
                s += ("<a:cubicBezTo>" + "".join(f'<a:pt x="{int(p[k])}" y="{int(p[k + 1])}"/>' for k in (0, 2, 4))
                      + "</a:cubicBezTo>")
            elif c[0] == "Z":
                s += "<a:close/>"
        out += f'<a:path w="{int(w)}" h="{int(h)}">{s}</a:path>'
    return ('<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="l" t="t" r="r" b="b"/>'
            f'<a:pathLst>{out}</a:pathLst></a:custGeom>')


def parse_svg_path(d):
    """Minimal SVG path parser (M,L,H,V,C,Z + relative). Returns list of subpaths in absolute coords."""
    toks = re.findall(r"[MmLlHhVvCcZz]|-?\d*\.?\d+(?:e-?\d+)?", d)
    i, cx, cy, sx, sy = 0, 0.0, 0.0, 0.0, 0.0
    subs, cur, cmd = [], None, None
    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        if re.match(r"[A-Za-z]", toks[i]):
            cmd = toks[i]; i += 1
            if cmd in "Zz":
                cur.append(("Z",)); cx, cy = sx, sy; continue
        rel = cmd.islower(); C = cmd.upper()
        if C == "M":
            x, y = num(), num()
            if rel: x += cx; y += cy
            cur = [("M", (x, y))]; subs.append(cur); cx, cy, sx, sy = x, y, x, y
            cmd = "l" if rel else "L"
        elif C == "L":
            x, y = num(), num()
            if rel: x += cx; y += cy
            cur.append(("L", (x, y))); cx, cy = x, y
        elif C == "H":
            x = num(); x = x + cx if rel else x
            cur.append(("L", (x, cy))); cx = x
        elif C == "V":
            y = num(); y = y + cy if rel else y
            cur.append(("L", (cx, y))); cy = y
        elif C == "C":
            p = [num() for _ in range(6)]
            if rel: p = [p[k] + (cx if k % 2 == 0 else cy) for k in range(6)]
            cur.append(("C", tuple(p))); cx, cy = p[4], p[5]
    return subs


def bbox(sub):
    xs, ys = [], []
    for c in sub:
        if c[0] in "ML": xs.append(c[1][0]); ys.append(c[1][1])
        if c[0] == "C": xs += list(c[1][0::2]); ys += list(c[1][1::2])
    return min(xs), min(ys), max(xs), max(ys)


def to_box(subs, bb, scale=1000):
    x0, y0, x1, y1 = bb
    out = []
    for sub in subs:
        n = []
        for c in sub:
            if c[0] in "ML": n.append((c[0], ((c[1][0] - x0) * scale, (c[1][1] - y0) * scale)))
            elif c[0] == "C": n.append(("C", tuple((v - (x0 if k % 2 == 0 else y0)) * scale for k, v in enumerate(c[1]))))
            else: n.append(c)
        out.append(n)
    return out, (x1 - x0) * scale, (y1 - y0) * scale


# ---------------------------------------------------------------- media parts
def add_media_part(prs, slide, path, ext, ctype, rtype, idx):
    blob = open(path, "rb").read()
    part = Part(PackURI(f"/ppt/media/sfx{idx}.{ext}"), ctype, prs.part.package, blob)
    return slide.part.relate_to(part, rtype)


def transition_xml(kind="morph", dur=1500, snd=None):
    """kind: morph | fade | fadeblack | none. snd: (rId, name)."""
    s = f'<p:sndAc><p:stSnd><p:snd r:embed="{snd[0]}" name="{snd[1]}"/></p:stSnd></p:sndAc>' if snd else ""
    p14 = 'xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main"'
    if kind == "morph":
        return (f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" {NSDECL}>'
                f'<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" {p14} Requires="p159">'
                f'<p:transition spd="slow" p14:dur="{dur}"><p159:morph option="byObject"/>{s}</p:transition></mc:Choice>'
                f'<mc:Fallback><p:transition spd="slow"><p:fade/>{s}</p:transition></mc:Fallback></mc:AlternateContent>')
    if kind == "fadeblack":
        return (f'<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" {NSDECL}>'
                f'<mc:Choice {p14} Requires="p14"><p:transition spd="slow" p14:dur="{dur}"><p:fade thruBlk="1"/>{s}</p:transition></mc:Choice>'
                f'<mc:Fallback><p:transition spd="slow"><p:fade thruBlk="1"/>{s}</p:transition></mc:Fallback></mc:AlternateContent>')
    if kind == "fade":
        return f'<p:transition {NSDECL} spd="slow"><p:fade/>{s}</p:transition>'
    return ""


def set_transition(slide, xml):
    sld = slide._element
    for old in sld.findall(f"{{{P_NS}}}transition"):
        sld.remove(old)
    for old in sld.findall("{http://schemas.openxmlformats.org/markup-compatibility/2006}AlternateContent"):
        sld.remove(old)
    if not xml:
        return
    el = etree.fromstring(xml)
    # transition goes right after clrMapOvr (before timing)
    cmo = sld.find(f"{{{P_NS}}}clrMapOvr")
    cmo.addnext(el)


def set_background_image(slide, path):
    img_part, rId = slide.part.get_or_add_image_part(path)
    csld = slide._element.find(f"{{{P_NS}}}cSld")
    old = csld.find(f"{{{P_NS}}}bg")
    if old is not None:
        csld.remove(old)
    bg = etree.fromstring(f'<p:bg {NSDECL}><p:bgPr><a:blipFill dpi="0" rotWithShape="1"><a:blip r:embed="{rId}"/>'
                          f'<a:srcRect/><a:stretch><a:fillRect/></a:stretch></a:blipFill><a:effectLst/></p:bgPr></p:bg>')
    csld.insert(0, bg)


# ---------------------------------------------------------------- animation timing
class Anim:
    """groups: each = {'trigger': 'click'|'start', 'steps': [[effect,...], ...]}.
    Each step starts after the previous step ends ("After Previous"); effects inside a step start together
    ("With Previous") with their own delay."""

    def __init__(self):
        self.groups = []
        self.media = []

    def start(self):
        self.groups.append({"trigger": "start", "steps": [[]]})
        return self

    def click(self):
        self.groups.append({"trigger": "click", "steps": [[]]})
        return self

    def then(self):
        self.groups[-1]["steps"].append([])
        return self

    def add(self, kind, spid, dur=0.6, delay=0.0, **kw):
        self.groups[-1]["steps"][-1].append(dict(kind=kind, spid=spid, dur=dur, delay=delay, **kw))
        return self

    # ---- xml
    def xml(self, sp_ids_with_body):
        self._id = 2
        self._grp = {}
        self._bld = []
        def nid():
            self._id += 1
            return self._id
        pars = ""
        for g in self.groups:
            gid = nid()
            if g["trigger"] == "start":
                cond = '<p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="2"/></p:cond>'
            else:
                cond = '<p:cond delay="indefinite"/>'
            inner, t0 = "", 0.0
            for si, step in enumerate(g["steps"]):
                if not step:
                    continue
                sid = nid()
                effs, end = "", 0.0
                for ei, e in enumerate(step):
                    if si == 0 and ei == 0:
                        nt = "clickEffect" if g["trigger"] == "click" else "afterEffect"
                    elif ei == 0:
                        nt = "afterEffect"
                    else:
                        nt = "withEffect"
                    effs += self._effect(e, nt, nid)
                    end = max(end, e["delay"] + e["dur"] * (2 if e.get("autorev") else 1))
                inner += (f'<p:par><p:cTn id="{sid}" fill="hold"><p:stCondLst><p:cond delay="{int(t0 * 1000)}"/>'
                          f'</p:stCondLst><p:childTnLst>{effs}</p:childTnLst></p:cTn></p:par>')
                t0 += end
            pars += (f'<p:par><p:cTn id="{gid}" fill="hold"><p:stCondLst>{cond}</p:stCondLst>'
                     f'<p:childTnLst>{inner}</p:childTnLst></p:cTn></p:par>')
        media = ""
        for spid in self.media:
            media += (f'<p:video><p:cMediaNode vol="80000"><p:cTn id="{nid()}" fill="hold" display="0">'
                      f'<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:endCondLst><p:cond evt="onStopAudio" delay="0">'
                      f'<p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:endCondLst></p:cTn><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                      f'</p:cMediaNode></p:video>')
        bld = "".join(f'<p:bldP spid="{s}" grpId="{g}" animBg="1"/>' for s, g in self._bld if s in sp_ids_with_body)
        bldlst = f"<p:bldLst>{bld}</p:bldLst>" if bld else ""
        return (f'<p:timing {NSDECL}><p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
                f'<p:childTnLst><p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq">'
                f'<p:childTnLst>{pars}</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/>'
                f'</p:tgtEl></p:cond></p:prevCondLst><p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl>'
                f'</p:cond></p:nextCondLst></p:seq>{media}</p:childTnLst></p:cTn></p:par></p:tnLst>{bldlst}</p:timing>')

    def _effect(self, e, nt, nid):
        k, spid = e["kind"], e["spid"]
        dur, delay = int(e["dur"] * 1000), int(e["delay"] * 1000)
        eid = nid()   # parent id first: ids increase depth-first, like PowerPoint writes them
        tgt = f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
        acc = ""
        if e.get("decel"): acc += f' decel="{int(e["decel"] * 1000)}"'
        if e.get("accel"): acc += f' accel="{int(e["accel"] * 1000)}"'
        g = self._grp.get(spid, -1) + 1
        self._grp[spid] = g
        self._bld.append((spid, g))
        def setvis(v, d=0):
            return (f'<p:set><p:cBhvr><p:cTn id="{nid()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{d}"/></p:stCondLst>'
                    f'</p:cTn>{tgt}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:to><p:strVal val="{v}"/></p:to></p:set>')
        def anim(attr, frm, to):
            return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{nid()}" dur="{dur}"{acc} fill="hold"/>{tgt}'
                    f'<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr><p:tavLst>'
                    f'<p:tav tm="0"><p:val><p:strVal val="{frm}"/></p:val></p:tav><p:tav tm="100000"><p:val>'
                    f'<p:strVal val="{to}"/></p:val></p:tav></p:tavLst></p:anim>')
        def effect(filt, trans="in", d=dur):
            return (f'<p:animEffect transition="{trans}" filter="{filt}"><p:cBhvr><p:cTn id="{nid()}" dur="{d}"/>{tgt}'
                    f'</p:cBhvr></p:animEffect>')
        cls, pid, sub, body = "entr", 10, 0, ""
        if k == "fade":
            body = setvis("visible") + effect("fade")
        elif k == "zoom":
            s = e.get("scale", 0.85)
            pid, sub = 53, 16
            body = setvis("visible") + anim("ppt_w", f"#ppt_w*{s}", "#ppt_w") + anim("ppt_h", f"#ppt_h*{s}", "#ppt_h") + effect("fade")
        elif k == "rise":
            dy = e.get("dy", 0.04)
            pid = 42
            body = setvis("visible") + effect("fade") + anim("ppt_x", "#ppt_x", "#ppt_x") + anim("ppt_y", f"#ppt_y+{dy}", "#ppt_y")
        elif k == "slide":   # fade in while moving from dx (fraction of slide width)
            dx = e.get("dx", -0.04)
            pid = 42
            body = setvis("visible") + effect("fade") + anim("ppt_x", f"#ppt_x+{dx}", "#ppt_x") + anim("ppt_y", "#ppt_y", "#ppt_y")
        elif k == "wipe":
            d = e.get("dir", "left")
            pid, sub = 22, {"left": 8, "right": 2, "up": 4, "down": 1}[d]
            filt = {"left": "wipe(left)", "right": "wipe(right)", "up": "wipe(down)", "down": "wipe(up)"}[d]
            body = setvis("visible") + effect(filt)
        elif k == "wheel":
            pid, sub = 21, 1
            body = setvis("visible") + effect("wheel(1)")
        elif k == "fadeout":
            cls = "exit"
            body = effect("fade", "out") + setvis("hidden", max(dur - 1, 0))
        elif k == "motion":
            cls, pid = "path", 0
            body = (f'<p:animMotion origin="layout" path="{e["path"]}" pathEditMode="relative" ptsTypes="AA">'
                    f'<p:cBhvr><p:cTn id="{nid()}" dur="{dur}"{acc} fill="hold"/>{tgt}<p:attrNameLst><p:attrName>ppt_x</p:attrName>'
                    f'<p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr><p:rCtr x="0" y="0"/></p:animMotion>')
        elif k == "pulse":
            cls, pid = "emph", 6
            sc = int(e.get("scale", 1.08) * 100000)
            body = (f'<p:animScale><p:cBhvr><p:cTn id="{nid()}" dur="{dur}" autoRev="1" fill="hold"/>{tgt}</p:cBhvr>'
                    f'<p:by x="{sc}" y="{sc}"/></p:animScale>')
        elif k == "media":
            self.media.append(spid)
            self._bld.pop()
            return (f'<p:par><p:cTn id="{eid}" presetID="1" presetClass="mediacall" presetSubtype="0" fill="hold" nodeType="{nt}">'
                    f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst><p:cmd type="call" cmd="playFrom(0.0)">'
                    f'<p:cBhvr><p:cTn id="{nid()}" dur="{dur}" fill="hold"/>{tgt}</p:cBhvr></p:cmd></p:childTnLst></p:cTn></p:par>')
        else:
            raise ValueError(k)
        return (f'<p:par><p:cTn id="{eid}" presetID="{pid}" presetClass="{cls}" presetSubtype="{sub}" fill="hold" grpId="{g}" '
                f'nodeType="{nt}"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>{body}</p:childTnLst>'
                f'</p:cTn></p:par>')


def set_timing(slide, anim):
    sld = slide._element
    for old in sld.findall(f"{{{P_NS}}}timing"):
        sld.remove(old)
    body_ids = {int(s.get("id")) for s in sld.xpath(".//p:sp/p:nvSpPr/p:cNvPr")}
    el = etree.fromstring(anim.xml(body_ids))
    # timing must come after transition (or AlternateContent) and before extLst
    ext = sld.find(f"{{{P_NS}}}extLst")
    if ext is not None:
        ext.addprevious(el)
    else:
        sld.append(el)
