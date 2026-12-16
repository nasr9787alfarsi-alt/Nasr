"""Re-draws the user's Simulink diagram (same structure) with every block numbered and
labelled with its official MATLAB/Simulink name + library."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle

fig, ax = plt.subplots(figsize=(22, 13.5))
ax.set_xlim(0, 205); ax.set_ylim(4, 126); ax.set_aspect("equal"); ax.axis("off")
fig.patch.set_facecolor("white")
PHYS, SIG, SPS, SL = "#1b3a6b", "black", "#e8f1ff", "#fff8e1"   # SPS blocks blue, Simulink blocks yellow

def block(x, y, w, h, inner="", fc="white", fs=8.5, ls="-", ec="black"):
    ax.add_patch(Rectangle((x + .45, y - .45), w, h, fc="#cfcfcf", ec="none", zorder=1))
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.4, ls=ls, zorder=2))
    if inner:
        ax.text(x + w / 2, y + h / 2, inner, ha="center", va="center", fontsize=fs, zorder=3)

def badge(x, y, n):
    ax.add_patch(Circle((x, y), 1.9, fc="#c00000", ec="white", lw=1, zorder=8))
    ax.text(x, y, str(n), ha="center", va="center", fontsize=8.5 if len(str(n)) < 3 else 7, color="white", weight="bold", zorder=9)

def name(x, y, s, lib, va="top", ha="center"):
    ax.text(x, y, s, ha=ha, va=va, fontsize=9.5, weight="bold", zorder=3)
    ax.text(x, y + (-2.4 if va == "top" else 2.4), lib, ha=ha, va=va, fontsize=7.5, color="#555", style="italic", zorder=3)

def sig(pts, c=SIG, lw=1.3):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, zorder=2)
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    d = np.array([x2 - x1, y2 - y1], float); d /= np.linalg.norm(d); n = np.array([-d[1], d[0]])
    tip = np.array([x2, y2]); base = tip - 1.5 * d
    ax.add_patch(Polygon([tip, base + .65 * n, base - .65 * n], color=c, zorder=4))

def node(x, y): ax.plot(x, y, "o", color=SIG, ms=4, zorder=5)
def phys(pts):
    xs, ys = zip(*pts); ax.plot(xs, ys, color=PHYS, lw=1.6, zorder=2)
def pport(x, y):
    ax.add_patch(Rectangle((x - .5, y - .5), 1, 1, fc="white", ec=PHYS, lw=1, zorder=5))

PY = [100, 96, 92]
SPSLIB = "Simscape › Electrical › Specialized Power Systems"

# 1 powergui
block(4, 26, 16, 7, "powergui\nDiscrete", fc=SPS); badge(4, 33, 1)
ax.text(4, 24.5, "powergui", fontsize=9.5, va="top", weight="bold")
ax.text(4, 22, "…› (top level of the library)", fontsize=7.5, va="top", color="#555", style="italic")

# 2 Three-Phase Source
block(4, 88, 16, 16, fc=SPS)
for yy in PY:
    ax.add_patch(Circle((9, yy), 1.5, fill=False, lw=1, zorder=3))
    pport(20, yy)
badge(4, 104, 2); name(12, 110, "Three-Phase Source", "…› Sources", va="bottom")

# 3 Three-Phase Breaker
block(32, 88, 16, 16, fc=SPS)
for yy in PY:
    ax.plot([36, 41], [yy, yy + 1.8], "k", lw=1.2, zorder=3); pport(32, yy); pport(48, yy)
ax.text(40, 102, "com", ha="center", fontsize=7, zorder=3)
badge(32, 104, 3); name(40, 86.5, "Three-Phase Breaker", "…› Switches and Breakers\n(older: Fundamental Blocks › Elements)")

# 4 Three-Phase V-I Measurement
block(58, 88, 16, 16, "V  A", fc=SPS, fs=10)
for yy in PY: pport(58, yy); pport(74, yy)
ax.text(64, 89.5, "Vabc", ha="center", fontsize=6.5, zorder=3); ax.text(71, 89.5, "Iabc", ha="center", fontsize=6.5, zorder=3)
badge(58, 104, 4); name(66, 110, "Three-Phase V-I Measurement", "…› Sensors and Measurements", va="bottom")

# 5, 6 Series RLC Branch
for k, x0 in enumerate([90, 134]):
    block(x0, 88, 16, 16, fc=SPS)
    for yy in PY:
        xs = np.linspace(x0 + 2, x0 + 7, 9)
        ax.plot(xs, yy + np.array([0, .6, -.6, .6, -.6, .6, -.6, .6, 0]), "k", lw=.9, zorder=3)
        t = np.linspace(np.pi, 0, 20)
        for j in range(3):
            ax.plot(x0 + 8.7 + 1.4 * j + .7 * np.cos(t), yy + .8 * np.sin(t), "k", lw=.9, zorder=3)
        pport(x0, yy); pport(x0 + 16, yy)
    badge(x0, 104, 5 + k)
    name(x0 + 8, 110, f"Three-Phase Series RLC Branch", f"(\"R-L Line {k+1}  50 %\")  …› Passives", va="bottom")

# 7 Three-Phase Fault
block(114, 70, 14, 9, "Fault\nA B C", fc=SPS, fs=8)
fx = [117, 121, 125]
for xx, yy in zip(fx, PY):
    pport(xx, 79); phys([(xx, 79), (xx, yy)]); ax.plot(xx, yy, "o", color=PHYS, ms=4, zorder=5)
badge(114, 79, 7); name(130, 78, "Three-Phase Fault", "…› Passives\n(older: Fundamental Blocks › Elements)", ha="left")

# 8 Three-Phase Series RLC Load
block(172, 88, 16, 16, "R-L\nload", fc=SPS)
for yy in PY: pport(172, yy)
badge(172, 104, 8); name(180, 86.5, "Three-Phase Series RLC Load", "(\"3-Phase R-L Load\")  …› Passives")

for yy in PY:
    phys([(20, yy), (32, yy)]); phys([(48, yy), (58, yy)]); phys([(74, yy), (90, yy)])
    phys([(106, yy), (134, yy)]); phys([(150, yy), (172, yy)])

# 9, 10 RMS
block(80, 56, 14, 6, "RMS", fc=SPS); badge(80, 62, 9)
block(80, 44, 14, 6, "RMS", fc=SPS); badge(80, 50, 10)
ax.text(87, 54.6, "RMS  (V)", ha="center", va="top", fontsize=8.5, weight="bold")
ax.text(87, 42.6, "RMS  (I)", ha="center", va="top", fontsize=8.5, weight="bold")
ax.text(87, 39.8, "…› Control & Measurements\n› Measurements", ha="center", va="top", fontsize=7, color="#555", style="italic")
sig([(64, 88), (64, 59), (80, 59)])       # Vabc ("Va")
sig([(71, 88), (71, 47), (80, 47)])       # Iabc ("Ia")
ax.text(62.5, 75, "Vabc\n(\"Va\")", ha="right", fontsize=8, color="#1f4e9c", weight="bold")
ax.text(72.5, 75, "Iabc\n(\"Ia\")", ha="left", fontsize=8, color="#1f4e9c", weight="bold")

# 11 Divide
block(100, 43, 10, 20, fc=SL); badge(100, 63, 11)
ax.text(101, 59, "×", fontsize=9, va="center"); ax.text(101, 47, "÷", fontsize=9, va="center")
ax.text(105, 53, "V/I", ha="center", va="center", fontsize=8.5)
ax.text(105, 41.5, "Divide", ha="center", va="top", fontsize=9, weight="bold")
ax.text(105, 39, "Simulink ›\nMath Operations", ha="center", va="top", fontsize=7, color="#555", style="italic")
sig([(94, 59), (100, 59)]); sig([(94, 47), (100, 47)])

# 12 Constant
block(114, 36, 10, 6, "17.89", fc=SL); badge(114, 42, 12)
ax.text(119, 34.5, "Constant", ha="center", va="top", fontsize=9, weight="bold")
ax.text(119, 32, "Simulink › Sources", ha="center", va="top", fontsize=7, color="#555", style="italic")

# 13 Relational Operator
block(130, 47, 10, 12, "<", fc=SL, fs=12); badge(130, 59, 13)
ax.text(135, 64, "Relational Operator", ha="center", va="bottom", fontsize=9, weight="bold")
ax.text(135, 61.5, "Simulink › Logic and Bit Operations", ha="center", va="bottom", fontsize=7, color="#555", style="italic")
sig([(110, 53), (120, 53), (120, 56), (130, 56)])
sig([(124, 39), (126, 39), (126, 50), (130, 50)])

# 14 Trip Latch + NOT (group, not a single block)
ax.add_patch(Rectangle((148, 40), 50, 25, fc="none", ec="#c00000", lw=1.5, ls="--", zorder=1))
ax.text(173, 66, "\"Trip Latch + NOT\" – NOT one Simulink block → built from 14a–14d", ha="center", va="bottom",
        fontsize=8.5, color="#c00000", weight="bold")
block(152, 50, 8, 8, "OR", fc=SL, fs=8); badge(152, 58, "14a")
block(152, 41.5, 8, 5, "1/z", fc=SL, fs=7.5); badge(148.5, 41.5, "14b")
block(168, 50, 8, 8, "NOT", fc=SL, fs=8); badge(168, 58, "14c")
block(182, 50, 12, 8, "Convert\n(double)", fc=SL, fs=7); badge(182, 58, "14d")
sig([(140, 53), (146, 53), (146, 56), (152, 56)])
node(164, 54); sig([(160, 54), (168, 54)]); sig([(164, 54), (164, 44), (160, 44)])
sig([(152, 44), (150, 44), (150, 52), (152, 52)])
sig([(176, 54), (182, 54)])
ax.text(152, 38.8, "14a Logical Operator (OR)  14b Memory  14c Logical Operator (NOT)  14d Data Type Conversion",
        fontsize=7, va="top", color="#333")
sig([(194, 54), (200, 54), (200, 120), (40, 120), (40, 104)], c="#c00000", lw=1.6)
ax.text(201.5, 85, "to Breaker  com", rotation=90, va="center", fontsize=8.5, color="#c00000", weight="bold")

# 15 Scope
block(176, 14, 12, 20, fc=SL); badge(176, 34, 15)
ax.add_patch(Rectangle((178, 19), 8, 9, fc="#e8f0ff", ec="k", lw=1, zorder=3))
ax.text(182, 12.5, "Scope", ha="center", va="top", fontsize=9, weight="bold")
ax.text(182, 10, "Simulink › Sinks", ha="center", va="top", fontsize=7, color="#555", style="italic")
node(146, 53); sig([(146, 53), (146, 30), (176, 30)])     # trip (relational output)
node(116, 53); sig([(116, 53), (116, 24), (176, 24)])     # Z = V/I
node(64, 59); sig([(64, 59), (64, 18), (176, 18)])        # V
ax.text(170, 31, "Trip", fontsize=7.5, ha="right", va="bottom"); ax.text(170, 25, "Z = V/I", fontsize=7.5, ha="right", va="bottom")
ax.text(170, 19, "V", fontsize=7.5, ha="right", va="bottom")

# legend
ax.add_patch(Rectangle((4, 6), 5, 3, fc=SPS, ec="k")); ax.text(10, 7.5, "Simscape Electrical (Specialized Power Systems) block", fontsize=8.5, va="center")
ax.add_patch(Rectangle((4, 1.5 + 9), 5, 3, fc=SL, ec="k")); ax.text(10, 12, "Standard Simulink block", fontsize=8.5, va="center")
ax.plot([60, 66], [12, 12], color=PHYS, lw=1.6); ax.text(67, 12, "Physical 3-phase connection (A, B, C)", fontsize=8.5, va="center")
ax.plot([60, 66], [7.5, 7.5], color=SIG, lw=1.3); ax.text(67, 7.5, "Simulink signal", fontsize=8.5, va="center")
ax.text(4, 16, "“…›” = Simscape › Electrical › Specialized Power Systems", fontsize=8.5, va="center", style="italic")

ax.set_title("Block Identification – your Simulink diagram with official MATLAB block names (numbers match the table)",
             fontsize=15, weight="bold", pad=6)
plt.savefig("/home/user/Nasr/exam_distance_relay/4_block_identification.png", dpi=160, bbox_inches="tight", facecolor="white")
