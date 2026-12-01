import re, sys, os
b = sys.argv[1] + "/ppt/"
src = open(b + "slideLayouts/slideLayout12.xml").read()
rels = open(b + "slideLayouts/_rels/slideLayout12.xml.rels").read()
# 1) name + dark background
x = src.replace('<p:cSld name="Short Title ">',
  '<p:cSld name="Cinematic Dark"><p:bg><p:bgPr><a:solidFill><a:srgbClr val="061A17"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>')
# 2) swoosh behind logo: translucent white instead of light grey
x = x.replace('<a:solidFill><a:schemeClr val="bg1"><a:lumMod val="95000"/></a:schemeClr></a:solidFill>',
              '<a:solidFill><a:srgbClr val="FFFFFF"><a:alpha val="7000"/></a:srgbClr></a:solidFill>', 1)
# 3) title placeholder colour -> white
x = x.replace('<a:defRPr sz="3600" b="1"><a:solidFill><a:schemeClr val="accent1"/></a:solidFill>',
              '<a:defRPr sz="3600" b="1"><a:solidFill><a:schemeClr val="bg1"/></a:solidFill>')
x = x.replace('<a:srgbClr val="00B477"/></a:solidFill><a:latin typeface="Segoe UI"', '<a:schemeClr val="bg1"/></a:solidFill><a:latin typeface="Segoe UI"', 1)
# 4) slide number: light text
x = x.replace('<p:ph type="sldNum" sz="quarter" idx="10"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>',
  '<p:ph type="sldNum" sz="quarter" idx="10"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle><a:lvl1pPr><a:defRPr><a:solidFill><a:srgbClr val="FFFFFF"><a:alpha val="55000"/></a:srgbClr></a:solidFill></a:defRPr></a:lvl1pPr></a:lstStyle>')
x = re.sub(r'<p14:creationId [^>]*/>', '', x)
assert 'Cinematic Dark' in x and 'alpha val="7000"' in x and '55000' in x
open(b + "slideLayouts/slideLayout14.xml", "w").write(x)
# white approved PDO lockup (image47 = white "For Oman" + emblem, same proportions as image1)
open(b + "slideLayouts/_rels/slideLayout14.xml.rels", "w").write(rels.replace("../media/image1.png", "../media/image47.png"))
ct = open(sys.argv[1] + "/[Content_Types].xml").read()
ct = ct.replace('<Override PartName="/ppt/slideLayouts/slideLayout12.xml"',
  '<Override PartName="/ppt/slideLayouts/slideLayout14.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/><Override PartName="/ppt/slideLayouts/slideLayout12.xml"')
open(sys.argv[1] + "/[Content_Types].xml", "w").write(ct)
mr = open(b + "slideMasters/_rels/slideMaster1.xml.rels").read()
mr = mr.replace("</Relationships>", '<Relationship Id="rId900" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout14.xml"/></Relationships>')
open(b + "slideMasters/_rels/slideMaster1.xml.rels", "w").write(mr)
m = open(b + "slideMasters/slideMaster1.xml").read()
ids = [int(i) for i in re.findall(r'<p:sldLayoutId id="(\d+)"', m)]
m = m.replace("</p:sldLayoutIdLst>", f'<p:sldLayoutId id="{max(ids)+1}" r:id="rId900"/></p:sldLayoutIdLst>')
open(b + "slideMasters/slideMaster1.xml", "w").write(m)
print("layout14 ok; ids", max(ids)+1)
