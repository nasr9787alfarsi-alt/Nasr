"""Hero export-line manifold, revision 3: close-up-grade mechanical detail.

Raised-face weld-neck flange joints (gasket, stud bolts, washers, hex nuts, hub with weld bead), outside-screw-and-yoke
gate valves (cast body with ribs, bolted bonnet, packing gland with eyebolts, arched yoke, yoke nut, threaded rising
stem, five-spoke dished handwheel with grip knuckles, blank stainless tag), steel H-beam supports on concrete plinths
with anchor bolts, T-shoes, guide angles and U-bolt clamps, and a gauge with a root valve.

Generic exterior equipment drawn for an illustration: sizes are plausible, not taken from the real Harweel export
manifold, and nothing here shows internals or carries markings.
"""
import math
import numpy as np
from mathutils import Vector

T_FL = 0.05      # flange disc thickness
RF = 0.008       # raised face + half gasket


def hexnut(mb, p, axis, af=0.046, h=0.03, mat="bolt"):
    """Hex nut (across-flats af) with a washer on the bearing side (axis points away from the joint)."""
    p, a = Vector(p), Vector(axis).normalized()
    R = af / math.sqrt(3)
    mb.cyl(p - a * (h / 2), p + a * (h / 2), R, mat, seg=6, smooth=False)
    mb.cyl(p - a * (h / 2 + 0.004), p - a * (h / 2), af * 0.62, mat, seg=16)


def stud(mb, p0, p1, r=0.012, mat="bolt"):
    """Threaded stud with chamfered ends."""
    p0, p1 = Vector(p0), Vector(p1)
    a = (p1 - p0).normalized()
    mb.cyl(p0 + a * 0.004, p1 - a * 0.004, r, mat, seg=10, caps=False)
    mb.cyl(p0, p0 + a * 0.004, r * 0.75, mat, seg=10, r1=r)
    mb.cyl(p1 - a * 0.004, p1, r, mat, seg=10, r1=r * 0.75)


def flange_joint(mb, x0, y, z, r, left="pipeg", right="pipeg", hub_left=True, hub_right=True, nb=None):
    """Raised-face flange joint whose gasket plane is x = x0 on a pipe along +X at (y, z) with outer radius r."""
    nb = nb or (12 if r > 0.16 else 8)
    Rf, Rb = r + 0.135, r + 0.088
    mb.cyl((x0 - 0.002, y, z), (x0 + 0.002, y, z), r + 0.07, "dark", seg=48)  # gasket
    for s, mat, hub in ((-1, left, hub_left), (1, right, hub_right)):
        mb.cyl((x0 + s * 0.002, y, z), (x0 + s * RF, y, z), r + 0.075, mat, seg=48)            # raised face
        mb.cyl((x0 + s * RF, y, z), (x0 + s * (RF + T_FL), y, z), Rf, mat, seg=56)             # flange disc
        if hub:
            xh0, xh1 = x0 + s * (RF + T_FL), x0 + s * (RF + T_FL + 0.095)
            mb.cyl((xh0, y, z), (xh1, y, z), r + 0.045, mat, seg=48, caps=False, r1=r + 0.006)  # weld-neck hub
            mb.torus((xh1, y, z), (1, 0, 0), r + 0.004, 0.007, mat, seg=48, sseg=6)           # girth weld bead
    L = RF + T_FL + 0.004 + 0.03 + 0.016
    for k in range(nb):
        t = 2 * math.pi * (k + 0.5) / nb
        yy, zz = y + Rb * math.cos(t), z + Rb * math.sin(t)
        stud(mb, (x0 - L, yy, zz), (x0 + L, yy, zz), 0.012 if r > 0.16 else 0.011)
        for s in (-1, 1):
            hexnut(mb, (x0 + s * (RF + T_FL + 0.004 + 0.015), yy, zz), (s, 0, 0), 0.046 if r > 0.16 else 0.042, 0.03)


def helix(mb, cx, cy, z0, z1, R, pitch, rt, mat):
    n = max(8, int((z1 - z0) / pitch * 16))
    ts = np.linspace(0, 2 * math.pi * (z1 - z0) / pitch, n)
    pts = [(cx + R * math.cos(t), cy + R * math.sin(t), z0 + (z1 - z0) * i / (n - 1)) for i, t in enumerate(ts)]
    mb.sweep(pts, rt, mat, up=(0, 0, 1), seg=5)


def flat_bar(mb, pts, a, b, depth_dir, mat):
    """Rectangular-section bar along a polyline: a = width in the bend plane, b = depth along depth_dir."""
    P = np.array(pts, float); Dd = np.array(depth_dir, float)
    verts, faces = [], []
    for i, p in enumerate(P):
        t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t)
        side = np.cross(t, Dd); side /= np.linalg.norm(side)
        for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            verts.append(tuple(p + side * sa * a / 2 + Dd * sb * b / 2))
    for i in range(len(P) - 1):
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((4 * i + k, 4 * i + k2, 4 * (i + 1) + k2, 4 * (i + 1) + k))
    faces.append((0, 3, 2, 1)); n = 4 * (len(P) - 1); faces.append((n, n + 1, n + 2, n + 3))
    mb.add(verts, faces, mat)


def gate_valve(mb, x, y, z, r, open_frac=0.85):
    """Flanged OS&Y gate valve (rising stem) in a line along +X at (y, z), pipe outer radius r."""
    Lff = 0.98
    xa, xb = x - Lff / 2, x + Lff / 2
    flange_joint(mb, xa, y, z, r, left="pipeg", right="valve", hub_left=True, hub_right=False)
    flange_joint(mb, xb, y, z, r, left="valve", right="pipeg", hub_left=False, hub_right=True)
    # cast body: end necks, barrel, bottom head, ribs
    mb.cyl((xa + RF + T_FL, y, z), (x - r - 0.02, y, z), r + 0.03, "valve", seg=48, caps=False, r1=r + 0.065)
    mb.cyl((x + r + 0.02, y, z), (xb - RF - T_FL, y, z), r + 0.065, "valve", seg=48, caps=False, r1=r + 0.03)
    zt = z + r + 0.2
    mb.cyl((x, y, z - r - 0.1), (x, y, zt), r + 0.085, "valve", seg=56, caps=False)
    mb.head((x, y, z - r - 0.1), (0, 0, -1), r + 0.085, 0.09, "valve", seg=56)
    for a in (0.0, math.pi):
        mb.box((x + (r + 0.095) * math.cos(a), y, (z - r + zt) / 2), (0.03, 0.05, zt - z + r - 0.05), "valve")
    # body / bonnet flange and studs
    mb.cyl((x, y, zt), (x, y, zt + 0.05), r + 0.15, "valve", seg=56)
    mb.cyl((x, y, zt + 0.05), (x, y, zt + 0.1), r + 0.15, "valve", seg=56)
    nbs = 12 if r > 0.16 else 10
    for k in range(nbs):
        t = 2 * math.pi * (k + 0.5) / nbs
        px, py = x + (r + 0.105) * math.cos(t), y + (r + 0.105) * math.sin(t)
        stud(mb, (px, py, zt - 0.045), (px, py, zt + 0.145), 0.011)
        hexnut(mb, (px, py, zt - 0.02), (0, 0, -1), 0.042, 0.03)
        hexnut(mb, (px, py, zt + 0.12), (0, 0, 1), 0.042, 0.03)
    # bonnet
    zb1 = zt + 0.1 + 0.3
    mb.cyl((x, y, zt + 0.1), (x, y, zb1), r * 0.78, "valve", seg=40, caps=False, r1=r * 0.46)
    mb.cyl((x, y, zb1), (x, y, zb1 + 0.04), r * 0.46 + 0.07, "valve", seg=40)
    # packing gland with two eyebolts
    mb.cyl((x, y, zb1 + 0.04), (x, y, zb1 + 0.09), 0.055, "valve", seg=24)
    mb.box((x, y, zb1 + 0.1), (0.07, 0.24, 0.025), "valve")
    for sy in (-1, 1):
        stud(mb, (x, y + sy * 0.095, zb1 + 0.02), (x, y + sy * 0.095, zb1 + 0.16), 0.008)
        hexnut(mb, (x, y + sy * 0.095, zb1 + 0.128), (0, 0, 1), 0.026, 0.018)
    # yoke: two flat cast legs (bowed, rectangular section) from the bonnet to the yoke head, either side of the stem
    zy = zb1 + 0.46
    for sx in (-1, 1):
        pts = []
        for t in np.linspace(0, 1, 16):
            off = (r * 0.46 + 0.05) * (1 - t) + 0.085 * t + 0.075 * math.sin(math.pi * t)
            pts.append((x + sx * off, y, zb1 + 0.02 + (zy - zb1 - 0.02) * t))
        flat_bar(mb, pts, 0.05, 0.075, (0, 1, 0), "valve")
        mb.box((x + sx * (r * 0.46 + 0.05), y, zb1 + 0.035), (0.09, 0.11, 0.03), "valve")  # leg foot pad
    mb.cyl((x, y, zy - 0.02), (x, y, zy + 0.07), 0.085, "valve", seg=32)
    hexnut(mb, (x, y, zy + 0.1), (0, 0, 1), 0.11, 0.05, mat="bolt")  # yoke nut
    # handwheel: dished, five tapered spokes, grip knuckles
    hz = zy + 0.16
    R = 0.2 + r * 0.8
    mb.cyl((x, y, hz - 0.01), (x, y, hz + 0.06), 0.06, "wheel", seg=24)
    mb.torus((x, y, hz), (0, 0, 1), R, 0.022, "wheel", seg=72, sseg=10)
    for k in range(5):
        t = 2 * math.pi * k / 5 + 0.3
        mb.cyl((x + 0.05 * math.cos(t), y + 0.05 * math.sin(t), hz + 0.03), (x + (R - 0.01) * math.cos(t), y + (R - 0.01) * math.sin(t), hz),
               0.017, "wheel", seg=10, r1=0.011)
    for k in range(20):
        t = 2 * math.pi * (k + 0.5) / 20
        mb.cyl((x + (R + 0.012) * math.cos(t), y + (R + 0.012) * math.sin(t), hz),
               (x + (R + 0.026) * math.cos(t), y + (R + 0.026) * math.sin(t), hz), 0.011, "wheel", seg=8)
    # blank stainless tag hanging from the rim by a wire
    ta = 4.3
    tx, ty = x + R * math.cos(ta), y + R * math.sin(ta)
    mb.cyl((tx, ty, hz - 0.02), (tx, ty, hz - 0.07), 0.0015, "bolt", seg=4, caps=False)
    mb.box((tx, ty, hz - 0.1), (0.003, 0.06, 0.04), "jbox", rz=ta)
    # threaded rising stem
    stop = hz + 0.06 + 0.1 + 0.18 * open_frac
    mb.cyl((x, y, zb1 + 0.09), (x, y, stop), 0.022, "bolt", seg=16)
    helix(mb, x, y, zy - 0.28, stop - 0.01, 0.022, 0.011, 0.0045, "bolt")
    mb.cyl((x, y, stop), (x, y, stop + 0.006), 0.018, "bolt", seg=16)


def support(mb, x, y_mid, pipes, pz, clamp=True):
    """Concrete plinth, anchor bolts, steel H-beam cross member, T-shoes, guide angles and U-bolt clamps."""
    mb.box((x, y_mid, 0.16), (0.7, 3.0, 0.32), "concrete")
    for sy in (-1, 1):
        py = y_mid + sy * 1.2
        mb.box((x, py, 0.33), (0.5, 0.4, 0.02), "steel")
        for ax in (-0.17, 0.17):
            for ay in (-0.13, 0.13):
                stud(mb, (x + ax, py + ay, 0.3), (x + ax, py + ay, 0.39), 0.012)
                hexnut(mb, (x + ax, py + ay, 0.355), (0, 0, 1), 0.04, 0.026)
    mb.box((x, y_mid, 0.348), (0.2, 2.8, 0.016), "steel")
    mb.box((x, y_mid, 0.425), (0.012, 2.8, 0.14), "steel")
    mb.box((x, y_mid, 0.502), (0.2, 2.8, 0.016), "steel")
    for k in range(6):  # web stiffeners
        yy = y_mid - 1.25 + k * 0.5
        mb.box((x, yy, 0.425), (0.19, 0.012, 0.14), "steel")
    top = 0.51
    for y, r in pipes:
        hb = pz - r
        mb.box((x, y, top + 0.008), (0.34, 0.22, 0.016), "steel")             # shoe base plate
        mb.box((x, y, (top + 0.016 + hb) / 2), (0.32, 0.018, hb - top - 0.016), "steel")  # shoe web
        mb.cyl((x - 0.18, y, pz), (x + 0.18, y, pz), r + 0.008, "steel", seg=48, caps=False)  # wear pad
        for sy in (-1, 1):  # guide angles
            mb.box((x, y + sy * 0.135, top + 0.03), (0.12, 0.012, 0.06), "steel")
            mb.box((x, y + sy * 0.16, top + 0.006), (0.12, 0.05, 0.012), "steel")
        if clamp:
            rc = r + 0.02
            pts = [(x + 0.14, y - rc, top + 0.02)]
            pts += [(x + 0.14, y - rc * math.cos(a), pz + rc * math.sin(a)) for a in np.linspace(0, math.pi, 17)]
            pts += [(x + 0.14, y + rc, top + 0.02)]
            mb.sweep(pts, 0.009, "bolt", up=(1, 0, 0), seg=8)
            for sy in (-1, 1):
                hexnut(mb, (x + 0.14, y + sy * rc, top + 0.03), (0, 0, 1), 0.028, 0.018)


def gauge_assembly(mb, gx, gy, pz, r_pipe):
    """Weldolet, nipple, root needle valve, snubber and gauge case (the dial face is a separate UV-mapped object)."""
    zt = pz + r_pipe
    mb.cyl((gx, gy, zt - 0.01), (gx, gy, zt + 0.035), 0.045, "pipeg", seg=20, r1=0.03)
    mb.cyl((gx, gy, zt + 0.035), (gx, gy, pz + 0.3), 0.017, "bolt", seg=12)
    mb.cyl((gx, gy, pz + 0.3), (gx, gy, pz + 0.37), 0.03, "bolt", seg=6, smooth=False)       # root valve body
    mb.cyl((gx, gy, pz + 0.335), (gx + 0.11, gy, pz + 0.335), 0.012, "bolt", seg=10)          # bonnet
    mb.cyl((gx + 0.12, gy - 0.05, pz + 0.335), (gx + 0.12, gy + 0.05, pz + 0.335), 0.007, "wheel", seg=8)  # T-handle
    mb.cyl((gx, gy, pz + 0.37), (gx, gy, pz + 0.44), 0.015, "bolt", seg=12)
    mb.cyl((gx, gy, pz + 0.44), (gx, gy, pz + 0.48), 0.022, "bolt", seg=6, smooth=False)      # snubber
    mb.cyl((gx, gy, pz + 0.48), (gx, gy, pz + 0.515), 0.012, "bolt", seg=12)
    mb.cyl((gx, gy + 0.035, pz + 0.6), (gx, gy - 0.045, pz + 0.6), 0.085, "jbox", seg=48)     # stainless case
    mb.torus((gx, gy - 0.047, pz + 0.6), (0, 1, 0), 0.08, 0.007, "jbox", seg=48, sseg=8)      # bezel
