# Pass-1 helper for the Mission Map panels / zoom snapshots.
# The snapshot sits under the live slide, so it must never contain TEXT or vector shapes:
# a raster of text rendered with other font metrics would show as doubled text in PowerPoint
# (the slide-31 overlap). Keep only pictures that are visible when the slide starts.
import sys, zipfile, re
from lxml import etree
src, dst = sys.argv[1:3]
NS = {'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'a': 'http://schemas.openxmlformats.org/drawingml/2006/main'}
zin = zipfile.ZipFile(src); zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
for it in zin.infolist():
    data = zin.read(it.filename)
    if re.match(r'ppt/slides/slide\d+\.xml$', it.filename):
        doc = etree.fromstring(data)
        ent = set()
        for ctn in doc.iterfind('.//p:cTn[@presetClass="entr"]', NS):
            for t in ctn.iterfind('.//p:spTgt', NS): ent.add(t.get('spid'))
        tree = doc.find('.//p:cSld/p:spTree', NS)
        for el in list(tree):
            nv = el.find('.//p:cNvPr', NS)
            if nv is None: continue
            nm = nv.get('name', '')
            keep_kind = el.tag.endswith('}pic')
            if (not keep_kind) or nv.get('id') in ent or (nm.startswith('!!') and not nm.startswith('!!z_')):
                tree.remove(el)
        for t in doc.findall('p:timing', NS): doc.remove(t)
        data = etree.tostring(doc, xml_declaration=True, encoding='UTF-8', standalone=True)
    zout.writestr(it, data)
zout.close()
