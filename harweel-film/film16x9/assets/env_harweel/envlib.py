"""Shared building blocks for the Harweel 3D world: a fast mesh builder, procedural materials and aerial haze.

Everything is procedural (no image textures) so the environment can be rebuilt and edited from these scripts.
Units are metres. World axes: +X = east, +Y = north, +Z = up.
"""
import math
import bpy
import numpy as np
from mathutils import Vector

# ----------------------------------------------------------------------------------------------- mesh builder


class MB:
    """Accumulates many primitives into one mesh (one object = fewer draw calls / BVH nodes)."""

    def __init__(self):
        self.V, self.F, self.M, self.S = [], [], [], []
        self.mats = []

    def _mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def add(self, verts, faces, mat, smooth=False):
        b = len(self.V)
        mi = self._mi(mat)
        self.V.extend(tuple(map(float, v)) for v in verts)
        for f in faces:
            self.F.append([b + i for i in f])
            self.M.append(mi)
            self.S.append(smooth)

    def box(self, c, s, mat, rz=0.0):
        cx, cy, cz = c
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        co, si = math.cos(rz), math.sin(rz)
        vs = []
        for z in (-hz, hz):
            for x, y in ((-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)):
                vs.append((cx + x * co - y * si, cy + x * si + y * co, cz + z))
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        self.add(vs, f, mat)

    def box2(self, lo, hi, mat):
        lo, hi = np.array(lo, float), np.array(hi, float)
        self.box((lo + hi) / 2, hi - lo, mat)

    @staticmethod
    def _frame(axis):
        a = Vector(axis).normalized()
        u = a.cross(Vector((0, 0, 1)) if abs(a.z) < 0.95 else Vector((1, 0, 0))).normalized()
        v = a.cross(u).normalized()
        return a, u, v

    def cyl(self, p0, p1, r, mat, seg=12, caps=True, smooth=True, r1=None):
        p0, p1 = Vector(p0), Vector(p1)
        a, u, v = self._frame(p1 - p0)
        r1 = r if r1 is None else r1
        ring = [(math.cos(2 * math.pi * k / seg), math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        vs = [p0 + r * (c * u + s * v) for c, s in ring] + [p1 + r1 * (c * u + s * v) for c, s in ring]
        f = [(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]
        self.add(vs, f, mat, smooth)
        if caps:
            self.add([p0 + r * (c * u + s * v) for c, s in ring], [tuple(range(seg))[::-1]], mat)
            self.add([p1 + r1 * (c * u + s * v) for c, s in ring], [tuple(range(seg))], mat)

    def sweep(self, pts, r, mat, up=(0, 1, 0), seg=32):
        """Tube along a polyline with a fixed reference axis (no ring twisting between segments)."""
        pts = [Vector(p) for p in pts]
        upv = Vector(up)
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            u = (upv - t * upv.dot(t)).normalized(); v = t.cross(u)
            rings.append([p + r * (math.cos(2 * math.pi * k / seg) * u + math.sin(2 * math.pi * k / seg) * v) for k in range(seg)])
        vs = [q for rg in rings for q in rg]
        f = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(pts) - 1) for k in range(seg)]
        self.add(vs, f, mat, True)

    def beam(self, p0, p1, w, mat):
        """Square steel member between two points (4-sided prism, flat shaded)."""
        p0, p1 = Vector(p0), Vector(p1)
        a, u, v = self._frame(p1 - p0)
        h = w / 2
        cs = [(-h, -h), (h, -h), (h, h), (-h, h)]
        vs = [p0 + x * u + y * v for x, y in cs] + [p1 + x * u + y * v for x, y in cs]
        self.add(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (3, 2, 1, 0), (4, 5, 6, 7)], mat)

    def head(self, c, axis, r, depth, mat, seg=16, rings=5):
        """Ellipsoidal vessel head (dome) on a ring of radius r centred at c, bulging along axis."""
        c = Vector(c)
        a, u, v = self._frame(axis)
        vs, f = [], []
        for i in range(rings):
            t = (math.pi / 2) * i / rings
            rr, d = r * math.cos(t), depth * math.sin(t)
            for k in range(seg):
                ang = 2 * math.pi * k / seg
                vs.append(c + d * a + rr * (math.cos(ang) * u + math.sin(ang) * v))
        vs.append(c + depth * a)
        for i in range(rings - 1):
            for k in range(seg):
                f.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
        top = len(vs) - 1
        for k in range(seg):
            f.append(((rings - 1) * seg + k, (rings - 1) * seg + (k + 1) % seg, top))
        self.add(vs, f, mat, True)

    def torus(self, c, axis, R, r, mat, seg=20, sseg=6):
        c = Vector(c)
        a, u, v = self._frame(axis)
        vs, f = [], []
        for i in range(seg):
            t = 2 * math.pi * i / seg
            d = math.cos(t) * u + math.sin(t) * v
            for j in range(sseg):
                s = 2 * math.pi * j / sseg
                vs.append(c + (R + r * math.cos(s)) * d + r * math.sin(s) * a)
        for i in range(seg):
            for j in range(sseg):
                f.append((i * sseg + j, i * sseg + (j + 1) % sseg, ((i + 1) % seg) * sseg + (j + 1) % sseg, ((i + 1) % seg) * sseg + j))
        self.add(vs, f, mat, True)

    def vessel_v(self, base, r, h, mat, seg=20):
        """Vertical pressure vessel standing on base point: shell + two ellipsoidal heads + skirt."""
        x, y, z = base
        self.cyl((x, y, z), (x, y, z + 0.6 * r), r * 0.98, mat, seg, caps=False)
        self.cyl((x, y, z + 0.6 * r), (x, y, z + 0.6 * r + h), r, mat, seg, caps=False)
        self.head((x, y, z + 0.6 * r + h), (0, 0, 1), r, r * 0.5, mat, seg)

    def vessel_h(self, c, r, L, mat, ax=(1, 0, 0), saddle_mat=None, seg=20):
        c = Vector(c)
        a = Vector(ax).normalized()
        p0, p1 = c - a * L / 2, c + a * L / 2
        self.cyl(p0, p1, r, mat, seg, caps=False)
        self.head(p1, a, r, r * 0.5, mat, seg)
        self.head(p0, -a, r, r * 0.5, mat, seg)
        if saddle_mat:
            for s in (-0.3, 0.3):
                p = c + a * L * s
                self.box((p.x, p.y, p.z - r * 0.75), (0.5 if abs(a.x) > 0.5 else r * 1.6, r * 1.6 if abs(a.x) > 0.5 else 0.5, r * 1.5), saddle_mat)

    def build(self, name, coll, mats):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.V, [], self.F)
        me.polygons.foreach_set("material_index", self.M)
        me.polygons.foreach_set("use_smooth", self.S)
        for m in self.mats:
            me.materials.append(mats[m])
        me.validate(clean_customdata=False)
        ob = bpy.data.objects.new(name, me)
        coll.objects.link(ob)
        return ob


def grid_mesh(name, X, Y, Z, coll, mat, uv=None):
    """Regular height-field mesh from 2D arrays."""
    ny, nx = X.shape
    V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(nx * ny).reshape(ny, nx)
    F = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
    me.update()
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    if uv is not None:
        U, W = uv
        lay = me.uv_layers.new(name="UVMap")
        uvv = np.stack([U.ravel(), W.ravel()], 1)[F.ravel()]
        lay.data.foreach_set("uv", uvv.astype(np.float32).ravel())
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def sines(x, y, waves):
    """Deterministic smooth noise: sum of plane waves [(amp, wavelength, angle, phase)]."""
    out = np.zeros_like(x)
    for amp, wl, ang, ph in waves:
        out += amp * np.sin((x * math.cos(ang) + y * math.sin(ang)) * 2 * math.pi / wl + ph)
    return out


def rand_waves(rng, n, amp, wl0, wl1, decay=1.0):
    ws = []
    for i in range(n):
        wl = wl0 * (wl1 / wl0) ** (i / max(1, n - 1))
        ws.append((amp * (wl / wl0) ** decay, wl, rng.uniform(0, math.pi), rng.uniform(0, 2 * math.pi)))
    return ws


# ----------------------------------------------------------------------------------------------- materials

HAZE = {"color": (1.0, 0.74, 0.52), "strength": 0.55, "dist": 20000.0, "max": 0.85}


def haze_group():
    ng = bpy.data.node_groups.get("AerialHaze")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("AerialHaze", "ShaderNodeTree")
    ng.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    for nm, typ, dv in (("Haze Color", "NodeSocketColor", HAZE["color"] + (1,)), ("Haze Strength", "NodeSocketFloat", HAZE["strength"]),
                        ("Distance", "NodeSocketFloat", HAZE["dist"]), ("Max", "NodeSocketFloat", HAZE["max"])):
        s = ng.interface.new_socket(nm, in_out="INPUT", socket_type=typ)
        s.default_value = dv
    ng.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    cam = N.new("ShaderNodeCameraData")
    div = N.new("ShaderNodeMath"); div.operation = "DIVIDE"
    neg = N.new("ShaderNodeMath"); neg.operation = "MULTIPLY"; neg.inputs[1].default_value = -1
    ex = N.new("ShaderNodeMath"); ex.operation = "EXPONENT"
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
    em = N.new("ShaderNodeEmission")
    mix = N.new("ShaderNodeMixShader")
    L.new(cam.outputs["View Distance"], div.inputs[0]); L.new(gi.outputs["Distance"], div.inputs[1])
    L.new(div.outputs[0], neg.inputs[0]); L.new(neg.outputs[0], ex.inputs[0]); L.new(ex.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], mx.inputs[0]); L.new(gi.outputs["Max"], mx.inputs[1])
    L.new(gi.outputs["Haze Color"], em.inputs["Color"]); L.new(gi.outputs["Haze Strength"], em.inputs["Strength"])
    L.new(mx.outputs[0], mix.inputs[0]); L.new(gi.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], go.inputs[0])
    return ng


SECTION_Y = -134.2  # y of the cinematic cross-section plane used by the Scene 01 -> underground transition


def cut_group():
    """Section cut: when the scene/view-layer property 'cut_on' is 1, every surface south of y = SECTION_Y becomes
    invisible, so the world appears sliced open along that plane (the strata wall stands exactly on it).
    'cut_on' is a keyframable custom property on the scene; it defaults to 0 (no cut) in every other scene."""
    ng = bpy.data.node_groups.get("SectionCut")
    if ng:
        return ng
    ng = bpy.data.node_groups.new("SectionCut", "ShaderNodeTree")
    ng.interface.new_socket("Shader", in_out="INPUT", socket_type="NodeSocketShader")
    ng.interface.new_socket("Shader", in_out="OUTPUT", socket_type="NodeSocketShader")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    at = N.new("ShaderNodeAttribute"); at.attribute_type = "VIEW_LAYER"; at.attribute_name = "cut_on"
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Position"], sep.inputs[0])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = SECTION_Y; L.new(sep.outputs["Y"], lt.inputs[0])
    mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(lt.outputs[0], mm.inputs[0]); L.new(at.outputs["Fac"], mm.inputs[1])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader"); L.new(mm.outputs[0], mix.inputs[0]); L.new(gi.outputs[0], mix.inputs[1]); L.new(tr.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], go.inputs[0])
    return ng


def finish(mat, shader_out, cut=True):
    """Route shader through the shared AerialHaze group (and the section-cut mask) into the material output."""
    nt = mat.node_tree
    out = nt.nodes.get("Material Output") or nt.nodes.new("ShaderNodeOutputMaterial")
    g = nt.nodes.new("ShaderNodeGroup"); g.node_tree = haze_group()
    nt.links.new(shader_out, g.inputs[0])
    last = g.outputs[0]
    if cut:
        c = nt.nodes.new("ShaderNodeGroup"); c.node_tree = cut_group()
        nt.links.new(last, c.inputs[0]); last = c.outputs[0]
    nt.links.new(last, out.inputs["Surface"])
    return mat


def new_mat(name):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.bl_idname != "ShaderNodeOutputMaterial":
            nt.nodes.remove(n)
    return m, nt.nodes, nt.links


def coord(N, L, kind="Object", scale=1.0):
    tc = N.new("ShaderNodeTexCoord")
    if scale == 1.0:
        return tc.outputs[kind]
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs[kind], mp.inputs[0])
    return mp.outputs[0]


def noise(N, L, vec, scale, detail=4.0, rough=0.55, dim="3D"):
    n = N.new("ShaderNodeTexNoise"); n.noise_dimensions = dim
    n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    if vec is not None:
        L.new(vec, n.inputs["Vector"])
    return n


def ramp(N, L, fac, stops):
    r = N.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    el[0].position, el[0].color = stops[0][0], tuple(stops[0][1]) + (1,)
    el[1].position, el[1].color = stops[-1][0], tuple(stops[-1][1]) + (1,)
    for p, c in stops[1:-1]:
        e = el.new(p); e.color = tuple(c) + (1,)
    L.new(fac, r.inputs[0])
    return r


def principled(N, base=None, rough=0.5, metal=0.0, spec=0.5, coat=0.0):
    b = N.new("ShaderNodeBsdfPrincipled")
    if base is not None:
        b.inputs["Base Color"].default_value = tuple(base) + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Coat Weight"].default_value = coat
    return b


def bump(N, L, height, strength, dist=0.1, normal=None):
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist
    L.new(height, bp.inputs["Height"])
    if normal is not None:
        L.new(normal, bp.inputs["Normal"])
    return bp.outputs["Normal"]


def mat_paint(name, base, rough=0.45, metal=0.0, var=0.08, grime=0.25, nscale=0.6, bump_s=0.05, coat=0.0, ao=False,
              dirt=0.3, streak=0.25, wear=0.0, dirt_h=1.6):
    """Painted / coated industrial surface: subtle colour variation, dust settling on upward faces, grime low down.
    dirt: sand-coloured dust band rising from the ground (world z 0..dirt_h); streak: faint vertical run-down streaks on
    side faces; wear: chipped paint on sharp convex edges showing bare steel (inside ambient occlusion finds the edges)."""
    m, N, L = new_mat(name)
    co = coord(N, L)
    n1 = noise(N, L, co, nscale, 6, 0.6)
    n2 = noise(N, L, co, 7.0, 3, 0.5)
    base = Vector(base)
    dark = base * (1 - var * 2.5)
    r = ramp(N, L, n1.outputs["Fac"], [(0.3, dark), (0.7, base)])
    # dust: upward-facing + noise mask, sand coloured
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
    up = N.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = 0.4; up.inputs["From Max"].default_value = 1.0
    L.new(sep.outputs["Z"], up.inputs["Value"])
    dm = N.new("ShaderNodeMath"); dm.operation = "MULTIPLY"; L.new(up.outputs[0], dm.inputs[0]); L.new(n2.outputs["Fac"], dm.inputs[1])
    dm2 = N.new("ShaderNodeMath"); dm2.operation = "MULTIPLY"; dm2.inputs[1].default_value = grime * 1.6; dm2.use_clamp = True
    L.new(dm.outputs[0], dm2.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"
    L.new(dm2.outputs[0], mix.inputs["Factor"]); L.new(r.outputs[0], mix.inputs["A"]); mix.inputs["B"].default_value = (0.66, 0.5, 0.35, 1)
    col = mix.outputs["Result"]
    # ground dust band + vertical streaks (weathering in the desert wind)
    if dirt or streak:
        gp = N.new("ShaderNodeNewGeometry")
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(gp.outputs["Position"], sp.inputs[0])
        if dirt:
            dz = N.new("ShaderNodeMapRange"); dz.inputs["From Min"].default_value = 0.0; dz.inputs["From Max"].default_value = dirt_h
            dz.inputs["To Min"].default_value = 1.0; dz.inputs["To Max"].default_value = 0.0; dz.interpolation_type = "SMOOTHSTEP"
            L.new(sp.outputs["Z"], dz.inputs["Value"])
            dn = noise(N, L, co, 3.0, 4, 0.6)
            dnm = N.new("ShaderNodeMapRange"); dnm.inputs["From Min"].default_value = 0.3; dnm.inputs["From Max"].default_value = 0.7
            dnm.inputs["To Min"].default_value = 0.45; dnm.inputs["To Max"].default_value = 1.0; L.new(dn.outputs["Fac"], dnm.inputs["Value"])
            df = N.new("ShaderNodeMath"); df.operation = "MULTIPLY"; L.new(dz.outputs[0], df.inputs[0]); L.new(dnm.outputs[0], df.inputs[1])
            df2 = N.new("ShaderNodeMath"); df2.operation = "MULTIPLY"; df2.inputs[1].default_value = dirt; L.new(df.outputs[0], df2.inputs[0])
            dmx = N.new("ShaderNodeMix"); dmx.data_type = "RGBA"; L.new(df2.outputs[0], dmx.inputs["Factor"])
            L.new(col, dmx.inputs["A"]); dmx.inputs["B"].default_value = (0.56, 0.42, 0.29, 1); col = dmx.outputs["Result"]
        if streak:
            mpz = N.new("ShaderNodeMapping"); mpz.inputs["Scale"].default_value = (5.0, 5.0, 0.35); L.new(co, mpz.inputs[0])
            sn = noise(N, L, mpz.outputs[0], 1.0, 3, 0.5)
            sr = N.new("ShaderNodeMapRange"); sr.inputs["From Min"].default_value = 0.55; sr.inputs["From Max"].default_value = 0.75
            L.new(sn.outputs["Fac"], sr.inputs["Value"])
            sd = N.new("ShaderNodeMath"); sd.operation = "ABSOLUTE"; L.new(sep.outputs["Z"], sd.inputs[0])
            side = N.new("ShaderNodeMath"); side.operation = "SUBTRACT"; side.inputs[0].default_value = 1.0; L.new(sd.outputs[0], side.inputs[1])
            sf = N.new("ShaderNodeMath"); sf.operation = "MULTIPLY"; L.new(sr.outputs[0], sf.inputs[0]); L.new(side.outputs[0], sf.inputs[1])
            sf2 = N.new("ShaderNodeMath"); sf2.operation = "MULTIPLY"; sf2.inputs[1].default_value = streak * 0.6; L.new(sf.outputs[0], sf2.inputs[0])
            smx = N.new("ShaderNodeMix"); smx.data_type = "RGBA"; smx.blend_type = "MULTIPLY"; L.new(sf2.outputs[0], smx.inputs["Factor"])
            L.new(col, smx.inputs["A"]); smx.inputs["B"].default_value = (0.55, 0.47, 0.40, 1); col = smx.outputs["Result"]
    b = principled(N, None, rough, metal, 0.5, coat)
    if wear:  # chipped paint on convex edges (inside-AO: rays into the solid exit early near an edge): bare steel shows through
        aoi = N.new("ShaderNodeAmbientOcclusion"); aoi.inside = True; aoi.only_local = True; aoi.samples = 8
        aoi.inputs["Distance"].default_value = 0.012
        em_ = N.new("ShaderNodeMapRange"); em_.inputs["From Min"].default_value = 0.95; em_.inputs["From Max"].default_value = 0.55
        L.new(aoi.outputs["AO"], em_.inputs["Value"])
        wn_ = noise(N, L, co, 38.0, 4, 0.7)
        wm = N.new("ShaderNodeMath"); wm.operation = "MULTIPLY"; L.new(em_.outputs[0], wm.inputs[0]); L.new(wn_.outputs["Fac"], wm.inputs[1])
        wr = N.new("ShaderNodeMapRange"); wr.inputs["From Min"].default_value = 0.38 - 0.1 * wear; wr.inputs["From Max"].default_value = 0.46 - 0.1 * wear
        L.new(wm.outputs[0], wr.inputs["Value"])
        wmx = N.new("ShaderNodeMix"); wmx.data_type = "RGBA"; L.new(wr.outputs[0], wmx.inputs["Factor"])
        L.new(col, wmx.inputs["A"]); wmx.inputs["B"].default_value = (0.36, 0.33, 0.30, 1); col = wmx.outputs["Result"]
        wmet = N.new("ShaderNodeMapRange"); wmet.inputs["To Min"].default_value = metal; wmet.inputs["To Max"].default_value = 0.85
        L.new(wr.outputs[0], wmet.inputs["Value"]); L.new(wmet.outputs[0], b.inputs["Metallic"])
    if ao:  # crevice grime (costly: only for close-up hero materials)
        aon = N.new("ShaderNodeAmbientOcclusion"); aon.samples = 6; aon.inputs["Distance"].default_value = 0.5
        aor = ramp(N, L, aon.outputs["AO"], [(0.0, (0.35, 0.3, 0.26)), (0.85, (1, 1, 1))])
        mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = grime * 2.4
        L.new(col, mul.inputs["A"]); L.new(aor.outputs[0], mul.inputs["B"])
        L.new(mul.outputs["Result"], b.inputs["Base Color"])
    else:
        L.new(col, b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = rough; rr.inputs["To Max"].default_value = min(1, rough + 0.35)
    L.new(dm2.outputs[0], rr.inputs["Value"]); L.new(rr.outputs[0], b.inputs["Roughness"])
    if bump_s:
        n3 = noise(N, L, co, 60.0, 2, 0.5)
        nb = bump(N, L, n2.outputs["Fac"], bump_s, 0.02)
        L.new(bump(N, L, n3.outputs["Fac"], 0.06, 0.002, normal=nb), b.inputs["Normal"])
    return finish(m, b.outputs[0])


def mat_emit(name, color, strength):
    m, N, L = new_mat(name)
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = tuple(color) + (1,); e.inputs["Strength"].default_value = strength
    return finish(m, e.outputs[0])
