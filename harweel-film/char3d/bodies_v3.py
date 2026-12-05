"""V3 bodies: sculpted (SDF) clothed bodies, hands/gloves, shoes/boots, accessories and image decals.

World space: feet on z=0, character faces -Y, character-left = +X. Built in a relaxed A-pose.
Every garment is its own mesh (so it can be textured and weighted separately).
"""
import math
import numpy as np
import bpy
from mathutils import Vector as V
import sculpt as S
import heads_v3 as H

principled = H.principled
SIDES = (("L", 1), ("R", -1))


def nrm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def proj_perp(v, d):
    v = np.asarray(v, float); d = nrm(d)
    return nrm(v - d * (v @ d))


def groove(P, signed, w=0.0018, depth=0.0011):
    """Shallow seam: added to an SDF it sinks the surface where `signed` ~ 0."""
    return depth * np.exp(-(signed / w) ** 2)


def rbox2(P, i, j, c, half, r):
    """Rounded rectangle in the (axis i, axis j) plane, infinite along the third axis."""
    q = np.stack([np.abs(P[:, i] - c[0]) - (half[0] - r), np.abs(P[:, j] - c[1]) - (half[1] - r)], 1)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - r


# ------------------------------------------------------------------ joints (A-pose)

def joints(kind):
    if kind == "Teacher":
        J = dict(head=(0, -0.035, 1.525), neckb=(0, 0.005, 1.4), pelvis=(0, 0.0, 0.9), spine=(0, -0.005, 1.04),
                 chest=(0, 0.0, 1.22), neckt=(0, -0.02, 1.47), top=(0, -0.03, 1.72))
        for s, sg in SIDES:
            J[f"clav.{s}"] = (sg * 0.03, 0.0, 1.38)
            J[f"sh.{s}"] = (sg * 0.19, 0.012, 1.352)
            J[f"el.{s}"] = (sg * 0.34, 0.036, 1.12)
            J[f"wr.{s}"] = (sg * 0.47, 0.004, 0.915)
            J[f"hip.{s}"] = (sg * 0.095, 0.0, 0.87)
            J[f"kn.{s}"] = (sg * 0.1, -0.012, 0.475)
            J[f"an.{s}"] = (sg * 0.1, 0.022, 0.088)
            J[f"ball.{s}"] = (sg * 0.106, -0.1, 0.028)
            J[f"toe.{s}"] = (sg * 0.11, -0.19, 0.028)
    else:
        J = dict(head=(0, -0.008, 1.685), neckb=(0, 0.0, 1.548), pelvis=(0, 0.0, 1.0), spine=(0, 0.0, 1.13),
                 chest=(0, 0.0, 1.34), neckt=(0, -0.005, 1.63), top=(0, -0.01, 1.86))
        for s, sg in SIDES:
            J[f"clav.{s}"] = (sg * 0.035, 0.0, 1.53)
            J[f"sh.{s}"] = (sg * 0.212, 0.0, 1.495)
            J[f"el.{s}"] = (sg * 0.385, 0.03, 1.243)
            J[f"wr.{s}"] = (sg * 0.538, 0.0, 1.012)
            J[f"hip.{s}"] = (sg * 0.1, 0.0, 0.98)
            J[f"kn.{s}"] = (sg * 0.106, -0.01, 0.54)
            J[f"an.{s}"] = (sg * 0.11, 0.024, 0.096)
            J[f"ball.{s}"] = (sg * 0.116, -0.11, 0.034)
            J[f"toe.{s}"] = (sg * 0.12, -0.21, 0.034)
    return {k: np.array(v, float) for k, v in J.items()}


# ------------------------------------------------------------------ hands

FING = [  # name, knuckle (u, v), segment lengths, base radius, spread (deg)
    ("Index", (0.0, 0.026), (0.036, 0.023, 0.019), 0.0104, 5),
    ("Middle", (0.004, 0.0085), (0.04, 0.025, 0.02), 0.0108, 0),
    ("Ring", (0.0, -0.0095), (0.037, 0.024, 0.019), 0.0101, -5),
    ("Pinky", (-0.008, -0.026), (0.029, 0.019, 0.017), 0.0089, -11),
]
RELAX = (14, 22, 14)


def hand_frame(J, s):
    wr = J[f"wr.{s}"]; el = J[f"el.{s}"]
    d = nrm(wr - el)
    sg = 1 if s == "L" else -1
    w = proj_perp((-sg, 0, 0), d)            # palm normal: out of the palm, toward the thigh
    v = proj_perp((0, -1, 0) - w * 0, d)     # thumb side: forward
    v = nrm(v - w * (v @ w))
    return wr, d, v, w


def hand_layout(scale=1.0, curl=RELAX):
    """Joint points of the relaxed hand in local (u, v, w) coordinates."""
    out = {}
    for name, (ku, kv), segs, r0, spread in FING:
        p = np.array([0.098 + ku, kv, 0.0]) * scale
        a = math.radians(spread)
        dirv = np.array([math.cos(a), math.sin(a), 0.0])
        pts = [p.copy()]; ang = 0.0
        for L, c in zip(segs, curl):
            ang += math.radians(c)
            dd = np.array([dirv[0] * math.cos(ang), dirv[1] * math.cos(ang), math.sin(ang)])
            p = p + dd * L * scale
            pts.append(p.copy())
        out[name] = (pts, r0 * scale)
    # thumb: metacarpal + 2 phalanges, opposed toward the palm side
    p0 = np.array([0.014, 0.026, 0.004]) * scale
    dirs = [nrm((0.55, 0.62, 0.42)), nrm((0.72, 0.44, 0.5)), nrm((0.82, 0.24, 0.52))]
    Ls = (0.04, 0.033, 0.027)
    pts = [p0]
    for dd, L in zip(dirs, Ls):
        pts.append(pts[-1] + dd * L * scale)
    out["Thumb"] = (pts, 0.0118 * scale)
    return out


def hand_local_sdf(Q, scale=1.0, curl=RELAX):
    sc = scale
    d = S.rbox(Q, (0.052 * sc, 0.0, 0.0), (0.05 * sc, 0.043 * sc, 0.0145 * sc), 0.012 * sc)       # palm
    d = S.smin(d, S.ellipsoid(Q, (0.0, 0.0, 0.0), (0.034 * sc, 0.03 * sc, 0.019 * sc)), 0.02 * sc)   # wrist
    d = S.smin(d, S.ellipsoid(Q, (0.036 * sc, 0.022 * sc, 0.007 * sc), (0.03 * sc, 0.019 * sc, 0.014 * sc)), 0.01 * sc)  # thenar
    d = S.smin(d, S.ellipsoid(Q, (0.05 * sc, -0.03 * sc, 0.006 * sc), (0.034 * sc, 0.012 * sc, 0.011 * sc)), 0.01 * sc)  # hypothenar
    lay = hand_layout(sc, curl)
    for name, (pts, r0) in lay.items():
        radii = [r0 * f for f in ((1.0, 0.9, 0.82, 0.74) if name != "Thumb" else (1.0, 0.86, 0.8, 0.72))]
        f = S.tapered_path(Q, [tuple(p) for p in pts], radii)
        f = S.smin(f, S.sphere(Q, tuple(pts[-1] - nrm(pts[-1] - pts[-2]) * r0 * 0.55), r0 * 0.78), 0.002)   # finger pad
        d = S.smin(d, f, 0.006 * sc if name != "Thumb" else 0.01 * sc)
        if name != "Thumb":
            d = S.smin(d, S.sphere(Q, tuple(pts[0] - np.array([0.0, 0.0, 0.006 * sc])), r0 * 0.95), 0.004 * sc)  # knuckle
            for k in (1, 2):   # dorsal joint wrinkles
                d = d + groove(Q, np.linalg.norm(Q - pts[k], axis=1) - r0 * 0.6, 0.0012 * sc, 0.0004) * (Q[:, 2] < pts[k][2])
        # nail
        tip = pts[-1]; dd = nrm(pts[-1] - pts[-2])
        up = nrm(np.cross(dd, np.cross(np.array([0, 0, 1.0]), dd)))
        nc = tip - dd * r0 * 0.75 - up * r0 * 0.72 * 0 + np.array([0, 0, -1.0]) * r0 * 0.62
        d = S.smin(d, S.ellipsoid(Q, tuple(nc), (r0 * 0.75, r0 * 0.72, r0 * 0.28)), 0.0012)
    return d


def to_local(P, origin, d, v, w):
    Q = P - origin
    return np.stack([Q @ d, Q @ v, Q @ w], 1)


def hand_sdf(P, J, s, scale=1.0, curl=RELAX):
    o, d, v, w = hand_frame(J, s)
    return hand_local_sdf(to_local(P, o, d, v, w), scale, curl)


def hand_world_points(J, s, scale=1.0, curl=RELAX):
    o, d, v, w = hand_frame(J, s)
    M = np.stack([d, v, w], 0)
    return {k: ([o + p @ M for p in pts], r) for k, (pts, r) in hand_layout(scale, curl).items()}


def nail_vcol(J, scale, base=(1, 1, 1), nail=(1.12, 1.02, 1.0)):
    """Lighter fingernail tint for the skin's vertex-colour multiplier."""
    pts = {s: hand_world_points(J, s, scale) for s, _ in SIDES}

    def fn(co):
        out = np.ones((len(co), 3)) * np.array(base)
        for s, _ in SIDES:
            o, d, v, w = hand_frame(J, s)
            for name, (p, r0) in pts[s].items():
                tip = p[-1]
                q = co - tip
                k = np.clip(1 - np.linalg.norm(q, axis=1) / (r0 * 1.1), 0, 1) * np.clip(-(q @ w) / (r0 * 0.4), 0, 1)
                out = out * (1 - k[:, None]) + np.array(nail)[None, :] * k[:, None]
        return out
    return fn


HAND_SCALE = {"Teacher": 1.12, "Engineer": 1.18}


def hand_box(J, s, sc, cuff=0.04):
    o, d, v, w = hand_frame(J, s)
    pts = [o - d * cuff] + [p for ps, _ in hand_world_points(J, s, sc).values() for p in ps]
    pts = np.array(pts)
    return pts.min(0) - 0.05, pts.max(0) + 0.05


def B_on(fn, xz):
    """Front surface point of a garment SDF at (x, z)."""
    y = H.surf_y(fn, xz[0], xz[1], y0=-0.3, y1=0.1)
    return np.array([xz[0], y, xz[1]])


# ------------------------------------------------------------------ decals (exact supplied images, projected)

def sdf_grad(fn, P, h=0.0004):
    g = np.zeros_like(P)
    for i in range(3):
        e = np.zeros(3); e[i] = h
        g[:, i] = (fn(P + e) - fn(P - e)) / (2 * h)
    return g / np.maximum(np.linalg.norm(g, axis=1)[:, None], 1e-9)


def project(fn, P, iters=6):
    for _ in range(iters):
        P = P - fn(P)[:, None] * sdf_grad(fn, P)
    return P


def decal(name, fn, centre, up_hint, width, height, image, coll, lift=0.0009, disc=False, res=48, mat_extra=None):
    """Conformal decal: a grid (or disc) laid onto the SDF surface around `centre`, UV-mapped to the whole image."""
    c = project(fn, np.array([centre], float))[0]
    n = sdf_grad(fn, np.array([c]))[0]
    up = proj_perp(up_hint, n); rt = np.cross(up, n)        # image right, as seen from outside
    us = np.linspace(-0.5, 0.5, res + 1)
    verts, uvs, faces = [], [], []
    for j, b in enumerate(us):
        for i, a in enumerate(us):
            if disc:
                rr = max(abs(a), abs(b)) * 2; ang = math.atan2(b, a) if (a or b) else 0.0
                # square grid -> disc (concentric mapping)
                if abs(a) >= abs(b):
                    r = a * 2; t = (math.pi / 4) * (b / a) if a else 0.0
                else:
                    r = b * 2; t = math.pi / 2 - (math.pi / 4) * (a / b) if b else 0.0
                x, y = 0.5 * r * math.cos(t), 0.5 * r * math.sin(t)
            else:
                x, y = a, b
            verts.append(c + rt * x * width + up * y * height)
            uvs.append((x + 0.5, y + 0.5))
    W = res + 1
    for j in range(res):
        for i in range(res):
            faces.append((j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i))
    P = project(fn, np.array(verts))
    P = P + sdf_grad(fn, P) * lift
    me = bpy.data.meshes.new(name); me.from_pydata(P.tolist(), [], faces); me.update()
    if disc:
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7); bm.to_mesh(me); bm.free()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uvl.data[li].uv = uvs[vi] if vi < len(uvs) else (0.5, 0.5)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    m = bpy.data.materials.new(name + "_Mat"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.load(image, check_existing=True); tex.image = img
    tex.interpolation = "Cubic"; tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.62
    b.inputs["Sheen Weight"].default_value = 0.3
    if mat_extra:
        mat_extra(b)
    me.materials.append(m)
    return ob


# ------------------------------------------------------------------ shared garment helpers

def limb(P, pts, radii):
    return S.tapered_path(P, [tuple(p) for p in pts], radii)


def plane_cut(P, point, normal):
    return (P - point) @ nrm(normal)


def ring_folds(P, centre, axis, amp, freq, radius):
    """Concentric folds around a joint (sleeve/leg bunching)."""
    q = P - centre
    t = q @ nrm(axis)
    m = np.exp(-(np.linalg.norm(q, axis=1) / radius) ** 2)
    return amp * m * np.sin(t * freq + 1.3 * S.noise(P, 14, 1, 41))


# ================================================================== TEACHER

def T_torso(P, J):
    d = S.ellipsoid(P, (0, 0.01, 1.225), (0.172, 0.118, 0.17))
    d = S.smin(d, S.ellipsoid(P, (0, -0.018, 1.03), (0.168, 0.135, 0.16)), 0.08)      # soft, rounded belly
    d = S.smin(d, S.ellipsoid(P, (0, 0.01, 0.89), (0.165, 0.115, 0.11)), 0.07)
    d = S.smin(d, S.ellipsoid(P, (0, 0.058, 1.28), (0.135, 0.07, 0.11)), 0.05)         # rounded upper back (stoop)
    for s, sg in SIDES:
        d = S.smin(d, S.round_cone(P, J["neckb"] + (sg * 0.04, 0, -0.012), J[f"sh.{s}"], 0.068, 0.056), 0.04)
    d = S.smin(d, S.round_cone(P, (0, 0.006, 1.34), (0, -0.016, 1.46), 0.058, 0.05), 0.03)
    return d


def T_vopen(z):
    return 0.012 + 0.088 * np.clip((z - 1.03) / (1.375 - 1.03), 0, 1)


def T_jacket(P, J):
    base = T_torso(P, J)
    d = base - 0.014 + 0.0016 * S.noise(P, 5, 2, 50)
    for s, sg in SIDES:
        sh, el, wr = J[f"sh.{s}"], J[f"el.{s}"], J[f"wr.{s}"]
        df = nrm(wr - el)
        end = wr - df * 0.022
        sl = limb(P, [sh + (-sg * 0.012, 0, 0.004), el, end], [0.074, 0.063, 0.054])
        sl = S.smax(sl, plane_cut(P, end, df), 0.003)                                    # sleeve hem
        sl = sl + ring_folds(P, el, nrm(el - sh) + df, 0.0022, 150, 0.07)                 # elbow bunching
        sl = sl + groove(P, plane_cut(P, end - df * 0.035, df), 0.0016, 0.0008)           # cuff seam
        d = S.smin(d, sl, 0.022)
        d = S.smin(d, S.ellipsoid(P, sh + (-sg * 0.018, 0.0, 0.022), (0.06, 0.062, 0.03)), 0.02)  # padded shoulder
        d = d + groove(P, plane_cut(P, sh + (-sg * 0.01, 0, 0), nrm(el - sh) * 0.6 + np.array([sg, 0, 0.0]) * 0.4), 0.0016, 0.0012)  # armhole seam
    d = S.sub(d, S.capsule(P, (0, 0.006, 1.37), (0, -0.03, 1.62), 0.061), 0.012)       # neck opening
    d = S.smax(d, -(P[:, 2] - 0.755), 0.004)                                             # hem
    z = P[:, 2]
    front = -(P[:, 1] + 0.02)
    vcut = S.smax(S.smax(np.abs(P[:, 0]) - T_vopen(z), 1.03 - z, 0.004), -front, 0.002)
    d = S.sub(d, vcut, 0.0025)
    # cutaway below the lower button
    cw = 0.012 + 0.04 * np.clip((0.83 - z) / 0.075, 0, 1) ** 1.4
    d = S.sub(d, S.smax(S.smax(np.abs(P[:, 0]) - cw, z - 0.83, 0.004), -front, 0.002), 0.002)
    # front edge overlap line
    d = d + groove(P, P[:, 0] - 0.012, 0.0013, 0.0012) * (z < 1.03) * (P[:, 1] < -0.05)
    # lapels: raised panels along the V, widening upward, with a notch
    lw = 0.026 + 0.042 * np.clip((z - 1.03) / 0.3, 0, 1)
    ax = np.abs(P[:, 0]); wv = T_vopen(z)
    band = S.smax(S.smax(wv - ax, ax - (wv + lw), 0.002), S.smax(1.03 - z, z - 1.395, 0.003), 0.003)
    band = S.smax(band, -front, 0.002)
    lap = S.smax(base - 0.0185, band, 0.0015)
    notch = S.smax(S.smax(np.abs(z - 1.335 + 0.4 * (ax - wv - 0.03)) - 0.005, wv + 0.022 - ax, 0.002), -front, 0.001)
    lap = S.sub(lap, notch, 0.0015)
    d = S.smin(d, lap, 0.002)
    # collar around the back of the neck
    nk = S.capsule(P, (0, 0.006, 1.35), (0, -0.02, 1.48), 0.068)
    col = S.smax(S.smax(np.abs(nk) - 0.0075, np.abs(z - 1.4) - 0.028, 0.004), -(P[:, 1] + 0.03), 0.01)
    d = S.smin(d, col, 0.004)
    # pockets: hip flaps and left breast welt
    for s, sg in SIDES:
        fl = S.smax(base - 0.0172, rbox2(P, 0, 2, (sg * 0.105, 0.87), (0.068, 0.02), 0.004), 0.0012)
        d = S.smin(d, S.smax(fl, -front, 0.002), 0.0015)
    welt = S.smax(base - 0.0162, rbox2(P, 0, 2, (0.095, 1.2 + 0.12 * (P[:, 0] - 0.095)), (0.045, 0.0075), 0.002), 0.001)
    d = S.smin(d, S.smax(welt, -front, 0.002), 0.001)
    # back seam + vent
    back = P[:, 1] > 0.04
    d = d + groove(P, P[:, 0], 0.0014, 0.0011) * back
    d = S.sub(d, S.smax(S.smax(np.abs(P[:, 0]) - 0.0018, P[:, 2] - 0.89, 0.0), -(P[:, 1] - 0.05), 0.0), 0.001)
    # soft drag folds from the button toward the hips (closed jacket over a belly)
    for s, sg in SIDES:
        a = np.array([0.0, -0.16, 0.99]); b = np.array([sg * 0.14, -0.12, 0.9])
        dd = S.capsule(P, a, b, 0.0)
        d = d + 0.0016 * np.exp(-(dd / 0.006) ** 2) * (P[:, 1] < -0.06)
    return d


def T_shirt(P, J):
    base = T_torso(P, J)
    d = base - 0.005
    d = S.smax(d, rbox2(P, 0, 2, (0, 1.22), (0.11, 0.22), 0.02), 0.01)
    d = S.smax(d, P[:, 1] + 0.02, 0.01)                                                  # front only
    z = P[:, 2]
    # collar band and collar points
    nk = S.capsule(P, (0, 0.006, 1.35), (0, -0.02, 1.48), 0.0575)
    col = S.smax(np.abs(nk) - 0.0035, np.abs(z - 1.427) - 0.018, 0.003)
    d = S.smin(d, col, 0.004)
    for s, sg in SIDES:
        pt = S.smax(np.abs(base - 0.009) - 0.0016, rbox2(P, 0, 2, (sg * 0.03, 1.405 - 0.3 * (np.abs(P[:, 0]) - 0.03)), (0.026, 0.016), 0.006), 0.001)
        d = S.smin(d, S.smax(pt, P[:, 1] + 0.04, 0.003), 0.002)
    d = d + groove(P, P[:, 0] - 0.0, 0.0012, 0.0006) * (z < 1.4)                          # placket
    return d


def T_cuffs(P, J):
    d = None
    for s, sg in SIDES:
        el, wr = J[f"el.{s}"], J[f"wr.{s}"]
        df = nrm(wr - el)
        a, b = wr - df * 0.05, wr - df * 0.008
        c = S.round_cone(P, a, b, 0.047, 0.043)
        c = S.smax(c, S.smax(-plane_cut(P, a, df), plane_cut(P, b, df), 0.001), 0.001)
        d = c if d is None else np.minimum(d, c)
    return d


BOW_Z = 1.318


def T_bowtie(P, J, y=None):
    z = BOW_Z
    y = (H.surf_y(lambda Q: T_shirt(Q, J), 0.0, z, y0=-0.3, y1=0.1) - 0.0075) if y is None else y
    d = S.ellipsoid(P, (0, y - 0.004, z), (0.0095, 0.0075, 0.012))                       # knot
    for sg in (1, -1):
        q = P - np.array([sg * 0.034, y, z])
        hz = 0.009 + 0.55 * np.clip(np.abs(P[:, 0]) - 0.008, 0, None)                    # flares out from the knot
        lobe = S.smax(S.smax(np.abs(P[:, 0]) - 0.058, 0.007 - np.abs(P[:, 0]), 0.004), np.abs(q[:, 2]) - hz, 0.004)
        lobe = S.smax(lobe, np.abs(q[:, 1] + 0.002 * np.cos(q[:, 0] * 60)) - 0.0065, 0.003)
        lobe = lobe + groove(P, q[:, 2], 0.0015, 0.0012) * (np.abs(q[:, 0]) < 0.02)       # pinch fold
        d = S.smin(d, lobe, 0.004)
    return d


def T_trousers(P, J):
    d = S.ellipsoid(P, (0, 0.012, 0.89), (0.162, 0.118, 0.11))
    for s, sg in SIDES:
        hp, kn, an = J[f"hip.{s}"], J[f"kn.{s}"], J[f"an.{s}"]
        leg = limb(P, [hp + (0, 0, 0.03), kn, an + (0, -0.006, 0.02)], [0.1, 0.075, 0.064])
        # pressed front crease
        lx = P[:, 0] - sg * 0.1
        leg = leg - 0.0018 * np.exp(-(lx / 0.004) ** 2) * (P[:, 1] < -0.03) * (P[:, 2] < 0.85)
        leg = leg + ring_folds(P, kn + (0, 0.05, 0), (0, 0, 1), 0.0016, 120, 0.06)       # behind-knee folds
        leg = leg + 0.0022 * np.sin(P[:, 2] * 210 + 2 * S.noise(P, 20, 1, 44)) * np.clip((0.2 - P[:, 2]) / 0.1, 0, 1)  # break over the shoe
        d = S.smin(d, leg, 0.03)
    d = S.smax(d, P[:, 2] - 0.99, 0.004)
    d = S.smax(d, -(P[:, 2] - (0.066 + 0.02 * np.clip(P[:, 1] + 0.02, 0, None) * 10)), 0.003)   # hem, lower at the back
    d = d + groove(P, P[:, 0], 0.0015, 0.001) * (P[:, 2] > 0.8)                          # fly / seat seam
    for s, sg in SIDES:
        d = d + groove(P, P[:, 0] - sg * 0.165 * np.clip(1 - (0.89 - P[:, 2]) * 0.4, 0, 1), 0.0016, 0.0009) * (np.abs(P[:, 1]) < 0.03)  # side seams
    return d


def shoe_sdf(P, J, s, kind):
    sg = 1 if s == "L" else -1
    x = sg * (0.107 if kind == "Teacher" else 0.118)
    if kind == "Teacher":
        toe = S.ellipsoid(P, (x, -0.098, 0.036), (0.046, 0.1, 0.038))
        heel = S.ellipsoid(P, (x, 0.04, 0.05), (0.04, 0.058, 0.05))
        inst = S.ellipsoid(P, (x, -0.04, 0.062), (0.04, 0.07, 0.045))
        d = S.smin(S.smin(toe, heel, 0.03), inst, 0.02)
        d = S.smax(d, -(P[:, 2] - 0.016), 0.002)
        d = S.smax(d, P[:, 2] - 0.105, 0.01)
        # opening for the ankle (hidden under the trousers) + toe-cap seam + lace bumps
        d = d + groove(P, np.abs(P[:, 1] + 0.12) - 0.0, 0.0014, 0.0008)
        for k in range(4):
            yy = -0.07 + k * 0.016
            d = S.smin(d, S.capsule(P, (x - 0.014, yy, 0.083 - k * 0.006 + 0.0), (x + 0.014, yy, 0.083 - k * 0.006), 0.0022), 0.002)
    else:
        toe = S.ellipsoid(P, (x, -0.1, 0.05), (0.056, 0.11, 0.05))
        heel = S.ellipsoid(P, (x, 0.04, 0.07), (0.05, 0.066, 0.07))
        shaft = S.round_cone(P, (x, 0.02, 0.06), (x, 0.022, 0.2), 0.058, 0.056)
        d = S.smin(S.smin(toe, heel, 0.03), shaft, 0.03)
        d = S.smax(d, -(P[:, 2] - 0.03), 0.003)
        d = S.smax(d, P[:, 2] - 0.2, 0.004)
        d = d + groove(P, np.linalg.norm((P - (x, -0.12, 0.03)) * (1, 0.8, 1.6), axis=1) - 0.085, 0.002, 0.0012)   # toe cap seam
        for k in range(5):
            zz = 0.085 + k * 0.022
            yy = -0.055 + k * 0.012
            d = S.smin(d, S.capsule(P, (x - 0.018, yy - 0.004, zz), (x + 0.018, yy - 0.004, zz), 0.0026), 0.002)
    return d


def sole_sdf(P, J, s, kind):
    sg = 1 if s == "L" else -1
    if kind == "Teacher":
        x = sg * 0.107
        d = S.ellipsoid(P, (x, -0.098, 0.03), (0.049, 0.104, 0.06))
        d = S.smin(d, S.ellipsoid(P, (x, 0.04, 0.03), (0.043, 0.062, 0.06)), 0.03)
        d = S.smax(d, np.abs(P[:, 2] - 0.009) - 0.009, 0.002)
        d = S.smin(d, S.rbox(P, (x, 0.05, 0.015), (0.036, 0.035, 0.015), 0.006), 0.002)   # heel block
    else:
        x = sg * 0.118
        d = S.ellipsoid(P, (x, -0.1, 0.03), (0.06, 0.116, 0.08))
        d = S.smin(d, S.ellipsoid(P, (x, 0.04, 0.03), (0.054, 0.07, 0.08)), 0.03)
        d = S.smax(d, np.abs(P[:, 2] - 0.017) - 0.017, 0.003)
        lug = np.sin(P[:, 1] * 260) * 0.0022
        d = S.smax(d, -(P[:, 2] - 0.004 + lug * (P[:, 2] < 0.012)), 0.001)
    return d


def book_sdf(P, part, c=(0, 0, 0), size=(0.155, 0.032, 0.225)):
    c = np.asarray(c, float)
    w, t, h = size
    if part == "cover":
        d = S.rbox(P, c, (w / 2, t / 2, h / 2), 0.003)
        inner = S.rbox(P, c + (0.006, 0, 0), (w / 2, t / 2 - 0.0028, h / 2 - 0.004), 0.001)
        d = S.sub(d, inner, 0.0)
        d = S.smin(d, S.capsule(P, c + (-w / 2, 0, -h / 2 + 0.002), c + (-w / 2, 0, h / 2 - 0.002), t / 2), 0.004)  # rounded spine
        for zz in (-h * 0.36, h * 0.36):                                                   # spine bands
            d = S.smin(d, S.torus(P, c + (-w / 2, 0, zz), t / 2, 0.0016), 0.001)
        return d
    d = S.rbox(P, c + (0.003, 0, 0), (w / 2 - 0.004, t / 2 - 0.0032, h / 2 - 0.005), 0.0015)
    d = d + 0.00035 * np.sin((P[:, 1] - c[1]) * 2600)                                     # page edges
    return d


# ================================================================== ENGINEER

def E_torso(P, J):
    # adult male build: broad flat-fronted chest, straight waist (no pinch), hips no wider than the waist
    d = S.rbox(P, (0, 0.004, 1.32), (0.18, 0.11, 0.18), 0.08)
    d = S.smin(d, S.ellipsoid(P, (0, 0.0, 1.35), (0.186, 0.112, 0.17)), 0.04)
    d = S.smin(d, S.ellipsoid(P, (0, 0.004, 1.1), (0.178, 0.12, 0.17)), 0.07)
    d = S.smin(d, S.ellipsoid(P, (0, 0.012, 0.985), (0.166, 0.118, 0.12)), 0.06)
    for s, sg in SIDES:
        d = S.smin(d, S.round_cone(P, J["neckb"] + (sg * 0.05, 0, -0.012), J[f"sh.{s}"], 0.08, 0.07), 0.05)
    d = S.smin(d, S.round_cone(P, (0, 0.004, 1.48), (0, -0.004, 1.62), 0.07, 0.064), 0.03)
    return d


def E_coverall(P, J, part="body"):
    base = E_torso(P, J)
    d = base - 0.012 + 0.0018 * S.noise(P, 5, 2, 60)
    z = P[:, 2]
    front = -(P[:, 1] + 0.02)
    for s, sg in SIDES:
        sh, el, wr = J[f"sh.{s}"], J[f"el.{s}"], J[f"wr.{s}"]
        df = nrm(wr - el)
        end = wr - df * 0.02
        sl = limb(P, [sh + (-sg * 0.014, 0, 0.0), el, end], [0.078, 0.067, 0.06])
        sl = S.smax(sl, plane_cut(P, end, df), 0.003)
        sl = sl + ring_folds(P, el, nrm(el - sh) + df, 0.0026, 140, 0.075)
        sl = sl + 0.002 * np.sin(((P - end) @ df) * 330) * np.clip(1 + ((P - end) @ df) / 0.045, 0, 1)    # elastic cuff gathers
        d = S.smin(d, sl, 0.025)
        d = d + groove(P, plane_cut(P, sh + (-sg * 0.012, 0, 0), nrm(el - sh) * 0.6 + np.array([sg, 0, 0.0]) * 0.4), 0.0018, 0.0013)
        hp, kn, an = J[f"hip.{s}"], J[f"kn.{s}"], J[f"an.{s}"]
        leg = limb(P, [hp + (0, 0, 0.04), kn, an + (0, -0.004, 0.06)], [0.1, 0.08, 0.073])
        leg = leg + ring_folds(P, kn, (0, 0.3, 1), 0.0022, 110, 0.07)
        leg = leg + 0.0025 * np.sin(z * 190 + 2 * S.noise(P, 18, 1, 61)) * np.clip((0.24 - z) / 0.1, 0, 1)
        d = S.smin(d, leg, 0.03)
        # side seam on the leg
        d = d + groove(P, P[:, 1] - 0.0, 0.0016, 0.0009) * (z < 0.95) * (np.abs(P[:, 0]) > 0.07)
    d = S.sub(d, S.capsule(P, (0, 0.004, 1.52), (0, -0.01, 1.75), 0.071), 0.01)       # neck opening
    d = S.smax(d, -(z - 0.13), 0.004)                                                  # leg hems over the boots
    # crotch seam, yoke seam, front placket
    d = d + groove(P, P[:, 0], 0.0016, 0.001) * (z < 1.0)
    d = d + groove(P, z - 1.44, 0.0016, 0.0012) * (np.abs(P[:, 0]) < 0.16)
    if part == "body":
        plk = S.smax(base - 0.0148, S.smax(np.abs(P[:, 0]) - 0.017, S.smax(0.94 - z, z - 1.5, 0.003), 0.002), 0.001)
        d = S.smin(d, S.smax(plk, -front, 0.002), 0.0015)
        # elastic waistband with gathers
        wb = S.smax(base - 0.0158 + 0.0011 * np.sin(np.arctan2(P[:, 0], -P[:, 1]) * 80), np.abs(z - 1.085) - 0.024, 0.003)
        d = S.smin(d, wb, 0.003)
        # chest pockets with flaps
        for s, sg in SIDES:
            pk = S.smax(base - 0.0147, rbox2(P, 0, 2, (sg * 0.1, 1.305), (0.06, 0.07), 0.01), 0.001)
            d = S.smin(d, S.smax(pk, -front, 0.002), 0.0012)
            fl = S.smax(base - 0.0175, rbox2(P, 0, 2, (sg * 0.1, 1.372), (0.064, 0.021), 0.006), 0.001)
            d = S.smin(d, S.smax(fl, -front, 0.002), 0.0012)
        # collar: band + fold-down points
        nk = S.capsule(P, (0, 0.004, 1.5), (0, -0.006, 1.64), 0.076)
        col = S.smax(np.abs(nk) - 0.0055, np.abs(z - 1.548) - 0.026, 0.004)
        d = S.smin(d, col, 0.004)
        for sg in (1, -1):
            pt = S.smax(np.abs(base - 0.0165) - 0.002,
                        rbox2(P, 0, 2, (sg * 0.05, 1.52 - 0.35 * (np.abs(P[:, 0]) - 0.05)), (0.034, 0.022), 0.009), 0.001)
            d = S.smin(d, S.smax(pt, -front, 0.003), 0.002)
        # cargo pocket on the right thigh, sleeve pen pocket on the left arm
        cp = S.smax(base * 0 + d - 0.004, S.smax(rbox2(P, 1, 2, (0.0, 0.7), (0.07, 0.085), 0.01), -(-P[:, 0] - 0.13), 0.002), 0.001)
        d = S.smin(d, cp, 0.0015)
        sh, el = J["sh.L"], J["el.L"]
        u = nrm(el - sh); c = sh + u * 0.11
        pp = S.smax(d - 0.003, S.smax(np.abs((P - c) @ u) - 0.045, np.abs((P - c) @ np.array([0, -1.0, 0])) - 0.018, 0.004), 0.001)
        d = S.smin(d, S.smax(pp, -((P - c) @ np.array([0, -1.0, 0.0])) + 0.0, 0.002), 0.0012)
    return d


def E_strips(P, J):
    """Light-grey reflective tape: shoulder strips over the yoke, bands above the elbows and round the shins."""
    cov = E_coverall(P, J, part="base")
    shell = S.smax(cov - 0.0018, -(cov + 0.003), 0.0)
    reg = None
    for s, sg in SIDES:
        sh, el = J[f"sh.{s}"], J[f"el.{s}"]
        u = nrm(el - sh)
        band = np.abs((P - (el - u * 0.07)) @ u) - 0.0245
        band = S.smax(band, np.linalg.norm(np.cross(P - sh, u), axis=1) - 0.11, 0.0)
        shs = S.smax(np.abs(P[:, 0] - sg * 0.148) - 0.0235, 1.44 - P[:, 2], 0.0)
        legb = S.smax(np.abs(P[:, 2] - 0.3) - 0.0245, -(np.abs(P[:, 0]) - 0.015), 0.0)
        r = np.minimum(np.minimum(band, shs), legb)
        reg = r if reg is None else np.minimum(reg, r)
    return S.smax(shell, reg, 0.0008)


def radio_parts(c, coll, mats):
    """Two-way radio clipped on the chest: red body, black top, screen, keypad, antenna."""
    red, black, screen, key = mats
    c = np.asarray(c, float)
    R = S.rot(roll=0)
    out = [S.sculpt("Engineer_Radio", lambda P: S.rbox(P, c, (0.024, 0.014, 0.052), 0.007), c - 0.08, c + 0.08, 0.0007, coll, [red], 1),
           S.sculpt("Engineer_RadioTop", lambda P: S.smin(S.rbox(P, c + (0, 0.0, 0.05), (0.0255, 0.0155, 0.012), 0.005),
                                                          S.capsule(P, c + (0.012, 0.0, 0.06), c + (0.012, 0.0, 0.125), 0.0042), 0.003),
                    c - 0.1, c + (0.1, 0.1, 0.16), 0.0007, coll, [black], 1),
           S.sculpt("Engineer_RadioScreen", lambda P: S.rbox(P, c + (0, -0.0135, 0.022), (0.016, 0.0015, 0.011), 0.002),
                    c - 0.08, c + 0.08, 0.0005, coll, [screen], 1),
           S.sculpt("Engineer_RadioKeys", lambda P: _keys(P, c), c - 0.08, c + 0.08, 0.00045, coll, [key], 1)]
    return out


def _keys(P, c):
    d = None
    for i in range(3):
        for j in range(4):
            k = S.rbox(P, c + (-0.012 + i * 0.012, -0.0135, -0.004 - j * 0.0095), (0.0045, 0.0016, 0.0032), 0.0012)
            d = k if d is None else np.minimum(d, k)
    return d


# ================================================================== builders


def mats_for(kind):
    if kind == "Teacher":
        return dict(
            suit=principled("T_SuitOlive", (0.34, 0.36, 0.17), rough=0.72, sheen=0.6, bump=0.08, bump_scale=900.0),
            shirt=principled("T_ShirtWhite", (0.9, 0.9, 0.88), rough=0.6, sheen=0.4, bump=0.03, bump_scale=1200.0),
            bow=principled("T_BowRed", (0.62, 0.06, 0.07), rough=0.45, sheen=0.7),
            trousers=principled("T_TrouserOlive", (0.32, 0.34, 0.16), rough=0.74, sheen=0.55, bump=0.08, bump_scale=900.0),
            shoe=principled("T_ShoeLeather", (0.035, 0.03, 0.028), rough=0.25, coat=0.6, spec=0.6),
            sole=principled("T_Sole", (0.06, 0.045, 0.035), rough=0.6),
            button=principled("T_Button", (0.12, 0.08, 0.05), rough=0.3, coat=0.5),
            book_cover=principled("T_BookCover", (0.36, 0.2, 0.09), rough=0.55, bump=0.1, bump_scale=400.0),
            book_pages=principled("T_BookPages", (0.92, 0.88, 0.78), rough=0.8),
        )
    return dict(
        cov=principled("E_CoverallBlue", (0.07, 0.2, 0.52), rough=0.78, sheen=0.5, bump=0.07, bump_scale=900.0),
        strip=principled("E_Reflective", (0.78, 0.8, 0.8), rough=0.32, metal=0.35, bump=0.05, bump_scale=2500.0),
        glove=principled("E_GloveBlack", (0.045, 0.045, 0.048), rough=0.72, sheen=0.5, bump=0.12, bump_scale=700.0),
        boot=principled("E_BootLeather", (0.03, 0.028, 0.027), rough=0.4, coat=0.3),
        sole=principled("E_BootSole", (0.025, 0.025, 0.025), rough=0.85),
        snap=principled("E_Snap", (0.6, 0.6, 0.62), rough=0.25, metal=1.0),
        radio_red=principled("E_RadioRed", (0.7, 0.07, 0.07), rough=0.4, coat=0.3),
        radio_black=principled("E_RadioBlack", (0.03, 0.03, 0.03), rough=0.45),
        radio_screen=principled("E_RadioScreen", (0.05, 0.08, 0.07), rough=0.08, coat=1.0),
        radio_key=principled("E_RadioKey", (0.12, 0.12, 0.12), rough=0.5),
    )


def build_body(kind, coll, J, skin, tex_dir, res=0.0034):
    M = mats_for(kind)
    out = {}
    if kind == "Teacher":
        out["jacket"] = S.sculpt("Teacher_Jacket", lambda P: T_jacket(P, J), (-0.6, -0.22, 0.75), (0.6, 0.22, 1.52), res, coll, [M["suit"]], 2)
        out["shirt"] = S.sculpt("Teacher_Shirt", lambda P: T_shirt(P, J), (-0.13, -0.2, 1.0), (0.13, 0.08, 1.48), res * 0.6, coll, [M["shirt"]], 2)
        out["cuffs"] = S.sculpt("Teacher_ShirtCuffs", lambda P: T_cuffs(P, J), (-0.56, -0.1, 0.86), (0.56, 0.12, 1.1), res * 0.5, coll, [M["shirt"]], 1)
        by = H.surf_y(lambda Q: T_shirt(Q, J), 0.0, BOW_Z, y0=-0.3, y1=0.1) - 0.0075
        out["bowtie"] = S.sculpt("Teacher_BowTie", lambda P: T_bowtie(P, J, by), (-0.075, by - 0.03, BOW_Z - 0.04), (0.075, by + 0.03, BOW_Z + 0.04), 0.0007, coll, [M["bow"]], 1)
        out["trousers"] = S.sculpt("Teacher_Trousers", lambda P: T_trousers(P, J), (-0.25, -0.17, 0.04), (0.25, 0.17, 1.04), res, coll, [M["trousers"]], 2)
        jf = lambda P: T_jacket(P, J)
        bpos = [B_on(jf, (0.0, z)) for z in (1.025, 0.935)]
        btn = lambda P: np.minimum.reduce([S.ellipsoid(P, tuple(p), (0.0085, 0.0032, 0.0085)) for p in bpos])
        out["buttons"] = S.sculpt("Teacher_Buttons", btn, (-0.02, -0.22, 0.9), (0.02, -0.1, 1.06), 0.0006, coll, [M["button"]], 1)
    else:
        out["coverall"] = S.sculpt("Engineer_Coverall", lambda P: E_coverall(P, J), (-0.64, -0.22, 0.1), (0.64, 0.22, 1.66), res, coll, [M["cov"]], 2)
        out["strips"] = S.sculpt("Engineer_ReflectiveStrips", lambda P: E_strips(P, J), (-0.64, -0.22, 0.24), (0.64, 0.22, 1.62), res * 0.6, coll, [M["strip"]], 1)
        snaps = lambda P: np.minimum.reduce([S.ellipsoid(P, (0, -0.135 - 0.0 * z, z), (0.0062, 0.003, 0.0062)) for z in (1.47, 1.38, 1.29, 1.2, 1.11, 1.02)])
        ob = S.sculpt("Engineer_Snaps", snaps, (-0.02, -0.25, 0.98), (0.02, -0.05, 1.5), 0.0006, coll, [M["snap"]], 1)
        out["snaps"] = ob
    # hands / gloves
    sc = HAND_SCALE[kind]
    for s, sg in SIDES:
        if kind == "Teacher":
            f = lambda P, s=s: hand_sdf(P, J, s, sc)
            lo_, hi_ = hand_box(J, s, sc)
            out[f"hand.{s}"] = S.sculpt(f"Teacher_Hand.{s}", f, lo_, hi_, 0.0011, coll, [skin], 2)
        else:
            def f(P, s=s):
                o, d_, v_, w_ = hand_frame(J, s)
                Q = to_local(P, o, d_, v_, w_)
                g = hand_local_sdf(Q, sc) - 0.0024
                g = S.smin(g, S.round_cone(Q, (-0.085, 0, 0), (0.014, 0, 0), 0.05, 0.036), 0.012)     # gauntlet cuff
                g = g + groove(Q, Q[:, 0] - 0.006, 0.0016, 0.001)                                     # cuff seam
                g = g + 0.0011 * np.exp(-((Q[:, 0] - 0.09) / 0.004) ** 2) * (Q[:, 2] < -0.008)        # knuckle seam
                return g
            lo_, hi_ = hand_box(J, s, sc, cuff=0.09)
            out[f"hand.{s}"] = S.sculpt(f"Engineer_Glove.{s}", f, lo_, hi_, 0.0012, coll, [M["glove"]], 2)
    # footwear
    for s, sg in SIDES:
        x = sg * 0.11
        lo, hi = (x - 0.09, -0.24, -0.005), (x + 0.09, 0.14, 0.23)
        out[f"shoe.{s}"] = S.sculpt(f"{kind}_{'Shoe' if kind == 'Teacher' else 'Boot'}.{s}", lambda P, s=s: shoe_sdf(P, J, s, kind),
                                    lo, hi, 0.0018, coll, [M["shoe" if kind == "Teacher" else "boot"]], 2)
        out[f"sole.{s}"] = S.sculpt(f"{kind}_Sole.{s}", lambda P, s=s: sole_sdf(P, J, s, kind), lo, hi, 0.0016, coll, [M["sole"]], 1)
    # accessories
    if kind == "Teacher":
        cover = S.sculpt("Teacher_Book", lambda P: book_sdf(P, "cover"), (-0.11, -0.04, -0.13), (0.11, 0.04, 0.13), 0.0011, coll, [M["book_cover"]], 1)
        pages = S.sculpt("Teacher_BookPages", lambda P: book_sdf(P, "pages"), (-0.11, -0.04, -0.13), (0.11, 0.04, 0.13), 0.0007, coll, [M["book_pages"]], 1)
        out["book"] = [cover, pages]
        # resting against the right thigh, beside the hand (it is gripped by the hand in the posed presentation)
        o, d_, v_, w_ = hand_frame(J, "R")
        for ob in out["book"]:
            ob.location = tuple(o + d_ * 0.07 + w_ * 0.045 + np.array([0.0, 0.0, 0.0]))
            ob.rotation_euler = (0.0, 0.0, math.radians(90))
    else:
        rc = B_on(lambda P: E_coverall(P, J), (-0.1, 1.39)) - np.array([0, 0.0155, 0])   # clipped flat on the fabric
        out["radio"] = radio_parts(rc, coll, (M["radio_red"], M["radio_black"], M["radio_screen"], M["radio_key"]))
        # decals from the supplied artwork
        emb = f"{tex_dir}/PDO_Emblem_supplied_x7.png"
        flag = f"{tex_dir}/Oman_Flag_supplied.png"
        covfn = lambda P: E_coverall(P, J)
        out["chest_emblem"] = decal("Engineer_ChestEmblem", covfn, (0.1, -0.2, 1.3), (0, 0, 1), 0.066, 0.066, emb, coll, disc=True)
        sh, el = J["sh.R"], J["el.R"]
        u = nrm(el - sh); c = sh + u * 0.1
        outward = nrm(np.array([-1.0, -0.55, 0.0]))                      # outside of the right upper sleeve, turned toward the front
        fw, fh = 0.078, 0.078 / (1090 / 633)
        out["flag"] = decal("Engineer_OmanFlag", covfn, c + outward * 0.08, -u, fw, fh, flag, coll, res=40)
    return out, M
