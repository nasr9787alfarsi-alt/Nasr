"""Revision 3 secondary detail for the Harweel plant asset.

Caged ladders, toe-boarded handrails, cable trays with cables, junction boxes and conduit, small-bore instrument piping
with needle valves, pipe shoes and U-bolt clamps, fireproofing, vessel nozzles with flanges, column platforms, tyre tracks.

These are GENERIC oil-and-gas details that make an illustrative plant read as a professionally designed facility.
Their positions are invented for the illustration; they are not the real Rabab Harweel equipment arrangement.
All builders append to an envlib.MB mesh builder; material keys refer to the M{} table in build_env.py.
"""
import math
import numpy as np
from mathutils import Vector


def _unit2(v):
    n = math.hypot(v[0], v[1])
    return v[0] / n, v[1] / n


def caged_ladder(mb, base, top_z, out, cage_from=2.3, extend=1.1, hoop=0.75):
    """Vertical rung ladder 0.2 m off a structure with a safety cage (hoops + vertical straps) from 2.3 m up.
    base = (x, y, z0) at the ladder centre line; out = 2D direction pointing away from the structure."""
    x, y, z0 = base
    ox, oy = _unit2(out)
    tx, ty = -oy, ox
    hw = 0.23
    z1 = top_z + extend
    for s in (-hw, hw):  # stiles (flat bar)
        mb.beam((x + tx * s, y + ty * s, z0), (x + tx * s, y + ty * s, z1), 0.05, "yellow")
    for z in np.arange(z0 + 0.3, top_z + 0.05, 0.3):  # rungs
        mb.cyl((x - tx * hw, y - ty * hw, z), (x + tx * hw, y + ty * hw, z), 0.014, "galv", seg=6, caps=False)
    if top_z - z0 < cage_from + 0.6:
        return
    R = 0.37
    cx, cy = x + ox * 0.30, y + oy * 0.30
    zs = list(np.arange(z0 + cage_from, z1 + 0.01, hoop))
    for z in zs:
        pts = [(x + tx * hw, y + ty * hw, z)]
        for a in np.linspace(math.pi / 2, -math.pi / 2, 11):
            pts.append((cx + R * (math.cos(a) * ox + math.sin(a) * tx), cy + R * (math.cos(a) * oy + math.sin(a) * ty), z))
        pts.append((x - tx * hw, y - ty * hw, z))
        mb.sweep(pts, 0.013, "yellow", up=(0, 0, 1), seg=5)
    for a in (-1.15, -0.55, 0.0, 0.55, 1.15):  # vertical straps
        px, py = cx + R * (math.cos(a) * ox + math.sin(a) * tx), cy + R * (math.cos(a) * oy + math.sin(a) * ty)
        mb.beam((px, py, zs[0]), (px, py, zs[-1]), 0.035, "yellow")


def rail_run(mb, a, b, z, posts=1.8):
    """Industrial handrail: top rail 1.1 m, knee rail 0.55 m, posts every ~1.8 m, 0.1 m toe board."""
    a, b = Vector((a[0], a[1], z)), Vector((b[0], b[1], z))
    mb.cyl(a + Vector((0, 0, 1.1)), b + Vector((0, 0, 1.1)), 0.024, "yellow", seg=6, caps=False)
    mb.cyl(a + Vector((0, 0, 0.55)), b + Vector((0, 0, 0.55)), 0.02, "yellow", seg=6, caps=False)
    d = b - a
    n = max(1, int(d.length / posts))
    for k in range(n + 1):
        p = a + d * (k / n)
        mb.cyl(p, p + Vector((0, 0, 1.1)), 0.024, "yellow", seg=6, caps=False)
    c = (a + b) / 2 + Vector((0, 0, 0.05))
    if abs(d.x) > abs(d.y):
        mb.box(c, (abs(d.x), 0.012, 0.1), "yellow")
    else:
        mb.box(c, (0.012, abs(d.y), 0.1), "yellow")


def rail_rect(mb, x0, y0, x1, y1, z, gap=None):
    """Handrail around a rectangle. gap = (side_index, centre, width) leaves an opening (stair/ladder access)."""
    sides = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]
    for i, (a, b) in enumerate(sides):
        if gap and gap[0] == i:
            c, w = gap[1], gap[2]
            if a[0] == b[0]:  # vertical side (const x): split along y
                lo, hi = sorted((a[1], b[1]))
                for s0, s1 in ((lo, c - w / 2), (c + w / 2, hi)):
                    if s1 - s0 > 0.3:
                        rail_run(mb, (a[0], s0), (a[0], s1), z)
            else:
                lo, hi = sorted((a[0], b[0]))
                for s0, s1 in ((lo, c - w / 2), (c + w / 2, hi)):
                    if s1 - s0 > 0.3:
                        rail_run(mb, (s0, a[1]), (s1, a[1]), z)
        else:
            rail_run(mb, a, b, z)


def tray_run(mb, p0, p1, w=0.5, ncab=4, side=(1, 0, 0)):
    """Ladder-type cable tray (two side rails + rungs) carrying a bundle of cables.
    Horizontal runs lie flat; vertical runs (risers) span along `side` and carry the cables on their outer face."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = d.length
    if L < 0.2:
        return
    a = d / L
    vert = abs(a.z) > 0.9
    if vert:
        s = Vector(side).normalized(); up = a.cross(s).normalized()
    else:
        s = a.cross(Vector((0, 0, 1))).normalized(); up = Vector((0, 0, 1))
    for k in (-1, 1):  # side rails (channel)
        o = s * (k * w / 2)
        mb.beam(p0 + o + up * 0.05, p1 + o + up * 0.05, 0.09 if not vert else 0.07, "galv")
    n = max(1, int(L / 0.6))
    for i in range(n + 1):  # rungs
        c = p0 + d * (i / n)
        mb.beam(c - s * (w / 2), c + s * (w / 2), 0.03, "galv")
    rr = [0.028, 0.022, 0.034, 0.018, 0.026, 0.03]
    t = -w / 2 + 0.06
    for k in range(ncab):  # cables lying in the tray
        r = rr[k % len(rr)]
        t += r
        if t > w / 2 - 0.04:
            break
        o = s * t + up * (0.03 + r)
        mb.cyl(p0 + o, p1 + o, r, "cable", seg=8, caps=False)
        t += r + 0.01


def junction_box(mb, x, y, z, face, conduit_to=None):
    """Instrument junction box (stainless enclosure) on a column face with a gland plate and conduit going up."""
    fx, fy = _unit2(face)
    c = (x + fx * 0.12, y + fy * 0.12, z)
    rz = math.atan2(fy, fx)
    mb.box(c, (0.2, 0.42, 0.52), "jbox", rz=rz)
    mb.box((c[0] + fx * 0.105, c[1] + fy * 0.105, z + 0.02), (0.01, 0.36, 0.44), "jbox_door", rz=rz)
    mb.box((c[0], c[1], z - 0.29), (0.14, 0.3, 0.06), "dark", rz=rz)  # gland plate
    if conduit_to is not None:
        mb.cyl((c[0], c[1], z + 0.26), (c[0], c[1], conduit_to), 0.016, "galv", seg=6, caps=False)


def needle_valve(mb, p, axis=(0, 0, 1), r=0.03):
    """Small instrument valve: hex body, bonnet and T-handle on small-bore tubing."""
    p = Vector(p)
    a = Vector(axis).normalized()
    side = a.cross(Vector((0, 0, 1))) if abs(a.z) < 0.9 else Vector((1, 0, 0))
    side.normalize()
    mb.cyl(p - a * 0.05, p + a * 0.05, r * 1.6, "bolt", seg=6)
    mb.cyl(p, p + side * 0.11, r * 0.7, "bolt", seg=8)
    h = p + side * 0.12
    up = a.cross(side).normalized()
    mb.cyl(h - up * 0.05, h + up * 0.05, 0.008, "wheel", seg=6)


def bent_pipe(mb, pts, r, mat, plane_n, bend=0.15, seg=8):
    """Pipe along a planar polyline with rounded bends (plane_n = normal of the plane the run lies in)."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d0, d1 = b - a, c - b
        rr = min(bend, d0.length / 2.2, d1.length / 2.2)
        p_in, p_out = b - d0.normalized() * rr, b + d1.normalized() * rr
        for t in np.linspace(0, 1, 6):
            out.append((1 - t) ** 2 * p_in + 2 * (1 - t) * t * b + t * t * p_out)
    out.append(P[-1])
    mb.sweep(out, r, mat, up=plane_n, seg=seg)


def smallbore_run(mb, rng, x, y, z_lo, z_hi, side_dir, mat):
    """A vertical small-bore line up a column face, bending off horizontally, with a needle valve and a pipe clip."""
    sx, sy = _unit2(side_dir)
    r = float(rng.choice([0.02, 0.026, 0.034]))
    off = 0.26
    bx, by = x + sx * off, y + sy * off
    run = float(rng.uniform(1.2, 3.5))
    tx, ty = -sy, sx
    zt = float(rng.uniform(z_lo + 1.5, z_hi))
    pts = [(bx, by, z_lo), (bx, by, zt), (bx + tx * run, by + ty * run, zt)]
    if rng.random() < 0.5:
        pts.append((bx + tx * run, by + ty * run, zt - float(rng.uniform(0.6, 1.5))))
    plane = (sx, sy, 0.0)
    bent_pipe(mb, pts, r, mat, plane, bend=0.12, seg=8)
    zv = float(rng.uniform(z_lo + 0.6, min(zt - 0.3, z_lo + 1.6)))
    needle_valve(mb, (bx, by, zv), (0, 0, 1), r)
    for zc in np.arange(z_lo + 0.4, zt - 0.2, 1.2):  # clips back to the column
        mb.box((x + sx * off * 0.55, y + sy * off * 0.55, zc), (0.05 + abs(sx) * off * 0.9, 0.05 + abs(sy) * off * 0.9, 0.03), "galv")


def nozzle(mb, p, d, r, L=0.45, mat="vessel", bolts=0):
    """Vessel nozzle: neck + raised-face flange (+ optional bolt heads)."""
    p, d = Vector(p), Vector(d).normalized()
    mb.cyl(p, p + d * L, r, mat, seg=14, caps=False)
    mb.cyl(p + d * L, p + d * (L + 0.06), r + 0.07, mat, seg=18)
    mb.cyl(p + d * (L + 0.06), p + d * (L + 0.1), r + 0.07, "dark", seg=18)  # blind / gasket face
    if bolts:
        _, u, v = mb._frame(d)
        for k in range(bolts):
            t = 2 * math.pi * k / bolts
            q = p + d * (L + 0.03) + (r + 0.045) * (math.cos(t) * u + math.sin(t) * v)
            mb.cyl(q - d * 0.05, q + d * 0.05, 0.012, "bolt", seg=6, caps=False)


def vessel_trim(mb, rng, cx, cy, z0, r, h, ladder=True):
    """Nozzles, a manway, a top platform with handrail and a caged ladder on a vertical vessel."""
    zt = z0 + 0.6 * r + h
    if zt - z0 < 2.5:  # very short drum: a top nozzle only
        nozzle(mb, (cx, cy, zt + 0.45 * r), (0, 0, 1), 0.1, L=0.3)
        return
    for k in range(int(rng.integers(2, 5))):
        a = float(rng.uniform(0, 2 * math.pi)); z = float(rng.uniform(z0 + 1.0, zt - 0.5))
        rn = float(rng.choice([0.08, 0.1, 0.14, 0.18]))
        nozzle(mb, (cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a), z), (math.cos(a), math.sin(a), 0), rn, L=0.35)
    a = float(rng.uniform(0, 2 * math.pi))
    nozzle(mb, (cx + r * 0.95 * math.cos(a), cy + r * 0.95 * math.sin(a), z0 + 1.4), (math.cos(a), math.sin(a), 0), 0.3, L=0.25, bolts=16)  # manway
    nozzle(mb, (cx, cy, zt + 0.45 * r), (0, 0, 1), 0.1, L=0.3)
    if ladder and h > 6.0:
        # top platform (grating) + rail, caged ladder from grade
        pr = r + 1.1
        mb.cyl((cx, cy, zt - 0.08), (cx, cy, zt), pr, "grating", seg=24)
        n = 16
        for k in range(n):
            t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            if k == 0:
                continue
            p0 = (cx + pr * math.cos(t0), cy + pr * math.sin(t0), zt)
            p1 = (cx + pr * math.cos(t1), cy + pr * math.sin(t1), zt)
            mb.cyl((p0[0], p0[1], zt + 1.1), (p1[0], p1[1], zt + 1.1), 0.024, "yellow", seg=6, caps=False)
            mb.cyl((p0[0], p0[1], zt + 0.55), (p1[0], p1[1], zt + 0.55), 0.02, "yellow", seg=6, caps=False)
            mb.cyl(p0, (p0[0], p0[1], zt + 1.1), 0.024, "yellow", seg=6, caps=False)
        la = 2 * math.pi * 0.5 / n
        lx, ly = cx + (r + 0.25) * math.cos(la), cy + (r + 0.25) * math.sin(la)
        caged_ladder(mb, (lx, ly, z0), zt, (math.cos(la), math.sin(la)))


def pipe_shoe(mb, s, t, z_beam_top, axis, clamp=False, pr=0.2):
    """T-shoe under a rack pipe (s = along-rack coordinate, t = across); optional U-bolt over the pipe."""
    P = (lambda a, b, z: (a, b, z)) if axis == "x" else (lambda a, b, z: (b, a, z))
    mb.box(P(s, t, z_beam_top + 0.01), (0.34, 0.2, 0.02) if axis == "x" else (0.2, 0.34, 0.02), "galv")
    mb.box(P(s, t, z_beam_top + 0.07), (0.3, 0.025, 0.12) if axis == "x" else (0.025, 0.3, 0.12), "galv")
    if clamp:
        zc = z_beam_top + 0.12 + pr
        pts = []
        for a in np.linspace(math.pi, 0, 9):
            pts.append(P(s, t + (pr + 0.015) * math.cos(a), zc + (pr + 0.015) * math.sin(a)))
        pts = [P(s, t - pr - 0.015, z_beam_top + 0.02)] + pts + [P(s, t + pr + 0.015, z_beam_top + 0.02)]
        mb.sweep(pts, 0.009, "bolt", up=(1, 0, 0) if axis == "x" else (0, 1, 0), seg=5)


def fireproofing(mb, x, y, h, w=0.62):
    """Concrete fireproofing encasing the lower part of a steel column."""
    mb.box((x, y, h / 2), (w, w, h), "fireproof")


def track_strip(name, pts, ground_fn, coll, mat, width=0.36, gauge=1.9, lift=0.012):
    """Pair of tyre-track strips following a smooth path (UV: U metres along, V 0..1 across each strip)."""
    import envlib as E
    P = np.array(pts, float)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    U = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    objs = []
    for k, side in enumerate((-1, 1)):
        c = P + Nn * side * gauge / 2
        Lf, Rt = c + Nn * width / 2, c - Nn * width / 2
        X = np.stack([Rt[:, 0], Lf[:, 0]]); Y = np.stack([Rt[:, 1], Lf[:, 1]])
        Z = ground_fn(X.ravel(), Y.ravel()).reshape(X.shape) + lift
        Uu = np.stack([U, U]); Vv = np.stack([np.zeros_like(U), np.ones_like(U)])
        ob = E.grid_mesh(f"{name}_{'LR'[k]}", X, Y, Z, coll, mat, uv=(Uu, Vv))
        ob.visible_shadow = False
        objs.append(ob)
    return objs


def smooth_path(ctrl, step=0.5):
    """Catmull-Rom through 2D control points, resampled every ~step metres."""
    pts = [np.array(p, float) for p in ctrl]
    pts = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(2, int(np.linalg.norm(p2 - p1) / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-2])
    return np.array(out)
