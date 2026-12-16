"""Electrical (three-line) circuit diagram of the Zone-1 impedance distance relay quiz."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

fig, ax = plt.subplots(figsize=(20, 11))
ax.set_xlim(0, 200); ax.set_ylim(0, 110); ax.set_aspect("equal"); ax.axis("off")
fig.patch.set_facecolor("white")
LW = 1.8
PH = {"A": 82, "B": 72, "C": 62}
PCOL = {"A": "#b8860b", "B": "#1f4e9c", "C": "#c0392b"}

def line(x1, y1, x2, y2, c="k", lw=LW, ls="-"):
    ax.plot([x1, x2], [y1, y2], color=c, lw=lw, ls=ls, solid_capstyle="round")

def dot(x, y, c="k"):
    ax.add_patch(Circle((x, y), 0.6, color=c, zorder=5))

def resistor(x, y, L=8, c="k"):
    n = 6; xs = np.linspace(x, x + L, 2 * n + 1)
    ys = [y] + [y + (1.3 if i % 2 else -1.3) for i in range(1, 2 * n)] + [y]
    ax.plot(xs, ys, color=c, lw=LW)

def inductor(x, y, L=8, c="k"):
    n = 4; r = L / (2 * n)
    for k in range(n):
        th = np.linspace(np.pi, 0, 30)
        ax.plot(x + r + 2 * r * k + r * np.cos(th), y + 1.6 * np.sin(th), color=c, lw=LW)

def ground(x, y):
    line(x, y, x, y - 2.5)
    for k, w in enumerate([2.4, 1.6, 0.8]):
        line(x - w, y - 2.5 - k * 0.8, x + w, y - 2.5 - k * 0.8)

def ac_source(x, y, c):
    ax.add_patch(Circle((x, y), 3, fill=False, lw=LW, ec=c))
    th = np.linspace(-np.pi, np.pi, 60)
    ax.plot(x + th / np.pi * 1.8, y + 1.0 * np.sin(th), color=c, lw=1.5)

def text(x, y, s, size=11, **kw):
    ax.text(x, y, s, fontsize=size, ha=kw.pop("ha", "center"), va=kw.pop("va", "center"), **kw)

# ---------------- Source (Y-grounded) ----------------
xs_src = 14
for p, y in PH.items():
    ac_source(xs_src, y, PCOL[p])
    line(xs_src + 3, y, 26, y, PCOL[p])
    line(xs_src - 3, y, 6, y)
    text(xs_src, y + 4.6, f"V$_{p}$", 10, color=PCOL[p])
line(6, 82, 6, 54); dot(6, 82); dot(6, 72); dot(6, 62); ground(6, 54)
text(14, 96, "3-Φ AC SUPPLY\n11 kV (L-L), 50 Hz\nY-grounded\nV$_{ph}$ = 6.351 kV", 11, weight="bold")
# source impedance (small)
for p, y in PH.items():
    resistor(26, y, 7); inductor(34, y, 7)
    line(41, y, 48, y, PCOL[p])
text(37.5, 55, "R$_s$=0.01 Ω, L$_s$=0.1 mH\n(near-ideal source)", 9, color="dimgray")

# relay bus label
for p, y in PH.items():
    dot(48, y, PCOL[p])
text(48, 91, "Bus 1\n(relay\nlocation)", 10, weight="bold")

# ---------------- VT (voltage measurement) ----------------
for k, (p, y) in enumerate(PH.items()):
    xv = 50.5 + 2.2 * k
    line(48, y, xv, y, PCOL[p])
for k, (p, y) in enumerate(PH.items()):
    xv = 50.5 + 2.2 * k
    line(xv, y, xv, 50, PCOL[p], lw=1.3)
ax.add_patch(FancyBboxPatch((48.5, 43), 9, 7, boxstyle="round,pad=0.3", fc="#eef5ff", ec="k", lw=1.5))
text(53, 46.5, "VT\n(V$_{abc}$)", 10, weight="bold")

# ---------------- Circuit breaker (3 poles) ----------------
for p, y in PH.items():
    line(48, y, 60, y, PCOL[p])
    ax.plot([60, 66], [y, y + 3], color="k", lw=2.2)       # contact (closed in normal)
    dot(60, y); dot(66.5, y)
    line(66.5, y, 74, y, PCOL[p])
ax.add_patch(Rectangle((57.5, 58), 11.5, 29, fill=False, ls="--", lw=1.4, ec="dimgray"))
line(63, 87, 63, 90, "k", 1.4, "--")
text(63, 95, "3-Φ CIRCUIT\nBREAKER (CB)\nnormally closed", 10, weight="bold")

# ---------------- CT (current measurement) ----------------
for k, (p, y) in enumerate(PH.items()):
    ax.add_patch(Circle((77, y), 2.2, fill=False, lw=1.5, ec="k"))
    line(74, y, 80, y, PCOL[p])
    line(77, y - 2.2, 77, 50 if k == 2 else y - 7.8, "k", 1.0)
line(77, 50, 77, 50)
text(81.5, 90, "CTs\n(I$_{abc}$)", 10, weight="bold")
ax.add_patch(FancyBboxPatch((72.5, 43), 9, 7, boxstyle="round,pad=0.3", fc="#eef5ff", ec="k", lw=1.5))
text(77, 46.5, "CT\n(I$_{abc}$)", 10, weight="bold")

# ---------------- Line section 1 (50 %) ----------------
for p, y in PH.items():
    line(80, y, 86, y, PCOL[p]); resistor(86, y, 8); inductor(95, y, 8); line(103, y, 112, y, PCOL[p])
ax.add_patch(Rectangle((84, 56), 21, 31, fill=False, lw=1.4, ec="#2c7a2c", ls="-."))
text(94.5, 95, "LINE SECTION 1 (50 %)\nR = 5 Ω, L = 31.83 mH\nZ = 5 + j10 Ω /phase", 10, weight="bold", color="#2c7a2c")

# ---------------- Fault point F ----------------
for k, (p, y) in enumerate(PH.items()):
    xf = 108 + 2 * k
    dot(xf, y, PCOL[p])
    line(xf, y, xf, 50, PCOL[p], lw=1.4)
ax.add_patch(Rectangle((104.5, 38), 11, 12, fc="#fff3f3", ec="red", lw=1.8))
text(110, 46, "3-Φ-G\nFAULT", 10, weight="bold", color="red")
text(110, 40.5, "at t = 0.1 s", 9, color="red")
line(110, 38, 110, 35, "red"); ground(110, 35)
text(103.5, 43, "Fault at F = 50 %\nof line length\nR$_{fault}$ = 0.001 Ω\nR$_{g}$ = 0.001 Ω", 9.5, color="red", ha="right")
ax.annotate("⚡", (114, 52), fontsize=22, color="red", ha="center")

# ---------------- Line section 2 (50 %) ----------------
for p, y in PH.items():
    line(112, y, 120, y, PCOL[p]); resistor(120, y, 8); inductor(129, y, 8); line(137, y, 150, y, PCOL[p])
ax.add_patch(Rectangle((118, 56), 21, 31, fill=False, lw=1.4, ec="#2c7a2c", ls="-."))
text(128.5, 95, "LINE SECTION 2 (50 %)\nR = 5 Ω, L = 31.83 mH\nZ = 5 + j10 Ω /phase", 10, weight="bold", color="#2c7a2c")
ax.annotate("", xy=(139, 102), xytext=(84, 102), arrowprops=dict(arrowstyle="<->", lw=1.3))
text(111.5, 104.5, "Total line impedance Z$_L$ = 10 + j20 Ω per phase  (|Z$_L$| = 22.36 Ω at 63.43°)", 11, weight="bold")

# ---------------- R-L load (Y grounded) ----------------
for k, (p, y) in enumerate(PH.items()):
    xl = 152 + 7 * k
    line(150, y, xl, y, PCOL[p]); dot(xl, y, PCOL[p])
    line(xl, y, xl, 56)
    ax.plot(xl + np.array([0, 1.2, -1.2, 1.2, -1.2, 0]), np.linspace(56, 48, 6), "k", lw=LW)
    th = np.linspace(np.pi / 2, -np.pi / 2, 30)
    for j in range(3):
        ax.plot(xl + 1.4 * np.cos(th), 46 - 2 * j + 1.0 * np.sin(th), "k", lw=LW)
    line(xl, 48, xl, 47); line(xl, 41, xl, 38)
line(152, 38, 166, 38); dot(159, 38); ground(159, 38)
text(176, 72, "3-Φ R-L LOAD\n(Y-grounded)\nP = 2.4 MW\nQ$_L$ = 1.8 Mvar\n(3 MVA, pf 0.8 lag)\nR = 32.27 Ω\nL = 77.03 mH /phase", 10, weight="bold", ha="left")
for k, p in enumerate("ABC"):
    text(150.5, PH[p] + 1.8, p, 10, color=PCOL[p], weight="bold")

# ---------------- Relay ----------------
ax.add_patch(FancyBboxPatch((44, 6), 56, 16, boxstyle="round,pad=0.5", fc="#fffbe6", ec="k", lw=2))
text(72, 18.5, "IMPEDANCE (DISTANCE) RELAY – Zone 1", 11.5, weight="bold")
text(72, 13.8, "Z = V$_1$ / I$_1$   →   TRIP if |Z| ≤ Z$_{set}$ = 0.8·|Z$_L$| = 17.89 Ω", 10.5)
text(72, 9.5, "Operating time: instantaneous (0 s intentional delay)", 10, style="italic")
ax.annotate("", xy=(53, 22.6), xytext=(53, 42.7), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#1f4e9c"))
text(49.5, 33, "V$_{abc}$", 11, color="#1f4e9c", weight="bold")
ax.annotate("", xy=(77, 22.6), xytext=(77, 42.7), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="#1f4e9c"))
text(80.5, 33, "I$_{abc}$", 11, color="#1f4e9c", weight="bold")
# trip line back to CB
ax.plot([88.5, 95, 95, 100], [16, 16, 16, 16], color="red", lw=0)
ax.plot([63, 63], [22.6, 54], color="red", lw=2, ls="--")
ax.annotate("", xy=(63, 57.8), xytext=(63, 54), arrowprops=dict(arrowstyle="-|>", lw=2, color="red"))
text(67.5, 33, "TRIP\n→ CB", 10.5, color="red", weight="bold")

# protected zone arrow
ax.annotate("", xy=(84, 30), xytext=(84 + 0.8 * 55, 30), arrowprops=dict(arrowstyle="<->", lw=1.5, color="purple"))
ax.plot([84, 84], [28, 56], color="purple", lw=0.8, ls=":")
ax.plot([84 + 0.8 * 55, 84 + 0.8 * 55], [28, 56], color="purple", lw=0.8, ls=":")
text(84 + 0.4 * 55, 26.5, "Zone-1 reach = 80 % of line (8 + j16 Ω)", 10, color="purple", weight="bold")

ax.set_title("Electrical Circuit Diagram – Impedance-Based Distance Relay (Zone 1) Protecting a 3-Φ Transmission Line Feeding an R-L Load",
             fontsize=15, weight="bold", pad=8)
plt.savefig("/home/user/Nasr/exam_distance_relay/1_electrical_circuit_diagram.png", dpi=170, bbox_inches="tight", facecolor="white")
