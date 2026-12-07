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
              dirt=0.3, streak=0.25, wear=0.0, dirt_h=1.6, bevel=0.02, sheen=0.0):
    """Painted / coated surface in the film's stylised look (revision 3b), matching the approved characters' shading:
    clean colour, soft forms, no photographic grime.
      var    : a very broad, gentle tonal drift across the object (no fine noise);
      grime  : a soft, light sand tint on upward-facing surfaces (dust settled by the wind);
      dirt   : a soft warm gradient rising from the ground (world z 0..dirt_h);
      wear   : painted edge highlights: convex edges are lightened, as an illustrator would paint them (hero assets);
      ao     : soft warm cavity shading in crevices (hero assets);
      bevel  : rounded-edge shading radius in metres (Bevel shader normal): the light rolls over every edge;
      coat / sheen : the same clear-coat and sheen language as the characters' helmet and fabrics.
    streak, nscale and bump_s are accepted for compatibility; streaks and micro-bump are not used in this look."""
    m, N, L = new_mat(name)
    co = coord(N, L)
    base = Vector(base)
    n1 = noise(N, L, co, 0.18, 2, 0.35)
    r = ramp(N, L, n1.outputs["Fac"], [(0.25, base * (1 - var * 1.1)), (0.75, base * (1 + var * 0.35))])
    col = r.outputs[0]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
    soft = noise(N, L, co, 0.45, 2, 0.4)  # one broad, soft mask shared by the dust layers
    if grime:
        up = N.new("ShaderNodeMapRange"); up.inputs["From Min"].default_value = 0.55; up.inputs["From Max"].default_value = 1.0
        up.interpolation_type = "SMOOTHSTEP"; L.new(sep.outputs["Z"], up.inputs["Value"])
        sm = N.new("ShaderNodeMapRange"); sm.inputs["From Min"].default_value = 0.3; sm.inputs["From Max"].default_value = 0.7
        sm.inputs["To Min"].default_value = 0.45; L.new(soft.outputs["Fac"], sm.inputs["Value"])
        dm = N.new("ShaderNodeMath"); dm.operation = "MULTIPLY"; L.new(up.outputs[0], dm.inputs[0]); L.new(sm.outputs[0], dm.inputs[1])
        dm2 = N.new("ShaderNodeMath"); dm2.operation = "MULTIPLY"; dm2.inputs[1].default_value = min(0.55, grime * 0.8); L.new(dm.outputs[0], dm2.inputs[0])
        mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L.new(dm2.outputs[0], mix.inputs["Factor"])
        L.new(col, mix.inputs["A"]); mix.inputs["B"].default_value = (0.86, 0.66, 0.46, 1); col = mix.outputs["Result"]
    if dirt:
        gp = N.new("ShaderNodeNewGeometry")
        sp = N.new("ShaderNodeSeparateXYZ"); L.new(gp.outputs["Position"], sp.inputs[0])
        dz = N.new("ShaderNodeMapRange"); dz.inputs["From Min"].default_value = 0.0; dz.inputs["From Max"].default_value = dirt_h
        dz.inputs["To Min"].default_value = 1.0; dz.inputs["To Max"].default_value = 0.0; dz.interpolation_type = "SMOOTHSTEP"
        L.new(sp.outputs["Z"], dz.inputs["Value"])
        df = N.new("ShaderNodeMath"); df.operation = "MULTIPLY"; df.inputs[1].default_value = dirt * 0.7; L.new(dz.outputs[0], df.inputs[0])
        dmx = N.new("ShaderNodeMix"); dmx.data_type = "RGBA"; L.new(df.outputs[0], dmx.inputs["Factor"])
        L.new(col, dmx.inputs["A"]); dmx.inputs["B"].default_value = (0.74, 0.54, 0.36, 1); col = dmx.outputs["Result"]
    if wear:  # painted edge highlight: inside AO finds convex edges (rays into the solid exit early near an edge)
        aoi = N.new("ShaderNodeAmbientOcclusion"); aoi.inside = True; aoi.only_local = True; aoi.samples = 6
        aoi.inputs["Distance"].default_value = 0.015
        em_ = N.new("ShaderNodeMapRange"); em_.inputs["From Min"].default_value = 0.92; em_.inputs["From Max"].default_value = 0.45
        em_.interpolation_type = "SMOOTHSTEP"; L.new(aoi.outputs["AO"], em_.inputs["Value"])
        ew = N.new("ShaderNodeMath"); ew.operation = "MULTIPLY"; ew.inputs[1].default_value = 0.55 * wear; L.new(em_.outputs[0], ew.inputs[0])
        lite = N.new("ShaderNodeMix"); lite.data_type = "RGBA"; lite.blend_type = "SCREEN"; lite.inputs["Factor"].default_value = 0.45
        L.new(col, lite.inputs["A"]); lite.inputs["B"].default_value = (1.0, 0.93, 0.82, 1)
        wmx = N.new("ShaderNodeMix"); wmx.data_type = "RGBA"; L.new(ew.outputs[0], wmx.inputs["Factor"])
        L.new(col, wmx.inputs["A"]); L.new(lite.outputs["Result"], wmx.inputs["B"]); col = wmx.outputs["Result"]
    b = principled(N, None, rough, metal, 0.5, coat)
    b.inputs["Coat Roughness"].default_value = 0.12
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = 0.4
    if ao:  # soft warm cavity shading (hero close-up materials only)
        aon = N.new("ShaderNodeAmbientOcclusion"); aon.samples = 6; aon.inputs["Distance"].default_value = 0.35
        aor = ramp(N, L, aon.outputs["AO"], [(0.0, (0.55, 0.42, 0.40)), (0.9, (1, 1, 1))])
        mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 0.8
        L.new(col, mul.inputs["A"]); L.new(aor.outputs[0], mul.inputs["B"]); col = mul.outputs["Result"]
    L.new(col, b.inputs["Base Color"])
    if bevel:
        bv = N.new("ShaderNodeBevel"); bv.samples = 4; bv.inputs["Radius"].default_value = bevel
        L.new(bv.outputs["Normal"], b.inputs["Normal"]); L.new(bv.outputs["Normal"], b.inputs["Coat Normal"])
    return finish(m, b.outputs[0])


def mat_emit(name, color, strength):
    m, N, L = new_mat(name)
    e = N.new("ShaderNodeEmission"); e.inputs["Color"].default_value = tuple(color) + (1,); e.inputs["Strength"].default_value = strength
    return finish(m, e.outputs[0])
