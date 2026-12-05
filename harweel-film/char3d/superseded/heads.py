"""Sculpted stylised heads, built procedurally.

Faces are shaped from a dense quad sphere by sculpt-like deformation fields (sockets, brow
ridge, cheekbones, cheeks, muzzle, chin, jaw line, nasolabial folds), then given real parts:
eyeballs with a shaded iris/pupil/cornea, upper and lower eyelids, sculpted nose and ears,
lips with a mouth opening, mouth interior, teeth and tongue. Hair, beards, moustaches and
brows are real hair strands (Blender hair curves) grown from scalp/beard shells.

Local head space: unit sphere, +X = character's left, -Y = face front, +Z = up.
"""
import math, random
import numpy as np
import bpy, bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import rigkit as K
from rigkit import V


def gauss(u, c, s):
    d = (u - c).length
    return math.exp(-(d * d) / (2 * s * s))


def unit(x, y, z):
    return V((x, y, z)).normalized()


def smooth(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ face shape
STYLE = {
    "teacher": dict(cheek_fat=0.075, chin=0.05, jaw_narrow=0.17, brow=0.05, cheekbone=0.035, muzzle=0.06,
                    nasolabial=0.022, eyebag=0.022, forehead_lines=0.0035, socket=0.075, dome=1.06, eye_r=0.205,
                    eye_x=0.37, eye_z=0.16, mouth_z=-0.47, mouth_w=0.22, nose="bulb"),
    "engineer": dict(cheek_fat=0.02, chin=0.085, jaw_narrow=0.12, brow=0.055, cheekbone=0.05, muzzle=0.045,
                     nasolabial=0.012, eyebag=0.0, forehead_lines=0.0, socket=0.08, dome=1.0, eye_r=0.19,
                     eye_x=0.36, eye_z=0.15, mouth_z=-0.47, mouth_w=0.22, nose="straight"),
}


def face_field(u, st):
    """Return displaced point (unit-ish space) for unit-sphere direction u."""
    p = u.copy()
    disp = 0.0
    sym = abs(u.x)
    us = V((sym, u.y, u.z))
    front = smooth(0.1, -0.6, u.y)       # 1 on the face, 0 at the back
    ex, ez = st["eye_x"], st["eye_z"]
    disp -= st["socket"] * gauss(us, unit(ex, -0.88, ez), 0.14) * front
    disp += st["brow"] * gauss(us, unit(ex - 0.03, -0.9, ez + 0.2), 0.14) * front
    disp += st["brow"] * 0.6 * gauss(us, unit(0, -0.95, ez + 0.14), 0.1)
    disp += st["cheekbone"] * gauss(us, unit(0.6, -0.72, -0.02), 0.17)
    disp += st["cheek_fat"] * gauss(us, unit(0.48, -0.78, -0.33), 0.2)
    disp += st["muzzle"] * gauss(us, unit(0, -0.92, -0.42), 0.25)
    disp += st["chin"] * gauss(us, unit(0, -0.74, -0.8), 0.17)
    disp += 0.035 * gauss(us, unit(0, -0.96, -0.02), 0.08)          # nose root bridge
    disp -= 0.035 * gauss(us, unit(0.84, -0.4, 0.3), 0.16)           # temples
    disp += st["eyebag"] * gauss(us, unit(ex, -0.9, ez - 0.17), 0.07)
    # nasolabial folds: groove along a curve from the nose wing to past the mouth corner
    for k in range(7):
        t = k / 6
        c = unit(0.16 + 0.13 * t, -0.93 + 0.05 * t, -0.17 - 0.33 * t)
        disp -= st["nasolabial"] * gauss(us, c, 0.035) * (1 - 0.4 * t)
        c2 = unit(0.19 + 0.13 * t, -0.91 + 0.05 * t, -0.17 - 0.33 * t)
        disp += st["nasolabial"] * 0.7 * gauss(us, c2, 0.05) * (1 - 0.4 * t)
    if st["forehead_lines"]:
        m = gauss(us, unit(0, -0.75, 0.62), 0.28) * front
        disp -= st["forehead_lines"] * m * (0.5 + 0.5 * math.sin(u.z * 70))
    p = u * (1 + disp)
    # jaw narrowing and lower-back of skull tucking into the neck
    jn = smooth(-0.2, -0.9, u.z)
    p.x *= 1 - st["jaw_narrow"] * jn
    p.y += 0.12 * jn * smooth(0.0, 0.8, u.y)
    if u.z > 0:
        p.z *= st["dome"]
    return p


def quad_sphere(cuts=26):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=cuts, use_grid_fill=True)
    for v in bm.verts:
        v.co = v.co.normalized()
    return bm


# ------------------------------------------------------------------ part builders
def lofted_lips(name, coll, mats, bvh, H, st, upper=True, res=(28, 10)):
    """Upper or lower lip as a rolled surface patch. H maps local->world (Matrix)."""
    nu, nv = res
    W = st["mouth_w"]
    zm = st["mouth_z"]
    verts, faces = [], []
    Hi = H.inverted()

    def surf_y(x, z):
        o = H @ V((x, -2.0, z))
        hit = bvh.ray_cast(o, (H.to_3x3() @ V((0, 1, 0))).normalized())
        if hit[0] is None:
            return -0.95
        return (Hi @ hit[0]).y

    for i in range(nu):
        u = -1 + 2 * i / (nu - 1)
        au = abs(u)
        if upper:
            border = zm + 0.085 * (1 - au ** 2) ** 0.7 - 0.022 * math.exp(-(u / 0.13) ** 2) + 0.012 * math.exp(-((au - 0.28) / 0.12) ** 2)
            inner = zm + 0.006 * (1 - au ** 2)
            thick = 0.042 * (1 - au ** 1.6) ** 0.8 + 0.004
        else:
            border = zm - 0.078 * (1 - au ** 2) ** 0.75
            inner = zm - 0.006 * (1 - au ** 2)
            thick = 0.048 * (1 - au ** 1.6) ** 0.8 + 0.004
        x0 = W * u * (1.12 if upper else 1.06)
        x1 = W * u * 0.97
        ys = surf_y(x0, border)
        for j in range(nv):
            v = j / (nv - 1)
            x = x0 + (x1 - x0) * v
            z = border + (inner - border) * (v ** 0.9)
            roll = math.sin(math.pi * min(1.0, v * 1.05)) * thick + v * v * thick * 0.4
            y = ys - roll + v * v * 0.06
            verts.append(tuple(H @ V((x, y, z))))
    for i in range(nu - 1):
        for j in range(nv - 1):
            a = i * nv + j
            faces.append((a, a + nv, a + nv + 1, a + 1) if upper else (a, a + 1, a + nv + 1, a + nv))
    ob = K.mesh_obj(name, verts, faces, coll, mats=mats)
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    return ob


def teeth_row(name, coll, mats, H, st, upper=True):
    zm = st["mouth_z"]
    W = st["mouth_w"] * 0.82
    pts, verts, faces = [], [], []
    n = 40
    for i in range(n):
        a = -1 + 2 * i / (n - 1)
        x = W * a
        y = -0.80 + 0.14 * a * a
        pts.append((x, y))
    h = 0.055
    for i, (x, y) in enumerate(pts):
        a = -1 + 2 * i / (n - 1)
        scal = 0.008 * abs(math.sin(a * math.pi * 3.5))  # tooth separations
        zt = zm + (0.004 if upper else -0.004)
        z0, z1 = (zt + h, zt + scal) if upper else (zt - h, zt - scal)
        for z, dy in ((z0, 0.025), (z1, 0.0), (z1, 0.028), (z0, 0.05)):
            verts.append(tuple(H @ V((x * (1 - dy), y + dy, z))))
    for i in range(n - 1):
        for k in range(3):
            a, b = i * 4 + k, i * 4 + k + 1
            faces.append((a, a + 4, b + 4, b) if upper else (a, b, b + 4, a + 4))
    ob = K.mesh_obj(name, verts, faces, coll, mats=mats)
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    return ob


def eyelid(name, coll, mats, center, r, up=True, edge_deg=28.0, coverage=80.0, tilt=0.0):
    """Shell hugging the eyeball from the top (or bottom) down to edge elevation; thick rolled edge."""
    verts, faces = [], []
    nu, nv = 28, 12
    for i in range(nu):
        az = math.radians(-80 + 160 * i / (nu - 1))     # around the front of the eye
        for j in range(nv):
            t = j / (nv - 1)
            if up:
                el = math.radians(edge_deg + (edge_deg + coverage - edge_deg) * (1 - t))
                el = math.radians(edge_deg) + (math.radians(min(90, edge_deg + coverage)) - math.radians(edge_deg)) * (1 - t)
            else:
                el = -(math.radians(-edge_deg) + (math.radians(min(90, -edge_deg + coverage)) - math.radians(-edge_deg)) * (1 - t))
            rr = r * (1.07 + 0.05 * math.exp(-((t - 1) / 0.12) ** 2))   # thicker rim at the edge
            # bend the edge with azimuth (almond shape)
            el += math.radians(tilt) * math.sin(az) * (1 if up else -1)
            el -= (math.radians(10) * (abs(az) / math.radians(80)) ** 2) * (1 if up else -1) * t
            x = rr * math.cos(el) * math.sin(az)
            y = -rr * math.cos(el) * math.cos(az)
            z = rr * math.sin(el)
            verts.append(tuple(V(center) + V((x, y, z))))
    for i in range(nu - 1):
        for j in range(nv - 1):
            a = i * nv + j
            faces.append((a, a + 1, a + nv + 1, a + nv) if up else (a, a + nv, a + nv + 1, a + 1))
    ob = K.mesh_obj(name, verts, faces, coll, mats=mats)
    # lash line material on the edge rows
    if len(mats) > 1:
        for p in ob.data.polygons:
            js = [vi % nv for vi in p.vertices]
            if min(js) >= nv - 3:
                p.material_index = 1
    sol = ob.modifiers.new("sol", "SOLIDIFY"); sol.thickness = r * 0.06; sol.offset = 1
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    return ob


def eye_material(name, iris_col, ring_col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
    # distance from the eye's forward axis (-Y), on the front hemisphere
    mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
    nt.links.new(sep.outputs["X"], mx.inputs[0]); nt.links.new(sep.outputs["X"], mx.inputs[1])
    mz = nt.nodes.new("ShaderNodeMath"); mz.operation = "MULTIPLY"
    nt.links.new(sep.outputs["Z"], mz.inputs[0]); nt.links.new(sep.outputs["Z"], mz.inputs[1])
    ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"
    nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(mz.outputs[0], ad.inputs[1])
    sq = nt.nodes.new("ShaderNodeMath"); sq.operation = "SQRT"; nt.links.new(ad.outputs[0], sq.inputs[0])
    nrm = nt.nodes.new("ShaderNodeVectorMath"); nrm.operation = "LENGTH"; nt.links.new(tc.outputs["Object"], nrm.inputs[0])
    dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"
    nt.links.new(sq.outputs[0], dv.inputs[0]); nt.links.new(nrm.outputs["Value"], dv.inputs[1])
    # back hemisphere -> treat as far (white)
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "LESS_THAN"; fr.inputs[1].default_value = 0.0
    nt.links.new(sep.outputs["Y"], fr.inputs[0])
    inv = nt.nodes.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0
    nt.links.new(fr.outputs[0], inv.inputs[1])
    dd = nt.nodes.new("ShaderNodeMath"); dd.operation = "ADD"
    nt.links.new(dv.outputs[0], dd.inputs[0]); nt.links.new(inv.outputs[0], dd.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.interpolation = "EASE"
    cr.elements[0].position = 0.0; cr.elements[0].color = (0.005, 0.005, 0.006, 1)
    cr.elements[1].position = 0.24; cr.elements[1].color = (0.01, 0.008, 0.008, 1)
    for pos, col in ((0.27, (*iris_col, 1)), (0.43, (*[c * 1.3 for c in iris_col], 1)), (0.49, (*ring_col, 1)),
                     (0.53, (0.85, 0.82, 0.8, 1)), (0.8, (0.93, 0.92, 0.9, 1)), (1.0, (0.86, 0.7, 0.68, 1))):
        e = cr.elements.new(pos); e.color = col
    # radial iris fibres
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90
    mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"; mixc.blend_type = "MULTIPLY"
    mixc.inputs["Factor"].default_value = 0.25
    nt.links.new(dd.outputs[0], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mixc.inputs["A"]); nt.links.new(nz.outputs["Color"], mixc.inputs["B"])
    nt.links.new(mixc.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    return m


def ear(name, coll, mats, center, size, side):
    """Ear: flattened ellipsoid with a concave bowl (concha), raised helix rim and a lobe."""
    def push(u, p):
        rim = smooth(0.55, 0.95, math.sqrt(u.y * u.y + u.z * u.z))
        q = V((p.x, p.y, p.z))
        if u.x * side < 0:   # inner (head-facing) side flattened
            q.x *= 0.35
        else:
            q.x *= 1.0 - 0.75 * (1 - rim) * smooth(-0.2, 0.6, -u.y * 0 + 1)  # concha bowl
            q.x += side * size[0] * 0.25 * rim
        if u.z < -0.55:      # lobe thicker and rounder
            q.x *= 1.2
        return q
    ob = K.ellipsoid(name, center, size, coll, mats=mats, seg=32, rings=20, push=push)
    R = Matrix.Translation(V(center)) @ Matrix.Rotation(math.radians(side * -12), 4, "Z") @ \
        Matrix.Rotation(math.radians(-10), 4, "X") @ Matrix.Translation(-V(center))
    K.transform_obj(ob, R)
    return ob


def nose(name, coll, mats, H, st, kind):
    """Nose: bridge + tip bulb + alae (wings) + nostrils, sculpted from a sphere."""
    big = kind == "teacher"

    def push(u, p):
        q = p.copy()
        # bulb at the tip (front-bottom)
        q += V((0, -0.05, 0)) * gauss(u, unit(0, -1, -0.25), 0.45) * (1.6 if big else 1.0)
        # alae
        for sx in (-1, 1):
            q += V((sx * 0.05, 0.0, -0.01)) * gauss(u, unit(sx * 0.85, -0.3, -0.45), 0.35)
        # nostrils (pushed inward from below)
        for sx in (-1, 1):
            q += V((0, 0.03, 0.04)) * gauss(u, unit(sx * 0.4, -0.35, -0.86), 0.18)
        # columella dip
        q += V((0, 0, 0.012)) * gauss(u, unit(0, -0.4, -0.9), 0.15)
        # bridge: stretch upward at the back-top
        if u.z > 0:
            q.z += 0.1 * u.z * (1.0 if not big else 0.6)
            q.x *= 1 - 0.45 * u.z
            q.y += 0.05 * u.z
        return q
    size = (0.15, 0.13, 0.125) if big else (0.115, 0.13, 0.13)
    c = V((0, -1.03, -0.05 if big else -0.045))
    ob = K.ellipsoid(name, (0, 0, 0), size, coll, mats=mats, seg=40, rings=24, push=lambda u, p: push(u, p))
    K.transform_obj(ob, H @ Matrix.Translation(c))
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 1
    return ob


# ------------------------------------------------------------------ hair strands
def hair_material(name, melanin, redness=0.3, rough=0.35, grey=0.0, tint=(1, 1, 1), color=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED":
            nt.nodes.remove(n)
    out = nt.nodes["Material Output"]
    h = nt.nodes.new("ShaderNodeBsdfHairPrincipled")
    h.parametrization = "MELANIN" if color is None else "COLOR"
    h.parametrization = "MELANIN" if color is None else "COLOR"
    if color is not None:
        h.inputs["Color"].default_value = (*color, 1)
    if color is None:
        h.inputs["Melanin"].default_value = melanin
        h.inputs["Melanin Redness"].default_value = redness
    h.inputs["Roughness"].default_value = rough
    h.inputs["Radial Roughness"].default_value = 0.4
    h.inputs["Coat"].default_value = 0.2
    if "Random Color" in h.inputs:
        h.inputs["Random Color"].default_value = 0.15
    if color is None:
        h.inputs["Tint"].default_value = (*tint, 1)
    if "Random Roughness" in h.inputs:
        h.inputs["Random Roughness"].default_value = 0.2
    nt.links.new(h.outputs[0], out.inputs["Surface"])
    return m


def sample_surface(ob, n, weight_fn, seed=1):
    """Area-weighted random points on mesh faces where weight_fn(co, normal) > 0 (world space)."""
    me = ob.data
    me.calc_loop_triangles()
    tris = []
    for lt in me.loop_triangles:
        a, b, c = (ob.matrix_world @ me.vertices[i].co for i in lt.vertices)
        nrm = (b - a).cross(c - a)
        area = nrm.length * 0.5
        if area <= 0:
            continue
        cen = (a + b + c) / 3
        w = weight_fn(cen, nrm.normalized())
        if w > 0:
            tris.append((a, b, c, nrm.normalized(), area * w))
    if not tris:
        return []
    rng = random.Random(seed)
    cum = np.cumsum([t[4] for t in tris])
    out = []
    for _ in range(n):
        k = int(np.searchsorted(cum, rng.random() * cum[-1]))
        a, b, c, nrm, _w = tris[min(k, len(tris) - 1)]
        r1, r2 = rng.random(), rng.random()
        if r1 + r2 > 1:
            r1, r2 = 1 - r1, 1 - r2
        out.append((a + (b - a) * r1 + (c - a) * r2, nrm))
    return out


def grow_strands(name, coll, mat, roots, length_fn, dir_fn, npts=6, r0=0.00016, r1=0.00004, gravity=0.3, curl=0.0, seed=2):
    rng = random.Random(seed)
    cv = bpy.data.hair_curves.new(name)
    cv.add_curves([npts] * len(roots))
    pos = np.zeros((len(roots) * npts, 3), np.float32)
    rad = np.zeros(len(roots) * npts, np.float32)
    for i, (p, nrm) in enumerate(roots):
        L = length_fn(p) * (0.75 + 0.5 * rng.random())
        d = dir_fn(p, nrm)
        d = (d + V((rng.gauss(0, 0.12), rng.gauss(0, 0.12), rng.gauss(0, 0.12)))).normalized()
        q = p.copy()
        seg = L / (npts - 1)
        for k in range(npts):
            pos[i * npts + k] = q
            t = k / (npts - 1)
            rad[i * npts + k] = r0 + (r1 - r0) * t
            # bend toward gravity and keep the strand close to the surface (combed)
            d = (d + V((0, 0, -gravity * 0.35)) + nrm * (-0.12) + V((rng.gauss(0, curl), rng.gauss(0, curl), rng.gauss(0, curl)))).normalized()
            # never grow into the skin
            if d.dot(nrm) < 0.05:
                d = (d + nrm * (0.05 - d.dot(nrm) + 0.05)).normalized()
            q = q + d * seg
    cv.attributes["position"].data.foreach_set("vector", pos.ravel())
    ra = cv.attributes.get("radius") or cv.attributes.new("radius", "FLOAT", "POINT")
    ra.data.foreach_set("value", rad)
    cv.materials.append(mat)
    ob = bpy.data.objects.new(name, cv)
    coll.objects.link(ob)
    return ob


# ------------------------------------------------------------------ assembly
def build_head(kind, coll, center, radii, mats):
    """center: world head centre; radii: world radii (x, y, z). Returns dict of objects."""
    st = STYLE[kind]
    C, R = V(center), V(radii)
    H = Matrix.Translation(C) @ Matrix.Diagonal((R.x, R.y, R.z, 1.0))      # local unit -> world
    Hs = Matrix.Translation(C) @ Matrix.Scale(R.x, 4)                      # uniform (for round parts)
    out = {}

    # ---- skull / face
    bm = quad_sphere(30)
    for v in bm.verts:
        v.co = face_field(v.co.copy(), st)
    me = bpy.data.meshes.new(f"{kind}_Head")
    bm.to_mesh(me); bm.free()
    head = bpy.data.objects.new(f"{kind.capitalize()}_Head", me); coll.objects.link(head)
    me.materials.append(mats["skin"])
    K.transform_obj(head, H)
    for p in me.polygons:
        p.use_smooth = True
    bvh_full = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
    # mouth opening (hidden under the lips)
    Hi = H.inverted()
    bm = bmesh.new(); bm.from_mesh(me)
    dead = []
    for v in bm.verts:
        l = Hi @ v.co
        if l.y < -0.3 and (l.x / (st["mouth_w"] * 0.92)) ** 2 + ((l.z - st["mouth_z"]) / 0.045) ** 2 < 1:
            dead.append(v)
    bmesh.ops.delete(bm, geom=dead, context="VERTS")
    bm.to_mesh(me); bm.free()
    sub = head.modifiers.new("sub", "SUBSURF"); sub.levels = 1; sub.render_levels = 2
    out["head"] = head

    # ---- eyes
    er = st["eye_r"] * R.x
    for s, g in (("L", 1), ("R", -1)):
        lx = g * st["eye_x"]
        # eyeball centre sits inside the socket
        surf = bvh_full.ray_cast(H @ V((lx, -2.0, st["eye_z"])), V((0, 1, 0)))[0]
        ec = V((C.x + lx * R.x, (surf.y if surf else C.y - R.y * 0.85) + er * 0.62, C.z + st["eye_z"] * R.z))
        eye = K.ellipsoid(f"{kind.capitalize()}_Eye.{s}", (0, 0, 0), (er, er, er), coll,
                          mats=(mats["eye"],), seg=40, rings=24,
                          push=lambda u, p: p + V((0, -0.08, 0)) * max(0.0, -u.y) ** 6 * p.length)  # cornea bulge
        eye.location = ec
        out[f"eye.{s}"] = eye
        tilt = 4 if kind == "teacher" else 6
        out[f"lid_up.{s}"] = eyelid(f"{kind.capitalize()}_LidUpper.{s}", coll, (mats["skin"], mats["lash"]), ec, er,
                                    up=True, edge_deg=30 if kind == "teacher" else 24, coverage=85, tilt=g * tilt * 0)
        out[f"lid_lo.{s}"] = eyelid(f"{kind.capitalize()}_LidLower.{s}", coll, (mats["skin"], mats["skin"]), ec, er,
                                    up=False, edge_deg=-40, coverage=60)
        out[f"eye_c.{s}"] = ec

    # ---- nose, ears
    out["nose"] = nose(f"{kind.capitalize()}_Nose", coll, (mats["skin"],), H, st, kind)
    for s, g in (("L", 1), ("R", -1)):
        ec = V((C.x + g * R.x * 0.97, C.y + R.y * 0.05, C.z + R.z * 0.0))
        out[f"ear.{s}"] = ear(f"{kind.capitalize()}_Ear.{s}", coll, (mats["skin"],), ec,
                              (R.x * 0.14, R.y * 0.25, R.z * 0.33 if kind == "teacher" else R.z * 0.3), g)

    # ---- mouth: lips, interior, teeth, tongue
    out["lip_up"] = lofted_lips(f"{kind.capitalize()}_LipUpper", coll, (mats["lips"],), bvh_full, H, st, upper=True)
    out["lip_lo"] = lofted_lips(f"{kind.capitalize()}_LipLower", coll, (mats["lips"],), bvh_full, H, st, upper=False)
    mi = K.ellipsoid(f"{kind.capitalize()}_MouthInside", (0, 0, 0), (st["mouth_w"] * 1.02, 0.25, 0.16), coll,
                     mats=(mats["mouth"],), seg=32, rings=16, keep=lambda u: u.y > -0.35)
    K.transform_obj(mi, H @ Matrix.Translation(V((0, -0.62, st["mouth_z"] - 0.02))))
    mi.data.flip_normals() if hasattr(mi.data, "flip_normals") else None
    out["mouth_in"] = mi
    out["teeth_up"] = teeth_row(f"{kind.capitalize()}_TeethUpper", coll, (mats["teeth"],), H, st, upper=True)
    out["teeth_lo"] = teeth_row(f"{kind.capitalize()}_TeethLower", coll, (mats["teeth"],), H, st, upper=False)
    tg = K.ellipsoid(f"{kind.capitalize()}_Tongue", (0, 0, 0), (st["mouth_w"] * 0.75, 0.2, 0.05), coll,
                     mats=(mats["tongue"],), seg=24, rings=12)
    K.transform_obj(tg, H @ Matrix.Translation(V((0, -0.6, st["mouth_z"] - 0.07))))
    out["tongue"] = tg
    out["H"] = H
    out["st"] = st
    out["bvh"] = BVHTree.FromObject(head, bpy.context.evaluated_depsgraph_get())
    return out


def local_of(H, p):
    return H.inverted() @ p


# ------------------------------------------------------------------ hair grooming per character
def groom(kind, ho, coll, hmats, density=1.0):
    head, H, st = ho["head"], ho["H"], ho["st"]
    Hi = H.inverted()
    mz, ez, exx = st["mouth_z"], st["eye_z"], st["eye_x"]
    # evaluated (subdivided) copy for accurate roots
    dg = bpy.context.evaluated_depsgraph_get()
    tmp_me = bpy.data.meshes.new_from_object(head.evaluated_get(dg))
    tmp = bpy.data.objects.new("tmp_sample", tmp_me)
    tmp.matrix_world = head.matrix_world
    down = V((0, 0, -1))
    T = kind == "teacher"
    base_only = [True]

    def L(co):
        return Hi @ co

    def in_mouth(l, mx=1.25, mzz=2.2):
        return (l.x / (st["mouth_w"] * mx)) ** 2 + ((l.z - mz) / (0.06 * mzz)) ** 2 < 1

    def beard_w(co, n):
        l = L(co)
        if l.y > (0.30 if T else 0.18) or l.z < -1.02:
            return 0
        ax = abs(l.x)
        zline = (-0.2 if T else -0.24) + (0.3 if T else 0.26) * smooth(0.45, 0.92, ax)
        if l.z > zline:
            return 0
        if in_mouth(l):
            return 0
        if ax < 0.24 and l.z > mz + 0.03:   # under the nose / moustache handled separately
            return 0
        return smooth(0.0, 0.07, zline - l.z) if not base_only[0] else smooth(0.03, 0.12, zline - l.z)

    def moust_w(co, n):
        l = L(co)
        if l.y > -0.55:
            return 0
        if abs(l.x) < (0.38 if T else 0.33) and mz + 0.03 < l.z < mz + (0.26 if T else 0.2):
            return 1 if not base_only[0] else 0.8
        return 0

    def brow_w(co, n):
        l = L(co)
        if l.y > -0.4:
            return 0
        for g in (-1, 1):
            dx = (l.x - g * (exx + 0.01)) / 0.2
            dz = (l.z - (ez + 0.255 - 0.06 * ((l.x * g - exx) / 0.2) ** 2 * 0)) / (0.06 if T else 0.05)
            if dx * dx + dz * dz < 1:
                return 1
        return 0

    def side_w(co, n):
        l = L(co)
        if l.z < -0.62 or (l.y < -0.42 and abs(l.x) < 0.8) or (T and l.y < -0.2 and abs(l.x) < 0.72):
            return 0
        top = (0.36 if T else 0.18) + (0.06 if T else 0.0) * max(0, l.y) - (0.12 if T else 0.0) * max(0, -l.y)
        if l.z > top:
            return 0
        return smooth(0.0, 0.1, top - l.z) if not base_only[0] else smooth(0.05, 0.16, top - l.z)

    # hair base colour under strands: smooth per-vertex mask blended in the skin shader (no stair steps)
    me = head.data
    ca = me.color_attributes.new("hairmask", "FLOAT_COLOR", "POINT")
    for v in me.vertices:
        co = head.matrix_world @ v.co
        w = max(beard_w(co, None), moust_w(co, None), side_w(co, None))
        ca.data[v.index].color = (w, w, w, 1)
    skin = me.materials[0]
    nt = skin.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "hairmask"
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = bsdf.inputs["Base Color"].default_value[:]
    mix.inputs["B"].default_value = hmats["base"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]
    nt.links.new(at.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    base_only[0] = False
    out = {}
    nrm_out = lambda p, n: n
    if T:
        out["beard_w"] = grow_strands("Teacher_BeardWhite", coll, hmats["white"], sample_surface(tmp, int(26000 * density), beard_w, 13),
                                    lambda p: 0.016 + 0.02 * smooth(-0.3, -0.95, L(p).z),
                                    lambda p, n: (n * 0.55 + down * 0.8).normalized(), npts=7, r0=0.0002, gravity=0.35, curl=0.05, seed=21)
        out["beard"] = grow_strands("Teacher_Beard", coll, hmats["beard"], sample_surface(tmp, int(30000 * density), beard_w, 3),
                                    lambda p: 0.016 + 0.02 * smooth(-0.3, -0.95, L(p).z),
                                    lambda p, n: (n * 0.55 + down * 0.8).normalized(), npts=7, r0=0.0002, gravity=0.35, curl=0.05)
        out["moustache"] = grow_strands("Teacher_Moustache", coll, hmats["beard"], sample_surface(tmp, int(9000 * density), moust_w, 4),
                                        lambda p: 0.022,
                                        lambda p, n: (n * 1.1 + V((math.copysign(0.45, L(p).x), 0, -0.55))).normalized(),
                                        npts=7, r0=0.00022, gravity=0.45, curl=0.03)
        out["brows"] = grow_strands("Teacher_Brows", coll, hmats["brow"], sample_surface(tmp, int(3600 * density), brow_w, 5),
                                    lambda p: 0.011,
                                    lambda p, n: (n * 0.45 + V((math.copysign(0.9, L(p).x), 0, 0.3))).normalized(),
                                    npts=5, r0=0.00022, gravity=0.05, curl=0.12)
        out["hair_w"] = grow_strands("Teacher_HairWhite", coll, hmats["white"], sample_surface(tmp, int(12000 * density), side_w, 16),
                                   lambda p: 0.028 + 0.01 * smooth(0.3, -0.4, L(p).z),
                                   lambda p, n: (n * 0.7 + V((0, 0.7, -0.35))).normalized(), npts=7, r0=0.00019,
                                   gravity=0.15, curl=0.12, seed=26)
        out["hair"] = grow_strands("Teacher_Hair", coll, hmats["hair"], sample_surface(tmp, int(18000 * density), side_w, 6),
                                   lambda p: 0.028 + 0.01 * smooth(0.3, -0.4, L(p).z),
                                   lambda p, n: (n * 0.7 + V((0, 0.7, -0.35))).normalized(), npts=7, r0=0.00019,
                                   gravity=0.15, curl=0.12)
    else:
        out["beard"] = grow_strands("Engineer_Beard", coll, hmats["beard"], sample_surface(tmp, int(60000 * density), beard_w, 3),
                                    lambda p: 0.0065 + 0.004 * smooth(-0.5, -0.95, L(p).z),
                                    lambda p, n: (n * 0.6 + down * 0.7).normalized(), npts=4, r0=0.00017, gravity=0.2, curl=0.04)
        out["moustache"] = grow_strands("Engineer_Moustache", coll, hmats["beard"], sample_surface(tmp, int(7000 * density), moust_w, 4),
                                        lambda p: 0.011,
                                        lambda p, n: (n * 1.0 + V((math.copysign(0.4, L(p).x), 0, -0.6))).normalized(),
                                        npts=4, r0=0.00018, gravity=0.2, curl=0.03)
        out["brows"] = grow_strands("Engineer_Brows", coll, hmats["brow"], sample_surface(tmp, int(3200 * density), brow_w, 5),
                                    lambda p: 0.008,
                                    lambda p, n: (n * 0.4 + V((math.copysign(0.9, L(p).x), 0, 0.2))).normalized(),
                                    npts=4, r0=0.0002, gravity=0.05, curl=0.06)
        out["hair"] = grow_strands("Engineer_Hair", coll, hmats["hair"], sample_surface(tmp, int(30000 * density), side_w, 6),
                                   lambda p: 0.011,
                                   lambda p, n: (n * 0.4 + V((0, 0.6, -0.6))).normalized(), npts=4, r0=0.00018,
                                   gravity=0.2, curl=0.05)
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(tmp_me)
    return out


def head_materials(kind):
    T = kind == "teacher"
    skin_col = (0.80, 0.47, 0.32) if T else (0.62, 0.34, 0.20)
    m = {
        "skin": K.mat(f"{kind}_Skin", skin_col, rough=0.45, sss=0.15),
        "lash": K.mat(f"{kind}_Lash", (0.02, 0.015, 0.012), rough=0.6),
        "eye": eye_material(f"{kind}_Eye", (0.18, 0.09, 0.03) if T else (0.09, 0.05, 0.02), (0.04, 0.025, 0.015)),
        "lips": K.mat(f"{kind}_Lips", (0.62, 0.27, 0.23) if T else (0.5, 0.24, 0.17), rough=0.35, sss=0.12),
        "mouth": K.mat(f"{kind}_MouthIn", (0.14, 0.025, 0.03), rough=0.5),
        "teeth": K.mat(f"{kind}_Teeth", (0.92, 0.9, 0.84), rough=0.22, coat=0.4),
        "tongue": K.mat(f"{kind}_Tongue", (0.55, 0.14, 0.15), rough=0.4, sss=0.2),
    }
    if T:
        hm = {"beard": hair_material("Teacher_BeardHair", 0, rough=0.32, color=(0.16, 0.16, 0.165)),
              "white": hair_material("Teacher_BeardWhiteHair", 0, rough=0.3, color=(0.62, 0.62, 0.64)),
              "brow": hair_material("Teacher_BrowHair", 0, rough=0.35, color=(0.2, 0.2, 0.2)),
              "hair": hair_material("Teacher_SideHair", 0, rough=0.33, color=(0.22, 0.22, 0.23)),
              "base": K.mat("Teacher_HairBase", (0.16, 0.155, 0.15), rough=0.8)}
    else:
        hm = {"beard": hair_material("Engineer_BeardHair", 0, rough=0.3, color=(0.012, 0.01, 0.009)),
              "brow": hair_material("Engineer_BrowHair", 0, rough=0.35, color=(0.012, 0.01, 0.009)),
              "hair": hair_material("Engineer_HeadHair", 0, rough=0.3, color=(0.012, 0.01, 0.009)),
              "base": K.mat("Engineer_HairBase", (0.012, 0.009, 0.008), rough=0.8)}
    return m, hm
