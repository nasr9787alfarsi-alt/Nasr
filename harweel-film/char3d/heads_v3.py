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
    els = [(0.0, (0.93, 0.91, 0.88)), (0.62, (0.96, 0.95, 0.93)), (0.805, (0.92, 0.9, 0.88)),
           (0.82, srgb(ring)), (0.835, srgb(iris)), (0.93, srgb(tuple(min(1, c * 1.6) for c in iris))),
           (0.955, srgb(tuple(c * 0.6 for c in iris))), (0.962, (0.01, 0.01, 0.01)), (1.0, (0.0, 0.0, 0.0))]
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


# ------------------------------------------------------------------ TEACHER
TEACHER_EYES = Eyes(0.039, -0.083, 0.012, 0.0158, up=0.24, low=0.40, tilt=0.12, corner=0.42)
ENGINEER_EYES = Eyes(0.036, -0.088, 0.016, 0.0148, up=0.30, low=0.36, tilt=-0.04, corner=0.36)


def teacher_face(P):
    e = TEACHER_EYES
    # large domed cranium (egg-shaped, wider above the ears), soft rounded lower face
    d = S.ellipsoid(P, (0, 0.012, 0.048), (0.118, 0.128, 0.128))
    d = S.smin(d, S.ellipsoid(P, (0, -0.03, -0.035), (0.098, 0.098, 0.098)), 0.045)
    # soft full cheeks
    for s in (1, -1):
        d = S.smin(d, S.ellipsoid(P, (s * 0.058, -0.072, -0.03), (0.046, 0.04, 0.042)), 0.03)
    # rounded chin and jaw (mostly under the beard)
    d = S.smin(d, S.ellipsoid(P, (0, -0.06, -0.098), (0.07, 0.066, 0.055)), 0.04)
    # brow ridge + forehead bulge
    d = S.smin(d, S.capsule(P, (-0.055, -0.1, 0.036), (0.055, -0.1, 0.036), 0.016), 0.022)
    d = S.smin(d, S.ellipsoid(P, (0, -0.08, 0.085), (0.085, 0.05, 0.06)), 0.03)
    # temples slightly hollow
    for s in (1, -1):
        d = S.sub(d, S.sphere(P, (s * 0.112, -0.05, 0.035), 0.02), 0.02)
    # eye sockets
    d = S.sub(d, e.socket(P), 0.004)
    # nose: soft bridge, round friendly bulb, alae, nostrils
    nose = S.capsule(P, (0, -0.104, 0.02), (0, -0.128, -0.022), 0.011)
    nose = S.smin(nose, S.sphere(P, (0, -0.133, -0.033), 0.021), 0.012)
    for s in (1, -1):
        nose = S.smin(nose, S.ellipsoid(P, (s * 0.019, -0.119, -0.041), (0.013, 0.012, 0.011)), 0.008)
    d = S.smin(d, nose, 0.008)
    for s in (1, -1):
        d = S.sub(d, S.ellipsoid(P, (s * 0.0105, -0.131, -0.052), (0.0055, 0.006, 0.0035)), 0.002)
    # lips (upper mostly under the moustache)
    d = S.smin(d, S.ellipsoid(P, (0, -0.108, -0.07), (0.027, 0.012, 0.008)), 0.006)
    d = S.smin(d, S.ellipsoid(P, (0, -0.104, -0.083), (0.025, 0.013, 0.0095)), 0.006)
    d = S.sub(d, S.ellipsoid(P, (0, -0.118, -0.0765), (0.026, 0.012, 0.0013)), 0.0008)   # lip parting
    # big friendly ears with rim and bowl
    for s in (1, -1):
        Rr = S.rot(yaw=s * 12, roll=s * -8)
        ear = S.ellipsoid(P, (s * 0.121, 0.006, -0.002), (0.017, 0.031, 0.045), Rr)
        ear = S.sub(ear, S.ellipsoid(P, (s * 0.13, 0.0, -0.002), (0.009, 0.019, 0.031), Rr), 0.004)
        d = S.smin(d, ear, 0.01)
    # neck
    d = S.smin(d, S.round_cone(P, (0, 0.012, -0.09), (0, 0.022, -0.26), 0.052, 0.058), 0.03)
    return d


def teacher_beard(P, face):
    # full rounded beard: dilated face below the cheek line + chin mass, mouth opening carved
    ax = np.abs(P[:, 0])
    zc = -0.03 + np.clip(ax - 0.045, 0, None) * 0.55
    region = P[:, 2] - zc                        # <0 below cheek line
    shell = face - 0.017 + 0.004 * S.noise(P, 18, 2, 4)
    d = S.smax(shell, region, 0.012)
    d = S.smin(d, S.ellipsoid(P, (0, -0.082, -0.158), (0.074, 0.054, 0.062)), 0.03)
    d = S.smax(d, P[:, 1] - 0.03, 0.02)         # stays in front of the ears/neck
    d = S.smax(d, -(P[:, 2] + 0.24), 0.02)
    d = S.sub(d, S.ellipsoid(P, (0, -0.118, -0.083), (0.022, 0.03, 0.009)), 0.004)   # show lower lip
    d = d + S.strands(P, (0, -0.02, 0), count=110, depth=0.0018, seed=1) + 0.0014 * S.noise(P, 45, 2, 6)
    return d


def teacher_moustache(P):
    d = None
    for s in (1, -1):
        Rr = S.rot(yaw=s * -18, roll=s * 22)
        m = S.ellipsoid(P, (s * 0.022, -0.118, -0.06), (0.032, 0.016, 0.0135), Rr)
        d = m if d is None else S.smin(d, m, 0.01)
    d = S.smax(d, S.plane(P, (0, -0.11, -0.073), (0, 0, -1)), 0.004)
    return d + S.strands(P, (0, -0.06, 0), count=140, depth=0.0011, seed=2)


def teacher_hair(P, face):
    # horseshoe pattern: sides and back only, bald crown and forehead
    shell = face - 0.009 + 0.0035 * S.noise(P, 16, 2, 8)
    keep = S.smax(P[:, 2] - 0.072, -(P[:, 2] + 0.07), 0.01)          # band from above the ears to the nape
    d = S.smax(shell, keep, 0.012)
    d = S.smax(d, -(P[:, 1] + 0.02) - 0.15 * np.clip(0.1 - np.abs(P[:, 0]), 0, None), 0.02)  # not on the face front
    for s in (1, -1):    # tufts puffing out above the ears
        d = S.smin(d, S.ellipsoid(P, (s * 0.112, -0.005, 0.045), (0.022, 0.05, 0.035)), 0.02)
    return d + S.strands(P, (0, 0, 0), count=80, depth=0.0015, seed=5)


def teacher_brows(P, s):
    pts = [(s * 0.018, -0.104, 0.036), (s * 0.04, -0.106, 0.042), (s * 0.06, -0.098, 0.038), (s * 0.072, -0.088, 0.03)]
    d = S.tapered_path(P, pts, [0.0075, 0.0085, 0.0072, 0.0045])
    return d + S.strands(P, (0, 0, 0.04), count=200, depth=0.0009, seed=7) + 0.0012 * S.noise(P, 90, 1, 9)


# ------------------------------------------------------------------ ENGINEER


def engineer_face(P):
    e = ENGINEER_EYES
    d = S.ellipsoid(P, (0, 0.008, 0.042), (0.106, 0.116, 0.112))         # shorter, broader-backed skull
    d = S.smin(d, S.ellipsoid(P, (0, -0.032, -0.03), (0.096, 0.094, 0.098)), 0.04)
    # high, defined cheekbones
    for s in (1, -1):
        d = S.smin(d, S.ellipsoid(P, (s * 0.066, -0.066, 0.0), (0.035, 0.034, 0.026), S.rot(yaw=s * 20)), 0.022)
    # square jaw and strong chin
    d = S.smin(d, S.rbox(P, (0, -0.04, -0.098), (0.076, 0.062, 0.035), 0.022), 0.03)
    d = S.smin(d, S.rbox(P, (0, -0.083, -0.118), (0.029, 0.022, 0.023), 0.012), 0.016)
    for s in (1, -1):
        d = S.smin(d, S.sphere(P, (s * 0.07, -0.03, -0.112), 0.022), 0.02)   # jaw angles
    # stronger straight brow ridge
    d = S.smin(d, S.capsule(P, (-0.058, -0.102, 0.04), (0.058, -0.102, 0.04), 0.017), 0.018)
    d = S.sub(d, e.socket(P), 0.004)
    # straight, narrower nose with defined tip
    nose = S.capsule(P, (0, -0.108, 0.026), (0, -0.136, -0.028), 0.0098)
    nose = S.smin(nose, S.sphere(P, (0, -0.137, -0.034), 0.0155), 0.01)
    for s in (1, -1):
        nose = S.smin(nose, S.ellipsoid(P, (s * 0.016, -0.123, -0.042), (0.011, 0.011, 0.0095)), 0.007)
    d = S.smin(d, nose, 0.007)
    for s in (1, -1):
        d = S.sub(d, S.ellipsoid(P, (s * 0.0095, -0.134, -0.0505), (0.0048, 0.0055, 0.003)), 0.002)
    # fuller lips (visible through the trimmed beard)
    d = S.smin(d, S.ellipsoid(P, (0, -0.111, -0.067), (0.027, 0.012, 0.0078)), 0.005)
    d = S.smin(d, S.ellipsoid(P, (0, -0.108, -0.0795), (0.025, 0.013, 0.0092)), 0.005)
    d = S.sub(d, S.ellipsoid(P, (0, -0.122, -0.0735), (0.026, 0.012, 0.0012)), 0.0008)
    for s in (1, -1):
        Rr = S.rot(yaw=s * 10, roll=s * -6)
        ear = S.ellipsoid(P, (s * 0.11, 0.004, -0.002), (0.014, 0.026, 0.037), Rr)
        ear = S.sub(ear, S.ellipsoid(P, (s * 0.118, 0.0, -0.002), (0.0075, 0.016, 0.025), Rr), 0.003)
        d = S.smin(d, ear, 0.008)
    d = S.smin(d, S.round_cone(P, (0, 0.01, -0.09), (0, 0.016, -0.26), 0.064, 0.072), 0.03)   # thick neck
    return d


def engineer_beard(P, face):
    ax = np.abs(P[:, 0])
    zc = -0.062 + np.clip(ax - 0.035, 0, None) * 1.05          # diagonal cheek line from sideburn to mouth corner
    region = P[:, 2] - zc
    shell = face - 0.0065 + 0.0012 * S.noise(P, 40, 2, 11)
    d = S.smax(shell, region, 0.005)
    d = S.smax(d, P[:, 1] - 0.03, 0.01)
    d = S.smax(d, -(P[:, 2] + 0.155), 0.012)                    # trimmed under the jaw
    d = S.sub(d, S.ellipsoid(P, (0, -0.118, -0.075), (0.028, 0.03, 0.0125)), 0.003)  # lips free
    # moustache bar joining to the chin beard at the mouth corners
    mo = S.capsule(P, (-0.026, -0.121, -0.0585), (0.026, -0.121, -0.0585), 0.0058)
    for s in (1, -1):
        mo = S.smin(mo, S.capsule(P, (s * 0.026, -0.119, -0.059), (s * 0.03, -0.112, -0.083), 0.0045), 0.004)
    d = S.smin(d, mo, 0.004)
    return d + S.strands(P, (0, -0.02, 0), count=220, depth=0.0007, seed=12) + 0.0006 * S.noise(P, 110, 1, 13)


def engineer_hair(P, face):
    shell = face - 0.006 + 0.0012 * S.noise(P, 30, 2, 14)
    d = S.smax(shell, -(P[:, 2] + 0.02), 0.01)                  # above the ears line
    d = S.smax(d, -(P[:, 1] + 0.055) - 2.5 * np.clip(P[:, 2] - 0.08, 0, None), 0.012)  # hairline at forehead
    for s in (1, -1):    # cut around the ears
        d = S.sub(d, S.sphere(P, (s * 0.112, 0.004, -0.004), 0.03), 0.006)
    # sideburns down to the beard
    for s in (1, -1):
        sb = S.smax(face - 0.005, S.rbox(P, (s * 0.1, -0.012, -0.03), (0.02, 0.014, 0.04), 0.008), 0.004)
        d = S.smin(d, sb, 0.006)
    return d + S.strands(P, (0, 0, 0), count=260, depth=0.0006, seed=15)


def engineer_brows(P, s):
    pts = [(s * 0.016, -0.105, 0.04), (s * 0.04, -0.108, 0.043), (s * 0.064, -0.1, 0.04)]
    d = S.tapered_path(P, pts, [0.0065, 0.0068, 0.0048])
    return d + S.strands(P, (0, 0, 0.04), count=240, depth=0.0006, seed=16)


def helmet_sdf(P):
    c = np.array([0, 0.004, 0.06])
    outer = S.ellipsoid(P, c, (0.142, 0.16, 0.122))
    inner = S.ellipsoid(P, c, (0.132, 0.15, 0.112))
    d = S.sub(outer, inner, 0.0)
    d = S.smax(d, -(P[:, 2] - 0.035), 0.004)                         # shell above the brim line
    # ribs over the top
    for x in (-0.035, 0.0, 0.035):
        rib = S.capsule(P, (x, -0.14, 0.11), (x, 0.13, 0.12), 0.007)
        rib = S.smax(rib, S.ellipsoid(P, c, (0.149, 0.168, 0.129)), 0.004)
        rib = S.smax(rib, -outer + 0.0, 0.002)
        d = S.smin(d, rib, 0.006)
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


def safety_glasses_sdf(P, part):
    """Wraparound dark safety glasses: cylindrical lens band around the face front with a bridge notch."""
    cz = ENGINEER_EYES.c[0][2]
    q = P - np.array([0, -0.005, cz])
    rad = np.sqrt(q[:, 0] ** 2 + q[:, 1] ** 2)
    ang = np.arctan2(q[:, 0], -q[:, 1])
    R = 0.117 + 0.004 * np.cos(ang * 2)
    band = np.abs(rad - R) - (0.0016 if part == "lens" else 0.0028)
    if part == "lens":
        h = 0.0205 - 0.004 * np.abs(np.sin(ang * 1.2))
        lens = S.smax(band, np.abs(q[:, 2] + 0.002) - h, 0.003)
        lens = S.smax(lens, np.abs(ang) - 1.05, 0.004)
        notch = S.ellipsoid(P, (0, -0.125, cz - 0.022), (0.011, 0.04, 0.016))
        return S.sub(lens, notch, 0.004)
    top = S.smax(band, np.abs(q[:, 2] - 0.019) - 0.0035, 0.002)
    top = S.smax(top, np.abs(ang) - 1.12, 0.004)
    arms = None
    for s in (1, -1):
        a = S.capsule(P, (s * 0.103, -0.06, cz + 0.016), (s * 0.115, 0.04, cz + 0.004), 0.0028)
        arms = a if arms is None else np.minimum(arms, a)
    return np.minimum(top, arms)


def round_glasses(name, coll, mat_frame, mat_lens):
    """Teacher's round wire glasses: rings, bridge, temples (mesh primitives = wire geometry)."""
    obs = []
    e = TEACHER_EYES
    yf = -0.123
    for s, c in zip("LR", e.c):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0255, minor_radius=0.00135, major_segments=64, minor_segments=10,
                                         location=(c[0] * 1.02, yf, c[2] - 0.002), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; o.name = f"{name}_GlassRing.{s}"; o.data.materials.append(mat_frame); obs.append(o)
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.025, depth=0.0012,
                                            location=(c[0] * 1.02, yf, c[2] - 0.002), rotation=(math.pi / 2, 0, 0))
        o = bpy.context.object; o.name = f"{name}_GlassLens.{s}"; o.data.materials.append(mat_lens); obs.append(o)
        # temple arm back to the ear
        x0 = c[0] * 1.02 + (0.0255 if s == "L" else -0.0255)
        pts = [V((x0, yf, c[2] + 0.002)), V((x0 * 1.55, yf + 0.03, c[2] + 0.004)), V((x0 * 2.75, -0.01, c[2])),
               V((x0 * 3.05, 0.012, c[2] - 0.022))]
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
        hairm = principled("T_HairGrey", (0.42, 0.42, 0.43), rough=0.55, sheen=0.4, vcol=True)
        beardm = principled("T_BeardGrey", (0.36, 0.36, 0.37), rough=0.6, sheen=0.4, vcol=True)
        browm = principled("T_BrowGrey", (0.5, 0.5, 0.5), rough=0.6, sheen=0.3)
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
        out[f"brow.{s}"] = S.sculpt(f"{kind}_Brow.{s}", lambda P, sg=sg: browF(P, sg), (min(0, sg * 0.09), -0.13, 0.0), (max(0, sg * 0.09), -0.07, 0.07), res * 0.7, coll, [browm], 1)
    out["eyes"] = eyeballs(kind, eyes, coll, eye)
    lash = (0.25, 0.2, 0.2) if kind == "Teacher" else (0.12, 0.09, 0.08)
    out["lids"] = lids(kind, eyes, coll, skin, lash)
    mc = np.array([0, -0.1, -0.075])
    out["mouth"] = mouth_interior(kind, mc, 0.024, coll,
                                  (principled(f"{kind[0]}_MouthDark", (0.18, 0.05, 0.05), rough=0.7),
                                   principled(f"{kind[0]}_Teeth", (0.92, 0.9, 0.84), rough=0.3, coat=0.3),
                                   principled(f"{kind[0]}_Tongue", (0.7, 0.3, 0.3), rough=0.45, sss=0.3)))
    if kind == "Teacher":
        out["glasses"] = round_glasses("Teacher", coll, principled("T_GlassFrame", (0.12, 0.1, 0.08), rough=0.25, metal=0.8),
                                       principled("T_GlassLens", (1, 1, 1), rough=0.0, transmission=1.0, spec=0.5))
    else:
        lensm = principled("E_GlassLens", (0.02, 0.025, 0.03), rough=0.04, spec=0.8, coat=1.0)
        framem = principled("E_GlassFrame", (0.03, 0.03, 0.03), rough=0.35)
        out["glasses"] = [S.sculpt("Engineer_SafetyLens", lambda P: safety_glasses_sdf(P, "lens"), (-0.14, -0.14, -0.03), (0.14, 0.06, 0.06), 0.0008, coll, [lensm], 1),
                          S.sculpt("Engineer_SafetyFrame", lambda P: safety_glasses_sdf(P, "frame"), (-0.14, -0.14, -0.03), (0.14, 0.06, 0.06), 0.0008, coll, [framem], 1)]
        if helmet:
            hm = principled("E_Helmet", (0.95, 0.95, 0.93), rough=0.28, coat=0.4, spec=0.5)
            out["helmet"] = S.sculpt("Engineer_Helmet", helmet_sdf, (-0.2, -0.24, -0.02), (0.2, 0.2, 0.2), 0.0012, coll, [hm], 2)
            out["helmet_band"] = S.sculpt("Engineer_HelmetSuspension", helmet_band_sdf, (-0.2, -0.24, -0.02), (0.2, 0.2, 0.2),
                                          0.001, coll, [principled("E_Suspension", (0.08, 0.08, 0.08), rough=0.6)], 1)
    out["eyes_obj"] = eyes
    return out
