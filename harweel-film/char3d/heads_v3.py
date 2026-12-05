"""V3 heads: two independently sculpted heads (SDF sculpting) with eyes, real eyelids, brows, hair,
beards, mouth interior, glasses and (engineer) helmet. Head-local space: metres, face toward -Y, Z up,
origin near the centre of the skull. build_head(kind, coll) returns a dict of named objects + metadata.
"""
import math
import numpy as np
import bpy
from mathutils import Vector as V
import sculpt as S

# ------------------------------------------------------------------ materials


def srgb(c):
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def principled(name, col, rough=0.5, sss=0.0, sss_rad=(1.0, 0.4, 0.25), sss_scale=0.008, spec=0.5, coat=0.0,
               metal=0.0, sheen=0.0, vcol=False, bump=0.0, bump_scale=300.0, transmission=0.0, alpha=1.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(col), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = sss_rad
        b.inputs["Subsurface Scale"].default_value = sss_scale
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
        b.inputs["IOR"].default_value = 1.45
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if vcol:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        mx.inputs["Factor"].default_value = 1.0
        mx.inputs[6].default_value = (*srgb(col), 1)
        nt.links.new(a.outputs["Color"], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bump_scale
        n.inputs["Detail"].default_value = 6
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        bp.inputs["Distance"].default_value = 0.0005
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def eye_material(name, iris, ring=(0.05, 0.03, 0.02), r=1.0):
    """Procedural eyeball: object-space angle from local -Y gives sclera / limbal ring / iris / pupil."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nrm = nt.nodes.new("ShaderNodeVectorMath"); nrm.operation = "NORMALIZE"
    nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(nrm.outputs[0], sep.inputs[0])
    neg = nt.nodes.new("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1
    nt.links.new(sep.outputs["Y"], neg.inputs[0])
    # radial streaks in the iris
    ns = nt.nodes.new("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value = 18; ns.inputs["Detail"].default_value = 4
    nt.links.new(nrm.outputs[0], ns.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); cr = ramp.color_ramp
    cr.interpolation = "EASE"
    els = [(0.0, (0.86, 0.82, 0.8)), (0.62, (0.95, 0.94, 0.92)), (0.875, (0.93, 0.92, 0.9)),
           (0.888, srgb(ring)), (0.9, srgb(iris)), (0.95, srgb(tuple(min(1, c * 1.6) for c in iris))),
           (0.968, srgb(tuple(c * 0.6 for c in iris))), (0.973, (0.01, 0.01, 0.01)), (1.0, (0.0, 0.0, 0.0))]
    cr.elements[0].position, cr.elements[0].color = els[0][0], (*els[0][1], 1)
    cr.elements[1].position, cr.elements[1].color = els[-1][0], (*els[-1][1], 1)
    for p, c in els[1:-1]:
        e = cr.elements.new(p); e.color = (*c, 1)
    mix = nt.nodes.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.012; nt.links.new(ns.outputs["Fac"], mix.inputs[0]); nt.links.new(neg.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    b.inputs["Subsurface Weight"].default_value = 0.05
    return m


def set_vcol(ob, fn):
    """fn(co: (N,3) array) -> (N,3) RGB multipliers (linear)."""
    me = ob.data
    co = np.array([v.co for v in me.vertices])
    col = np.clip(fn(co), 0, 2)
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    flat = np.concatenate([col, np.ones((len(col), 1))], axis=1).ravel()
    attr.data.foreach_set("color", flat.astype(np.float32))


# ------------------------------------------------------------------ shared face parts


class Eyes:
    def __init__(self, cx, cy, cz, re, up, low, tilt=0.0, corner=0.35):
        self.c = [np.array([s * cx, cy, cz]) for s in (1, -1)]   # [L(+x), R(-x)]
        self.re, self.up, self.low, self.tilt, self.corner = re, up, low, tilt, corner

    def socket(self, P):
        d = None
        for c in self.c:
            di = S.sphere(P, c, self.re + 0.0034)
            d = di if d is None else np.minimum(d, di)
        return d

    def lid_sdf(self, P, side, which):
        c = self.c[0 if side == "L" else 1]
        q = P - c
        R = self.re + 0.0011
        sh = np.abs(np.linalg.norm(q, axis=1) - (R + 0.0017)) - 0.0017
        elev = np.arctan2(q[:, 2], -q[:, 1])
        az = np.arctan2(q[:, 0] * (1 if side == "L" else -1), -q[:, 1])      # + = outer corner
        if which == "up":
            th = self.up - self.corner * az ** 2 - self.tilt * az
            cut = (th - elev) * R
        else:
            th = -self.low + self.corner * 0.8 * az ** 2 - self.tilt * 0.5 * az
            cut = (elev - th) * R
        front = q[:, 1] - 0.003            # keep front part only
        d = S.smax(sh, cut, 0.0012)
        return S.smax(d, front, 0.002)


def eyeballs(name, eyes, coll, mat):
    obs = []
    for s, c in zip("LR", eyes.c):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=eyes.re, location=tuple(c))
        o = bpy.context.object; o.name = f"{name}_Eye.{s}"
        for cc in o.users_collection:
            cc.objects.unlink(o)
        coll.objects.link(o)
        bpy.ops.object.shade_smooth()
        o.data.materials.append(mat)
        obs.append(o)
    return obs


def lids(name, eyes, coll, skin, lash_col):
    obs = []
    for s, c in zip("LR", eyes.c):
        for which in ("up", "low"):
            lo, hi = c - eyes.re - 0.008, c + eyes.re + 0.008
            o = S.sculpt(f"{name}_Lid_{which}.{s}", lambda P, s=s, w=which: eyes.lid_sdf(P, s, w), lo, hi, 0.00045,
                         coll, [skin], smooth_iters=2)
            # lash line darkening near the lid edge
            def vc(co, c=c, s=s, w=which):
                q = co - c
                R = eyes.re + 0.0011
                elev = np.arctan2(q[:, 2], -q[:, 1]); az = np.arctan2(q[:, 0] * (1 if s == "L" else -1), -q[:, 1])
                th = (eyes.up - eyes.corner * az ** 2 - eyes.tilt * az) if w == "up" else \
                    (-eyes.low + eyes.corner * 0.8 * az ** 2 - eyes.tilt * 0.5 * az)
                dist = np.abs(elev - th) * R
                k = np.clip(1 - dist / (0.0016 if w == "up" else 0.0009), 0, 1)
                out = np.ones((len(co), 3))
                return out * (1 - k[:, None]) + np.array(lash_col)[None, :] * k[:, None]
            set_vcol(o, vc)
            obs.append(o)
    return obs


def mouth_interior(name, c, w, coll, mats):
    """Dark mouth cavity, teeth arcs and tongue behind the lips (visible when the mouth opens)."""
    dark, teeth, tongue = mats
    cav = S.sculpt(f"{name}_MouthCavity", lambda P: S.ellipsoid(P, c + np.array([0, 0.022, -0.006]), (w * 0.95, 0.03, 0.022)),
                   c - 0.06, c + 0.06, 0.0015, coll, [dark], smooth_iters=1)
    def teeth_sdf(P, dz, rr):
        q = P - (c + np.array([0, 0.026, dz]))
        ring = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2) - rr
        d = np.sqrt(ring ** 2) - 0.0032
        d = np.maximum(d, np.abs(q[:, 2]) - 0.0045)
        d = np.maximum(d, q[:, 1] + 0.004)        # front arc only
        return d
    up = S.sculpt(f"{name}_TeethUpper", lambda P: teeth_sdf(P, 0.0035, w * 0.78), c - 0.06, c + 0.06, 0.0007, coll, [teeth], 1)
    lo = S.sculpt(f"{name}_TeethLower", lambda P: teeth_sdf(P, -0.0075, w * 0.72), c - 0.06, c + 0.06, 0.0007, coll, [teeth], 1)
    tg = S.sculpt(f"{name}_Tongue", lambda P: S.ellipsoid(P, c + np.array([0, 0.026, -0.011]), (w * 0.55, 0.026, 0.008)),
                  c - 0.06, c + 0.06, 0.001, coll, [tongue], 1)
    return [cav, up, lo, tg]


# ------------------------------------------------------------------ surface probing (features are placed ON the sculpted surface)


def surf_y(fn, x, z, y0=-0.26, y1=0.02, n=2800):
    """Front-most surface point (y) of an SDF along a ray in +Y at (x, z)."""
    ys = np.linspace(y0, y1, n)
    d = fn(np.stack([np.full(n, x), ys, np.full(n, z)], 1))
    i = int(np.argmax(d < 0))
    return float(ys[i]) if d[i] < 0 else None


def surf_x(fn, y, z, n=2800):
    xs = np.linspace(0.26, 0.0, n)
    d = fn(np.stack([xs, np.full(n, y), np.full(n, z)], 1))
    i = int(np.argmax(d < 0))
    return float(xs[i]) if d[i] < 0 else None


def wrinkles(P, zs, w=0.0026, depth=0.0007, xspan=0.055, ycut=-0.08):
    """Shallow horizontal creases across the forehead (adds depth to d => surface sinks)."""
    k = np.zeros(len(P))
    for z in zs:
        bend = z - 0.25 * P[:, 0] ** 2 / 0.06            # creases curve down toward the temples
        k += np.exp(-((P[:, 2] - bend) / w) ** 2)
    m = np.clip(1 - (np.abs(P[:, 0]) / xspan) ** 2, 0, 1) * np.clip((ycut - P[:, 1]) / 0.02, 0, 1)
    return depth * k * m


class Face:
    """Base skull/jaw SDF + landmark-driven features. Landmarks are probed on the base surface."""

    def __init__(self, base, eye_x, eye_z, re, eye_in, lids, mouth_z, nose_tip_z):
        self.base = base
        self.ys_eye = surf_y(base, eye_x, eye_z)
        cy = self.ys_eye + eye_in + re
        self.eyes = Eyes(eye_x, cy, eye_z, re, *lids)
        self.ys_mouth = surf_y(base, 0, mouth_z)
        self.mouth_z = mouth_z
        self.ys_bridge = surf_y(base, 0, eye_z + 0.008)
        self.nose_tip_z = nose_tip_z


# ------------------------------------------------------------------ TEACHER (elderly, round, kind)


def teacher_base(P):
    d = S.ellipsoid(P, (0, 0.012, 0.05), (0.116, 0.128, 0.128))                 # tall domed cranium
    d = S.smin(d, S.ellipsoid(P, (0, -0.03, -0.035), (0.096, 0.098, 0.096)), 0.045)
    for s in (1, -1):
        d = S.smin(d, S.ellipsoid(P, (s * 0.054, -0.076, -0.036), (0.042, 0.04, 0.038)), 0.03)  # full soft cheeks
        d = S.smin(d, S.ellipsoid(P, (s * 0.058, -0.052, -0.088), (0.04, 0.042, 0.034)), 0.03)  # slight jowls
        d = S.sub(d, S.sphere(P, (s * 0.112, -0.05, 0.035), 0.02), 0.02)                       # hollow temples
    d = S.smin(d, S.ellipsoid(P, (0, -0.07, -0.104), (0.042, 0.048, 0.034)), 0.03)                 # soft round chin
    d = S.smin(d, S.capsule(P, (-0.048, -0.106, 0.036), (0.048, -0.106, 0.036), 0.0135), 0.02)   # brow ridge
    d = S.smin(d, S.ellipsoid(P, (0, -0.08, 0.088), (0.082, 0.05, 0.06)), 0.03)                   # high forehead
    for s in (1, -1):
        Rr = S.rot(yaw=s * 12, roll=s * -8)
        ear = S.ellipsoid(P, (s * 0.118, 0.006, -0.002), (0.017, 0.031, 0.046), Rr)             # big ears
        ear = S.sub(ear, S.ellipsoid(P, (s * 0.127, 0.0, -0.002), (0.009, 0.019, 0.031), Rr), 0.004)
        ear = S.sub(ear, S.ellipsoid(P, (s * 0.123, -0.006, -0.02), (0.006, 0.008, 0.01), Rr), 0.003)  # concha
        d = S.smin(d, ear, 0.01)
    d = S.smin(d, S.round_cone(P, (0, 0.012, -0.09), (0, 0.022, -0.26), 0.05, 0.056), 0.03)
    return d


TF = Face(teacher_base, 0.036, 0.011, 0.0148, 0.0065, (0.40, 0.48, 0.10, 0.30), -0.074, -0.034)
TEACHER_EYES = TF.eyes


def face_features(P, F, d, nose, lips, nasolabial, bags, orbit):
    e = F.eyes
    for c in e.c:
        # orbit: soft depression the eye sits in (brow overhang above, cheek below)
        d = S.sub(d, S.ellipsoid(P, (c[0], F.ys_eye - orbit[0], c[2] + 0.001), orbit[1]), orbit[2])
    d = S.sub(d, e.socket(P), 0.003)
    if bags:
        for c in e.c:
            d = S.smin(d, S.ellipsoid(P, (c[0] * 1.02, c[1] - e.re - 0.0015, c[2] - e.re * 0.95), bags), 0.004)
    d = S.smin(d, nose(P), 0.008)
    ym, zm = F.ys_mouth, F.mouth_z
    up, lo, w = lips
    d = S.smin(d, S.ellipsoid(P, (0, ym - up[0], zm + 0.006), up[1]), 0.005)
    d = S.smin(d, S.ellipsoid(P, (0, ym - lo[0], zm - 0.0075), lo[1]), 0.005)
    d = S.sub(d, S.ellipsoid(P, (0, ym - 0.012, zm), (w, 0.014, 0.0011)), 0.0008)         # lip parting
    for s in (1, -1):
        d = S.sub(d, S.sphere(P, (s * w * 0.98, ym - 0.002, zm), 0.0028), 0.003)            # mouth corners
    if nasolabial:
        for s in (1, -1):
            a = (s * 0.022, surf_y(F.base, 0.022, -0.042) - 0.001, -0.042)
            b = (s * 0.034, surf_y(F.base, 0.034, zm - 0.008) + 0.001, zm - 0.008)
            d = S.sub(d, S.capsule(P, a, b, nasolabial), 0.006)
    return d


def teacher_nose(P):
    yb = TF.ys_bridge
    n = S.capsule(P, (0, yb + 0.001, 0.022), (0, yb - 0.022, -0.02), 0.0098)
    n = S.smin(n, S.sphere(P, (0, yb - 0.027, -0.031), 0.0185), 0.012)                    # friendly round bulb
    for s in (1, -1):
        n = S.smin(n, S.ellipsoid(P, (s * 0.018, yb - 0.013, -0.039), (0.012, 0.011, 0.0105)), 0.008)
    for s in (1, -1):
        n = S.sub(n, S.ellipsoid(P, (s * 0.0098, yb - 0.025, -0.0505), (0.0052, 0.006, 0.0032)), 0.002)
    return n


def teacher_face(P):
    d = teacher_base(P)
    d = face_features(P, TF, d, teacher_nose, ((0.002, (0.025, 0.009, 0.0062)), (0.003, (0.023, 0.011, 0.0085)), 0.025),
                      0.0024, (0.014, 0.0045, 0.0052), (0.004, (0.022, 0.012, 0.017), 0.011))
    return d + wrinkles(P, (0.072, 0.088, 0.104), depth=0.0007)


def teacher_beard(P, face):
    ax = np.abs(P[:, 0])
    zc = np.minimum(-0.092 + np.clip(ax - 0.022, 0, None) * 0.95, -0.004)   # cheek line: chin -> sideburn
    region = P[:, 2] - zc
    shell = teacher_base(P) - 0.014 + 0.003 * S.noise(P, 16, 2, 4)
    d = S.smax(shell, region, 0.01)
    d = S.smin(d, S.ellipsoid(P, (0, -0.082, -0.135), (0.056, 0.046, 0.042)), 0.03)   # rounded chin mass
    d = S.smax(d, P[:, 1] - (0.03 - 0.6 * np.clip(-0.09 - P[:, 2], 0, None)), 0.015)  # in front of ears/neck
    d = S.smax(d, -(P[:, 2] + 0.168 + 0.009 * S.noise(P * np.array([1, 1, 0.2]), 22, 1, 31)), 0.02)   # uneven tips
    d = S.sub(d, S.ellipsoid(P, (0, TF.ys_mouth - 0.012, TF.mouth_z - 0.008), (0.02, 0.03, 0.008)), 0.004)  # lower lip free
    return d + S.streaks(P, 34, 0.0034, stretch=0.3, flow=(0, -0.25, 1), seed=1) + S.streaks(P, 95, 0.0011, flow=(0, -0.25, 1), seed=3)


def teacher_moustache(P):
    xs = [-0.047, -0.033, -0.016, 0.0, 0.016, 0.033, 0.047]
    zs = [-0.088, -0.074, -0.064, -0.063, -0.064, -0.074, -0.088]
    pts = [(x, surf_y(teacher_face, x, z) - 0.0035 + 0.004 * abs(x) / 0.047, z) for x, z in zip(xs, zs)]
    d = S.tapered_path(P, pts, [0.0035, 0.0075, 0.0095, 0.009, 0.0095, 0.0075, 0.0035])
    return d + S.streaks(P, 90, 0.0011, flow=(1, 0, -0.7), seed=2)


def teacher_hair(P, face):
    shell = face - 0.0055 + 0.0025 * S.noise(P, 16, 2, 8)
    keep = S.smax(P[:, 2] - 0.062 + 0.02 * np.clip(P[:, 1], 0, None), -(P[:, 2] + 0.06), 0.01)          # band from above the ears to the nape
    d = S.smax(shell, keep, 0.012)
    d = S.smax(d, -(P[:, 1] + 0.012), 0.012)                          # sides/back only, ends at the sideburn
    for s in (1, -1):    # soft tufts above the ears
        d = S.smin(d, S.ellipsoid(P, (s * 0.106, 0.012, 0.042), (0.015, 0.04, 0.024)), 0.016)
    for s in (1, -1):    # sideburns down to the beard, in front of the ears
        sb = S.smax(face - 0.006, S.rbox(P, (s * 0.1, -0.022, 0.012), (0.024, 0.012, 0.05), 0.008), 0.004)
        d = S.smin(d, sb, 0.008)
    for s in (1, -1):    # cut around the ears
        d = S.sub(d, S.ellipsoid(P, (s * 0.12, 0.006, -0.004), (0.026, 0.026, 0.042)), 0.004)
    return d + S.streaks(P, 40, 0.0026, stretch=0.3, flow=(0, 1, -0.5), seed=5)


def brow_points(face, xs, zs, out=0.0015):
    return [(x, surf_y(face, x, z) - out, z) for x, z in zip(xs, zs)]


def teacher_brows(P, s, _cache={}):
    if "pts" not in _cache:
        _cache["pts"] = brow_points(teacher_face, [0.014, 0.03, 0.047, 0.062, 0.071], [0.034, 0.041, 0.042, 0.036, 0.026])
    pts = [(s * x, y, z) for x, y, z in _cache["pts"]]
    d = S.tapered_path(P, pts, [0.0055, 0.0078, 0.0078, 0.0062, 0.0035])
    return d + S.streaks(P, 140, 0.0012, flow=(1, 0, 0.3), seed=7)


# ------------------------------------------------------------------ ENGINEER (40s, strong, square)


def engineer_base(P):
    d = S.ellipsoid(P, (0, 0.008, 0.044), (0.104, 0.116, 0.11))          # shorter, broader-backed skull
    d = S.smin(d, S.ellipsoid(P, (0, -0.03, -0.03), (0.094, 0.094, 0.096)), 0.04)
    for s in (1, -1):
        d = S.smin(d, S.ellipsoid(P, (s * 0.064, -0.07, 0.0), (0.032, 0.032, 0.024), S.rot(yaw=s * 20)), 0.02)  # high cheekbones
        d = S.sub(d, S.ellipsoid(P, (s * 0.064, -0.09, -0.05), (0.02, 0.02, 0.026)), 0.02)                    # cheek hollows
        d = S.smin(d, S.sphere(P, (s * 0.07, -0.028, -0.11), 0.022), 0.02)                                     # jaw angles
    d = S.smin(d, S.rbox(P, (0, -0.042, -0.098), (0.074, 0.062, 0.035), 0.022), 0.03)                        # square jaw
    d = S.smin(d, S.rbox(P, (0, -0.088, -0.118), (0.028, 0.02, 0.023), 0.012), 0.016)                        # strong chin
    d = S.smin(d, S.capsule(P, (-0.054, -0.105, 0.04), (0.054, -0.105, 0.04), 0.0155), 0.016)                 # heavy straight brow
    d = S.smin(d, S.ellipsoid(P, (0, -0.07, 0.075), (0.078, 0.045, 0.05)), 0.03)
    for s in (1, -1):
        Rr = S.rot(yaw=s * 10, roll=s * -6)
        ear = S.ellipsoid(P, (s * 0.106, 0.004, -0.002), (0.013, 0.025, 0.036), Rr)
        ear = S.sub(ear, S.ellipsoid(P, (s * 0.114, 0.0, -0.002), (0.007, 0.015, 0.024), Rr), 0.003)
        d = S.smin(d, ear, 0.008)
    d = S.smin(d, S.round_cone(P, (0, 0.01, -0.09), (0, 0.016, -0.26), 0.064, 0.072), 0.03)                   # thick neck
    return d


EF = Face(engineer_base, 0.034, 0.016, 0.0142, 0.0085, (0.34, 0.42, -0.05, 0.30), -0.072, -0.035)
ENGINEER_EYES = EF.eyes


def engineer_nose(P):
    yb = EF.ys_bridge
    n = S.capsule(P, (0, yb + 0.0005, 0.026), (0, yb - 0.026, -0.026), 0.0088)             # straight, defined bridge
    n = S.smin(n, S.sphere(P, (0, yb - 0.028, -0.033), 0.0135), 0.009)
    for s in (1, -1):
        n = S.smin(n, S.ellipsoid(P, (s * 0.0155, yb - 0.015, -0.04), (0.0105, 0.01, 0.0092)), 0.006)
        n = S.sub(n, S.ellipsoid(P, (s * 0.009, yb - 0.025, -0.0485), (0.0046, 0.0052, 0.0028)), 0.002)
    return n


def engineer_face(P):
    d = engineer_base(P)
    return face_features(P, EF, d, engineer_nose, ((0.0025, (0.025, 0.009, 0.0068)), (0.004, (0.024, 0.012, 0.009)), 0.0255),
                         0.0018, None, (0.003, (0.021, 0.012, 0.015), 0.01))


def engineer_beard_base(P):
    """Smooth jaw/cheek volume the trimmed beard follows (no cheek hollows or nose/lip detail)."""
    d = S.ellipsoid(P, (0, -0.03, -0.03), (0.094, 0.094, 0.096))
    d = S.smin(d, S.rbox(P, (0, -0.042, -0.098), (0.074, 0.062, 0.035), 0.022), 0.03)
    d = S.smin(d, S.rbox(P, (0, -0.085, -0.116), (0.03, 0.022, 0.024), 0.014), 0.02)
    for s in (1, -1):
        d = S.smin(d, S.sphere(P, (s * 0.07, -0.028, -0.11), 0.022), 0.02)
        d = S.smin(d, S.ellipsoid(P, (s * 0.06, -0.07, -0.02), (0.035, 0.035, 0.035)), 0.02)
    return d


def engineer_beard(P, face):
    ax = np.abs(P[:, 0])
    zc = np.minimum(-0.058 + np.clip(ax - 0.03, 0, None) * 0.9, 0.0)   # cheek line from sideburn to mouth corner
    region = P[:, 2] - zc
    shell = engineer_beard_base(P) - 0.0062
    d = S.smax(shell, region, 0.004)
    d = S.smax(d, P[:, 1] - (0.004 - 0.45 * np.clip(-0.03 - P[:, 2], 0, None)), 0.006)
    d = S.smax(d, -(P[:, 2] + 0.152), 0.012)                    # trimmed under the jaw
    ym, zm = EF.ys_mouth, EF.mouth_z
    d = S.sub(d, S.ellipsoid(P, (0, ym - 0.008, zm - 0.004), (0.03, 0.03, 0.0125)), 0.003)  # lips free
    mo = None
    for x0, x1 in ((-0.028, 0.0), (0.0, 0.028)):
        z0 = zm + 0.012
        a = (x0, surf_y(engineer_face, x0, z0) - 0.002, z0); b = (x1, surf_y(engineer_face, x1, z0) - 0.002, z0)
        c = S.capsule(P, a, b, 0.0055)
        mo = c if mo is None else S.smin(mo, c, 0.003)
    for s in (1, -1):
        z0, z1 = zm + 0.01, zm - 0.016
        a = (s * 0.029, surf_y(engineer_face, s * 0.029, z0) - 0.0015, z0)
        b = (s * 0.031, surf_y(engineer_face, s * 0.031, z1) - 0.0015, z1)
        mo = S.smin(mo, S.capsule(P, a, b, 0.0045), 0.004)
    d = S.smin(d, mo, 0.004)
    return d + S.streaks(P, 170, 0.00055, flow=(0, -0.2, 1), seed=12)


def engineer_hair(P, face):
    shell = face - 0.006 + 0.0012 * S.noise(P, 30, 2, 14)
    d = S.smax(shell, -(P[:, 2] + 0.02), 0.01)                  # above the ear line
    d = S.smax(d, -(P[:, 1] + 0.06) - 2.5 * np.clip(P[:, 2] - 0.08, 0, None), 0.012)  # hairline at the forehead
    for s in (1, -1):
        d = S.sub(d, S.sphere(P, (s * 0.106, 0.004, -0.004), 0.028), 0.006)
    for s in (1, -1):
        sb = S.smax(face - 0.005, S.rbox(P, (s * 0.094, -0.016, -0.03), (0.02, 0.013, 0.04), 0.008), 0.004)
        d = S.smin(d, sb, 0.006)
    return d + S.streaks(P, 110, 0.0008, flow=(0, 1, 0), seed=15)


def engineer_brows(P, s, _cache={}):
    if "pts" not in _cache:
        _cache["pts"] = brow_points(engineer_face, [0.012, 0.03, 0.048, 0.062], [0.039, 0.042, 0.042, 0.037])
    pts = [(s * x, y, z) for x, y, z in _cache["pts"]]
    d = S.tapered_path(P, pts, [0.0058, 0.0064, 0.006, 0.0038])
    return d + S.streaks(P, 160, 0.0008, flow=(1, 0, 0.2), seed=16)


def helmet_sdf(P):
    c = np.array([0, 0.004, 0.06])
    outer = S.ellipsoid(P, c, (0.142, 0.16, 0.122))
    inner = S.ellipsoid(P, c, (0.132, 0.15, 0.112))
    d = S.sub(outer, inner, 0.0)
    d = S.smax(d, -(P[:, 2] - 0.035), 0.004)                         # shell above the brim line
    # three raised ribs running front to back over the crown
    ribs = S.smax(S.ellipsoid(P, c, (0.1485, 0.1665, 0.1285)), -(P[:, 2] - 0.095), 0.01)
    ribs = S.smax(ribs, -(P[:, 1] + 0.075), 0.012)                    # ribs stop short of the front badge area
    slab = None
    for x in (-0.034, 0.0, 0.034):
        sl = np.abs(P[:, 0] - x) - 0.0055
        slab = sl if slab is None else np.minimum(slab, sl)
    ribs = S.smax(ribs, slab, 0.003)
    ribs = S.smax(ribs, -outer - 0.004, 0.002)
    d = S.smin(d, ribs, 0.004)
    # brim: front peak + narrow side/back rim
    brim = S.ellipsoid(P, (0, -0.01, 0.036), (0.158, 0.19, 0.012))
    brim = S.sub(brim, S.ellipsoid(P, (0, 0.005, 0.03), (0.128, 0.146, 0.05)), 0.002)
    peak = S.ellipsoid(P, (0, -0.15, 0.04), (0.1, 0.06, 0.008), S.rot(pitch=-8))
    peak = S.sub(peak, S.ellipsoid(P, (0, 0.005, 0.03), (0.128, 0.146, 0.05)), 0.002)
    d = S.smin(d, S.smin(brim, peak, 0.01), 0.008)
    return d


def helmet_band_sdf(P):
    c = np.array([0, 0.004, 0.058])
    ring = S.ellipsoid(P, c, (0.124, 0.142, 0.06))
    ring = S.smax(S.shell(ring, 0.0035), np.abs(P[:, 2] - 0.05) - 0.012, 0.002)
    straps = S.smax(S.shell(S.ellipsoid(P, c, (0.114, 0.132, 0.1)), 0.002),
                    np.minimum(np.abs(P[:, 0]) - 0.008, np.abs(P[:, 1]) - 0.008), 0.0)
    straps = S.smax(straps, -(P[:, 2] - 0.06), 0.0)
    return np.minimum(ring, straps)


def _lens2d(u, v, cu, hw, hh, r):
    q = np.stack([np.abs(u - cu) - (hw - r), np.abs(v) - (hh - r)], 1)
    return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - r


def sunglasses_sdf(P, part):
    """Engineer's dark wraparound sport sunglasses: two curved lenses on a cylinder around the face, top bar, arms."""
    e = ENGINEER_EYES
    cz = e.c[0][2] - 0.001
    q = P - np.array([0, -0.006, cz])
    rad = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2)
    ang = np.arctan2(q[:, 0], -q[:, 1])
    R = 0.1185 + 0.004 * np.cos(ang * 2)
    u = ang * 0.118; v = q[:, 2] - 0.0005 * np.abs(u) / 0.06
    shape = None
    for s in (1, -1):
        l2 = _lens2d(u, v + 0.0035 * np.clip(s * u / 0.06, 0, 1), s * 0.035, 0.029, 0.0185, 0.011)
        shape = l2 if shape is None else np.minimum(shape, l2)
    shape = S.smin(shape, np.maximum(np.abs(u) - 0.012, np.abs(v - 0.012) - 0.006), 0.003)   # bridge
    notch = S.ellipsoid(P, (0, -0.128, cz - 0.02), (0.0105, 0.04, 0.017))
    if part == "lens":
        d = S.smax(np.abs(rad - R) - 0.0014, shape, 0.0006)
        return S.sub(d, notch, 0.003)
    rim = S.smax(np.abs(rad - (R + 0.0005)) - 0.0026, np.abs(shape + 0.0008) - 0.0014, 0.0005)
    rim = S.smax(rim, -(v - 0.004), 0.002)                           # half-rim along the top edges
    rim = S.sub(rim, notch, 0.002)
    arms = None
    for s in (1, -1):
        x0 = s * (0.118 * np.sin(0.58) + 0.0)
        a = S.capsule(P, (s * 0.098, -0.072, cz + 0.013), (s * surf_x(engineer_face, -0.02, cz + 0.01) * 1.02 + s * 0.004, -0.02, cz + 0.01), 0.0026)
        a = S.smin(a, S.capsule(P, (s * surf_x(engineer_face, -0.02, cz + 0.01) * 1.02 + s * 0.004, -0.02, cz + 0.01),
                               (s * 0.108, 0.02, cz - 0.012), 0.0024), 0.003)
        arms = a if arms is None else np.minimum(arms, a)
    return np.minimum(rim, arms)


def teacher_glasses_sdf(P, part):
    """Thick dark rounded-rectangle frames (as on the character sheet), slightly wrapped, resting on the nose."""
    e = TEACHER_EYES
    cx, cz = e.c[0][0] + 0.002, e.c[0][2] - 0.001
    yf = TF.ys_eye - 0.0105
    yc = yf + 1.4 * P[:, 0] ** 2
    ax = np.abs(P[:, 0])
    l2 = _lens2d(ax, P[:, 2] - cz, cx, 0.0235, 0.0178, 0.0095)
    if part == "lens":
        return S.smax(np.abs(P[:, 1] - yc) - 0.0007, l2 + 0.0005, 0.0003)
    frame = S.smax(np.abs(l2) - 0.0025, np.abs(P[:, 1] - yc) - 0.0024, 0.0008)
    bz = cz + 0.008
    bridge = S.capsule(P, (-0.016, yf - 0.0005, bz), (0.016, yf - 0.0005, bz), 0.0024)
    bridge = S.smax(bridge, -(P[:, 2] - (bz - 0.0045 + 2.5 * P[:, 0] ** 2 * 0)), 0.0)
    frame = S.smin(frame, bridge, 0.002)
    pads = None
    for s in (1, -1):    # nose pads
        p = S.ellipsoid(P, (s * 0.0125, yf + 0.006, cz - 0.004), (0.0018, 0.004, 0.0055))
        pads = p if pads is None else np.minimum(pads, p)
    frame = np.minimum(frame, pads)
    for s in (1, -1):    # temples: hinge at the outer top corner, along the head side, over the ear
        ex = cx + 0.0235
        pts = [(s * (ex - 0.001), yf + 1.4 * ex ** 2, cz + 0.008)]
        for y in (-0.095, -0.07, -0.04, -0.012, 0.006):
            sx = surf_x(teacher_base, y, cz + 0.006)
            pts.append((s * (sx + 0.0032), y, cz + 0.006 - (0.0 if y < -0.012 else 0.004)))
        pts.append((s * (surf_x(teacher_base, 0.022, cz - 0.02) + 0.002), 0.022, cz - 0.022))
        t = S.tapered_path(P, pts, [0.0026, 0.0022, 0.0019, 0.0018, 0.0018, 0.0018, 0.0016])
        frame = S.smin(frame, t, 0.002)
    return frame


def round_glasses(name, coll, mat_frame, mat_lens):
    """Teacher's round wire glasses: rings, bridge, temples (mesh primitives = wire geometry)."""
    obs = []
    e = TEACHER_EYES
    yf = surf_y(teacher_face, e.c[0][0], e.c[0][2]) - 0.011
    for s, c in zip("LR", e.c):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0215, minor_radius=0.0012, major_segments=64, minor_segments=10,
                                         location=(c[0] * 1.02, yf, c[2] - 0.002), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; o.name = f"{name}_GlassRing.{s}"; o.data.materials.append(mat_frame); obs.append(o)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.0208, depth=0.0012,
                                            location=(c[0] * 1.02, yf, c[2] - 0.002), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; o.name = f"{name}_GlassLens.{s}"; o.data.materials.append(mat_lens); obs.append(o)
        # temple arm back to the ear
        x0 = c[0] * 1.02 + (0.0215 if s == "L" else -0.0215)
        sg = 1 if s == "L" else -1
        pts = [V((x0, yf, c[2] + 0.002)), V((sg * 0.098, yf + 0.012, c[2] + 0.004)), V((sg * 0.117, -0.06, c[2] + 0.003)),
               V((sg * 0.126, -0.005, c[2] - 0.004)), V((sg * 0.128, 0.014, c[2] - 0.026))]
        cu = bpy.data.curves.new(f"{name}_Temple.{s}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0012
        sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for p, pt in zip(sp.points, pts):
            p.co = (*pt, 1)
        o = bpy.data.objects.new(f"{name}_Temple.{s}", cu); coll.objects.link(o); o.data.materials.append(mat_frame)
        obs.append(o)
    # bridge arc
    cu = bpy.data.curves.new(f"{name}_Bridge", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0013
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
    z = e.c[0][2] + 0.002
    for bp, x in zip(sp.bezier_points, (-0.0145, 0.0145)):
        bp.co = (x, yf - 0.001, z); bp.handle_left_type = bp.handle_right_type = "FREE"
        bp.handle_left = (x - 0.004, yf, z); bp.handle_right = (x + 0.004 if x < 0 else x + 0.004, yf - 0.004, z + 0.006)
    sp.bezier_points[0].handle_right = (-0.006, yf - 0.006, z + 0.007)
    sp.bezier_points[1].handle_left = (0.006, yf - 0.006, z + 0.007)
    o = bpy.data.objects.new(f"{name}_Bridge", cu); coll.objects.link(o); o.data.materials.append(mat_frame); obs.append(o)
    for o in obs:
        for cc in list(o.users_collection):
            if cc != coll:
                cc.objects.unlink(o)
        if o.name not in coll.objects:
            coll.objects.link(o)
    return obs


# ------------------------------------------------------------------ builders
BOX = (np.array([-0.17, -0.2, -0.3]), np.array([0.17, 0.17, 0.22]))


def build_head(kind, coll, helmet=True, res=0.0012):
    lo, hi = BOX
    out = {}
    if kind == "Teacher":
        skin = principled("T_Skin", (0.86, 0.62, 0.5), rough=0.48, sss=0.25, spec=0.42, vcol=True, bump=0.04)
        hairm = principled("T_HairGrey", (0.26, 0.26, 0.27), rough=0.55, sheen=0.5, vcol=True)
        beardm = principled("T_BeardGrey", (0.19, 0.19, 0.2), rough=0.58, sheen=0.5, vcol=True)
        browm = principled("T_BrowGrey", (0.2, 0.2, 0.21), rough=0.6, sheen=0.4)
        eye = eye_material("T_Eye", (0.42, 0.24, 0.1))
        lips = principled("T_Lips", (0.62, 0.36, 0.33), rough=0.4, sss=0.2)
        faceF, beardF, mousF, hairF, browF, eyes = teacher_face, teacher_beard, teacher_moustache, teacher_hair, teacher_brows, TEACHER_EYES
        tone = np.array([1.0, 1.0, 1.0]); blush = np.array([1.08, 0.86, 0.84])
    else:
        skin = principled("E_Skin", (0.72, 0.5, 0.37), rough=0.46, sss=0.22, spec=0.42, vcol=True, bump=0.04)
        hairm = principled("E_HairBlack", (0.05, 0.045, 0.04), rough=0.5, sheen=0.35, vcol=True)
        beardm = principled("E_BeardBlack", (0.06, 0.05, 0.045), rough=0.55, sheen=0.35, vcol=True)
        browm = principled("E_BrowBlack", (0.05, 0.045, 0.04), rough=0.55, sheen=0.3)
        eye = eye_material("E_Eye", (0.22, 0.12, 0.05))
        lips = principled("E_Lips", (0.55, 0.33, 0.28), rough=0.4, sss=0.2)
        faceF, beardF, mousF, hairF, browF, eyes = engineer_face, engineer_beard, None, engineer_hair, engineer_brows, ENGINEER_EYES
        tone = np.array([1.0, 1.0, 1.0]); blush = np.array([1.05, 0.9, 0.86])

    def face_fn(P):
        return faceF(P)
    head = S.sculpt(f"{kind}_Head", face_fn, lo, hi, res, coll, [skin, lips], smooth_iters=3)

    # skin colour variation: warmer nose/cheeks/ears, lips material zone via vertex colour
    def skin_vc(co):
        out = np.ones((len(co), 3)) * tone
        def bump(c, r, w=1.0):
            dd = np.linalg.norm((co - np.array(c)) / np.array(r), axis=1)
            return np.clip(1 - dd, 0, 1)[:, None] * w
        k = bump((0, -0.13, -0.035), (0.03, 0.03, 0.03), 0.9)
        for s in (1, -1):
            k = k + bump((s * 0.06, -0.08, -0.025), (0.035, 0.03, 0.03), 0.7) + bump((s * 0.12, 0.004, 0), (0.025, 0.04, 0.05), 0.8)
        lipk = bump((0, -0.108, -0.077), (0.03, 0.02, 0.015), 1.6)
        k = np.clip(k, 0, 1)
        out = out * (1 - k) + blush * k
        lipc = np.array([0.82, 0.55, 0.55])
        out = out * (1 - np.clip(lipk, 0, 1)) + lipc * np.clip(lipk, 0, 1)
        return out
    set_vcol(head, skin_vc)
    out["head"] = head
    face_cache = None

    def beard_fn(P):
        return beardF(P, faceF(P))
    out["beard"] = S.sculpt(f"{kind}_Beard", beard_fn, (-0.16, -0.2, -0.29), (0.16, 0.08, 0.04), res, coll, [beardm], smooth_iters=1)
    grey = (lambda co: np.clip(0.95 + 0.25 * S.noise(co, 60, 2, 21)[:, None] * np.ones((1, 3)), 0.6, 1.4)) if kind == "Teacher" \
        else (lambda co: np.clip(1.0 + 0.3 * S.noise(co, 80, 2, 22)[:, None] * np.ones((1, 3)), 0.6, 1.6))
    set_vcol(out["beard"], grey)
    if mousF:
        out["moustache"] = S.sculpt(f"{kind}_Moustache", mousF, (-0.07, -0.16, -0.1), (0.07, -0.08, -0.035), res * 0.8, coll, [beardm], smooth_iters=1)
        set_vcol(out["moustache"], grey)

    def hair_fn(P):
        return hairF(P, faceF(P))
    out["hair"] = S.sculpt(f"{kind}_Hair", hair_fn, lo, hi, res, coll, [hairm], smooth_iters=1)
    set_vcol(out["hair"], grey)
    for s, sg in (("L", 1), ("R", -1)):
        out[f"brow.{s}"] = S.sculpt(f"{kind}_Brow.{s}", lambda P, sg=sg: browF(P, sg), (min(0, sg * 0.09), -0.16, 0.0), (max(0, sg * 0.09), -0.06, 0.07), res * 0.7, coll, [browm], 1)
    out["eyes"] = eyeballs(kind, eyes, coll, eye)
    lash = (0.25, 0.2, 0.2) if kind == "Teacher" else (0.12, 0.09, 0.08)
    out["lids"] = lids(kind, eyes, coll, skin, lash)
    F = TF if kind == "Teacher" else EF
    mc = np.array([0, F.ys_mouth + 0.012, F.mouth_z])
    out["mouth"] = mouth_interior(kind, mc, 0.024, coll,
                                  (principled(f"{kind[0]}_MouthDark", (0.18, 0.05, 0.05), rough=0.7),
                                   principled(f"{kind[0]}_Teeth", (0.92, 0.9, 0.84), rough=0.3, coat=0.3),
                                   principled(f"{kind[0]}_Tongue", (0.7, 0.3, 0.3), rough=0.45, sss=0.3)))
    if kind == "Teacher":
        gb = ((-0.16, -0.16, -0.04), (0.16, 0.05, 0.06))
        out["glasses"] = [S.sculpt("Teacher_GlassFrame", lambda P: teacher_glasses_sdf(P, "frame"), *gb, 0.0007, coll,
                                   [principled("T_GlassFrame", (0.05, 0.04, 0.035), rough=0.22, coat=0.6)], 1),
                          S.sculpt("Teacher_GlassLens", lambda P: teacher_glasses_sdf(P, "lens"), *gb, 0.0006, coll,
                                   [principled("T_GlassLens", (1, 1, 1), rough=0.0, transmission=1.0, spec=0.5)], 1)]
    else:
        lensm = principled("E_GlassLens", (0.22, 0.24, 0.27), rough=0.02, spec=0.8, transmission=1.0)
        framem = principled("E_GlassFrame", (0.03, 0.03, 0.03), rough=0.35)
        out["glasses"] = [S.sculpt("Engineer_SunLens", lambda P: sunglasses_sdf(P, "lens"), (-0.14, -0.15, -0.03), (0.14, 0.06, 0.06), 0.0007, coll, [lensm], 1),
                          S.sculpt("Engineer_SunFrame", lambda P: sunglasses_sdf(P, "frame"), (-0.14, -0.15, -0.03), (0.14, 0.06, 0.06), 0.0007, coll, [framem], 1)]
        if helmet:
            hm = principled("E_Helmet", (0.95, 0.95, 0.93), rough=0.28, coat=0.4, spec=0.5)
            out["helmet"] = S.sculpt("Engineer_Helmet", helmet_sdf, (-0.2, -0.24, -0.02), (0.2, 0.2, 0.2), 0.0012, coll, [hm], 2)
            out["helmet_band"] = S.sculpt("Engineer_HelmetSuspension", helmet_band_sdf, (-0.2, -0.24, -0.02), (0.2, 0.2, 0.2),
                                          0.001, coll, [principled("E_Suspension", (0.08, 0.08, 0.08), rough=0.6)], 1)
    out["eyes_obj"] = eyes
    return out
