"""Procedural sculpting toolkit: signed-distance-field (SDF) modelling -> continuous organic meshes.

Shapes are combined with smooth unions/subtractions (no visible primitive joints), evaluated on a voxel
grid with numpy and polygonised with marching cubes (scikit-image), then cleaned up in Blender.
All functions take P: (N, 3) float array of points and return (N,) signed distances (metres).
"""
import math
import numpy as np

# ------------------------------------------------------------------ transforms


def rot(yaw=0.0, pitch=0.0, roll=0.0):
    """Rotation matrix (degrees): yaw about Z, pitch about X, roll about Y. Used as local = (P - c) @ R."""
    y, p, r = (math.radians(a) for a in (yaw, pitch, roll))
    Rz = np.array([[math.cos(y), -math.sin(y), 0], [math.sin(y), math.cos(y), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]])
    Ry = np.array([[math.cos(r), 0, math.sin(r)], [0, 1, 0], [-math.sin(r), 0, math.cos(r)]])
    return Rz @ Rx @ Ry


def local(P, c, R=None):
    Q = P - np.asarray(c, float)
    return Q @ R if R is not None else Q


def mirror_x(P):
    Q = P.copy(); Q[:, 0] = np.abs(Q[:, 0]); return Q


# ------------------------------------------------------------------ primitives


def sphere(P, c, r):
    return np.linalg.norm(P - np.asarray(c, float), axis=1) - r


def ellipsoid(P, c, r, R=None):
    q = local(P, c, R) / np.asarray(r, float)
    k0 = np.linalg.norm(q, axis=1)
    k1 = np.linalg.norm(q / np.asarray(r, float), axis=1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def capsule(P, a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float)
    pa, ba = P - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - r


def round_cone(P, a, b, ra, rb):
    """Capsule with radius varying linearly from ra (at a) to rb (at b)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    pa, ba = P - a, b - a
    h = np.clip((pa @ ba) / (ba @ ba), 0, 1)
    return np.linalg.norm(pa - h[:, None] * ba, axis=1) - (ra + (rb - ra) * h)


def tapered_path(P, pts, radii):
    """Smoothly varying tube through a polyline (min over round cones)."""
    d = None
    for i in range(len(pts) - 1):
        di = round_cone(P, pts[i], pts[i + 1], radii[i], radii[i + 1])
        d = di if d is None else np.minimum(d, di)
    return d


def rbox(P, c, half, rad=0.0, R=None):
    q = np.abs(local(P, c, R)) - (np.asarray(half, float) - rad)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - rad


def torus(P, c, R_, r, Rm=None):
    """Ring in the local XY plane (axis local Z)."""
    q = local(P, c, Rm)
    xy = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - R_
    return np.sqrt(xy ** 2 + q[:, 2] ** 2) - r


def plane(P, point, normal):
    n = np.asarray(normal, float); n = n / np.linalg.norm(n)
    return (P - np.asarray(point, float)) @ n


# ------------------------------------------------------------------ operators


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def sub(a, b, k=0.0):
    """a minus b (smooth)."""
    return smax(a, -b, k) if k > 0 else np.maximum(a, -b)


def shell(d, t):
    return np.abs(d) - t


# ------------------------------------------------------------------ noise (deterministic, vectorised)
_RNG = np.random.default_rng(1234)
_DIRS = _RNG.normal(size=(48, 3)); _DIRS /= np.linalg.norm(_DIRS, axis=1)[:, None]
_PH = _RNG.random(48) * 2 * np.pi


def noise(P, freq, octaves=3, seed=0):
    """Smooth band-limited noise in [-1, 1] (sum of random-direction sinusoids)."""
    out = np.zeros(len(P)); amp = 1.0; tot = 0.0
    for o in range(octaves):
        f = freq * (2.0 ** o)
        for j in range(6):
            k = (seed * 7 + o * 6 + j) % 48
            out += amp * np.sin(f * 2 * np.pi * (P @ _DIRS[k]) + _PH[k]) / 6
        tot += amp; amp *= 0.5
    return out / tot * 2.2


def strands(P, axis_c, up=(0, 0, 1), count=90, depth=0.0016, wobble=0.004, seed=0):
    """Hair-strand grooves: ridges running along `up`, arranged around a vertical axis through axis_c."""
    q = P - np.asarray(axis_c, float)
    ang = np.arctan2(q[:, 0], -q[:, 1])
    w = noise(P * np.array([1, 1, 0.25]), 9, 2, seed) * wobble * 60
    return depth * np.sin(ang * count + w) + 0.6 * depth * noise(P, 70, 2, seed + 3)


def streaks(P, freq=60, depth=0.0012, stretch=0.18, flow=(0, 0, 1), seed=0):
    """Hair clumps: noise stretched along the flow direction (irregular strands, not regular grooves)."""
    f = np.asarray(flow, float); f = f / np.linalg.norm(f)
    along = (P @ f)[:, None] * f[None, :]
    Q = (P - along) + along * stretch
    return depth * (0.7 * noise(Q, freq, 2, seed) + 0.3 * noise(Q, freq * 2.7, 1, seed + 5))


# ------------------------------------------------------------------ meshing


def polygonize(fn, lo, hi, h, chunk=2_000_000):
    """Evaluate fn on a grid with spacing h over [lo, hi] and return (verts, faces) via marching cubes."""
    from skimage.measure import marching_cubes
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    n = np.ceil((hi - lo) / h).astype(int) + 1
    xs, ys, zs = (lo[i] + np.arange(n[i]) * h for i in range(3))
    vol = np.empty((n[0], n[1], n[2]), np.float32)
    # evaluate in slabs along x to bound memory
    per = max(1, chunk // (n[1] * n[2]))
    Y, Z = np.meshgrid(ys, zs, indexing="ij")
    for i0 in range(0, n[0], per):
        i1 = min(n[0], i0 + per)
        X = np.repeat(xs[i0:i1], n[1] * n[2])
        P = np.stack([X, np.tile(Y.ravel(), i1 - i0), np.tile(Z.ravel(), i1 - i0)], axis=1)
        vol[i0:i1] = fn(P).reshape(i1 - i0, n[1], n[2])
    if vol.min() > 0 or vol.max() < 0:
        raise ValueError("surface not inside the sampling box")
    v, f, _, _ = marching_cubes(vol, 0.0, spacing=(h, h, h))
    v += lo
    return v, f[:, ::-1]


def to_blender(name, v, f, coll=None, smooth_iters=4, mats=()):
    import bpy, bmesh
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], f.tolist())
    me.update()
    ob = bpy.data.objects.new(name, me)
    (coll or bpy.context.scene.collection).objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    for _ in range(smooth_iters):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    for m in mats:
        me.materials.append(m)
    return ob


def sculpt(name, fn, lo, hi, h, coll=None, mats=(), smooth_iters=3, decimate=None):
    v, f = polygonize(fn, lo, hi, h)
    ob = to_blender(name, v, f, coll, smooth_iters, mats)
    if decimate:
        import bpy
        m = ob.modifiers.new("dec", "DECIMATE"); m.ratio = decimate
        bpy.context.view_layer.objects.active = ob
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)
    return ob
