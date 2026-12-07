"""SCENE 02 - THE HISTORY OF HARWEEL: the timeline assets (pre-production / visual development build).

Everything here is real Blender geometry, materials, lights and analytic Geometry Nodes effects, built on top of the
Scene 01 production scene (sc01.blend), so the frames come from the production world, cameras and render settings.

The design (SC02_PREPRODUCTION.md):
  * The glowing section line of Scene 01 becomes the TIME SEAM: a filament of light in a shallow sand furrow that runs
    east, towards the sunrise. Distance along it is proportional to time (8 m per year); the geography is illustrative.
  * The pulse that ends Scene 01 runs on and stops at 1997. Light floods into the sand and a TIME RING sweeps outward:
    everything it passes returns to 1997 (the plant, the roads and the cut in the earth are gone; empty desert).
    Built as two view layers (Present / Y1997) mixed in the compositor by the ring radius.
  * 1997 (discovery, oil hidden in an unusual way): the year RISES OUT OF THE SAND it was hidden under. Sand-cast
    numerals with light leaking through hairline cracks; sand pours off them; light pools around the base.
  * 2004 (first oil, Zalzala, one of the fields of the Harweel cluster): the four field outlines of the cluster draw
    themselves in light on the sand (illustrative shapes and positions); Zalzala fills with amber; a bead of amber light
    rises from it; the year forms as a glass shell that FILLS WITH OIL from the bottom; the seam beyond turns amber.
  * 2014, 2019, 2024 wait further along the seam, set into the sand and unlit (they awaken in Scenes 06, 07 and 08).
  * The ending: the sand at the 1997 point drains into a funnel, like an hourglass, opening onto the layers below:
    the camera follows it down into Scene 03.
All animation is driven by keyframed scene properties (read by shaders as VIEW_LAYER attributes and by Geometry Nodes
through drivers), so any frame renders on its own.
"""
import math, os, sys
import bpy, bmesh
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "assets", "env_harweel"))
sys.path.insert(0, os.path.join(HERE, "..", "sc01_desert_reveal"))
import envlib as E      # noqa: E402  (shared material helpers: haze, noise, ramps)
import sc01_fx          # noqa: E402  (G: analytic Geometry Nodes helper)

FPS = 24.0
SY = E.SECTION_Y
FONT_YEAR = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
FONT_LABEL = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
PER_YEAR = 8.0                      # metres of seam per year: the spacing of the milestones is proportional to time
X97 = -80.0
XY = {y: X97 + (y - 1997) * PER_YEAR for y in (1997, 2004, 2014, 2019, 2024)}
YAW = math.radians(-32.0)           # 1997 faces south-west, towards the camera's path along the seam
YAWS = {1997: 18.0, 2004: -40.0, 2014: -56.0, 2019: -58.0, 2024: -60.0}   # 1997 faces south: the low sun (azimuth
#                                     15 deg, elevation 8 deg) rakes across its face and shows the cast sand   # later years turn towards the west, where
#                                     the camera looks at them from (along the seam, towards the sunrise)
Y_OFF = 6.0                         # the years stand 6 m north of the seam
H_YEAR = 3.2                        # numeral height (m)

AMBER = (1.0, 0.50, 0.11)
WARM = (1.0, 0.80, 0.50)


# ------------------------------------------------------------------------------------------------ small shader helpers
class SN:
    def __init__(self, mat):
        self.m = mat; self.N = mat.node_tree.nodes; self.L = mat.node_tree.links

    def n(self, t, **kw):
        n = self.N.new(t)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def _set(self, sock, v):
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, tuple):
            sock.default_value = v
        else:
            self.L.new(v, sock)

    def op(self, o, a, b=None, c=None):
        n = self.n("ShaderNodeMath", operation=o)
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self._set(n.inputs[i], v)
        return n.outputs[0]

    def mr(self, v, a, b, c=0.0, d=1.0, smooth=True):
        n = self.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        for k, x in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            self._set(n.inputs[k], x)
        self._set(n.inputs["Value"], v)
        return n.outputs[0]

    def attr(self, name, kind="VIEW_LAYER"):
        return self.n("ShaderNodeAttribute", attribute_type=kind, attribute_name=name).outputs["Fac"]

    def xyz(self, kind="Object"):
        tc = self.n("ShaderNodeTexCoord"); s = self.n("ShaderNodeSeparateXYZ")
        self.L.new(tc.outputs[kind], s.inputs[0])
        return tc.outputs[kind], s.outputs["X"], s.outputs["Y"], s.outputs["Z"]

    def world(self):
        g = self.n("ShaderNodeNewGeometry"); s = self.n("ShaderNodeSeparateXYZ")
        self.L.new(g.outputs["Position"], s.inputs[0])
        return g.outputs["Position"], s.outputs["X"], s.outputs["Y"], s.outputs["Z"]

    def mix(self, f, a, b):
        n = self.n("ShaderNodeMix", data_type="RGBA")
        self._set(n.inputs["Factor"], f); self._set(n.inputs["A"], a if not isinstance(a, tuple) else a + (1,) if len(a) == 3 else a)
        self._set(n.inputs["B"], b if not isinstance(b, tuple) else b + (1,) if len(b) == 3 else b)
        return n.outputs["Result"]

    def scale_col(self, col, f):
        n = self.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); n.inputs["Factor"].default_value = 1.0
        self._set(n.inputs["A"], col if not isinstance(col, tuple) else col + (1,))
        c = self.n("ShaderNodeCombineColor"); self._set(c.inputs[0], f); self._set(c.inputs[1], f); self._set(c.inputs[2], f)
        self.L.new(c.outputs[0], n.inputs["B"])
        return n.outputs["Result"]


def new_mat(name):
    m, N, L = E.new_mat(name)
    return m, SN(m)


def out(m, s, shader, haze=True):
    """Route through the shared AerialHaze group (no section cut: the 1997 world is whole)."""
    if haze:
        E.finish(m, shader, cut=False)
    else:
        s.L.new(shader, m.node_tree.nodes["Material Output"].inputs["Surface"])
    return m


def keys(scene, prop, pairs, interp="BEZIER"):
    from bpy_extras import anim_utils
    for f, v in pairs:
        scene[prop] = float(v); scene.keyframe_insert(f'["{prop}"]', frame=f)
    ad = scene.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        if fc.data_path == f'["{prop}"]':
            for kp in fc.keyframe_points:
                kp.interpolation = interp
                if interp == "BEZIER":
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()


def drive(target, path, scene, prop, expr="v", index=-1):
    """Driver: target.path = expr(scene[prop]). Expressions stay 'simple' (no Python needed at render time)."""
    fc = target.driver_add(path, index) if index >= 0 else target.driver_add(path)
    d = fc.driver; d.type = "SCRIPTED"; d.expression = expr
    v = d.variables.new(); v.name = "v"; v.type = "SINGLE_PROP"
    v.targets[0].id_type = "SCENE"; v.targets[0].id = scene; v.targets[0].data_path = f'["{prop}"]'
    return fc


def gn_input(g, name):
    s = g.ng.interface.new_socket(name, in_out="INPUT", socket_type="NodeSocketFloat")
    return g.gi.outputs[name], s.identifier


def gn_object(name, ng, coll, drivers=(), scene=None, shadow=False):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    md = ob.modifiers.new("GN", "NODES"); md.node_group = ng
    for ident, prop, expr in drivers:
        drive(ob, f'modifiers["GN"].properties.inputs.{ident}.value', scene, prop, expr)   # Blender 5.x input path
    ob.visible_shadow = shadow
    return ob


# ------------------------------------------------------------------------------------------------ the 1997 ground
def ground_1997(scene, coll):
    """Local twins of the linked desert terrain for the 1997 view layer. They reuse the linked meshes (no copy of the
    environment asset); only their sand material is a local copy, with (1) the plant's compacted gravel pad switched
    off (there is no plant in 1997), (2) the glowing front of the time ring, (3) the hole of the hourglass funnel."""
    src = bpy.data.materials["Ground_DesertGravel"]
    m = src.copy(); m.name = "Ground_DesertGravel_1997"
    s = SN(m)
    for n in s.N:     # the pad mask: two edge ramps (|x| < 285, |y| < 185) multiplied; set both to 0 -> no pad
        if n.bl_idname == "ShaderNodeMapRange" and abs(n.inputs["From Min"].default_value - 285) < 1e-3 or \
                n.bl_idname == "ShaderNodeMapRange" and abs(n.inputs["From Min"].default_value - 185) < 1e-3:
            n.inputs["To Min"].default_value = 0.0
    outn = m.node_tree.nodes["Material Output"]
    prev = outn.inputs["Surface"].links[0].from_socket
    _, wx, wy, wz = s.world()
    # (2) time ring: a warm band of light on the sand at radius ring_r around the 1997 point (it is the visible front of
    # the wave that turns the present back into 1997)
    dx = s.op("SUBTRACT", wx, X97); dy = s.op("SUBTRACT", wy, SY)
    d = s.op("SQRT", s.op("ADD", s.op("MULTIPLY", dx, dx), s.op("MULTIPLY", dy, dy)))
    R = s.attr("ring_r"); rg = s.attr("ring_glow")
    band = s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", s.op("SUBTRACT", d, R), 1.3), 2.0), -1.0))
    trail = s.op("MULTIPLY", s.op("LESS_THAN", d, R), s.op("EXPONENT", s.op("DIVIDE", s.op("SUBTRACT", d, R), 12.0)))
    ring = s.op("MULTIPLY", s.op("ADD", band, s.op("MULTIPLY", trail, 0.06)), rg)
    em = s.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.64, 0.30, 1)
    s.L.new(s.op("MULTIPLY", ring, 2.6), em.inputs["Strength"])
    add = s.n("ShaderNodeAddShader"); s.L.new(prev, add.inputs[0]); s.L.new(em.outputs[0], add.inputs[1])
    # a soft pool of light around the 1997 point while the year rises (light leaking up through the sand)
    dyy = s.op("SUBTRACT", wy, SY + Y_OFF * 0.55)
    dp = s.op("SQRT", s.op("ADD", s.op("MULTIPLY", dx, dx), s.op("MULTIPLY", s.op("MULTIPLY", dyy, dyy), 3.0)))
    pool = s.op("MULTIPLY", s.op("EXPONENT", s.op("MULTIPLY", s.op("DIVIDE", dp, 3.2), -1.0)), s.attr("y97_pool"))
    em2 = s.n("ShaderNodeEmission"); em2.inputs["Color"].default_value = (1.0, 0.66, 0.32, 1)
    s.L.new(s.op("MULTIPLY", pool, 2.2), em2.inputs["Strength"])
    add2 = s.n("ShaderNodeAddShader"); s.L.new(add.outputs[0], add2.inputs[0]); s.L.new(em2.outputs[0], add2.inputs[1])
    # (3) the hourglass funnel opens at the 1997 point: the sand is cut away inside funnel_r
    fx_ = s.op("SUBTRACT", wx, X97); fy_ = s.op("SUBTRACT", wy, SY)
    fd = s.op("SQRT", s.op("ADD", s.op("MULTIPLY", fx_, fx_), s.op("MULTIPLY", fy_, fy_)))
    hole = s.op("LESS_THAN", fd, s.op("MULTIPLY", s.attr("funnel_r"), 0.985))
    tr = s.n("ShaderNodeBsdfTransparent")
    mx = s.n("ShaderNodeMixShader"); s.L.new(hole, mx.inputs[0]); s.L.new(add2.outputs[0], mx.inputs[1]); s.L.new(tr.outputs[0], mx.inputs[2])
    s.L.new(mx.outputs[0], outn.inputs["Surface"])
    obs = []
    for name in ("Terrain_DesertPlain", "Terrain_DuneField"):
        so = bpy.data.objects.get(name)
        if not so:
            continue
        ob = bpy.data.objects.new(name + "_1997", so.data); coll.objects.link(ob)
        ob.matrix_world = so.matrix_world
        for slot in ob.material_slots:
            mat = slot.material
            slot.link = "OBJECT"
            slot.material = m if (mat and mat.name == "Ground_DesertGravel") else mat
        obs.append(ob)
    sc = bpy.data.collections.get("TERRAIN_Scatter")   # natural pebbles and shrubs stay (they belong to any year)
    if sc:
        coll.children.link(sc)
    return m, obs


# ------------------------------------------------------------------------------------------------ the time seam
def seam(scene, coll, ground_mat, height):
    """A filament of light in a shallow furrow of sand, following the ground, from far west to the eastern dunes.
    Material: steady glow; brighter 'past' (west of now_x) than 'future'; a travelling pulse (pulse_x / pulse_amt, as in
    Scene 01); east of the 2004 milestone it turns amber once oil flows (amber_amt)."""
    xs = [x * 1.0 for x in range(-600, 701)]
    # furrow profile across the seam: (dy, dz) - two low berms of pushed-aside sand, the filament in the trough
    prof = [(-0.62, -0.004), (-0.40, 0.018), (-0.22, 0.034), (-0.11, 0.022), (-0.05, 0.006),
            (0.05, 0.006), (0.11, 0.022), (0.22, 0.034), (0.40, 0.018), (0.62, -0.004)]
    me = bpy.data.meshes.new("TL_SeamFurrow"); bm = bmesh.new()
    rows = []
    for x in xs:
        h = height(x)
        rows.append([bm.verts.new((x, SY + dy, h + dz)) for dy, dz in prof])
    for i in range(len(rows) - 1):
        for j in range(len(prof) - 1):
            bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]))
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(ground_mat)
    fur = bpy.data.objects.new("TL_SeamFurrow", me); coll.objects.link(fur)
    # the filament: a thin rounded tube in the trough
    cu = bpy.data.curves.new("TL_SeamCore", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.022; cu.bevel_resolution = 2
    sp = cu.splines.new("POLY"); sp.points.add(len(xs) - 1)
    for p, x in zip(sp.points, xs):
        p.co = (x, SY, height(x) + 0.03, 1.0)
    m, s = new_mat("TL_SeamGlow")
    _, wx, _, _ = s.world()
    nowx = s.attr("now_x"); past = s.mr(wx, s.op("ADD", nowx, 1.5), s.op("SUBTRACT", nowx, 1.5))  # 1 west of now
    base = s.op("MULTIPLY", s.op("ADD", 0.16, s.op("MULTIPLY", past, 0.84)), s.attr("seam_on"))
    d = s.op("SUBTRACT", wx, s.attr("pulse_x"))
    head = s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", d, 1.8), 2.0), -1.0))
    tail = s.op("MULTIPLY", s.op("LESS_THAN", d, 0.0), s.op("EXPONENT", s.op("DIVIDE", d, 14.0)))
    pulse = s.op("MULTIPLY", s.op("ADD", head, s.op("MULTIPLY", tail, 0.3)), s.attr("pulse_amt"))
    amb = s.op("MULTIPLY", s.mr(wx, XY[2004] - 1.0, XY[2004] + 3.0), s.attr("amber_amt"))   # oil flows east of 2004
    col = s.mix(amb, (1.0, 0.74, 0.44), (1.0, 0.52, 0.12))
    col = s.mix(s.op("MINIMUM", head, 1.0), col, (1.0, 0.96, 0.88))
    em = s.n("ShaderNodeEmission"); s.L.new(col, em.inputs["Color"])
    s.L.new(s.op("ADD", s.op("MULTIPLY", base, s.op("ADD", 7.0, s.op("MULTIPLY", amb, 3.0))), s.op("MULTIPLY", pulse, 1600.0)), em.inputs["Strength"])
    # the filament breaks where the hourglass funnel opens (end of the scene)
    _, _, wy, _ = s.world()
    fx_ = s.op("SUBTRACT", wx, X97); fy_ = s.op("SUBTRACT", wy, SY)
    hole = s.op("LESS_THAN", s.op("SQRT", s.op("ADD", s.op("MULTIPLY", fx_, fx_), s.op("MULTIPLY", fy_, fy_))), s.attr("funnel_r"))
    tr = s.n("ShaderNodeBsdfTransparent"); mx = s.n("ShaderNodeMixShader")
    s.L.new(hole, mx.inputs[0]); s.L.new(em.outputs[0], mx.inputs[1]); s.L.new(tr.outputs[0], mx.inputs[2])
    out(m, s, mx.outputs[0], haze=True)
    cu.materials.append(m)
    core = bpy.data.objects.new("TL_SeamCore", cu); coll.objects.link(core)
    core.visible_shadow = False
    return fur, core


# ------------------------------------------------------------------------------------------------ typography
def year_object(text, name, coll, mat, size=H_YEAR / 0.727, extrude=0.26, bevel=0.035, voxel=0.03, disp=0.0):
    """Extruded 3D year (Inter Display SemiBold, the film's typeface family), converted to a closed mesh, remeshed so it
    reads as one solid cast object, optionally roughened (sand-cast). Origin at the baseline centre; stands upright,
    facing local -Y. size: em size so that the cap/figure height is ~H_YEAR (figures are ~0.727 em in Inter)."""
    cu = bpy.data.curves.new(name + "_txt", "FONT"); cu.body = text
    cu.font = bpy.data.fonts.load(FONT_YEAR, check_existing=True)
    cu.size = size; cu.extrude = extrude; cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.resolution_u = 24
    cu.align_x = "CENTER"; cu.space_character = 1.02
    tmp = bpy.data.objects.new(name + "_txt", cu); coll.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp); bpy.data.curves.remove(cu)
    me.name = name
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    rm = ob.modifiers.new("Remesh", "REMESH"); rm.mode = "VOXEL"; rm.voxel_size = voxel; rm.adaptivity = 0.0; rm.use_smooth_shade = True
    if disp > 0:
        tx = bpy.data.textures.new(name + "_grain", "CLOUDS"); tx.noise_scale = 0.18; tx.noise_depth = 2
        dm = ob.modifiers.new("Cast", "DISPLACE"); dm.texture = tx; dm.strength = disp; dm.mid_level = 0.5; dm.texture_coords = "LOCAL"
    me.materials.append(mat)
    ob.rotation_euler = (math.radians(90), 0.0, YAW)
    return ob


def place(ob, year, z=0.0, tilt=(0.0, 0.0)):
    ob.location = (XY[year], SY + Y_OFF, z)
    ob.rotation_euler = (math.radians(90 + tilt[0]), math.radians(tilt[1]), math.radians(YAWS[year]))


def mat_sandcast():
    """1997: compacted desert sand, cast into the year; warm light leaks through hairline cracks (y97_glow)."""
    m, s = new_mat("TL_Year1997_SandCast")
    co, x, y, z = s.xyz("Object")
    mac = E.noise(s.N, s.L, co, 0.9, 4, 0.6)
    gr = s.n("ShaderNodeTexVoronoi"); gr.inputs["Scale"].default_value = 70.0; s.L.new(co, gr.inputs["Vector"])
    base = E.ramp(s.N, s.L, mac.outputs["Fac"], [(0.3, (0.58, 0.33, 0.17)), (0.55, (0.74, 0.47, 0.26)), (0.8, (0.86, 0.62, 0.38))])
    # cracks: thin voronoi cell edges, only in patches
    warp = E.noise(s.N, s.L, co, 1.3, 3, 0.6)
    wco = s.n("ShaderNodeMix", data_type="VECTOR"); wco.inputs["Factor"].default_value = 0.35
    s.L.new(co, wco.inputs["A"]); s.L.new(warp.outputs["Color"], wco.inputs["B"])
    cv = s.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); cv.inputs["Scale"].default_value = 2.4
    s.L.new(wco.outputs["Result"], cv.inputs["Vector"])
    patch = E.noise(s.N, s.L, co, 0.55, 2, 0.5)
    crack = s.op("MULTIPLY", s.mr(cv.outputs["Distance"], 0.014, 0.0), s.mr(patch.outputs["Fac"], 0.52, 0.64))
    glow = s.attr("y97_glow")
    b = E.principled(s.N, None, 0.92, 0.0, 0.3)
    b.inputs["Sheen Weight"].default_value = 0.4; b.inputs["Sheen Tint"].default_value = (1.0, 0.8, 0.6, 1)
    s.L.new(s.mix(s.op("MULTIPLY", crack, 0.85), base.outputs[0], (0.35, 0.18, 0.08)), b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1.0, 0.50, 0.16, 1)
    # cracks glow; a faint warm light also rises from the base while the year is still coming out of the sand
    lowglow = s.op("MULTIPLY", s.mr(z, 0.9, 0.0), 0.35)
    s.L.new(s.op("MULTIPLY", s.op("ADD", s.op("MULTIPLY", crack, 7.0), lowglow), glow), b.inputs["Emission Strength"])
    nb = E.bump(s.N, s.L, gr.outputs["Distance"], 0.25, 0.004)
    nb = E.bump(s.N, s.L, s.op("MULTIPLY", crack, -1.0), 0.6, 0.01, normal=nb)
    s.L.new(nb, b.inputs["Normal"])
    return out(m, s, b.outputs[0])


def mat_oilglass():
    """2004: a glass shell (y04_shell) that fills with amber oil from the bottom (y04_fill = 0..1 of the height), with a
    bright meniscus at the oil surface."""
    m, s = new_mat("TL_Year2004_OilGlass")
    co, x, y, z = s.xyz("Object")
    # object z is the figure height direction (local Y of the text, rotated upright): use local Y before rotation
    hgt = y
    lvl = s.op("MULTIPLY", s.attr("y04_fill"), H_YEAR * 1.02)
    filled = s.mr(hgt, s.op("ADD", lvl, 0.025), s.op("SUBTRACT", lvl, 0.025))
    menis = s.op("MULTIPLY", s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", s.op("SUBTRACT", hgt, lvl), 0.035), 2.0), -1.0)),
                 s.op("MULTIPLY", s.op("GREATER_THAN", lvl, 0.02), s.op("LESS_THAN", lvl, H_YEAR * 0.99)))
    swirl = E.noise(s.N, s.L, co, 2.2, 3, 0.55)
    oilc = s.mix(s.mr(swirl.outputs["Fac"], 0.3, 0.75), (0.30, 0.09, 0.01), (0.42, 0.14, 0.015))
    oile = s.mix(s.mr(swirl.outputs["Fac"], 0.3, 0.75), (1.0, 0.36, 0.035), (1.0, 0.44, 0.06))
    oil = E.principled(s.N, None, 0.14, 0.0, 0.5, coat=0.9)
    s.L.new(oilc, oil.inputs["Base Color"]); s.L.new(oile, oil.inputs["Emission Color"])
    oil.inputs["Emission Strength"].default_value = 1.1
    oil.inputs["Subsurface Weight"].default_value = 0.0
    glass = E.principled(s.N, (1.0, 0.95, 0.88), 0.04, 0.0, 0.6, coat=0.0)
    glass.inputs["Transmission Weight"].default_value = 1.0; glass.inputs["IOR"].default_value = 1.2
    tr = s.n("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.62, 0.58, 0.54, 1)   # smoky glass
    shell = s.n("ShaderNodeMixShader"); shell.inputs[0].default_value = 0.5
    s.L.new(tr.outputs[0], shell.inputs[1]); s.L.new(glass.outputs[0], shell.inputs[2])
    # a light rim on the glass edges (fresnel), so the empty shell reads against the sand
    lw = s.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    rim = s.n("ShaderNodeEmission"); rim.inputs["Color"].default_value = (1.0, 0.92, 0.78, 1)
    s.L.new(s.op("MULTIPLY", s.op("POWER", lw.outputs["Facing"], 3.0), 2.2), rim.inputs["Strength"])
    shell2 = s.n("ShaderNodeAddShader"); s.L.new(shell.outputs[0], shell2.inputs[0]); s.L.new(rim.outputs[0], shell2.inputs[1])
    shell = shell2
    body = s.n("ShaderNodeMixShader"); s.L.new(filled, body.inputs[0]); s.L.new(shell.outputs[0], body.inputs[1]); s.L.new(oil.outputs[0], body.inputs[2])
    me_ = s.n("ShaderNodeEmission"); me_.inputs["Color"].default_value = (1.0, 0.86, 0.6, 1); s.L.new(s.op("MULTIPLY", menis, 30.0), me_.inputs["Strength"])
    add = s.n("ShaderNodeAddShader"); s.L.new(body.outputs[0], add.inputs[0]); s.L.new(me_.outputs[0], add.inputs[1])
    # the shell forms from the sand upwards: visible below the forming level, with a thin bright edge at the level
    sl = s.op("MULTIPLY", s.attr("y04_shell"), H_YEAR * 1.08)
    shown = s.mr(hgt, s.op("ADD", sl, 0.02), s.op("SUBTRACT", sl, 0.02))
    fedge = s.op("MULTIPLY", s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", s.op("SUBTRACT", hgt, sl), 0.03), 2.0), -1.0)),
                 s.op("MULTIPLY", s.op("LESS_THAN", s.attr("y04_shell"), 0.999), s.op("GREATER_THAN", s.attr("y04_shell"), 0.002)))
    fe = s.n("ShaderNodeEmission"); fe.inputs["Color"].default_value = (1.0, 0.9, 0.7, 1); s.L.new(s.op("MULTIPLY", fedge, 40.0), fe.inputs["Strength"])
    add2 = s.n("ShaderNodeAddShader"); s.L.new(add.outputs[0], add2.inputs[0]); s.L.new(fe.outputs[0], add2.inputs[1])
    vis = s.n("ShaderNodeMixShader"); s.L.new(s.op("MAXIMUM", shown, s.op("MINIMUM", fedge, 1.0)), vis.inputs[0])
    tr2 = s.n("ShaderNodeBsdfTransparent"); s.L.new(tr2.outputs[0], vis.inputs[1]); s.L.new(add2.outputs[0], vis.inputs[2])
    # shadows: glass lets the sun through; the oil inside casts an amber-tinted shadow (no black glass shadows)
    sh_col = s.mix(filled, (0.8, 0.78, 0.75), (0.86, 0.70, 0.52))
    sh_col = s.mix(shown, (1.0, 1.0, 1.0), sh_col)
    sh = s.n("ShaderNodeBsdfTransparent"); s.L.new(sh_col, sh.inputs["Color"])
    lp = s.n("ShaderNodeLightPath")
    fin = s.n("ShaderNodeMixShader"); s.L.new(lp.outputs["Is Shadow Ray"], fin.inputs[0])
    s.L.new(vis.outputs[0], fin.inputs[1]); s.L.new(sh.outputs[0], fin.inputs[2])
    return out(m, s, fin.outputs[0])


def mat_dormant():
    """2014 / 2019 / 2024 before their time: the same sand-cast year, unlit, dusted, set into the sand."""
    m, s = new_mat("TL_Year_Dormant")
    co, x, y, z = s.xyz("Object")
    mac = E.noise(s.N, s.L, co, 0.8, 4, 0.6)
    base = E.ramp(s.N, s.L, mac.outputs["Fac"], [(0.3, (0.60, 0.40, 0.24)), (0.7, (0.78, 0.56, 0.36))])
    b = E.principled(s.N, None, 0.95, 0.0, 0.25)
    b.inputs["Sheen Weight"].default_value = 0.5; b.inputs["Sheen Tint"].default_value = (1.0, 0.8, 0.6, 1)
    s.L.new(base.outputs[0], b.inputs["Base Color"])
    gr = s.n("ShaderNodeTexVoronoi"); gr.inputs["Scale"].default_value = 60.0; s.L.new(co, gr.inputs["Vector"])
    s.L.new(E.bump(s.N, s.L, gr.outputs["Distance"], 0.25, 0.004), b.inputs["Normal"])
    return out(m, s, b.outputs[0])


def label(text, name, coll, loc, yaw, size, mat):
    """Field name lying on the sand (small, letter-spaced capitals)."""
    cu = bpy.data.curves.new(name, "FONT"); cu.body = text.upper()
    cu.font = bpy.data.fonts.load(FONT_LABEL, check_existing=True)
    cu.size = size; cu.space_character = 1.35; cu.align_x = "CENTER"; cu.extrude = 0.004
    ob = bpy.data.objects.new(name, cu); coll.objects.link(ob)
    cu.materials.append(mat)
    ob.location = loc; ob.rotation_euler = (0.0, 0.0, yaw)
    ob.visible_shadow = False
    return ob


# ------------------------------------------------------------------------------------------------ the Harweel cluster
# Illustrative only: the source names the fields (Harweel, Zalzala, Sakhiya, Dafiq) but gives no map of them. The
# shapes, sizes and positions are invented for the picture and are captioned as illustrative.
FIELDS = [  # name, centre (x, y), half-axes (a, b), rotation, shape seed, draw property
    ("Harweel", (XY[1997] - 4.0, SY + 21.0), (17.0, 7.5), 0.10, 1, "draw_H"),
    ("Zalzala", (XY[2004] + 4.0, SY + 21.0), (13.0, 6.5), -0.18, 2, "draw_Z"),
    ("Sakhiya", (XY[2004] - 24.0, SY + 40.0), (10.5, 5.5), 0.35, 3, "draw_S"),
    ("Dafiq", (XY[2004] + 22.0, SY + 40.0), (9.5, 5.0), -0.30, 4, "draw_D"),
]


def field_loop(c, ab, rot, seed, k=1.0, n=220):
    ph = [seed * 1.7, seed * 2.9, seed * 4.1]
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        r = k * (1 + 0.13 * math.sin(2 * t + ph[0]) + 0.08 * math.sin(3 * t + ph[1]) + 0.04 * math.sin(5 * t + ph[2]))
        x0, y0 = ab[0] * r * math.cos(t), ab[1] * r * math.sin(t)
        pts.append((c[0] + x0 * math.cos(rot) - y0 * math.sin(rot), c[1] + x0 * math.sin(rot) + y0 * math.cos(rot)))
    return pts


def ribbon(name, pts, width, z, coll, mat, closed=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    n = len(pts); L = [0.0]
    for i in range(1, n + 1):
        a, b = pts[i - 1], pts[i % n]
        L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    vs = []
    for i in range(n + 1):
        a, b = pts[(i - 1) % n], pts[(i + 1) % n]
        tx, ty = b[0] - a[0], b[1] - a[1]; tl = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / tl, tx / tl
        p = pts[i % n]
        vs.append((bm.verts.new((p[0] + nx * width / 2, p[1] + ny * width / 2, z)),
                   bm.verts.new((p[0] - nx * width / 2, p[1] - ny * width / 2, z)), L[i] / L[-1]))
    for i in range(n):
        f = bm.faces.new((vs[i][0], vs[i + 1][0], vs[i + 1][1], vs[i][1]))
        for lp, uv in zip(f.loops, ((vs[i][2], 0), (vs[i + 1][2], 0), (vs[i + 1][2], 1), (vs[i][2], 1))):
            lp[uvl].uv = uv
    bm.to_mesh(me); bm.free(); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob); ob.visible_shadow = False
    return ob


def mat_fieldline(name, prop, color, strength, amber_prop=None):
    """Outline of a field drawn in light along its length (UV u) as prop goes 0 -> 1, with a bright drawing head."""
    m, s = new_mat(name)
    uv = s.n("ShaderNodeUVMap"); sp = s.n("ShaderNodeSeparateXYZ"); s.L.new(uv.outputs[0], sp.inputs[0])
    u, v = sp.outputs["X"], sp.outputs["Y"]
    dr = s.attr(prop)
    started = s.op("GREATER_THAN", dr, 0.002)
    on = s.op("MULTIPLY", s.mr(u, s.op("ADD", dr, 0.004), s.op("SUBTRACT", dr, 0.004)), started)
    head = s.op("MULTIPLY", s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", s.op("SUBTRACT", u, dr), 0.012), 2.0), -1.0)),
                s.op("MULTIPLY", s.op("LESS_THAN", dr, 0.999), started))
    edge = s.op("SUBTRACT", 1.0, s.op("POWER", s.op("ABSOLUTE", s.op("MULTIPLY", s.op("SUBTRACT", v, 0.5), 2.0)), 3.0))
    col = color
    if amber_prop:
        col = s.mix(s.attr(amber_prop), color, AMBER)
    em = s.n("ShaderNodeEmission"); s._set(em.inputs["Color"], col if not isinstance(col, tuple) else col + (1,))
    st = s.op("MULTIPLY", s.op("ADD", s.op("MULTIPLY", on, strength), s.op("MULTIPLY", head, strength * 6)), edge)
    s.L.new(st, em.inputs["Strength"])
    tr = s.n("ShaderNodeBsdfTransparent")
    mx = s.n("ShaderNodeMixShader"); s.L.new(s.op("MINIMUM", s.op("ADD", on, head), 1.0), mx.inputs[0])
    s.L.new(tr.outputs[0], mx.inputs[1]); s.L.new(em.outputs[0], mx.inputs[2])
    return out(m, s, mx.outputs[0])


def label_wipe(s):
    """0..1 visibility of a field label: written left to right as labels_on goes 0 -> 1 (object x of the text)."""
    _, x, _, _ = s.xyz("Object")
    front = s.op("SUBTRACT", s.op("MULTIPLY", s.attr("labels_on"), 11.0), 5.5)
    return s.mr(x, s.op("ADD", front, 0.6), s.op("SUBTRACT", front, 0.6))


def cluster(scene, coll):
    obs = []
    lab_m, ls = new_mat("TL_FieldLabel")
    e = ls.n("ShaderNodeEmission"); e.inputs["Color"].default_value = (1.0, 0.92, 0.80, 1)
    s_ = ls.op("MULTIPLY", label_wipe(ls), 2.6); ls.L.new(s_, e.inputs["Strength"])
    trl = ls.n("ShaderNodeBsdfTransparent"); mxl = ls.n("ShaderNodeMixShader"); ls.L.new(label_wipe(ls), mxl.inputs[0])
    ls.L.new(trl.outputs[0], mxl.inputs[1]); ls.L.new(e.outputs[0], mxl.inputs[2])
    out(lab_m, ls, mxl.outputs[0])
    lab_z, lz = new_mat("TL_FieldLabel_Zalzala")
    e = lz.n("ShaderNodeEmission"); lz.L.new(lz.mix(lz.attr("oil_fill"), (1.0, 0.92, 0.80), (1.0, 0.62, 0.22)), e.inputs["Color"])
    lz.L.new(lz.op("MULTIPLY", label_wipe(lz), lz.op("ADD", 2.6, lz.op("MULTIPLY", lz.attr("oil_fill"), 4.0))), e.inputs["Strength"])
    trl = lz.n("ShaderNodeBsdfTransparent"); mxl = lz.n("ShaderNodeMixShader"); lz.L.new(label_wipe(lz), mxl.inputs[0])
    lz.L.new(trl.outputs[0], mxl.inputs[1]); lz.L.new(e.outputs[0], mxl.inputs[2])
    out(lab_z, lz, mxl.outputs[0])
    for name, c, ab, rot, seed, prop in FIELDS:
        zal = name == "Zalzala"
        m_out = mat_fieldline(f"TL_Field_{name}", prop, (1.0, 0.84, 0.62), 4.5, amber_prop="oil_fill" if zal else None)
        m_in = mat_fieldline(f"TL_FieldContour_{name}", prop, (1.0, 0.82, 0.58), 1.6, amber_prop="oil_fill" if zal else None)
        obs.append(ribbon(f"TL_Field_{name}", field_loop(c, ab, rot, seed), 0.12, 0.02, coll, m_out))
        for k in (0.68, 0.38):
            obs.append(ribbon(f"TL_FieldContour_{name}_{k}", field_loop(c, ab, rot, seed, k), 0.05, 0.018, coll, m_in))
        # label just outside the outline, on the side facing the camera path
        lp = field_loop(c, ab, rot, seed, 1.0, 8)
        lx, ly = min(lp, key=lambda p: p[1] - 0.3 * p[0])
        obs.append(label(name, f"TL_Label_{name}", coll, (lx - 1.0, ly - 2.4, 0.03), YAW * 0.5, 1.05, lab_z if zal else lab_m))
    # Zalzala fills with amber (oil_fill): a soft radial fill inside its outline
    name, c, ab, rot, seed, prop = FIELDS[1]
    pts = field_loop(c, ab, rot, seed, 0.99, 160)
    me = bpy.data.meshes.new("TL_FieldFill_Zalzala"); bm = bmesh.new()
    cv = bm.verts.new((c[0], c[1], 0.016)); ring = [bm.verts.new((p[0], p[1], 0.016)) for p in pts]
    for i in range(len(ring)):
        bm.faces.new((cv, ring[i], ring[(i + 1) % len(ring)]))
    bm.to_mesh(me); bm.free()
    m, s = new_mat("TL_FieldFill_Zalzala")
    _, wx, wy, _ = s.world()
    dx = s.op("DIVIDE", s.op("SUBTRACT", wx, c[0]), ab[0]); dy = s.op("DIVIDE", s.op("SUBTRACT", wy, c[1]), ab[1])
    rr = s.op("SQRT", s.op("ADD", s.op("MULTIPLY", dx, dx), s.op("MULTIPLY", dy, dy)))
    f = s.attr("oil_fill")
    grow = s.mr(rr, s.op("ADD", s.op("MULTIPLY", f, 1.3), 0.02), s.op("MULTIPLY", f, 1.3))
    tex = E.noise(s.N, s.L, s.world()[0], 0.55, 6, 0.65)
    fine = E.noise(s.N, s.L, s.world()[0], 4.0, 3, 0.6)
    soak = s.op("MULTIPLY", s.mr(tex.outputs["Fac"], 0.32, 0.68, 0.15, 1.0), s.mr(fine.outputs["Fac"], 0.3, 0.7, 0.6, 1.0))
    a = s.op("MULTIPLY", s.op("MULTIPLY", grow, s.mr(rr, 0.55, 1.0, 1.0, 0.0)), soak)
    em = s.n("ShaderNodeEmission"); em.inputs["Color"].default_value = AMBER + (1,); s.L.new(s.op("MULTIPLY", a, 1.6), em.inputs["Strength"])
    tr = s.n("ShaderNodeBsdfTransparent"); mx = s.n("ShaderNodeMixShader"); s.L.new(s.op("MULTIPLY", a, 0.55), mx.inputs[0])
    s.L.new(tr.outputs[0], mx.inputs[1]); s.L.new(em.outputs[0], mx.inputs[2])
    out(m, s, mx.outputs[0]); me.materials.append(m)
    fo = bpy.data.objects.new("TL_FieldFill_Zalzala", me); coll.objects.link(fo); fo.visible_shadow = False
    obs.append(fo)
    return obs


# ------------------------------------------------------------------------------------------------ first oil (2004)
def first_oil(scene, coll):
    """First oil (2004): a slow stream of glowing amber beads wells up out of the Zalzala field and rises (oil_rise
    0..1 sets how high the stream has climbed), with a warm light at its foot. Analytic Geometry Nodes, no cache."""
    name, c, ab, rot, seed, prop = FIELDS[1]
    bx, by = c[0] - 2.0, c[1] - 1.5
    g = sc01_fx.G("TL_FirstOil_Stream")
    A, ident = gn_input(g, "A")
    n = 420
    u = g.rnd(0.0, 1.0, g.idx, 41)
    ph = g.op("FRACT", g.op("ADD", u, g.op("MULTIPLY", g.time, 0.11)))          # each bead climbs, loops
    top = g.op("MULTIPLY", A, 5.2)
    z = g.op("MULTIPLY", g.op("POWER", ph, 1.25), top)
    vis = g.op("LESS_THAN", ph, g.op("MINIMUM", g.op("MULTIPLY", A, 1.4), 1.0))
    # a narrow, gently twisting column, wider at its foot, thinning as it climbs
    th = g.op("ADD", g.rnd(0.0, 6.2832, g.idx, 42), g.op("MULTIPLY", z, 1.1))
    rr = g.op("MULTIPLY", g.op("SQRT", g.rnd(0.0, 1.0, g.idx, 43)), g.op("ADD", 0.10, g.op("MULTIPLY", g.op("SUBTRACT", 1.0, ph), 0.45)))
    x = g.op("ADD", bx, g.op("MULTIPLY", rr, g.op("COSINE", th)))
    y = g.op("ADD", by, g.op("MULTIPLY", rr, g.op("SINE", th)))
    rad = g.op("MULTIPLY", g.op("MULTIPLY", vis, g.rnd(0.03, 0.075, g.idx, 44)), g.op("SUBTRACT", 1.0, g.op("MULTIPLY", ph, 0.55)))
    m, s = new_mat("TL_FirstOil")
    b = E.principled(s.N, (0.55, 0.20, 0.02), 0.1, 0.0, 0.5, coat=0.8)
    b.inputs["Emission Color"].default_value = (1.0, 0.44, 0.07, 1); b.inputs["Emission Strength"].default_value = 1.3
    out(m, s, b.outputs[0])
    ng = g.out([g.points(n, g.xyz(x, y, g.op("ADD", z, 0.02)), rad, m)])
    ob = gn_object("TL_FirstOil_Stream", ng, coll, drivers=((ident, "oil_rise", "v"),), scene=scene)
    ld = bpy.data.lights.new("TL_FirstOil_Light", "POINT"); ld.color = (1.0, 0.5, 0.14); ld.shadow_soft_size = 0.4
    lo = bpy.data.objects.new("TL_FirstOil_Light", ld); coll.objects.link(lo); lo.location = (bx, by, 0.6)
    drive(ld, "energy", scene, "oil_rise", "500*min(1, v*4)")
    lo.visible_camera = False
    return ob


# ------------------------------------------------------------------------------------------------ 1997 effects
def rise_offset(t, ta, tb, depth):
    s = min(1.0, max(0.0, (t - ta) / (tb - ta)))
    s = s * s * (3 - 2 * s)
    return -depth * (1 - s)


def sand_spill(scene, coll, year_ob, ta, tb, depth, n=16000):
    """Sand pouring off the 1997 numerals as they rise: grains are sampled on the numerals' surface (at their final
    pose), ride up with them, then are released one by one and fall to the ground (analytic: no cache)."""
    import random
    rnd = random.Random(1997)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = year_ob.evaluated_get(dg); me = ev.to_mesh()
    mw = year_ob.matrix_world.copy(); mw.translation.z = 0.0
    tris = []
    me.calc_loop_triangles()
    tot = 0.0
    for lt in me.loop_triangles:
        nrm = (mw.to_3x3() @ lt.normal).normalized()
        w = lt.area * (0.25 + 1.5 * max(0.0, nrm.z))   # more grains on the upward faces (sand sits on top)
        tot += w; tris.append((tot, lt))
    pts = []
    import bisect
    cum = [t[0] for t in tris]
    for i in range(n):
        lt = tris[min(len(tris) - 1, bisect.bisect(cum, rnd.random() * tot))][1]
        a, b = rnd.random(), rnd.random()
        if a + b > 1:
            a, b = 1 - a, 1 - b
        v0, v1, v2 = (me.vertices[j].co for j in lt.vertices)
        p = mw @ (v0 + (v1 - v0) * a + (v2 - v0) * b)
        pts.append(p)
    ev.to_mesh_clear()
    pm = bpy.data.meshes.new("TL_Y1997_SpillPts"); pm.from_pydata([tuple(p) for p in pts], [], [])
    rel = pm.attributes.new("rel", "FLOAT", "POINT"); vx = pm.attributes.new("vx", "FLOAT", "POINT"); vy = pm.attributes.new("vy", "FLOAT", "POINT")
    rad = pm.attributes.new("rad", "FLOAT", "POINT")
    for i, p in enumerate(pts):
        hfrac = max(0.0, min(1.0, p.z / H_YEAR))
        # a grain lets go once the numerals have risen past it (higher grains a little later), plus scatter
        rel.data[i].value = ta + (tb - ta) * (0.15 + 0.7 * hfrac ** 0.7) + rnd.uniform(-0.25, 0.45)
        ang = rnd.uniform(0, 2 * math.pi); sp_ = rnd.uniform(0.05, 0.45)
        vx.data[i].value = math.cos(ang) * sp_; vy.data[i].value = math.sin(ang) * sp_ - 0.15
        rad.data[i].value = rnd.uniform(0.004, 0.011) if rnd.random() > 0.06 else rnd.uniform(0.016, 0.03)
    g = sc01_fx.G("TL_Y1997_Spill")
    N, L = g.N, g.L
    pos = N.new("GeometryNodeInputPosition").outputs[0]
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(pos, sep.inputs[0])

    def att(nm):
        a_ = N.new("GeometryNodeInputNamedAttribute"); a_.data_type = "FLOAT"; a_.inputs["Name"].default_value = nm
        return a_.outputs["Attribute"]
    t = g.time; tr_ = att("rel")
    # the numerals' rise offset at time u: -depth*(1-smoothstep)
    def rise(u):
        s_ = g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("SUBTRACT", u, ta), tb - ta), 0.0), 1.0)
        ss = g.op("MULTIPLY", g.op("MULTIPLY", s_, s_), g.op("SUBTRACT", 3.0, g.op("MULTIPLY", s_, 2.0)))
        return g.op("MULTIPLY", g.op("SUBTRACT", 1.0, ss), -depth)
    tt = g.op("MAXIMUM", g.op("SUBTRACT", t, tr_), 0.0)
    released = g.op("GREATER_THAN", t, tr_)
    z_rel = g.op("ADD", sep.outputs["Z"], rise(tr_))
    zf = g.op("SUBTRACT", z_rel, g.op("MULTIPLY", g.op("MULTIPLY", tt, tt), 4.905))
    z = g.op("MAXIMUM", zf, 0.006)
    landed = g.op("LESS_THAN", zf, 0.006)
    # time since landing: fades the grain into the sand
    t_land = g.op("SQRT", g.op("DIVIDE", g.op("MAXIMUM", z_rel, 0.0), 4.905))
    after = g.op("SUBTRACT", tt, t_land)
    fade = g.op("SUBTRACT", 1.0, g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", after, 0.6), 0.0), 1.0))
    x = g.op("ADD", sep.outputs["X"], g.op("MULTIPLY", att("vx"), g.op("MINIMUM", tt, t_land)))
    y = g.op("ADD", sep.outputs["Y"], g.op("MULTIPLY", att("vy"), g.op("MINIMUM", tt, t_land)))
    vis = g.op("MULTIPLY", released, g.op("ADD", g.op("SUBTRACT", 1.0, landed), g.op("MULTIPLY", landed, fade)))
    # before release grains are hidden (they would double the surface)
    r = g.op("MULTIPLY", att("rad"), vis)
    sp_n = N.new("GeometryNodeSetPosition"); L.new(g.gi.outputs[0], sp_n.inputs["Geometry"]); L.new(g.xyz(x, y, z), sp_n.inputs["Position"])
    m2p = N.new("GeometryNodeMeshToPoints"); L.new(sp_n.outputs[0], m2p.inputs["Mesh"]); L.new(r, m2p.inputs["Radius"])
    mat = sc01_fx.mat_grain("TL_SandGrain_1997", (0.92, 0.70, 0.46), 0.5, 0.5)
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat; L.new(m2p.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], g.go.inputs[0])
    ob = bpy.data.objects.new("TL_Y1997_Spill", pm); coll.objects.link(ob)
    md = ob.modifiers.new("GN", "NODES"); md.node_group = g.ng
    return ob


def ring_front(scene, coll):
    """The visible front of the time ring: a low curtain of sand and light thrown up along radius ring_r."""
    g = sc01_fx.G("TL_TimeRingFront")
    R, ident = gn_input(g, "R")
    A, ident2 = gn_input(g, "A")
    n = 40000
    th = g.rnd(0.0, 2 * math.pi, g.idx, 11)
    jr = g.op("MULTIPLY", g.op("POWER", g.rnd(0, 1, g.idx, 12), 2.0), g.rnd(-1.0, 1.0, g.idx, 13))
    r = g.op("ADD", R, g.op("MULTIPLY", jr, 2.5))
    behind = g.op("MAXIMUM", g.op("SUBTRACT", R, r), 0.0)     # grains left behind the front settle
    h = g.op("MULTIPLY", g.op("POWER", g.rnd(0, 1, g.idx, 14), 3.0), g.op("MULTIPLY", g.op("MINIMUM", g.op("DIVIDE", R, 30.0), 1.0), 1.6))
    z = g.op("MULTIPLY", h, g.op("EXPONENT", g.op("MULTIPLY", behind, -0.8)))
    x = g.op("ADD", X97, g.op("MULTIPLY", r, g.op("COSINE", th)))
    y = g.op("ADD", SY, g.op("MULTIPLY", r, g.op("SINE", th)))
    rad = g.op("MULTIPLY", g.op("MULTIPLY", A, g.rnd(0.006, 0.022, g.idx, 15)), g.op("ADD", 0.6, g.op("DIVIDE", R, 260.0)))
    mat = sc01_fx.mat_grain("TL_RingSand", (1.0, 0.78, 0.52), 0.6, 0.6)
    b_ = mat.node_tree.nodes["Principled BSDF"]
    b_.inputs["Emission Color"].default_value = (1.0, 0.66, 0.32, 1); b_.inputs["Emission Strength"].default_value = 1.5
    ng = g.out([g.points(n, g.xyz(x, y, z), rad, mat)])
    return gn_object("TL_TimeRingFront", ng, coll, drivers=((ident, "ring_r", "v"), (ident2, "ring_glow", "v")), scene=scene)


def funnel(scene, coll):
    """The hourglass: the sand at the 1997 point drains into a funnel that opens onto the layers below (funnel_r).
    Walls banded in the Scene 01 layer colours (illustrative); a warm light far below (what was hidden)."""
    nseg, R0 = 96, 1.0
    prof = [(1.0, 0.0), (0.86, -0.07), (0.70, -0.17), (0.56, -0.30), (0.47, -0.45), (0.43, -0.62), (0.42, -1.0),
            (0.42, -2.0), (0.42, -3.5), (0.42, -5.5), (0.42, -8.0)]
    me = bpy.data.meshes.new("TL_Funnel"); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / nseg), r * math.sin(2 * math.pi * k / nseg), z)) for k in range(nseg)])
    for i in range(len(rings) - 1):
        for k in range(nseg):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % nseg], rings[i + 1][(k + 1) % nseg], rings[i + 1][k]))
            f.smooth = True
    bm.normal_update(); bm.to_mesh(me); bm.free()
    m, s = new_mat("TL_Funnel")
    co, x, y, z = s.xyz("Object")
    _, wx, wy, wz = s.world()
    # sand on the funnel slope (z > -0.6 R): streaks flowing inward and down
    ang = s.n("ShaderNodeMath", operation="ARCTAN2"); s.L.new(y, ang.inputs[0]); s.L.new(x, ang.inputs[1])
    rr = s.op("SQRT", s.op("ADD", s.op("MULTIPLY", x, x), s.op("MULTIPLY", y, y)))
    flow = s.n("ShaderNodeCombineXYZ")
    s.L.new(s.op("MULTIPLY", ang.outputs[0], 1.2), flow.inputs[0])
    s.L.new(s.op("ADD", s.op("MULTIPLY", rr, 1.4), s.op("MULTIPLY", s.attr("fx_time"), 0.35)), flow.inputs[1])
    st = E.noise(s.N, s.L, flow.outputs[0], 2.2, 5, 0.62)
    terr = s.op("SINE", s.op("ADD", s.op("MULTIPLY", rr, 38.0), s.op("MULTIPLY", st.outputs["Fac"], 7.0)))
    gn_ = E.noise(s.N, s.L, co, 9.0, 3, 0.6)
    sand = s.mix(s.op("ADD", s.op("MULTIPLY", s.mr(terr, -1.0, 1.0), 0.35), s.op("MULTIPLY", gn_.outputs["Fac"], 0.4)),
                 (0.70, 0.45, 0.25), (0.88, 0.64, 0.40))
    # strata on the shaft wall, by world depth (generic near-surface layers, as in Scene 01)
    bands = E.ramp(s.N, s.L, s.mr(wz, 0.0, -32.0, 0.0, 1.0, smooth=False),
                   [(0.0, (0.90, 0.64, 0.40)), (0.04, (0.86, 0.62, 0.42)), (0.08, (0.92, 0.58, 0.30)), (0.22, (0.86, 0.52, 0.28)),
                    (0.27, (0.58, 0.28, 0.22)), (0.38, (0.88, 0.85, 0.76)), (0.62, (0.82, 0.50, 0.32)), (0.80, (0.40, 0.34, 0.46)),
                    (1.0, (0.16, 0.15, 0.27))])
    wall = s.mr(z, -0.5, -0.75)
    col = s.mix(wall, sand, bands.outputs[0])
    col = s.mix(s.mr(wz, -10.0, -30.0), col, (0.05, 0.06, 0.14))     # deep navy below, as under Scene 01's layers
    b = E.principled(s.N, None, 0.9, 0.0, 0.3)
    b.inputs["Sheen Weight"].default_value = 0.4
    s.L.new(col, b.inputs["Base Color"])
    # the deep glow lights the lowest wall from below
    deep = s.mr(wz, -12.0, -34.0)
    b.inputs["Emission Color"].default_value = (1.0, 0.56, 0.20, 1)
    s.L.new(s.op("MULTIPLY", s.op("MULTIPLY", deep, deep), 0.25), b.inputs["Emission Strength"])
    s.L.new(E.bump(s.N, s.L, s.op("ADD", terr, s.op("MULTIPLY", gn_.outputs["Fac"], 0.6)), 0.25, 0.02), b.inputs["Normal"])
    out(m, s, b.outputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new("TL_Funnel", me); coll.objects.link(ob)
    ob.location = (X97, SY, 0.0)
    for i in range(3):
        drive(ob, "scale", scene, "funnel_r", "max(0.001, v)", index=i)
    # the warm light far below: what was hidden (Scene 03 shows what it is)
    ld = bpy.data.lights.new("TL_Funnel_DeepLight", "POINT"); ld.color = (1.0, 0.55, 0.2); ld.shadow_soft_size = 1.0
    lo = bpy.data.objects.new("TL_Funnel_DeepLight", ld); coll.objects.link(lo); lo.location = (X97, SY, -22.0)
    drive(ld, "energy", scene, "funnel_r", "min(1, v/4)*25000.0")
    lo.visible_camera = False
    disc = bpy.data.meshes.new("TL_Funnel_Deep"); bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=1.0, segments=48); bm.to_mesh(disc); bm.free()
    dm, ds = new_mat("TL_Funnel_DeepGlow")
    e = ds.n("ShaderNodeEmission"); e.inputs["Color"].default_value = (1.0, 0.52, 0.2, 1); e.inputs["Strength"].default_value = 0.35
    out(dm, ds, e.outputs[0], haze=False); disc.materials.append(dm)
    do = bpy.data.objects.new("TL_Funnel_Deep", disc); coll.objects.link(do); do.parent = ob; do.location = (0, 0, -7.9); do.scale = (0.42, 0.42, 1)
    # sand grains sliding down the slope in a slow spiral
    g = sc01_fx.G("TL_FunnelGrains")
    Rr, ident = gn_input(g, "R")
    n = 15000
    ph = g.op("FRACT", g.op("ADD", g.op("MULTIPLY", g.time, 0.32), g.rnd(0, 1, g.idx, 31)))
    r = g.op("MULTIPLY", Rr, g.op("SUBTRACT", 1.0, g.op("MULTIPLY", g.op("POWER", ph, 1.6), 0.56)))
    th = g.op("ADD", g.rnd(0, 2 * math.pi, g.idx, 32), g.op("MULTIPLY", ph, 1.4))
    zz = g.op("MULTIPLY", Rr, g.op("MULTIPLY", g.op("POWER", ph, 1.9), -0.62))
    rad = g.op("MULTIPLY", g.op("MINIMUM", g.op("DIVIDE", Rr, 2.0), 1.0), g.rnd(0.004, 0.011, g.idx, 33))
    gm = sc01_fx.mat_grain("TL_FunnelGrain", (0.93, 0.72, 0.48), 0.5, 0.5)
    ng = g.out([g.points(n, g.xyz(g.op("ADD", X97, g.op("MULTIPLY", r, g.op("COSINE", th))),
                                  g.op("ADD", SY, g.op("MULTIPLY", r, g.op("SINE", th))), g.op("ADD", zz, 0.02)), rad, gm)])
    gn_object("TL_FunnelGrains", ng, coll, drivers=((ident, "funnel_r", "v"),), scene=scene)
    return ob


def sand_collar(scene, coll, year_ob, ground_mat, prop="y97_rise"):
    """The sand the 1997 numerals break through: a low heap pushed up around their footprint and between the figures
    (a shape key driven by the rise), shaded with the same 1997 sand as the ground it grows out of."""
    import random
    rnd = random.Random(97)
    me0 = year_ob.data
    xs = [v.co.x for v in me0.vertices]; zs = [v.co.z for v in me0.vertices]
    x0, x1, z0, z1 = min(xs), max(xs), min(zs), max(zs)
    yaw = year_ob.rotation_euler.z
    ux, uy = math.cos(yaw), math.sin(yaw)            # along the text
    wx_, wy_ = math.sin(yaw), -math.cos(yaw)          # local +z of the glyph plane in the world (the text's front)
    cx, cy = year_ob.location.x, year_ob.location.y
    waves = [(rnd.uniform(0, 6.3), rnd.uniform(0.6, 2.2), rnd.uniform(0, 6.3), rnd.uniform(0.02, 0.05)) for _ in range(9)]
    step = 0.09
    nu = int((x1 - x0 + 4.4) / step) + 1; nw = int((z1 - z0 + 4.4) / step) + 1
    bm = bmesh.new(); grid = []
    heights = []
    for i in range(nu):
        u = x0 - 2.2 + i * step; row = []
        for j in range(nw):
            w = z0 - 2.2 + j * step                  # glyph-plane local z (the extrusion axis; +z is the front)
            du = max(x0 - u, 0.0, u - x1); dw = max(z0 - w, 0.0, w - z1)
            dout = math.hypot(du, dw)
            h = 0.30 * math.exp(-(dout / 0.75) ** 1.6)
            h *= 1.0 + sum(a * math.sin(f * u + p) * math.sin(f * 1.3 * w + p * 0.7) for p, f, _, a in
                           [(p_, f_, q_, a_ * 6) for p_, f_, q_, a_ in waves])
            h = max(0.0, h)
            X = cx + u * ux + w * wx_; Y = cy + u * uy + w * wy_
            row.append(bm.verts.new((X, Y, -0.04))); heights.append((X, Y, h - 0.005))
        grid.append(row)
    for i in range(nu - 1):
        for j in range(nw - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    me = bpy.data.meshes.new("TL_Y1997_SandCollar"); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(ground_mat)
    ob = bpy.data.objects.new("TL_Y1997_SandCollar", me); coll.objects.link(ob)
    ob.shape_key_add(name="Basis")
    sk = ob.shape_key_add(name="Heap")
    for k, (X, Y, h) in enumerate(heights):
        sk.data[k].co = (X, Y, h)
    drive(sk, "value", scene, prop, "min(1, v*2.2)")
    return ob


def uplight(scene, coll, year, prop, energy, color=(1.0, 0.62, 0.28)):
    """Warm light from the sand in front of a year, aimed up at its face: the light that leaks from beneath."""
    yaw = math.radians(YAWS[year])
    fx, fy = math.sin(yaw), -math.cos(yaw)
    ld = bpy.data.lights.new(f"TL_Uplight_{year}", "AREA"); ld.shape = "RECTANGLE"; ld.size = 9.0; ld.size_y = 1.2
    ld.color = color
    lo = bpy.data.objects.new(f"TL_Uplight_{year}", ld); coll.objects.link(lo)
    lo.location = (XY[year] + fx * 2.2, SY + Y_OFF + fy * 2.2, 0.12)
    aim = Vector((XY[year], SY + Y_OFF, 2.0))
    lo.rotation_euler = (aim - Vector(lo.location)).to_track_quat("-Z", "Y").to_euler()
    drive(ld, "energy", scene, prop, f"v*{energy:.1f}")
    lo.visible_camera = False
    return lo


def sand_slide(scene, coll, year_ob, ta, tb, z0, n=60000):
    """1997 lifts out of the sand on its baseline, like a lid (rotation 0 -> 90 deg between ta and tb seconds, smoothstep,
    origin rising from z0 to 0). The sand lying on its face rides with it, then slides off once the face is steep enough
    (each grain has its own angle of repose) and pours to the ground, where it settles and fades into the sand.
    Analytic Geometry Nodes: grains are sampled on the figures at their final upright pose; nothing is simulated."""
    import random, bisect
    rnd = random.Random(1997)
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = year_ob.evaluated_get(dg); me = ev.to_mesh()
    mw = year_ob.matrix_world.copy(); mw.translation.z = 0.0
    H = Vector((mw.translation.x, mw.translation.y, 0.0))
    yaw = year_ob.rotation_euler.z
    axis = Vector((math.cos(yaw), math.sin(yaw), 0.0))
    face_n = Vector((math.sin(yaw), -math.cos(yaw), 0.0))
    me.calc_loop_triangles()
    tris, cum, tot = [], [], 0.0
    for lt in me.loop_triangles:
        nw = (mw.to_3x3() @ lt.normal).normalized()
        kind = 0 if nw.dot(face_n) > 0.6 else (1 if nw.z > 0.6 else 2)
        w = lt.area * (1.0, 0.6, 0.04)[kind]
        if w <= 0:
            continue
        tot += w; tris.append((lt, kind)); cum.append(tot)

    def ss(u):
        u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)

    def inv_ss(y):
        lo, hi = 0.0, 1.0
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if ss(mid) < y else (lo, mid)
        return (lo + hi) / 2

    def pose(q, s):          # position of a point (offset q from the hinge at the final pose) at smoothstep value s
        from mathutils import Matrix
        R = Matrix.Rotation(math.radians(90.0) * s - math.radians(90.0), 3, axis)
        return Vector((H.x, H.y, z0 * (1 - s))) + R @ q, R
    Q, REL, PREL, VREL, TL, RAD = [], [], [], [], [], []
    for i in range(n):
        lt, kind = tris[min(len(tris) - 1, bisect.bisect(cum, rnd.random() * tot))]
        a, b = rnd.random(), rnd.random()
        if a + b > 1:
            a, b = 1 - a, 1 - b
        v0, v1, v2 = (me.vertices[j].co for j in lt.vertices)
        p = mw @ (v0 + (v1 - v0) * a + (v2 - v0) * b)
        q = p - H
        theta = rnd.uniform(26.0, 60.0) if kind == 0 else (rnd.uniform(64.0, 89.0) if kind == 1 else rnd.uniform(20.0, 50.0))
        s_r = theta / 90.0
        t_r = ta + (tb - ta) * inv_ss(s_r)
        pr, R = pose(q, s_r)
        down = -(R @ Vector((0.0, 0.0, 1.0)))                    # down the face, towards the hinge
        v = down * rnd.uniform(0.4, 1.4) + face_n * rnd.uniform(0.05, 0.5) + axis * rnd.uniform(-0.15, 0.15)
        # landing time on the ground (z = 0.006) under gravity
        A_, B_, C_ = -4.905, v.z, pr.z - 0.006
        disc = B_ * B_ - 4 * A_ * C_
        t_land = max(0.0, (-B_ - math.sqrt(max(0.0, disc))) / (2 * A_))
        Q.append(q); REL.append(t_r); PREL.append(pr); VREL.append(v); TL.append(t_land)
        RAD.append(rnd.uniform(0.006, 0.014) if rnd.random() > 0.06 else rnd.uniform(0.016, 0.03))
    ev.to_mesh_clear()
    pm = bpy.data.meshes.new("TL_Y1997_SandSlidePts"); pm.from_pydata([tuple(H)] * n, [], [])
    for nm, typ, vals in (("q", "FLOAT_VECTOR", Q), ("p_rel", "FLOAT_VECTOR", PREL), ("v_rel", "FLOAT_VECTOR", VREL),
                          ("rel", "FLOAT", REL), ("t_land", "FLOAT", TL), ("rad", "FLOAT", RAD)):
        at = pm.attributes.new(nm, typ, "POINT")
        for i, val in enumerate(vals):
            if typ == "FLOAT":
                at.data[i].value = val
            else:
                at.data[i].vector = tuple(val)
    g = sc01_fx.G("TL_Y1997_SandSlide")
    N, L = g.N, g.L

    def att(nm, vec=False):
        a_ = N.new("GeometryNodeInputNamedAttribute"); a_.data_type = "FLOAT_VECTOR" if vec else "FLOAT"
        a_.inputs["Name"].default_value = nm
        return a_.outputs["Attribute"]

    def vmath(o, a, b=None, sc=None):
        n_ = N.new("ShaderNodeVectorMath"); n_.operation = o
        L.new(a, n_.inputs[0])
        if b is not None:
            if isinstance(b, (tuple, list)):
                n_.inputs[1].default_value = b
            else:
                L.new(b, n_.inputs[1])
        if sc is not None:
            if isinstance(sc, (int, float)):
                n_.inputs["Scale"].default_value = sc
            else:
                L.new(sc, n_.inputs["Scale"])
        return n_.outputs[0]
    t = g.time
    u = g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("SUBTRACT", t, ta), tb - ta), 0.0), 1.0)
    s_ = g.op("MULTIPLY", g.op("MULTIPLY", u, u), g.op("SUBTRACT", 3.0, g.op("MULTIPLY", u, 2.0)))
    rot = N.new("ShaderNodeVectorRotate"); rot.rotation_type = "AXIS_ANGLE"
    L.new(att("q", True), rot.inputs["Vector"]); rot.inputs["Axis"].default_value = tuple(axis)
    L.new(g.op("SUBTRACT", g.op("MULTIPLY", s_, math.radians(90.0)), math.radians(90.0)), rot.inputs["Angle"])
    hinge = g.xyz(H.x, H.y, g.op("MULTIPLY", g.op("SUBTRACT", 1.0, s_), z0))
    ride = vmath("ADD", rot.outputs[0], hinge)
    dt = g.op("MAXIMUM", g.op("SUBTRACT", t, att("rel")), 0.0)
    dtc = g.op("MINIMUM", dt, att("t_land"))
    fall = vmath("ADD", vmath("ADD", att("p_rel", True), vmath("SCALE", att("v_rel", True), sc=dtc)),
                 g.xyz(0.0, 0.0, g.op("MULTIPLY", g.op("MULTIPLY", dtc, dtc), -4.905)))
    released = g.op("GREATER_THAN", t, att("rel"))
    mixp = N.new("ShaderNodeMix"); mixp.data_type = "VECTOR"
    L.new(released, mixp.inputs["Factor"]); L.new(ride, mixp.inputs["A"]); L.new(fall, mixp.inputs["B"])
    fade = g.op("SUBTRACT", 1.0, g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("SUBTRACT", dt, att("t_land")), 0.9), 0.0), 1.0))
    stir = g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("SUBTRACT", t, ta - 0.6), 0.6), 0.0), 1.0)
    r = g.op("MULTIPLY", g.op("MULTIPLY", att("rad"), stir), g.op("ADD", g.op("SUBTRACT", 1.0, released), g.op("MULTIPLY", released, fade)))
    sp_n = N.new("GeometryNodeSetPosition"); L.new(g.gi.outputs[0], sp_n.inputs["Geometry"]); L.new(mixp.outputs["Result"], sp_n.inputs["Position"])
    m2p = N.new("GeometryNodeMeshToPoints"); L.new(sp_n.outputs[0], m2p.inputs["Mesh"]); L.new(r, m2p.inputs["Radius"])
    mat = sc01_fx.mat_grain("TL_SandGrain_1997", (0.80, 0.55, 0.33), 0.6, 0.5)
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat; L.new(m2p.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], g.go.inputs[0])
    ob = bpy.data.objects.new("TL_Y1997_SandSlide", pm); coll.objects.link(ob)
    md = ob.modifiers.new("GN", "NODES"); md.node_group = g.ng
    return ob
