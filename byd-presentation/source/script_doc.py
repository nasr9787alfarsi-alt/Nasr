import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from content import SLIDES
GREEN, TEAL, GREY = RGBColor(0x00, 0xB4, 0x77), RGBColor(0x08, 0x9A, 0xA2), RGBColor(0x5A, 0x5A, 0x5A)
doc = Document()
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
st = doc.styles["Normal"]; st.font.name = "Segoe UI"; st.font.size = Pt(10.5)
def h(text, size, color, bold=True, after=4):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = bold; r.font.size = Pt(size); r.font.color.rgb = color
    p.paragraph_format.space_after = Pt(after); return p
def label(text):
    p = doc.add_paragraph(); r = p.add_run(text.upper()); r.bold = True; r.font.size = Pt(8.5); r.font.color.rgb = TEAL
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(2)
h("BYD: Build Your Dreams", 26, GREEN, after=2)
h("Speaker script, slide guide and visual concept", 13, GREY, bold=False, after=14)
total = sum(d["dur"] for d in SLIDES)
label("Running time")
doc.add_paragraph(f"14 presented slides, about {total // 60} min {total % 60:02d} s including pauses and animation beats "
                  "(the script alone is about 1,240 words, roughly 9.5 minutes at a relaxed speaking pace). Slide 15 is a reference slide and is not presented.")
label("Visual concept: “The Charge”")
for t in [
    "BYD began as a battery company, and this audience works in energy, so the story is told as a battery charging from 0% to 100%.",
    "Blade cells: long, thin rounded bars (a nod to BYD's Blade Battery) are the recurring shape: fact markers, chart bars, milestone and lesson cards.",
    "Charge ring: a glowing ring, echoing PDO's round emblem, fills clockwise around the BYD logo at the opening and again at the close.",
    "Two moods: dark 'night' scenes in a deep PDO green-black for dramatic moments; bright white PDO scenes for calm, explanatory moments. The rhythm alternates on purpose.",
    "Living timeline: a thin timeline along the bottom (1966 to 2025) fills with green and glides to each new year using the Morph transition.",
    "PDO branding: built on the official PDO template, with its layouts, Segoe UI fonts, green-teal palette and approved logos (white version on dark slides). The dark backgrounds use PDO's own swoosh pattern, and the photos are framed in PDO's signature curved shape.",
    "Motion: Morph transitions between chapters; a mechanical rolling counter (1914, 4,000); a phone battery that transforms into a car; a charge-up bar chart; and an embedded 3D animation of Blade cells assembling into a pack.",
    "Sound: five short, original effects (swell, whoosh, ticking roll, impact, shimmer) on five transitions only. The talk works fully with sound muted.",
]:
    doc.add_paragraph(t, style="List Bullet")
label("Before you present")
for t in ["Use PowerPoint 2019 or Microsoft 365 for the Morph transitions; older versions fall back to a smooth fade automatically.",
          "Everything is embedded (video, sounds, images), so no internet connection is needed.",
          "In the editor, the 3D video on slide 10 shows an empty first frame; it plays automatically in Slide Show.",
          "Fonts are Segoe UI (standard on Windows). [CLICK] in the script means: advance once."]:
    doc.add_paragraph(t, style="List Bullet")
for d in SLIDES:
    doc.add_page_break()
    h(f"Slide {d['n']}: {d['title']}", 17, GREEN, after=2)
    p = doc.add_paragraph(); r = p.add_run(f"About {d['dur']} seconds"); r.font.color.rgb = GREY; r.italic = True
    label("Main message"); doc.add_paragraph(d["message"])
    label("Text on the slide")
    for t in d["onscreen"]:
        doc.add_paragraph(t, style="List Bullet")
    label("Speaking script")
    for t in d["script"]:
        p = doc.add_paragraph()
        if t.startswith("[CLICK]"):
            r = p.add_run("[CLICK] "); r.bold = True; r.font.color.rgb = TEAL; t = t[8:]
        r = p.add_run(t); r.font.size = Pt(12)
        p.paragraph_format.space_after = Pt(6)
    label("Animation and transition"); doc.add_paragraph(d["motion"])
    label("Sound"); doc.add_paragraph(d["sound"])
doc.save(sys.argv[1]); print("saved")
