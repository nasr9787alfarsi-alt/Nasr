"""Simulink-style block diagram of the Zone-1 distance relay model (matches build_distance_relay_model.m)."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, FancyBboxPatch

fig, ax = plt.subplots(figsize=(22, 13.5))
ax.set_xlim(0, 205); ax.set_ylim(0, 126); ax.set_aspect("equal"); ax.axis("off")
fig.patch.set_facecolor("white")
PHYS = "#1b3a6b"     # physical (electrical) connection
SIG = "black"

def block(x, y, w, h, inner="", fc="white", ec="black", lw=1.4, fs=9):
    ax.add_patch(Rectangle((x + 0.5, y - 0.5), w, h, fc="#d0d0d0", ec="none", zorder=1))   # shadow
    ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=lw, zorder=2))
    if inner:
        ax.text(x + w / 2, y + h / 2, inner, ha="center", va="center", fontsize=fs, zorder=3)

def label(x, y, name, params="", va="top", ha="center"):
    s = name if not params else name
    ax.text(x, y, name, ha=ha, va=va, fontsize=9.5, weight="bold", zorder=3)
    if params:
        off = -2.3 if va == "top" else 2.3
        ax.text(x, y + off, params, ha=ha, va=va, fontsize=8, color="#333", zorder=3, linespacing=1.25)

def sig(pts, arrow=True, c=SIG, lw=1.3):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=c, lw=lw, zorder=2, solid_capstyle="butt")
    if arrow:
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        d = np.array([x2 - x1, y2 - y1], float); d /= np.linalg.norm(d)
        n = np.array([-d[1], d[0]])
        tip = np.array([x2, y2]); base = tip - 1.6 * d
        ax.add_patch(Polygon([tip, base + 0.7 * n, base - 0.7 * n], color=c, zorder=4))

def phys(pts):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=PHYS, lw=1.6, zorder=2)

def pport(x, y, side):           # physical port square
    ax.add_patch(Rectangle((x - 0.55, y - 0.55), 1.1, 1.1, fc="white", ec=PHYS, lw=1.1, zorder=5))

def ptext(x, y, s, ha="left", fs=7):
    ax.text(x, y, s, ha=ha, va="center", fontsize=fs, color="#444", zorder=6)

def node(x, y):
    ax.plot(x, y, "o", color=SIG, ms=4, zorder=5)

PY = [99, 95, 91]   # A, B, C rows of the power section

# ================= POWER (physical) SECTION =================
# Three-Phase Source
block(6, 87, 14, 16)
th = np.linspace(-np.pi, np.pi, 40)
for k, yy in enumerate(PY):
    ax.add_patch(plt.Circle((11.5, yy), 1.7, fill=False, lw=1, zorder=3))
    ax.plot(11.5 + th / np.pi * 1.1, yy + 0.7 * np.sin(th), lw=0.8, color="k", zorder=3)
    pport(20, yy, "r"); ptext(18.5, yy, "ABC"[k], "right")
label(13, 117, "Three-Phase Source", "11e3 V (L-L rms), 0°, 50 Hz\nYg, R = 0.01 Ω, L = 1e-4 H", va="top")

# Three-Phase Breaker
block(34, 87, 14, 16)
for k, yy in enumerate(PY):
    ax.plot([37, 41], [yy, yy + 1.8], "k", lw=1.2, zorder=3); ax.plot([41, 45], [yy, yy], "k", lw=0, zorder=3)
    pport(34, yy, "l"); pport(48, yy, "r")
    ptext(35.2, yy - 1.3, "ABC"[k]); ptext(46.8, yy - 1.3, "abc"[k], "right")
ax.text(41, 101.2, "com", ha="center", fontsize=7, color="#444", zorder=6)
label(41, 85.5, "Three-Phase Breaker", "Initial: closed\nA, B, C switching: on\nExternal control: on\nRon = 0.001 Ω, Rs = 1e6 Ω, Cs = inf", va="top")

# Three-Phase V-I Measurement
block(60, 87, 14, 16)
for k, yy in enumerate(PY):
    pport(60, yy, "l"); pport(74, yy, "r")
    ptext(61.2, yy, "ABC"[k]); ptext(72.8, yy, "abc"[k], "right")
ax.text(67, 96.5, "V\nA", ha="center", va="center", fontsize=8, weight="bold", zorder=6)
ax.text(64, 88.7, "Iabc", ha="center", fontsize=6.5, zorder=6); ax.text(70, 88.7, "Vabc", ha="center", fontsize=6.5, zorder=6)
label(67, 117, "Three-Phase V-I Measurement (B1)", "V: phase-to-ground (V)\nI: yes (A)\n= relay location", va="top")

# Line section 1
def rl_icon(x0, y0):
    for yy in PY:
        xs = np.linspace(x0 + 2, x0 + 6, 9); ys = yy + np.array([0, .7, -.7, .7, -.7, .7, -.7, .7, 0])
        ax.plot(xs, ys, "k", lw=0.9, zorder=3)
        t = np.linspace(np.pi, 0, 20)
        for j in range(3):
            ax.plot(x0 + 7 + 0.7 + 1.4 * j + 0.7 * np.cos(t), yy + 0.8 * np.sin(t), "k", lw=0.9, zorder=3)
block(86, 87, 14, 16); rl_icon(86, 87)
for yy in PY: pport(86, yy, "l"); pport(100, yy, "r")
label(93, 117, "Line Section 1 (50 %)", "Three-Phase Series RLC Branch\nBranch type: RL\nR = 5 Ω, L = 31.83e-3 H", va="top")

# Line section 2
block(124, 87, 14, 16); rl_icon(124, 87)
for yy in PY: pport(124, yy, "l"); pport(138, yy, "r")
label(131, 117, "Line Section 2 (50 %)", "Three-Phase Series RLC Branch\nBranch type: RL\nR = 5 Ω, L = 31.83e-3 H", va="top")

# Three-Phase Fault (ports on top)
block(105, 70, 14, 10)
fx = [108, 112, 116]
for k, xx in enumerate(fx):
    pport(xx, 80, "t"); ax.text(xx, 78.2, "ABC"[k], ha="center", fontsize=7, color="#444", zorder=6)
ax.text(112, 74, "3-Φ-G FAULT", ha="center", va="center", fontsize=9, color="red", weight="bold", zorder=6)
label(120.5, 80, "Three-Phase Fault", "Phases A, B, C + Ground: on\nRon = Rg = 0.001 Ω\nTransition time: [0.1] s (status 0→1)", va="top", ha="left")

# Three-Phase Series RLC Load
block(160, 87, 14, 16)
for k, yy in enumerate(PY):
    pport(160, yy, "l"); ptext(161.2, yy, "ABC"[k])
for k in range(3):
    xx = 165 + 3 * k
    ax.plot([xx, xx], [100, 90], "k", lw=0.8, zorder=3)
ax.plot([165, 171], [90, 90], "k", lw=0.8, zorder=3)
label(167, 85.5, "Three-Phase Series RLC Load", "Yg, Vn = 11e3 V, fn = 50 Hz\nP = 2.4e6 W\nQL = 1.8e6 var, QC = 0", va="top")

# Physical connections (3 conductors each)
for yy in PY:
    phys([(20, yy), (34, yy)]); phys([(48, yy), (60, yy)]); phys([(74, yy), (86, yy)])
    phys([(100, yy), (124, yy)]); phys([(138, yy), (160, yy)])
for xx, yy in zip(fx, PY):
    phys([(xx, 80), (xx, yy)]); ax.plot(xx, yy, "o", color=PHYS, ms=4, zorder=5)

# powergui
block(4, 52, 20, 10, "powergui\n\nDiscrete,\nTs = 5e-05 s", fc="#f4f4f4", fs=8)
label(14, 50.5, "powergui", "Simulation type: Discrete\nSample time Ts = 50e-6 s", va="top")

# ================= SIGNAL (relay) SECTION =================
# Sequence analyzers
block(80, 56, 16, 10, "Three-Phase\nSequence\nAnalyzer", fs=7.5)
block(80, 36, 16, 10, "Three-Phase\nSequence\nAnalyzer", fs=7.5)
label(88, 55, "Seq. Analyzer V", "Positive sequence, f = 50 Hz", va="top")
label(88, 35, "Seq. Analyzer I", "Positive sequence, f = 50 Hz", va="top")
ax.text(95, 63, "Mag", ha="right", fontsize=7, zorder=6); ax.text(95, 59, "Phase", ha="right", fontsize=7, zorder=6)
ax.text(95, 43, "Mag", ha="right", fontsize=7, zorder=6); ax.text(95, 39, "Phase", ha="right", fontsize=7, zorder=6)

# Vabc (x=70) and Iabc (x=64) from B1
sig([(70, 87), (70, 61), (80, 61)])
sig([(64, 87), (64, 41), (80, 41)])
node(70, 76); sig([(70, 76), (75, 76)])
block(75, 73, 12, 6, "[Vabc]", fs=8); ax.text(81, 71.8, "Goto", ha="center", va="top", fontsize=8, weight="bold")
node(64, 69); sig([(64, 69), (59, 69)])
block(47, 66, 12, 6, "[Iabc]", fs=8); ax.text(53, 64.8, "Goto", ha="center", va="top", fontsize=8, weight="bold")

# MATLAB Function block (relay)
block(112, 22, 24, 46, fc="#fffbe6", lw=1.8)
ax.text(124, 47, "MATLAB Function\n\nDistance Relay\nZone 1\n\nZ = V1/I1\nTrip if\n|Z| ≤ Zset", ha="center", va="center", fontsize=8.5, zorder=6)
ins = [("Vmag", 63), ("Vang", 59), ("Imag", 43), ("Iang", 39), ("Zset", 31), ("t", 25)]
for n_, yy in ins:
    ax.text(113, yy, n_, fontsize=7, va="center", zorder=6)
outs = [("Zmag", 62), ("Zang", 52), ("Zone", 42), ("Trip", 32)]
for n_, yy in outs:
    ax.text(135, yy, n_, fontsize=7, va="center", ha="right", zorder=6)
label(124, 21, "Distance_Relay (MATLAB Function)", "", va="top")

sig([(96, 63), (112, 63)]); sig([(96, 59), (112, 59)])
sig([(96, 43), (112, 43)]); sig([(96, 39), (112, 39)])
block(99, 28.5, 8, 5, "17.889", fs=7.5); ax.text(103, 34.2, "Constant (Zset)", ha="center", fontsize=7.5, weight="bold")
sig([(107, 31), (112, 31)])
block(99, 22.5, 8, 5, "clock", fs=7); ax.text(103, 21.5, "Clock", ha="center", va="top", fontsize=7.5, weight="bold")
sig([(107, 25), (112, 25)])

# Displays
disp = [("Zmag (Ω)", 62, "11.18"), ("Zang (deg)", 52, "63.43"), ("Zone", 42, "1"), ("Trip", 32, "1")]
for n_, yy, v in disp:
    block(150, yy - 3, 14, 6, v, fc="#f7f7f7", fs=9)
    ax.text(165, yy, f"Display – {n_}", fontsize=7.5, va="center", weight="bold")
sig([(136, 62), (150, 62)]); sig([(136, 52), (150, 52)]); sig([(136, 42), (150, 42)]); sig([(136, 32), (150, 32)])
node(142, 62); sig([(142, 62), (142, 71), (146, 71)])
block(146, 68, 12, 6, "[Zmag]", fs=8); ax.text(159, 71, "Goto", va="center", fontsize=8, weight="bold")

# Trip -> NOT -> Data Type Conversion -> breaker com
node(142, 32); sig([(142, 32), (142, 8), (148, 8)])
block(148, 4, 10, 8, "NOT", fs=8.5); ax.text(153, 3, "Logical Operator", ha="center", va="top", fontsize=7.5, weight="bold")
sig([(158, 8), (164, 8)])
block(164, 4, 14, 8, "Convert\n(double)", fs=8); ax.text(171, 3, "Data Type Conversion", ha="center", va="top", fontsize=7.5, weight="bold")
node(145, 32); sig([(145, 32), (145, 24), (148, 24)]) if False else None
sig([(178, 8), (198, 8), (198, 123), (41, 123), (41, 103)], c="#c00000", lw=1.6)
ax.text(199, 70, "CB command: 1 = closed, 0 = open (= NOT Trip)", rotation=90, va="center", fontsize=8.5, color="#c00000", weight="bold")
# Trip goto (for scope)
node(145, 32); sig([(145, 32), (145, 19), (150, 19)])
block(150, 16, 12, 6, "[Trip]", fs=8); ax.text(163, 19, "Goto", va="center", fontsize=8, weight="bold")

# Scope group (From blocks)
froms = [("[Vabc]", 26), ("[Iabc]", 20), ("[Zmag]", 14), ("[Trip]", 8)]
for n_, yy in froms:
    block(6, yy - 2.5, 12, 5, n_, fs=8)
    sig([(18, yy), (32, yy)])
ax.text(12, 30.5, "From blocks", ha="center", fontsize=8, weight="bold")
block(32, 4, 14, 25, fc="white")
ax.add_patch(FancyBboxPatch((34.5, 12), 9, 9, boxstyle="round,pad=0.4", fc="#e8f0ff", ec="k", lw=1, zorder=4))
ax.text(39, 2.8, "Scope (4 inputs)", ha="center", va="top", fontsize=8.5, weight="bold")
ax.text(48, 16, "In1: Vabc (V)\nIn2: Iabc (A)\nIn3: |Z| (Ω)\nIn4: Trip", fontsize=7.5, va="center")

# MATLAB function code summary
ax.add_patch(FancyBboxPatch((60, 2), 78, 15.5, boxstyle="round,pad=0.4", fc="#fbfbfb", ec="#888", lw=1))
code = ("function [Zmag,Zang,Zone,Trip] = Distance_Relay(Vmag,Vang,Imag,Iang,Zset,t)\n"
        "persistent latch Zt;  if isempty(latch), latch = 0; Zt = complex(0); end\n"
        "Z = (Vmag/max(Imag,1e-6))*exp(1j*(Vang-Iang)*pi/180);        % apparent impedance V1/I1\n"
        "if latch==0 && t>0.04 && Imag>1 && abs(Z)<=Zset, latch = 1; Zt = Z; end   % Zone 1, no delay\n"
        "if latch, Z = Zt; end    % hold Z seen at trip instant (CB stays open: latched trip)\n"
        "Zmag = abs(Z);  Zang = angle(Z)*180/pi;  Zone = latch;  Trip = latch;")
ax.text(61.5, 9.8, code, fontsize=6.9, family="monospace", va="center", zorder=6)

# legend
ax.plot([150, 158], [118, 118], color=PHYS, lw=1.6); ax.text(159, 118, "Physical (electrical) connection – 3 conductors A, B, C", fontsize=8, va="center")
ax.plot([150, 158], [114.5, 114.5], color=SIG, lw=1.3); ax.text(159, 114.5, "Simulink signal line (→ direction)", fontsize=8, va="center")
ax.plot([150, 158], [111, 111], color="#c00000", lw=1.6); ax.text(159, 111, "Breaker control (com) signal", fontsize=8, va="center")

ax.set_title("MATLAB Simulink Block Diagram – Zone-1 Impedance Distance Relay  (Simscape Electrical › Specialized Power Systems)",
             fontsize=15, weight="bold", pad=6)
plt.savefig("/home/user/Nasr/exam_distance_relay/2_simulink_block_diagram.png", dpi=160, bbox_inches="tight", facecolor="white")
