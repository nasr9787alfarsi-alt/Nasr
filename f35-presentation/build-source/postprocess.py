"""Inject native PowerPoint animations + transitions into a pptxgenjs deck.

usage: python postprocess.py in.pptx anim.json out.pptx
"""
import json, sys, zipfile, re
from lxml import etree

NS = {
    'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
    'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
}
P = '{%s}' % NS['p']

src, animf, dst = sys.argv[1:4]
ANIM = json.load(open(animf))


class Ids:
    def __init__(self):
        self.n = 0

    def __call__(self):
        self.n += 1
        return self.n


def tgt(spid):
    return f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'


def set_visible(ids, spid):
    return (f'<p:set><p:cBhvr><p:cTn id="{ids()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'{tgt(spid)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>')


def set_hidden(ids, spid, delay):
    return (f'<p:set><p:cBhvr><p:cTn id="{ids()}" dur="1" fill="hold"><p:stCondLst><p:cond delay="{delay}"/></p:stCondLst></p:cTn>'
            f'{tgt(spid)}<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="hidden"/></p:to></p:set>')


def anim_prop(ids, spid, attr, v0, v1, dur):
    def val(v):
        return f'<p:strVal val="{v}"/>' if isinstance(v, str) else f'<p:fltVal val="{v}"/>'
    return (f'<p:anim calcmode="lin" valueType="num"><p:cBhvr additive="base"><p:cTn id="{ids()}" dur="{dur}" fill="hold"/>'
            f'{tgt(spid)}<p:attrNameLst><p:attrName>{attr}</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val>{val(v0)}</p:val></p:tav><p:tav tm="100000"><p:val>{val(v1)}</p:val></p:tav></p:tavLst></p:anim>')


def anim_effect(ids, spid, filt, dur):
    return (f'<p:animEffect transition="in" filter="{filt}"><p:cBhvr><p:cTn id="{ids()}" dur="{dur}"/>{tgt(spid)}</p:cBhvr></p:animEffect>')


WIPE = {'wipeLeft': (8, 'wipe(left)'), 'wipeRight': (2, 'wipe(right)'), 'wipeUp': (4, 'wipe(up)'), 'wipeDown': (1, 'wipe(down)')}


def effect(ids, fx, spid, dur, delay, node, is_sp_text):
    """Return (xml, is_entrance)."""
    grp = ' grpId="0"' if is_sp_text else ''
    head = lambda pid, cls, sub, extra='': (f'<p:par><p:cTn id="{ids()}" presetID="{pid}" presetClass="{cls}" presetSubtype="{sub}"{extra} fill="hold"{grp} nodeType="{node}">'
                                              f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>')
    tail = '</p:childTnLst></p:cTn></p:par>'
    if fx == 'fade':
        return head(10, 'entr', 0) + set_visible(ids, spid) + anim_effect(ids, spid, 'fade', dur) + tail
    if isinstance(fx, str) and fx in WIPE:
        sub, f = WIPE[fx]
        return head(22, 'entr', sub) + set_visible(ids, spid) + anim_effect(ids, spid, f, dur) + tail
    if fx == 'zoom':
        return (head(53, 'entr', 16) + set_visible(ids, spid) + anim_prop(ids, spid, 'ppt_w', 0, '#ppt_w', dur)
                + anim_prop(ids, spid, 'ppt_h', 0, '#ppt_h', dur) + anim_effect(ids, spid, 'fade', dur) + tail)
    if fx in ('fadeUp', 'fadeRight'):
        if fx == 'fadeUp':
            px, py = ('#ppt_x', '#ppt_x'), ('#ppt_y+0.06', '#ppt_y')
        else:
            px, py = ('#ppt_x-0.04', '#ppt_x'), ('#ppt_y', '#ppt_y')
        return (head(42, 'entr', 0, ' decel="100000"') + set_visible(ids, spid) + anim_effect(ids, spid, 'fade', dur)
                + anim_prop(ids, spid, 'ppt_x', px[0], px[1], dur) + anim_prop(ids, spid, 'ppt_y', py[0], py[1], dur) + tail)
    if fx == 'flyRight':
        return (head(2, 'entr', 2, ' decel="100000"') + set_visible(ids, spid)
                + anim_prop(ids, spid, 'ppt_x', '1+#ppt_w/2', '#ppt_x', dur) + anim_prop(ids, spid, 'ppt_y', '#ppt_y', '#ppt_y', dur) + tail)
    if fx == 'appear':
        return head(1, 'entr', 0) + set_visible(ids, spid) + tail
    if fx == 'vanish':
        return head(1, 'exit', 0) + set_hidden(ids, spid, 0) + tail
    if fx == 'fadeOut':
        return (head(10, 'exit', 0) + f'<p:animEffect transition="out" filter="fade"><p:cBhvr><p:cTn id="{ids()}" dur="{dur}"/>{tgt(spid)}</p:cBhvr></p:animEffect>'
                + set_hidden(ids, spid, dur - 1) + tail)
    if isinstance(fx, dict) and fx.get('path'):
        d = ' '.join(f'L {x / 13.333:.4f} {y / 7.5:.4f}' for x, y in fx['path'])
        return (f'<p:par><p:cTn id="{ids()}" presetID="0" presetClass="path" presetSubtype="0" accel="30000" decel="40000" fill="hold"{grp} nodeType="{node}">'
                f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
                f'<p:animMotion origin="layout" path="M 0 0 {d} E" pathEditMode="relative" ptsTypes="{"A" * (len(fx["path"]) + 1)}">'
                f'<p:cBhvr><p:cTn id="{ids()}" dur="{dur}" fill="hold"/>{tgt(spid)}<p:attrNameLst><p:attrName>ppt_x</p:attrName><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr></p:animMotion>' + tail)
    if fx in ('spinLoop', 'spinLoopSlow'):
        return (f'<p:par><p:cTn id="{ids()}" presetID="8" presetClass="emph" presetSubtype="0" repeatCount="indefinite" fill="hold" nodeType="{node}">'
                f'<p:stCondLst><p:cond delay="{delay}"/></p:stCondLst><p:childTnLst>'
                f'<p:animRot by="21600000"><p:cBhvr><p:cTn id="{ids()}" dur="{dur}" fill="hold"/>{tgt(spid)}'
                f'<p:attrNameLst><p:attrName>r</p:attrName></p:attrNameLst></p:cBhvr></p:animRot>' + tail)
    raise ValueError(fx)


def build_timing(steps, name2id, textsp):
    ids = Ids()
    root_id, seq_id = ids(), ids()
    groups = []  # each: {'auto':bool, 'slices':[{'start':ms,'effects':[xml], 'end':ms}]}
    for st in steps:
        trig = st['trig']
        if trig in ('auto', 'click') or not groups:
            groups.append({'auto': trig == 'auto', 'slices': [], 'first': True})
            g = groups[-1]
            g['slices'].append({'start': 0, 'end': 0, 'fx': []})
            node = 'afterEffect' if trig == 'auto' else 'clickEffect'
        else:
            g = groups[-1]
            if trig == 'after':
                prev = g['slices'][-1]
                g['slices'].append({'start': prev['end'], 'end': prev['end'], 'fx': []})
                node = 'afterEffect'
            else:
                node = 'withEffect'
        sl = g['slices'][-1]
        delay = int(st.get('delay', 0))
        dur = int(st.get('dur', 500))
        first_in_step = True
        for nm in st['names']:
            if nm not in name2id:
                raise KeyError(f'shape name not found: {nm!r}')
            spid = name2id[nm]
            nt = node if first_in_step else 'withEffect'
            first_in_step = False
            sl['fx'].append((st['fx'], spid, dur, delay, nt))
        is_loop = isinstance(st['fx'], str) and st['fx'].startswith('spinLoop')
        sl['end'] = max(sl['end'], sl['start'] + delay + (0 if is_loop else dur))

    out = []
    for g in groups:
        cond = '<p:cond delay="indefinite"/>' + (f'<p:cond evt="onBegin" delay="0"><p:tn val="{seq_id}"/></p:cond>' if g['auto'] else '')
        gx = f'<p:par><p:cTn id="{ids()}" fill="hold"><p:stCondLst>{cond}</p:stCondLst><p:childTnLst>'
        for sl in g['slices']:
            gx += f'<p:par><p:cTn id="{ids()}" fill="hold"><p:stCondLst><p:cond delay="{sl["start"]}"/></p:stCondLst><p:childTnLst>'
            for fx, spid, dur, delay, nt in sl['fx']:
                gx += effect(ids, fx, spid, dur, delay, nt, spid in textsp and not (isinstance(fx, str) and fx.startswith('spin')))
            gx += '</p:childTnLst></p:cTn></p:par>'
        gx += '</p:childTnLst></p:cTn></p:par>'
        out.append(gx)
    bld = ''.join(f'<p:bldP spid="{i}" grpId="0" animBg="1"/>' for i in sorted(textsp_used))
    xml = (f'<p:timing xmlns:p="{NS["p"]}"><p:tnLst><p:par><p:cTn id="{root_id}" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
           f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="{seq_id}" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
           + ''.join(out) +
           '</p:childTnLst></p:cTn><p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
           '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>'
           '</p:childTnLst></p:cTn></p:par></p:tnLst>'
           + (f'<p:bldLst>{bld}</p:bldLst>' if bld else '') + '</p:timing>')
    return xml


TRANS = {
    'fade': '<p:transition xmlns:p="{p}" spd="med"><p:fade/></p:transition>',
    'fadeBlack': '<p:transition xmlns:p="{p}" spd="slow"><p:fade thruBlk="1"/></p:transition>',
    'none': '<p:transition xmlns:p="{p}"/>',
    'push': '<p:transition xmlns:p="{p}" spd="slow"><p:push dir="u"/></p:transition>',
    'morph': ('<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006">'
              '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
              '<p:transition xmlns:p="{p}" xmlns:p14="http://schemas.microsoft.com/office/powerpoint/2010/main" spd="slow" p14:dur="1800"><p159:morph option="byObject"/></p:transition>'
              '</mc:Choice><mc:Fallback><p:transition xmlns:p="{p}" spd="slow"><p:fade/></p:transition></mc:Fallback></mc:AlternateContent>'),
}

zin = zipfile.ZipFile(src)
zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
report = []
# --- de-duplicate identical media (pptxgenjs stores one copy per use) ---
import hashlib, posixpath
first, remap = {}, {}
for item in zin.infolist():
    if item.filename.startswith('ppt/media/'):
        h = hashlib.md5(zin.read(item.filename)).hexdigest()
        if h in first: remap[posixpath.basename(item.filename)] = posixpath.basename(first[h])
        else: first[h] = item.filename
report.append(f'media: {len(first)} unique files kept, {len(remap)} duplicates removed')
def fix_rels(data):
    t = data.decode('utf-8')
    for a, b in remap.items():
        t = t.replace(f'../media/{a}"', f'../media/{b}"')
    return t.encode('utf-8')
for item in zin.infolist():
    if item.filename.endswith('/'): continue
    if item.filename.startswith('ppt/media/') and posixpath.basename(item.filename) in remap: continue
    data = zin.read(item.filename)
    if item.filename.endswith('.rels'): data = fix_rels(data)
    m = re.fullmatch(r'ppt/slides/slide(\d+)\.xml', item.filename)
    if m and m.group(1) in ANIM:
        n = m.group(1)
        spec = ANIM[n]
        doc = etree.fromstring(data)
        name2id, textsp = {}, set()
        for el in doc.iter(P + 'cNvPr'):
            nm = el.get('name')
            if nm in name2id:
                raise ValueError(f'slide {n}: duplicate shape name {nm!r}')
            name2id[nm] = el.get('id')
            sp = el.getparent().getparent()
            if sp.tag == P + 'sp' and sp.find(P + 'txBody') is not None:
                textsp.add(el.get('id'))
        for el in doc.iter(P + 'cNvPr'):
            if el.get('name') == 'Title':
                nv = el.getparent()
                c = nv.find(P + 'cNvSpPr')
                if c is not None and 'txBox' in c.attrib: del c.attrib['txBox']
                nvpr = nv.find(P + 'nvPr')
                for ch in list(nvpr): nvpr.remove(ch)
                etree.SubElement(nvpr, P + 'ph', type='title')
        animated = {name2id[nm] for st in spec['steps'] for nm in st['names'] if not (isinstance(st['fx'], str) and st['fx'].startswith('spin'))}
        textsp_used = textsp & animated
        # remove any existing transition/timing
        for tag in ('transition', 'timing'):
            for el in doc.findall(P + tag):
                doc.remove(el)
        clr = doc.find(P + 'clrMapOvr')
        idx = list(doc).index(clr) + 1 if clr is not None else 1
        tr = etree.fromstring(TRANS[spec['transition']].replace('{p}', NS['p']))
        doc.insert(idx, tr)
        if spec['steps']:
            tm = etree.fromstring(build_timing(spec['steps'], name2id, textsp))
            doc.insert(idx + 1, tm)
        data = etree.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True)
        clicks = sum(1 for st in spec['steps'] if st['trig'] == 'click')
        report.append(f'slide {n}: {spec["transition"]}, {len(spec["steps"])} steps, {clicks} clicks')
    zout.writestr(item, data)
zout.close()
print('\n'.join(report))
