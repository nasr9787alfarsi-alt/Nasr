"""Post-fix for docx-js output: unique bookmark ids and schema order of paragraph borders.
Usage: python3 fix_docx.py in.docx out.docx"""
import re, sys, zipfile
src, dst = sys.argv[1:3]
zin = zipfile.ZipFile(src)
xml = zin.read("word/document.xml").decode("utf8")
# 1) unique ids for each bookmarkStart/End pair (pairs are adjacent per paragraph)
n = [0]
def ren(m):  # bookmarks are non-overlapping start/end pairs: number them in sequence
    tag = m.group(0)
    if tag.startswith("<w:bookmarkStart"):
        n[0] += 1
    return re.sub(r'w:id="\d+"', f'w:id="{n[0]}"', tag)
xml = re.sub(r'<w:bookmark(?:Start|End) [^>]*/>', ren, xml)
# 2) w:pBdr children in schema order: top, left, bottom, right, between, bar
order = ["top", "left", "bottom", "right", "between", "bar"]
def fixb(m):
    parts = re.findall(r'<w:(\w+) [^>]*/>', m.group(1))
    els = {k: e for k, e in zip(parts, re.findall(r'<w:\w+ [^>]*/>', m.group(1)))}
    return "<w:pBdr>" + "".join(els[k] for k in order if k in els) + "</w:pBdr>"
xml = re.sub(r'<w:pBdr>(.*?)</w:pBdr>', fixb, xml, flags=re.S)
with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
    for it in zin.infolist():
        if it.filename.endswith("/"):
            continue
        z.writestr(it, xml.encode("utf8") if it.filename == "word/document.xml" else zin.read(it.filename))
print("bookmarks renumbered:", n[0])
