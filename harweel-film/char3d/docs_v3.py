"""Build Character_Design_Report.pdf and Rig_Test_Report.pdf for the V3 approval package.
Usage: python3 docs_v3.py PACKAGE_ROOT   (expects Teacher/Renders, Engineer/Renders, Combined, */Rig_Documentation)"""
import sys, os, json, glob
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle, KeepTogether

ROOT = os.path.abspath(sys.argv[1])
DOC = f"{ROOT}/Documentation"
os.makedirs(DOC, exist_ok=True)
NOTES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "v3_review_notes.json")))
ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=18, spaceAfter=8)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=13, spaceBefore=10, spaceAfter=4)
BODY = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=13)
SMALL = ParagraphStyle("s", parent=BODY, fontSize=8, leading=10, textColor=colors.HexColor("#555555"))
W = A4[0] - 30 * mm
TMP = []


def img(path, width=W, max_h=200 * mm):
    if not os.path.exists(path):
        return Paragraph(f"[missing image: {os.path.basename(path)}]", SMALL)
    from PIL import Image as PI
    im = PI.open(path).convert("RGB")
    w, h = im.size
    tmp = os.path.join(DOC, ".tmp_" + os.path.basename(path).rsplit(".", 1)[0] + ".jpg")
    im.save(tmp, quality=86, optimize=True)
    TMP.append(tmp)
    path = tmp
    s = min(width / w, max_h / h)
    return Image(path, w * s, h * s)


def bullets(items):
    return [Paragraph("&bull; " + t, BODY) for t in items]


def table(rows, widths):
    t = Table(rows, colWidths=widths)
    t.setStyle(TableStyle([("FONT", (0, 0), (-1, -1), "Helvetica", 8.5), ("FONT", (0, 0), (-1, 0), "Helvetica-Bold", 8.5),
                           ("GRID", (0, 0), (-1, -1), 0.3, colors.grey), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e6e6e6"))]))
    return t


def P(t, st=BODY):
    return Paragraph(t, st)


def build(name, story):
    d = SimpleDocTemplate(f"{DOC}/{name}", pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                          title=name.replace("_", " ").replace(".pdf", ""))
    d.build(story)
    print("pdf", name, os.path.getsize(f"{DOC}/{name}"))


def rep(kind):
    return json.load(open(f"{ROOT}/{kind}/Rig_Documentation/{kind}_export_report.json"))


# ------------------------------------------------------------------ design report
s = [P("PDO Characters - Character Design Report", H1), P(NOTES["status"], BODY), Spacer(1, 4)]
s += [P("1. How these characters were made (tools and method)", H2)] + bullets(NOTES["method"])
s += [P("2. Side-by-side and silhouette test", H2), img(f"{ROOT}/Combined/sheets/C_1_Side_by_Side.png", max_h=95 * mm),
      img(f"{ROOT}/Combined/sheets/C_2_Silhouettes.png", max_h=70 * mm)] + bullets(NOTES["distinct"])
for kind in ("Teacher", "Engineer"):
    w = kind[0]; r = rep(kind)
    s += [PageBreak(), P(f"3{'a' if w == 'T' else 'b'}. {kind}", H2)] + bullets(NOTES[f"{kind}_design"])
    s += [img(f"{ROOT}/{kind}/Renders/sheets/{w}_1_Turnaround.png", max_h=90 * mm),
          img(f"{ROOT}/{kind}/Renders/sheets/{w}_2_Face_Hands.png", max_h=75 * mm), PageBreak(),
          img(f"{ROOT}/{kind}/Renders/sheets/{w}_6_Clothing_Accessories.png", max_h=150 * mm)]
    rows = [["Mesh", "Faces", "Topology", "Shape keys"]]
    for n, m in sorted(r["meshes"].items(), key=lambda kv: -kv[1]["faces"])[:14]:
        rows.append([n.replace(kind + "_", ""), f"{m['faces']:,}", "quads (retopo)" if m["quads"] else "triangles (sculpt mesh)", str(len(m["shape_keys"]))])
    tot = sum(m["faces"] for m in r["meshes"].values())
    s += [Spacer(1, 4), P(f"Largest meshes (total {tot:,} faces across {len(r['meshes'])} meshes):", SMALL), table(rows, [60 * mm, 25 * mm, 50 * mm, 25 * mm])]
s += [PageBreak(), P("4. Branding: PDO emblem and Oman flag", H2)] + bullets(NOTES["branding"])
s += [img(f"{ROOT}/Engineer/References/branding_comparison.png", max_h=120 * mm)]
s += [P("5. Known limitations (honest assessment)", H2)] + bullets(NOTES["limitations"])
s += [P("6. Decisions needed from you", H2)] + bullets(NOTES["questions"])
build("Character_Design_Report.pdf", s)

# ------------------------------------------------------------------ rig test report
s = [P("PDO Characters - Rig Test Report", H1), P(NOTES["status"], BODY)]
s += [P("1. Skeleton and controls (identical layout on both characters)", H2)] + bullets(NOTES["rig_layout"])
s += [P("2. Skinning method", H2)] + bullets(NOTES["skinning"])
s += [P("3. Deformation stress tests", H2), P(NOTES["deform_intro"], BODY)]
for kind in ("Teacher", "Engineer"):
    s += [img(f"{ROOT}/{kind}/Rig_Documentation/{kind}_deformation_tests.png", max_h=210 * mm)]
s += [P("Results", H2)]
rows = [["Test", "Teacher", "Engineer"]] + [[P(t, SMALL), P(a, SMALL), P(b, SMALL)] for t, a, b in NOTES["deform_results"]]
s += [table(rows, [45 * mm, 67 * mm, 67 * mm])]
s += [PageBreak(), P("4. Facial controls: expressions, blink, eye direction", H2)]
for kind in ("Teacher", "Engineer"):
    s += [img(f"{ROOT}/{kind}/Renders/sheets/{kind[0]}_3_Expressions.png", max_h=110 * mm)]
s += [img(f"{ROOT}/Engineer/Renders/sheets/E_3b_Eyes_Without_Glasses.png", max_h=60 * mm)]
s += bullets(NOTES["face_results"])
s += [PageBreak(), P("5. English lip-sync visemes", H2)]
for kind in ("Teacher", "Engineer"):
    s += [img(f"{ROOT}/{kind}/Renders/sheets/{kind[0]}_4_Visemes.png", max_h=105 * mm)]
s += [PageBreak(), P("6. Hands and fingers", H2)]
for kind in ("Teacher", "Engineer"):
    s += [img(f"{ROOT}/{kind}/Renders/sheets/{kind[0]}_5_Hand_Gestures.png", max_h=110 * mm)]
s += bullets(NOTES["hand_results"])
s += [PageBreak(), P("7. Files and exports", H2)] + bullets(NOTES["exports"])
s += [P("8. Open rig issues", H2)] + bullets(NOTES["rig_issues"])
build("Rig_Test_Report.pdf", s)

for f in set(TMP):
    os.remove(f)
