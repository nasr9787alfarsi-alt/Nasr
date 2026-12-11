"""Scene 02 timeline spacing: a plan diagram of the time seam (PIL only, no Blender).

Numbers are the ones the scene is built from (sc02_timeline.py): the seam runs x = -600..700 m along y = SECTION_Y
(1,300 m); 1997 sits at x = -80 m; PER_YEAR = 8 m; every other year's position is X97 + (year - 1997) * 8.
Usage: python3 sc02_spacing_diagram.py OUT.png
"""
import sys
from PIL import Image, ImageDraw, ImageFont

SEAM = (-600.0, 700.0)
X97, PER_YEAR = -80.0, 8.0
MILESTONES = {1997: "revealed", 2004: "revealed", 2014: "dormant", 2019: "dormant", 2024: "dormant"}
XS = {y: X97 + (y - 1997) * PER_YEAR for y in MILESTONES}

S = 2                                    # drawn at 2x
W, H = 1920 * S, 1180 * S
SURFACE, INK, INK2, GRID = "#ffffff", "#191919", "#666666", "#d9d9d9"
C_REV, C_DOR = "#257de0", "#f47230"      # validated categorical slots 1 and 2 (light surface)
FD = "/usr/share/fonts/opentype/inter/"


def font(name, px):
    return ImageFont.truetype(FD + name, px * S)


F_T, F_H, F_B, F_S, F_N = (font("InterDisplay-SemiBold.otf", 40), font("Inter-SemiBold.otf", 24),
                           font("Inter-Medium.otf", 20), font("Inter-Regular.otf", 18), font("InterDisplay-SemiBold.otf", 26))

im = Image.new("RGB", (W, H), SURFACE)
d = ImageDraw.Draw(im)


def text(xy, s, f, fill=INK, anchor="la"):
    d.text((xy[0] * S, xy[1] * S), s, font=f, fill=fill, anchor=anchor)


def line(a, b, fill, w):
    d.line([(a[0] * S, a[1] * S), (b[0] * S, b[1] * S)], fill=fill, width=int(w * S))


def rrect(x0, y0, x1, y1, fill, r=4):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill)


def marker(x, y, kind, r=9):
    box = [(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S]
    if kind == "revealed":
        d.ellipse(box, fill=C_REV, outline=SURFACE, width=2 * S)
    else:
        d.ellipse(box, fill=SURFACE, outline=C_DOR, width=3 * S)


L, R = 110, 1810
text((L, 54), "Scene 02 · the time seam: how distance shows time", F_T)
text((L, 104), "Plan view (from above), west on the left. Distance along the seam is proportional to time: 8 m per year. "
     "Positions away from the seam are illustrative, not geographic.", F_B, INK2)

# ---------------------------------------------------------------- 1. the whole seam (1,300 m)
y1 = 270
text((L, y1 - 100), "1  The whole seam: 1,300 m (x = −600 m to +700 m)", F_H)
k1 = (R - L) / (SEAM[1] - SEAM[0])
px = lambda x: L + (x - SEAM[0]) * k1
rrect(px(SEAM[0]), y1 - 5, px(X97) - 2, y1 + 5, GRID)
rrect(px(XS[2024]) + 2, y1 - 5, px(SEAM[1]), y1 + 5, GRID)
rrect(px(X97), y1 - 7, px(XS[2024]), y1 + 7, C_REV)
for x in range(-600, 701, 100):
    line((px(x), y1 + 16), (px(x), y1 + 24), INK2, 1.5)
    text((px(x), y1 + 30), (f"{x:+d} m" if x else "0 m").replace("-", "−"), F_S, INK2, "ma")
text((px(-340), y1 - 36), "Scene 01's section line, continued west to the horizon", F_S, INK2, "ms")
text((px(-340), y1 - 14), "520 m · no dates", F_S, INK2, "ms")
text((px(418), y1 - 36), "continues east towards the sunrise", F_S, INK2, "ms")
text((px(418), y1 - 14), "564 m · no dates", F_S, INK2, "ms")
text((px(28), y1 - 36), "dated stretch", F_B, INK, "ms")
text((px(28), y1 - 14), "216 m", F_S, INK, "ms")
# zoom guides
for xa, xb in ((X97, L), (XS[2024], R)):
    line((px(xa), y1 + 56), (xb, y1 + 106), GRID, 1.5)

# ---------------------------------------------------------------- 2. the dated stretch (216 m = 27 years x 8 m)
y2 = 520
text((L, y2 - 120), "2  The dated stretch: 1997 to 2024 = 27 years × 8 m = 216 m (x = −80 m to +136 m)", F_H)
k2 = (R - L) / (XS[2024] - X97)
qx = lambda x: L + (x - X97) * k2
line((qx(X97), y2), (qx(XS[2024]), y2), C_REV, 4)
for yr in range(1997, 2025):
    x = qx(X97 + (yr - 1997) * PER_YEAR)
    big = yr in MILESTONES
    line((x, y2 - (18 if big else 9)), (x, y2 + (18 if big else 9)), INK if big else INK2, 2 if big else 1.5)
    if not big:
        text((x, y2 + 16), f"’{yr % 100:02d}", F_S, "#9a9a9a", "ma")
for yr, kind in MILESTONES.items():
    x = qx(XS[yr])
    marker(x, y2, kind)
    text((x, y2 - 52), str(yr), F_N, INK, "ms")
    text((x, y2 - 26), f"x = {XS[yr]:+.0f} m".replace("-", "−"), F_S, INK2, "ms")
# distances between milestones
yb = y2 + 72
ys = sorted(MILESTONES)
for a, b in zip(ys, ys[1:]):
    xa, xb = qx(XS[a]) + 4, qx(XS[b]) - 4
    line((xa, yb), (xb, yb), INK2, 1.5)
    line((xa, yb - 7), (xa, yb + 7), INK2, 1.5); line((xb, yb - 7), (xb, yb + 7), INK2, 1.5)
    text(((xa + xb) / 2, yb + 14), f"{XS[b] - XS[a]:.0f} m", F_B, INK, "ma")
    text(((xa + xb) / 2, yb + 40), f"{b - a} years", F_S, INK2, "ma")
# legend
ly = y2 + 190
marker(L + 10, ly, "revealed")
text((L + 30, ly), "revealed in Scene 02 (1997 discovery, 2004 first oil)", F_B, INK, "lm")
marker(L + 620, ly, "dormant")
text((L + 640, ly), "visible but dormant: awakened in Scenes 06, 07 and 08", F_B, INK, "lm")
line((L + 1250, ly - 12), (L + 1250, ly + 12), INK2, 1.5)
text((L + 1262, ly), "a small light mark every year (every 8 m)", F_B, INK, "lm")

# ---------------------------------------------------------------- 3. what is and is not to scale
y3 = 760
text((L, y3), "3  What is to scale, and what is not", F_H)
rows = [
    ("To scale (time)", "Only distance ALONG the seam, between 1997 and 2024: 8 m = 1 year. The gaps read 7 : 10 : 5 : 5."),
    ("Not to scale", "The years stand 6 m north of the seam (for legibility). The Harweel cluster outlines, their sizes and "
                     "positions are illustrative,"),
    ("", "with no real field boundaries or geography; on screen they carry the caption “Illustrative · field shapes and positions not to scale”."),
    ("No dates outside", "West of 1997 and east of 2024 the seam carries no dates and no scale: it is the line running on "
                         "to the horizon."),
    ("Numeral size", "The numerals are 2.4 m tall; the three dormant years (2014, 2019, 2024) are drawn 1.6× larger (3.8 m) and "
                     "turned towards the held wide view,"),
    ("", "because they are only ever seen from far off. Their positions along the seam are unchanged: only their size and facing differ."),
    ("Why 8 m", "At the 35 mm lens, the held wide view (frames 698–718) holds all 216 m with the five numerals clearly apart;"),
    ("", "the 40 m gaps (2014–2019–2024) are foreshortened there but stay three separate numerals (checked in the frame-708 render)."),
]
yy = y3 + 50
for a, b in rows:
    if a:
        text((L, yy), a, F_B, INK)
    text((L + 230, yy), b, F_S, INK2)
    yy += 38
text((L, H / S - 40), "Values from sc02_timeline.py (PER_YEAR = 8.0, X97 = −80.0; seam sampled x = −600 … 700). "
     "Plan diagram, not a render.", F_S, "#9a9a9a")

out = sys.argv[1] if len(sys.argv) > 1 else "HARWEEL_Sc02_MOTION_timeline_spacing.png"
im.save(out)
print("saved", out, im.size)
