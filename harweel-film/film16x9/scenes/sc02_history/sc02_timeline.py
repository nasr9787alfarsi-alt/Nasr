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
YAWS = {1997: 18.0, 2004: -40.0, 2014: -76.8, 2019: -79.1, 2024: -80.7}   # 1997 faces south: the low sun (azimuth
#                                     15 deg, elevation 8 deg) rakes across its face and shows the cast sand; the later
#                                     years turn west, to face the held wide view (f698-718) from which they are seen
DORMANT_SCALE = 1.6                 # 2014 / 2019 / 2024 are 1.6x the size: seen only from far off, they stay readable
Y_OFF = 6.0                         # the years stand 6 m north of the seam
H_YEAR = 3.2                        # nominal numeral height (m) used to size the type
H_FIG, FIG_BASE = 2.38, -0.086      # the figures as built (measured, local y): 2.38 m from base (y = -0.086) to top

AMBER = (1.0, 0.50, 0.11)
WARM = (1.0, 0.80, 0.50)
# the hourglass rim is not a circle: slumped, scalloped sand (k lobes, amplitude, phase). Shared by the funnel mesh and
# by the ground and seam materials that cut the hole, so the rim and the hole always match.
FUNNEL_WOB = ((3, 0.055, 0.4), (5, 0.035, 1.9), (8, 0.022, 4.1), (13, 0.012, 2.7))


def wob(theta):
    return 1.0 + sum(a * math.sin(k * theta + p) for k, a, p in FUNNEL_WOB)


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

    def funnel_hole(self, wx, wy, scale=0.985):
        """1 inside the (irregular) hourglass rim at radius funnel_r around the 1997 point, else 0."""
        dx = self.op("SUBTRACT", wx, X97); dy = self.op("SUBTRACT", wy, SY)
        d = self.op("SQRT", self.op("ADD", self.op("MULTIPLY", dx, dx), self.op("MULTIPLY", dy, dy)))
        th = self.n("ShaderNodeMath", operation="ARCTAN2"); self._set(th.inputs[0], dy); self._set(th.inputs[1], dx)
        w = 1.0
        for k, a, p in FUNNEL_WOB:
            w = self.op("ADD", w, self.op("MULTIPLY", self.op("SINE", self.op("ADD", self.op("MULTIPLY", th.outputs[0], float(k)), p)), a))
        return self.op("LESS_THAN", d, self.op("MULTIPLY", self.op("MULTIPLY", self.attr("funnel_r"), scale), w))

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
    # the same irregular front as the compositor's dissolve (RING_NOISE), so the light on the sand sits exactly where
    # the present day gives way: a broken, uneven band, never a clean circle
    wpos = s.n("ShaderNodeCombineXYZ"); s.L.new(wx, wpos.inputs[0]); s.L.new(wy, wpos.inputs[1]); s.L.new(wz, wpos.inputs[2])
    d = s.op("ADD", d, ring_noise_shader(s, wpos.outputs[0]))
    brk = E.noise(s.N, s.L, wpos.outputs[0], 0.35, 3, 0.6).outputs["Fac"]
    band = s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", s.op("SUBTRACT", d, R), 2.4), 2.0), -1.0))
    band = s.op("MULTIPLY", band, s.mr(brk, 0.30, 0.70, 0.25, 1.15))
    trail = s.op("MULTIPLY", s.op("LESS_THAN", d, R), s.op("EXPONENT", s.op("DIVIDE", s.op("SUBTRACT", d, R), 10.0)))
    ring = s.op("MULTIPLY", s.op("ADD", band, s.op("MULTIPLY", trail, 0.05)), rg)
    em = s.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.68, 0.36, 1)
    s.L.new(s.op("MULTIPLY", ring, 1.25), em.inputs["Strength"])
    add = s.n("ShaderNodeAddShader"); s.L.new(prev, add.inputs[0]); s.L.new(em.outputs[0], add.inputs[1])
    # a soft pool of light around the 1997 point while the year rises (light leaking up through the sand)
    dyy = s.op("SUBTRACT", wy, SY + Y_OFF * 0.55)
    dp = s.op("SQRT", s.op("ADD", s.op("MULTIPLY", dx, dx), s.op("MULTIPLY", s.op("MULTIPLY", dyy, dyy), 3.0)))
    pool = s.op("MULTIPLY", s.op("EXPONENT", s.op("MULTIPLY", s.op("DIVIDE", dp, 3.2), -1.0)), s.attr("y97_pool"))
    em2 = s.n("ShaderNodeEmission"); em2.inputs["Color"].default_value = (1.0, 0.66, 0.32, 1)
    s.L.new(s.op("MULTIPLY", pool, 2.2), em2.inputs["Strength"])
    add2 = s.n("ShaderNodeAddShader"); s.L.new(add.outputs[0], add2.inputs[0]); s.L.new(em2.outputs[0], add2.inputs[1])
    # (3) the hourglass funnel opens at the 1997 point: the sand is cut away inside funnel_r
    hole = s.funnel_hole(wx, wy, 0.985)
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
    hole = s.funnel_hole(wx, wy, 1.0)
    tr = s.n("ShaderNodeBsdfTransparent"); mx = s.n("ShaderNodeMixShader")
    s.L.new(hole, mx.inputs[0]); s.L.new(em.outputs[0], mx.inputs[1]); s.L.new(tr.outputs[0], mx.inputs[2])
    out(m, s, mx.outputs[0], haze=True)
    cu.materials.append(m)
    core = bpy.data.objects.new("TL_SeamCore", cu); coll.objects.link(core)
    core.visible_shadow = False
    year_ticks(coll, height)
    return fur, core


def year_ticks(coll, height):
    """One small mark across the seam for every year from 1997 to 2024 (8 m apart), longer at the five milestones, so the
    spacing reads as TIME: the audience can count the years between two milestones. Marks west of now_x (the past) glow;
    marks ahead are faint. Nothing is marked before 1997 or after 2024."""
    me = bpy.data.meshes.new("TL_YearTicks"); bm = bmesh.new()
    for yr in range(1997, 2025):
        x = X97 + (yr - 1997) * PER_YEAR
        half = 0.62 if yr in XY else 0.34
        z = height(x) + 0.045
        bmesh.ops.create_cube(bm, size=1.0, matrix=__import__("mathutils").Matrix.LocRotScale(
            Vector((x, SY, z)), None, Vector((0.05, 2 * half, 0.014))))
    bm.to_mesh(me); bm.free()
    m, s = new_mat("TL_YearTick")
    _, wx, wy, _ = s.world()
    nowx = s.attr("now_x")
    past = s.mr(wx, s.op("ADD", nowx, 1.0), s.op("SUBTRACT", nowx, 1.0))
    em = s.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.86, 0.66, 1)
    s.L.new(s.op("MULTIPLY", s.op("ADD", 0.5, s.op("MULTIPLY", past, 2.6)), s.attr("seam_on")), em.inputs["Strength"])
    tr = s.n("ShaderNodeBsdfTransparent"); mx = s.n("ShaderNodeMixShader")
    s.L.new(s.funnel_hole(wx, wy, 1.0), mx.inputs[0]); s.L.new(em.outputs[0], mx.inputs[1]); s.L.new(tr.outputs[0], mx.inputs[2])
    out(m, s, mx.outputs[0])
    me.materials.append(m)
    ob = bpy.data.objects.new("TL_YearTicks", me); coll.objects.link(ob); ob.visible_shadow = False
    return ob


# ------------------------------------------------------------------------------------------------ typography
def year_object(text, name, coll, mat, size=H_YEAR / 0.727, extrude=0.26, bevel=0.035, voxel=0.03, disp=0.0, inset=0.0):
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
    if inset > 0:     # an inner body: the surface moved inwards along its normals (no texture: uniform offset)
        im = ob.modifiers.new("Inset", "DISPLACE"); im.mid_level = 0.0; im.strength = -inset
    if disp > 0:
        tx = bpy.data.textures.new(name + "_grain", "CLOUDS"); tx.noise_scale = 0.35; tx.noise_depth = 2
        dm = ob.modifiers.new("Cast", "DISPLACE"); dm.texture = tx; dm.strength = disp; dm.mid_level = 0.5; dm.texture_coords = "LOCAL"
    me.materials.append(mat)
    ob.rotation_euler = (math.radians(90), 0.0, YAW)
    return ob


def place(ob, year, z=0.0, tilt=(0.0, 0.0)):
    ob.location = (XY[year], SY + Y_OFF, z)
    ob.rotation_euler = (math.radians(90 + tilt[0]), math.radians(tilt[1]), math.radians(YAWS[year]))


def sand_layers(s, co, y):
    """Shared look of the sand-cast years (stylised, not photographic): soft horizontal compaction layers (the sand was
    packed in courses, like rammed earth), a gentle large-scale tone change, and a fine even grain. Returns
    (base colour socket, height socket for the bump)."""
    warp = E.noise(s.N, s.L, co, 0.6, 2, 0.5)
    yy = s.op("ADD", y, s.op("MULTIPLY", warp.outputs["Fac"], 0.10))
    course = s.op("SINE", s.op("MULTIPLY", yy, 2 * math.pi / 0.21))                    # courses about 21 cm high
    band = s.mr(course, -0.2, 0.9)
    mac = E.noise(s.N, s.L, co, 0.7, 3, 0.5)
    base = E.ramp(s.N, s.L, mac.outputs["Fac"], [(0.3, (0.66, 0.40, 0.21)), (0.7, (0.80, 0.54, 0.31))])
    col = s.mix(s.op("MULTIPLY", band, 0.35), base.outputs[0], (0.88, 0.66, 0.42))      # lighter, drier top of each course
    grain = s.n("ShaderNodeTexWhiteNoise", noise_dimensions="3D")
    gsc = s.n("ShaderNodeVectorMath", operation="SCALE"); s.L.new(co, gsc.inputs[0]); gsc.inputs["Scale"].default_value = 260.0
    s.L.new(gsc.outputs[0], grain.inputs["Vector"])
    h = s.op("ADD", s.op("MULTIPLY", band, 0.5), s.op("MULTIPLY", grain.outputs["Value"], 0.25))
    return col, h


def mat_sandcast():
    """1997: desert sand cast into the year, in soft compacted courses; warm light leaks through hairline cracks
    (y97_glow): the oil hidden below."""
    m, s = new_mat("TL_Year1997_SandCast")
    co, x, y, z = s.xyz("Object")
    col, h = sand_layers(s, co, y)
    # cracks: thin, irregular cell edges, only in patches
    warp = E.noise(s.N, s.L, co, 1.3, 3, 0.6)
    wco = s.n("ShaderNodeMix", data_type="VECTOR"); wco.inputs["Factor"].default_value = 0.35
    s.L.new(co, wco.inputs["A"]); s.L.new(warp.outputs["Color"], wco.inputs["B"])
    cv = s.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); cv.inputs["Scale"].default_value = 2.4
    s.L.new(wco.outputs["Result"], cv.inputs["Vector"])
    patch = E.noise(s.N, s.L, co, 0.55, 2, 0.5)
    crack = s.op("MULTIPLY", s.mr(cv.outputs["Distance"], 0.012, 0.0), s.mr(patch.outputs["Fac"], 0.52, 0.64))
    glow = s.attr("y97_glow")
    b = E.principled(s.N, None, 0.9, 0.0, 0.3)
    b.inputs["Sheen Weight"].default_value = 0.35; b.inputs["Sheen Tint"].default_value = (1.0, 0.82, 0.62, 1)
    s.L.new(s.mix(s.op("MULTIPLY", crack, 0.85), col, (0.35, 0.18, 0.08)), b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (1.0, 0.50, 0.16, 1)
    lowglow = s.op("MULTIPLY", s.mr(y, 0.9, 0.0), 0.3)
    s.L.new(s.op("MULTIPLY", s.op("ADD", s.op("MULTIPLY", crack, 7.0), lowglow), glow), b.inputs["Emission Strength"])
    nb = E.bump(s.N, s.L, h, 0.3, 0.006)
    nb = E.bump(s.N, s.L, s.op("MULTIPLY", crack, -1.0), 0.6, 0.01, normal=nb)
    s.L.new(nb, b.inputs["Normal"])
    return out(m, s, b.outputs[0])


def mat_glass2004():
    """2004, the vessel: clear glass (true refraction, fresnel reflections, a faint cool tint at grazing angles, as thick
    glass has). It forms from the sand upwards (y04_shell) with a soft bright edge at the forming level. Shadow rays pass
    through almost untinted, so the empty vessel casts a light shadow and the oil inside casts its own."""
    m, s = new_mat("TL_Year2004_Glass")
    co, x, y, z = s.xyz("Object")
    lw = s.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.3
    tint = s.mix(s.op("POWER", lw.outputs["Facing"], 2.0), (0.98, 0.99, 0.985), (0.80, 0.93, 0.90))
    g = E.principled(s.N, None, 0.012, 0.0, 0.5)
    s.L.new(tint, g.inputs["Base Color"])
    g.inputs["Transmission Weight"].default_value = 1.0; g.inputs["IOR"].default_value = 1.47
    sl = s.op("ADD", s.op("MULTIPLY", s.attr("y04_shell"), H_FIG + 0.12), FIG_BASE)
    shown = s.mr(y, s.op("ADD", sl, 0.02), s.op("SUBTRACT", sl, 0.02))
    forming = s.op("MULTIPLY", s.op("LESS_THAN", s.attr("y04_shell"), 0.999), s.op("GREATER_THAN", s.attr("y04_shell"), 0.002))
    fedge = s.op("MULTIPLY", s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", s.op("SUBTRACT", y, sl), 0.045), 2.0), -1.0)), forming)
    fe = s.n("ShaderNodeEmission"); fe.inputs["Color"].default_value = (1.0, 0.93, 0.80, 1); s.L.new(s.op("MULTIPLY", fedge, 5.0), fe.inputs["Strength"])
    add = s.n("ShaderNodeAddShader"); s.L.new(g.outputs[0], add.inputs[0]); s.L.new(fe.outputs[0], add.inputs[1])
    vis = s.n("ShaderNodeMixShader"); s.L.new(s.op("MAXIMUM", shown, s.op("MINIMUM", fedge, 1.0)), vis.inputs[0])
    tr = s.n("ShaderNodeBsdfTransparent"); s.L.new(tr.outputs[0], vis.inputs[1]); s.L.new(add.outputs[0], vis.inputs[2])
    sh = s.n("ShaderNodeBsdfTransparent"); s.L.new(s.mix(shown, (1.0, 1.0, 1.0), (0.90, 0.92, 0.90)), sh.inputs["Color"])
    lp = s.n("ShaderNodeLightPath")
    fin = s.n("ShaderNodeMixShader"); s.L.new(lp.outputs["Is Shadow Ray"], fin.inputs[0])
    s.L.new(vis.outputs[0], fin.inputs[1]); s.L.new(sh.outputs[0], fin.inputs[2])
    return out(m, s, fin.outputs[0])


def mat_oil2004():
    """2004, the oil inside the vessel (a body 4 cm inside the glass): dark, glossy crude that glows amber where the low
    sun shines through its thin edges. It fills from the bottom (y04_fill), with a bright line at the oil surface."""
    m, s = new_mat("TL_Year2004_Oil")
    co, x, y, z = s.xyz("Object")
    lvl = s.op("ADD", s.op("MULTIPLY", s.attr("y04_fill"), H_FIG), FIG_BASE)       # y04_fill = fraction of the figure height
    below = s.mr(y, s.op("ADD", lvl, 0.012), s.op("SUBTRACT", lvl, 0.012))
    # crude is near-black and glossy; its colour shows only where it is thin and the low sun comes through (amber-brown)
    oil = E.principled(s.N, (0.011, 0.007, 0.004), 0.05, 0.0, 0.6, coat=0.8)
    trl = s.n("ShaderNodeBsdfTranslucent"); trl.inputs["Color"].default_value = (0.50, 0.25, 0.06, 1)
    body = s.n("ShaderNodeMixShader"); body.inputs[0].default_value = 0.10
    s.L.new(oil.outputs[0], body.inputs[1]); s.L.new(trl.outputs[0], body.inputs[2])
    lw = s.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.45
    rim = s.n("ShaderNodeEmission"); rim.inputs["Color"].default_value = (1.0, 0.60, 0.20, 1)
    s.L.new(s.op("MULTIPLY", s.op("POWER", lw.outputs["Facing"], 3.0), 0.55), rim.inputs["Strength"])
    a1 = s.n("ShaderNodeAddShader"); s.L.new(body.outputs[0], a1.inputs[0]); s.L.new(rim.outputs[0], a1.inputs[1])
    # seen through the open top (above the level the body is cut away): the far inner walls read as the dark surface
    geo = s.n("ShaderNodeNewGeometry")
    back = E.principled(s.N, (0.014, 0.009, 0.005), 0.3, 0.0, 0.2)
    side = s.n("ShaderNodeMixShader"); s.L.new(geo.outputs["Backfacing"], side.inputs[0])
    s.L.new(a1.outputs[0], side.inputs[1]); s.L.new(back.outputs[0], side.inputs[2])
    menis = s.op("MULTIPLY", s.op("EXPONENT", s.op("MULTIPLY", s.op("POWER", s.op("DIVIDE", s.op("SUBTRACT", y, lvl), 0.02), 2.0), -1.0)),
                 s.op("MULTIPLY", s.op("GREATER_THAN", lvl, FIG_BASE + 0.05), s.op("LESS_THAN", lvl, FIG_BASE + H_FIG * 0.99)))
    me_ = s.n("ShaderNodeEmission"); me_.inputs["Color"].default_value = (1.0, 0.76, 0.42, 1); s.L.new(s.op("MULTIPLY", menis, 6.0), me_.inputs["Strength"])
    a2 = s.n("ShaderNodeAddShader"); s.L.new(side.outputs[0], a2.inputs[0]); s.L.new(me_.outputs[0], a2.inputs[1])
    tr = s.n("ShaderNodeBsdfTransparent")
    vis = s.n("ShaderNodeMixShader"); s.L.new(below, vis.inputs[0]); s.L.new(tr.outputs[0], vis.inputs[1]); s.L.new(a2.outputs[0], vis.inputs[2])
    sh = s.n("ShaderNodeBsdfTransparent"); s.L.new(s.mix(below, (1.0, 1.0, 1.0), (0.16, 0.10, 0.05)), sh.inputs["Color"])
    lp = s.n("ShaderNodeLightPath")
    fin = s.n("ShaderNodeMixShader"); s.L.new(lp.outputs["Is Shadow Ray"], fin.inputs[0])
    s.L.new(vis.outputs[0], fin.inputs[1]); s.L.new(sh.outputs[0], fin.inputs[2])
    return out(m, s, fin.outputs[0])


def mat_dormant():
    """2014 / 2019 / 2024 before their time: the same sand-cast family as 1997, unlit, dusted, set into the sand."""
    m, s = new_mat("TL_Year_Dormant")
    co, x, y, z = s.xyz("Object")
    col, h = sand_layers(s, co, y)
    b = E.principled(s.N, None, 0.95, 0.0, 0.25)
    b.inputs["Sheen Weight"].default_value = 0.5; b.inputs["Sheen Tint"].default_value = (1.0, 0.8, 0.6, 1)
    s.L.new(s.mix(0.25, col, (0.70, 0.52, 0.36)), b.inputs["Base Color"])        # a little greyer: dust, not yet lit
    s.L.new(E.bump(s.N, s.L, h, 0.25, 0.006), b.inputs["Normal"])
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
        # one clean outline per field (no inner contours: they read as a map, and the shapes are illustrative anyway)
        obs.append(ribbon(f"TL_Field_{name}", field_loop(c, ab, rot, seed), 0.14 if zal else 0.11, 0.02, coll, m_out))
        # label just outside the outline, on the side facing the camera path
        lp = field_loop(c, ab, rot, seed, 1.0, 8)
        lx, ly = min(lp, key=lambda p: p[1] - 0.3 * p[0])
        obs.append(label(name, f"TL_Label_{name}", coll, (lx - 1.0, ly - 2.4, 0.03), YAW * 0.5, 1.05, lab_z if zal else lab_m))
    # Zalzala soaks dark with oil (oil_fill): a soft radial stain spreading inside its outline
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
    # oil-soaked sand: darker, browner and a little glossy where it is wet; no glow (it must not read as fire or resin)
    wet = E.principled(s.N, (0.045, 0.028, 0.016), 0.22, 0.0, 0.5, coat=0.35)
    tr = s.n("ShaderNodeBsdfTransparent"); mx = s.n("ShaderNodeMixShader"); s.L.new(s.op("MINIMUM", s.op("MULTIPLY", a, 0.85), 0.8), mx.inputs[0])
    s.L.new(tr.outputs[0], mx.inputs[1]); s.L.new(wet.outputs[0], mx.inputs[2])
    out(m, s, mx.outputs[0]); me.materials.append(m)
    fo = bpy.data.objects.new("TL_FieldFill_Zalzala", me); coll.objects.link(fo); fo.visible_shadow = False
    obs.append(fo)
    return obs


# ------------------------------------------------------------------------------------------------ first oil (2004)
WELL = (FIELDS[1][1][0] - 2.0, FIELDS[1][1][1] - 1.5)          # where first oil wells up inside the Zalzala outline


def mat_crude(name, rim=0.6):
    """Crude oil on the sand: dark and glossy, amber where light passes through its thin edges."""
    m, s = new_mat(name)
    oil = E.principled(s.N, (0.04, 0.016, 0.005), 0.06, 0.0, 0.65, coat=0.7)
    lw = s.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    e = s.n("ShaderNodeEmission"); e.inputs["Color"].default_value = (0.75, 0.42, 0.14, 1)
    s.L.new(s.op("MULTIPLY", s.op("POWER", lw.outputs["Facing"], 2.0), rim), e.inputs["Strength"])
    add = s.n("ShaderNodeAddShader"); s.L.new(oil.outputs[0], add.inputs[0]); s.L.new(e.outputs[0], add.inputs[1])
    return out(m, s, add.outputs[0])


def first_oil(scene, coll, height):
    """First oil (2004), from Zalzala: a glossy dome of oil swells up through the sand inside the Zalzala outline
    (oil_rise), then a thread of oil runs from it across the sand to the foot of the 2004 vessel (oil_flow), which then
    fills (y04_fill). The oil that fills the year is visibly the oil from Zalzala."""
    m = mat_crude("TL_Crude", 0.12)
    wx, wy = WELL
    wz = height(wx, wy)
    # the dome: a flattened sphere, half under the sand, swelling with oil_rise
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    me = bpy.data.meshes.new("TL_OilWell"); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(m)
    dome = bpy.data.objects.new("TL_OilWell", me); coll.objects.link(dome)
    dome.location = (wx, wy, wz - 0.05)
    drive(dome, "scale", scene, "oil_rise", "0.001+1.1*v", index=0)
    drive(dome, "scale", scene, "oil_rise", "0.001+1.1*v", index=1)
    drive(dome, "scale", scene, "oil_rise", "0.001+0.32*v", index=2)
    # the thread: a gently curving rivulet down to the back of the 2004 base (the vessel fills from there)
    yaw = math.radians(YAWS[2004])
    # it runs south, past the right-hand end of the figures, and round in front of them, where it pools (in view)
    ux, uy = math.cos(yaw), math.sin(yaw)                      # along the text
    nx_, ny_ = math.sin(yaw), -math.cos(yaw)                   # out of its face
    bx, by = XY[2004] + 3.4 * ux + 1.0 * nx_, SY + Y_OFF + 3.4 * uy + 1.0 * ny_
    ctrl = [(wx, wy), (wx + 2.4, wy - 4.5), (wx + 3.8, wy - 9.5), (wx + 3.6, wy - 13.6), (bx + 0.9, by + 0.3), (bx, by)]
    cu = bpy.data.curves.new("TL_OilThread", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = 0.24; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("NURBS"); sp.points.add(len(ctrl) - 1); sp.use_endpoint_u = True; sp.order_u = 4
    for pt, (x, y) in zip(sp.points, ctrl):
        pt.co = (x, y, height(x, y) - 0.15, 1.0)            # a tube sunk in the sand reads as a flat rivulet
    cu.bevel_factor_mapping_end = "RESOLUTION"; cu.use_path = True
    cu.materials.append(m)
    th = bpy.data.objects.new("TL_OilThread", cu); coll.objects.link(th)
    drive(cu, "bevel_factor_end", scene, "oil_flow", "max(0.001, v)")
    th.scale = (1.0, 1.0, 0.5)                                # flattened: a glossy ribbon ~0.4 m wide on the sand
    th.location.z = 0.0
    # its head: a rounded bead of oil that leads the flow (it rides the same curve), so the movement reads
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.24)
    me = bpy.data.meshes.new("TL_OilHead"); bm.to_mesh(me); bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True
    me.materials.append(m)
    hd = bpy.data.objects.new("TL_OilHead", me); coll.objects.link(hd)
    fp = hd.constraints.new("FOLLOW_PATH"); fp.target = th; fp.use_fixed_location = True
    drive(fp, "offset_factor", scene, "oil_flow", "min(max(v, 0.0), 1.0)")
    drive(hd, "scale", scene, "oil_flow", "0.001+min(1, v*25)*(1-0.4*max(0, v-0.9)*10)", index=0)
    drive(hd, "scale", scene, "oil_flow", "0.001+min(1, v*25)*(1-0.4*max(0, v-0.9)*10)", index=1)
    drive(hd, "scale", scene, "oil_flow", "0.001+0.34*min(1, v*25)", index=2)
    # the pool: where the flow arrives the oil gathers round the foot of 2004 (spreading out from the arrival point,
    # along the base of the figures), before it rises inside the glass
    import random
    rnd = random.Random(2004)
    cx, cy = XY[2004] + 0.3 * ux + 0.75 * nx_, SY + Y_OFF + 0.3 * uy + 0.75 * ny_   # the pool: along the front of the base
    ph = [rnd.uniform(0, 6.283) for _ in range(4)]
    bm = bmesh.new(); ring = []
    cz = height(cx, cy)
    for i in range(96):
        a = 6.2832 * i / 96
        w = 1.0 + 0.14 * math.sin(3 * a + ph[0]) + 0.08 * math.sin(5 * a + ph[1]) + 0.05 * math.sin(9 * a + ph[2])
        px_, py_ = 4.3 * w * math.cos(a), 1.05 * w * math.sin(a)
        ring.append(bm.verts.new((cx + px_ * ux + py_ * nx_ - bx, cy + px_ * uy + py_ * ny_ - by, 0.0)))
    cv = bm.verts.new((cx - bx, cy - by, 0.035))
    for i in range(96):
        bm.faces.new((cv, ring[i], ring[(i + 1) % 96])).smooth = True
    me = bpy.data.meshes.new("TL_OilPool"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    pool = bpy.data.objects.new("TL_OilPool", me); coll.objects.link(pool)
    pool.location = (bx, by, cz + 0.012)                      # scaled from the arrival point
    for i_ in (0, 1):
        drive(pool, "scale", scene, "oil_pool", "0.001+v", index=i_)
    drive(pool, "scale", scene, "oil_pool", "0.001+min(1, v*3)", index=2)
    pool.visible_shadow = False
    # a soft light at the well while the oil comes up (not seen by the camera): it puts a highlight on the wet dome
    ld = bpy.data.lights.new("TL_FirstOil_Light", "POINT"); ld.color = (1.0, 0.86, 0.70); ld.shadow_soft_size = 0.6
    lo = bpy.data.objects.new("TL_FirstOil_Light", ld); coll.objects.link(lo); lo.location = (wx, wy - 1.0, wz + 0.8)
    drive(ld, "energy", scene, "oil_rise", "90*min(1, v*3)")     # a highlight on the dome, not a glow
    lo.visible_camera = False
    return dome, th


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


def ring_noise_gn(g, vec):
    """RING_NOISE in Geometry Nodes (same noise as the compositor and the ground light)."""
    tot = None
    for sc_, det, amp in RING_NOISE:
        n_ = g.N.new("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = sc_; n_.inputs["Detail"].default_value = det
        g.L.new(vec, n_.inputs["Vector"])
        t_ = g.op("MULTIPLY", g.op("SUBTRACT", n_.outputs["Fac"], 0.5), amp)
        tot = t_ if tot is None else g.op("ADD", tot, t_)
    return tot


def ring_curtain(scene, coll):
    """The front of the time ring as a physical event, not a wipe: a low, rolling wall of sand dust, lit from below by
    the ring's light, riding exactly on the dissolve front (same lean, same irregular edge). Where it passes, the
    present day is gone. Four thin sheets (two behind the front, two ahead of it), shaded as billowing, sunlit,
    semi-transparent dust; never dense enough to be written into the Position pass (alpha stays below the 0.5
    threshold), so it shows identically in both layers and never disturbs the mix. In both view layers."""
    import numpy as np
    nseg = 1024
    zs = (-1.0, 0.0, 0.6, 1.3, 2.1, 3.1, 4.4, 6.0, 8.0)
    offs = (-3.2, -1.3, 0.3, 1.6)
    th = np.linspace(0.0, 2 * math.pi, nseg, endpoint=False)
    verts, faces = [], []
    for o_ in offs:
        base = len(verts)
        for z_ in zs:
            verts += [(t_, z_, o_) for t_ in th]
        for j in range(len(zs) - 1):
            for k in range(nseg):
                a = base + j * nseg + k; b = base + j * nseg + (k + 1) % nseg
                faces.append((a, b, b + nseg, a + nseg))
    me = bpy.data.meshes.new("TL_RingCurtain"); me.from_pydata(verts, [], faces)
    vz = np.array(verts, dtype=np.float32)
    for nm, col in (("zh", 1), ("off", 2)):
        at = me.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", vz[:, col].copy())
    g = sc01_fx.G("TL_RingCurtain")
    R, ident = gn_input(g, "R")
    sp = g.N.new("ShaderNodeSeparateXYZ"); g.L.new(g.N.new("GeometryNodeInputPosition").outputs[0], sp.inputs[0])
    t_, zh, off = sp.outputs[0], sp.outputs[1], sp.outputs[2]
    hs = g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("ADD", R, 3.0), 22.0), 0.2), 1.0)    # small when the ring is born
    zz = g.op("MULTIPLY", zh, hs)
    rb = g.op("MAXIMUM", g.op("ADD", g.op("ADD", R, off), g.op("MULTIPLY", g.op("MAXIMUM", zz, 0.0), RING_TOP_FIRST)), 0.2)
    p0 = g.xyz(g.op("ADD", X97, g.op("MULTIPLY", rb, g.op("COSINE", t_))), g.op("ADD", SY, g.op("MULTIPLY", rb, g.op("SINE", t_))), 0.0)
    r = g.op("MAXIMUM", g.op("SUBTRACT", rb, ring_noise_gn(g, p0)), 0.2)
    pos = g.xyz(g.op("ADD", X97, g.op("MULTIPLY", r, g.op("COSINE", t_))), g.op("ADD", SY, g.op("MULTIPLY", r, g.op("SINE", t_))), zz)
    spn = g.N.new("GeometryNodeSetPosition"); g.L.new(g.gi.outputs[0], spn.inputs["Geometry"]); g.L.new(pos, spn.inputs["Position"])
    g.L.new(spn.outputs[0], g.go.inputs[0])
    # the dust
    m, s = new_mat("TL_RingDust")
    _, wx, wy, wz = s.world()
    zha = s.n("ShaderNodeAttribute"); zha.attribute_type = "GEOMETRY"; zha.attribute_name = "zh"
    ofa = s.n("ShaderNodeAttribute"); ofa.attribute_type = "GEOMETRY"; ofa.attribute_name = "off"
    zhv, ofv = zha.outputs["Fac"], ofa.outputs["Fac"]
    tm = s.attr("fx_time")
    v1 = s.n("ShaderNodeCombineXYZ"); s.L.new(s.op("MULTIPLY", wx, 0.10), v1.inputs[0]); s.L.new(s.op("MULTIPLY", wy, 0.10), v1.inputs[1])
    s.L.new(s.op("SUBTRACT", s.op("MULTIPLY", wz, 0.24), s.op("MULTIPLY", tm, 0.55)), v1.inputs[2])
    v2 = s.n("ShaderNodeCombineXYZ"); s.L.new(s.op("MULTIPLY", wx, 0.45), v2.inputs[0]); s.L.new(s.op("MULTIPLY", wy, 0.45), v2.inputs[1])
    s.L.new(s.op("SUBTRACT", s.op("MULTIPLY", wz, 0.65), s.op("MULTIPLY", tm, 1.4)), v2.inputs[2])
    n1 = E.noise(s.N, s.L, v1.outputs[0], 1.0, 4, 0.6).outputs["Fac"]
    n2 = E.noise(s.N, s.L, v2.outputs[0], 1.0, 3, 0.55).outputs["Fac"]
    billow = s.op("ADD", s.op("MULTIPLY", n1, 0.7), s.op("MULTIPLY", n2, 0.3))
    hp = s.op("EXPONENT", s.op("DIVIDE", s.op("MAXIMUM", zhv, 0.0), -2.3))
    dens = s.op("MULTIPLY", s.mr(billow, 0.36, 0.70), hp)
    dens = s.op("MULTIPLY", dens, s.mr(ofv, -3.2, 0.3, 0.55, 1.0))
    alpha = s.op("MINIMUM", s.op("MULTIPLY", s.op("MULTIPLY", dens, s.attr("ring_glow")), 0.42), 0.42)
    dif = s.n("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (0.90, 0.72, 0.52, 1)
    trl = s.n("ShaderNodeBsdfTranslucent"); trl.inputs["Color"].default_value = (0.95, 0.74, 0.50, 1)
    dm = s.n("ShaderNodeMixShader"); dm.inputs[0].default_value = 0.45; s.L.new(dif.outputs[0], dm.inputs[1]); s.L.new(trl.outputs[0], dm.inputs[2])
    em = s.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.70, 0.40, 1)
    s.L.new(s.op("MULTIPLY", s.op("ADD", 0.35, s.op("MULTIPLY", s.op("EXPONENT", s.op("DIVIDE", s.op("MAXIMUM", zhv, 0.0), -1.0)), 1.6)),
                 s.attr("ring_glow")), em.inputs["Strength"])
    ad = s.n("ShaderNodeAddShader"); s.L.new(dm.outputs[0], ad.inputs[0]); s.L.new(em.outputs[0], ad.inputs[1])
    tr = s.n("ShaderNodeBsdfTransparent")
    mx = s.n("ShaderNodeMixShader"); s.L.new(alpha, mx.inputs[0]); s.L.new(tr.outputs[0], mx.inputs[1]); s.L.new(ad.outputs[0], mx.inputs[2])
    out(m, s, mx.outputs[0], haze=False)     # no aerial-haze mix: it would turn the transparent parts into haze
    me.materials.append(m)
    ob = bpy.data.objects.new("TL_RingCurtain", me); coll.objects.link(ob)
    md = ob.modifiers.new("GN", "NODES"); md.node_group = g.ng
    drive(ob, f'modifiers["GN"].properties.inputs.{ident}.value', scene, "ring_r", "v")
    ob.visible_shadow = False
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
    r = g.op("SUBTRACT", r, ring_noise_gn(g, g.xyz(g.op("ADD", X97, g.op("MULTIPLY", r, g.op("COSINE", th))),
                                                   g.op("ADD", SY, g.op("MULTIPLY", r, g.op("SINE", th))), 0.0)))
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


FUNNEL_CHUTES = [2 * math.pi * i / 9 + 0.21 * math.sin(i * 2.3) for i in range(9)]   # avalanche chutes on the slope


RING_TOP_FIRST = 0.35     # the ring front leans outward: higher parts are reached first (the plant erodes from the top)
# the front is never a clean circle: world-fixed noise added to the ring distance (compositor, ground light and dust
# curtain all use these numbers): (scale, detail, metres of displacement)
RING_NOISE = ((0.08, 2.0, 7.0), (0.9, 3.0, 1.4))


def ring_noise_shader(s, vec):
    """RING_NOISE as shader nodes on a world-position vector (returns metres to add to the ring distance)."""
    tot = None
    for sc_, det, amp in RING_NOISE:
        n_ = s.n("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = sc_; n_.inputs["Detail"].default_value = det
        s.L.new(vec, n_.inputs["Vector"])
        t_ = s.op("MULTIPLY", s.op("SUBTRACT", n_.outputs["Fac"], 0.5), amp)
        tot = t_ if tot is None else s.op("ADD", tot, t_)
    return tot


def ring_metric(x, y, z):
    """Distance used by the time ring (compositor and grains must agree): horizontal distance from the 1997 point,
    minus RING_TOP_FIRST x height."""
    import numpy as np
    return np.hypot(x - X97, y - SY) - RING_TOP_FIRST * np.maximum(z, 0.0)


THIN_A, THIN_B = 0.06, 0.50           # plant_crumble: seconds after letting go when a grain starts to thin / is gone


def plant_crumble(scene, coll, objs, ring_frames, ring_radii, cam_ref, n=500000, seed=1997):
    """The plant does not vanish: as the time ring reaches each part of it, that part crumbles into sand. Grains are
    sampled on the real plant surfaces (more on the faces turned towards the camera path), let go at the moment the
    ring's dissolve reaches them (same metric as the compositor), glow briefly with the ring's light, are carried
    outward by the 'wind of time' and fall, thinning into the dust within about 1.3 s. They live in the 1997 layer
    only, so each grain appears exactly where the present-day surface has just dissolved. Analytic Geometry Nodes, no
    cache."""
    import numpy as np
    rng = np.random.default_rng(seed)
    dg = bpy.context.evaluated_depsgraph_get()
    P, NR, W = [], [], []
    C = np.array(cam_ref)
    for ob in objs:
        ev = ob.evaluated_get(dg); me = ev.to_mesh()
        me.calc_loop_triangles()
        nt = len(me.loop_triangles)
        if nt == 0:
            ev.to_mesh_clear(); continue
        nv = len(me.vertices)
        co = np.empty(nv * 3, dtype=np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3).astype(np.float64)
        tri = np.empty(nt * 3, dtype=np.int32); me.loop_triangles.foreach_get("vertices", tri); tri = tri.reshape(-1, 3)
        M = np.array(ob.matrix_world)
        wco = co @ M[:3, :3].T + M[:3, 3]
        a, b, c = wco[tri[:, 0]], wco[tri[:, 1]], wco[tri[:, 2]]
        cr = np.cross(b - a, c - a); area = 0.5 * np.linalg.norm(cr, axis=1); nrm = cr / np.maximum(2 * area[:, None], 1e-9)
        cen = (a + b + c) / 3.0
        to_c = C - cen; dist = np.linalg.norm(to_c, axis=1); to_c /= dist[:, None]
        facing = np.clip(np.abs((nrm * to_c).sum(1)), 0.15, 1.0)
        w = area * facing / (1.0 + dist / 60.0) ** 2      # far parts (seen small) get few grains: they go to dust
        P.append((a, b, c)); NR.append(nrm); W.append(w)
        ev.to_mesh_clear()
    A = np.concatenate([p[0] for p in P]); B = np.concatenate([p[1] for p in P]); Cc = np.concatenate([p[2] for p in P])
    NRM = np.concatenate(NR); Wt = np.concatenate(W)
    idx = rng.choice(len(Wt), size=n, p=Wt / Wt.sum())
    u, v = rng.random(n), rng.random(n)
    flip = u + v > 1; u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    pts = A[idx] + (B[idx] - A[idx]) * u[:, None] + (Cc[idx] - A[idx]) * v[:, None]
    nrm = NRM[idx]
    d = ring_metric(pts[:, 0], pts[:, 1], pts[:, 2])
    # each grain lets go a little after the front passes (up to 0.22 s): a part is never all in the air at once, so the
    # falling sand never keeps the shape of what it was (no ghost of the plant)
    t_rel = np.interp(d, ring_radii, ring_frames) / FPS + rng.uniform(-0.02, 0.22, n) \
        + rng.uniform(0.0, 0.3, n) * np.clip(pts[:, 2] / 40.0, 0.0, 1.0)      # high up (stacks), spread wider still
    radial = np.stack([pts[:, 0] - X97, pts[:, 1] - SY, np.zeros(n)], 1)
    radial /= np.maximum(np.linalg.norm(radial, axis=1, keepdims=True), 1e-6)
    # most of the sand pours down where it was (the structure collapses into a heap); a part is caught by the
    # front's gust and carried outward with the dust curtain
    # front's gust and carried outward with the dust; the gust shears with height (tall parts lean over and break up at
    # once: no standing column of grains), and every grain gets its own turbulent push
    blown = rng.random(n) < 0.55
    zc0 = np.maximum(pts[:, 2], 0.0)
    shear = np.clip(zc0 * 0.4, 0.0, 12.0)
    vel = radial * (np.where(blown, rng.uniform(2.5, 7.0, n), rng.uniform(0.4, 1.6, n)) + shear)[:, None] \
        + nrm * rng.uniform(0.2, 1.0, n)[:, None] + rng.normal(0.0, 2.2, (n, 3))
    vel[:, 2] += np.where(blown, rng.uniform(0.3, 1.4, n), rng.uniform(-0.6, 0.2, n))
    # full gravity: with gravity eased (first pass) the sand from the 40 m stacks took about 4 s to land, and the plant
    # hung behind the rising 1997 as a ghost of itself
    g_eff = 9.81
    zc = np.maximum(pts[:, 2], 0.0)
    t_land = (vel[:, 2] + np.sqrt(vel[:, 2] ** 2 + 2 * g_eff * (zc + 0.02))) / g_eff
    big = rng.random(n) < 0.15
    rad = np.where(big, rng.uniform(0.05, 0.10, n), rng.uniform(0.025, 0.055, n))
    # seen from 40-150 m a 5 cm grain is far below a pixel and the cloud reads as a ghost: grains far from the
    # camera's path are drawn larger, so the falling sand keeps a readable body
    rad *= np.clip(np.linalg.norm(pts - C, axis=1) / 45.0, 1.0, 1.4)
    pm = bpy.data.meshes.new("TL_PlantCrumblePts")
    pm.vertices.add(n); pm.vertices.foreach_set("co", pts.astype(np.float32).ravel())
    for nm, typ, vals in (("vel", "FLOAT_VECTOR", vel), ("rel", "FLOAT", t_rel), ("t_land", "FLOAT", t_land), ("rad", "FLOAT", rad)):
        at = pm.attributes.new(nm, typ, "POINT")
        at.data.foreach_set("vector" if typ == "FLOAT_VECTOR" else "value", np.asarray(vals, dtype=np.float32).ravel())
    g = sc01_fx.G("TL_PlantCrumble")
    N, L = g.N, g.L

    def att(nm, vec=False):
        a_ = N.new("GeometryNodeInputNamedAttribute"); a_.data_type = "FLOAT_VECTOR" if vec else "FLOAT"
        a_.inputs["Name"].default_value = nm
        return a_.outputs["Attribute"]

    def vadd(a_, b_):
        n_ = N.new("ShaderNodeVectorMath"); n_.operation = "ADD"; L.new(a_, n_.inputs[0]); L.new(b_, n_.inputs[1]); return n_.outputs[0]

    def vscale(a_, f_):
        n_ = N.new("ShaderNodeVectorMath"); n_.operation = "SCALE"; L.new(a_, n_.inputs[0]); L.new(f_, n_.inputs["Scale"]); return n_.outputs[0]
    t = g.time
    dt = g.op("MAXIMUM", g.op("SUBTRACT", t, att("rel")), 0.0)
    dtc = g.op("MINIMUM", dt, att("t_land"))
    pos = vadd(vadd(N.new("GeometryNodeInputPosition").outputs[0], vscale(att("vel", True), dtc)),
               g.xyz(0.0, 0.0, g.op("MULTIPLY", g.op("MULTIPLY", dtc, dtc), -0.5 * g_eff)))
    released = g.op("GREATER_THAN", t, att("rel"))
    fade = g.op("SUBTRACT", 1.0, g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("SUBTRACT", dt, att("t_land")), 0.5), 0.0), 1.0))
    # the falling sand thins into the dust: full size for THIN_A s after it lets go, gone THIN_B s after (whether it
    # has landed or not), so every part of the plant has turned to sand and gone within about 1.3 s of the front
    thin = g.op("SUBTRACT", 1.0, g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("SUBTRACT", dt, THIN_A), THIN_B - THIN_A), 0.0), 1.0))
    r = g.op("MULTIPLY", g.op("MULTIPLY", g.op("MULTIPLY", att("rad"), released), fade), thin)
    sp_n = N.new("GeometryNodeSetPosition"); L.new(g.gi.outputs[0], sp_n.inputs["Geometry"]); L.new(pos, sp_n.inputs["Position"])
    m2p = N.new("GeometryNodeMeshToPoints"); L.new(sp_n.outputs[0], m2p.inputs["Mesh"]); L.new(r, m2p.inputs["Radius"])
    # 'heat': the grain glows with the ring's light for a moment after it lets go
    stn = N.new("GeometryNodeStoreNamedAttribute"); stn.data_type = "FLOAT"; stn.domain = "POINT"
    stn.inputs["Name"].default_value = "heat"
    L.new(m2p.outputs[0], stn.inputs["Geometry"]); L.new(g.op("EXPONENT", g.op("MULTIPLY", dt, -3.5)), stn.inputs["Value"])
    # light sand (it must read against the bright sky as sand, not as dark specks), with a constant faint glow (the
    # ring's light inside the dust) plus the brief 'heat' of the moment it lets go
    mat = sc01_fx.mat_grain("TL_PlantSand", (0.93, 0.75, 0.53), 0.7, 0.5)
    nt_ = mat.node_tree; bsdf = nt_.nodes["Principled BSDF"]
    ha = nt_.nodes.new("ShaderNodeAttribute"); ha.attribute_type = "GEOMETRY"; ha.attribute_name = "heat"
    mm = nt_.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; mm.inputs[1].default_value = 2.0; mm.inputs[2].default_value = 0.35
    nt_.links.new(ha.outputs["Fac"], mm.inputs[0])
    bsdf.inputs["Emission Color"].default_value = (1.0, 0.74, 0.46, 1); nt_.links.new(mm.outputs[0], bsdf.inputs["Emission Strength"])
    sm = N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat; L.new(stn.outputs[0], sm.inputs["Geometry"])
    L.new(sm.outputs[0], g.go.inputs[0])
    ob = bpy.data.objects.new("TL_PlantCrumble", pm); coll.objects.link(ob)
    md = ob.modifiers.new("GN", "NODES"); md.node_group = g.ng
    ob.visible_shadow = False
    return ob


def funnel(scene, coll, z0=0.0):
    """The hourglass (end of Scene 02, hand-off to Scene 03): the sand at the 1997 point drains into a funnel.
    It is sand, not a hole: an irregular, scalloped brink (FUNNEL_WOB), avalanche chutes down the slope with sand
    sliding in them, then a short throat through the gravel crust that opens into the chamber below (chamber()): the
    lower bulb of the hourglass. The throat walls carry Scene 01's near-surface layer colours (sand, then crust), shaded
    by light only: no glowing contacts, no rings. Unit size, scaled by funnel_r (4.5 m at full size: the brink 9 m
    across, the throat about 3.9 m wide and 3.9 m deep)."""
    nseg = 144
    # a skirt outside the brink rolls down under the terrain, and the brink itself sits 4 cm proud of it: wherever the
    # ground dips, the eye sees a rounded sand lip, never the cut edge of a surface. Below the neck the throat flares
    # out under the chamber roof (THROAT_Z), so the roof's edge is never seen.
    prof = [(1.14, -0.10), (1.07, -0.045), (1.03, -0.012), (1.0, 0.006), (0.985, 0.004), (0.965, -0.004), (0.945, -0.016),
            (0.93, -0.03), (0.86, -0.07), (0.78, -0.115), (0.70, -0.17), (0.63, -0.23), (0.56, -0.30),
            (0.51, -0.37), (0.47, -0.45), (0.44, -0.53), (0.43, -0.62), (0.425, -0.68), (0.428, -0.74), (0.44, -0.79),
            (0.48, -0.83), (0.56, -0.855), (0.68, -0.868), (0.80, -0.873)]
    me = bpy.data.meshes.new("TL_Funnel"); bm = bmesh.new()
    rings = []
    for r, z in prof:
        slope = z > -0.63
        row = []
        for k in range(nseg):
            th = 2 * math.pi * k / nseg
            w = wob(th) if slope else 1.0 + (wob(th) - 1.0) * 0.4 + 0.012 * math.sin(7 * th + z * 2.0)
            rr, zz = r * w, z
            if slope and z < -0.01 and r < 1.0:
                for c in FUNNEL_CHUTES:
                    dth = math.atan2(math.sin(th - c), math.cos(th - c))
                    g = math.exp(-(dth / 0.10) ** 2) * min(1.0, -z / 0.15)
                    rr += 0.03 * g; zz -= 0.018 * g
            row.append(bm.verts.new((rr * math.cos(th), rr * math.sin(th), zz)))
        rings.append(row)
    for i in range(len(rings) - 1):
        for k in range(nseg):
            f = bm.faces.new((rings[i][k], rings[i][(k + 1) % nseg], rings[i + 1][(k + 1) % nseg], rings[i + 1][k]))
            f.smooth = True
    bm.normal_update(); bm.to_mesh(me); bm.free()
    # the material starts as a copy of the 1997 ground (same sand, same ripples, same light), read in world space, and
    # only becomes the funnel's own sand and rock inside the brink: no seam between the desert and the hourglass
    gsrc = bpy.data.materials["Ground_DesertGravel_1997"]
    m = gsrc.copy(); m.name = "TL_Funnel"
    s = SN(m)
    holemix = s.N["Material Output"].inputs["Surface"].links[0].from_node
    ground_sh = holemix.inputs[1].links[0].from_socket
    s.N.remove(holemix)
    gpos = s.n("ShaderNodeNewGeometry")
    for n_ in list(s.N):
        if n_.bl_idname == "ShaderNodeTexCoord":
            for l_ in list(n_.outputs["Object"].links):
                s.L.new(gpos.outputs["Position"], l_.to_socket)
    co, x, y, z = s.xyz("Object")
    _, wx, wy, wz = s.world()
    ang = s.n("ShaderNodeMath", operation="ARCTAN2"); s.L.new(y, ang.inputs[0]); s.L.new(x, ang.inputs[1])
    rr = s.op("SQRT", s.op("ADD", s.op("MULTIPLY", x, x), s.op("MULTIPLY", y, y)))
    # the slope: sand sliding down, streaks moving inwards along the chutes (fx_time); slump terraces only in broken
    # patches (never complete rings)
    flow = s.n("ShaderNodeCombineXYZ")
    s.L.new(s.op("MULTIPLY", ang.outputs[0], 3.0), flow.inputs[0])
    s.L.new(s.op("ADD", s.op("MULTIPLY", rr, 6.0), s.op("MULTIPLY", s.attr("fx_time"), 1.1)), flow.inputs[1])
    st = E.noise(s.N, s.L, flow.outputs[0], 1.6, 4, 0.6)
    slump = s.op("SINE", s.op("ADD", s.op("MULTIPLY", rr, 30.0), s.op("MULTIPLY", st.outputs["Fac"], 5.0)))
    patch = s.mr(E.noise(s.N, s.L, co, 2.2, 2, 0.5).outputs["Fac"], 0.45, 0.65)
    sand = s.mix(s.op("ADD", s.op("MULTIPLY", s.op("MULTIPLY", s.mr(slump, -1.0, 1.0), patch), 0.08),
                      s.op("MULTIPLY", st.outputs["Fac"], 0.55)),
                 (0.74, 0.49, 0.28), (0.90, 0.67, 0.43))
    # the throat wall: Scene 01's near-surface layer colours by depth (illustrative), each bed slightly irregular
    wob_z = s.op("ADD", wz, s.op("MULTIPLY", s.op("SINE", s.op("MULTIPLY", ang.outputs[0], 2.0)), 0.15))
    bands = E.ramp(s.N, s.L, s.mr(wob_z, 0.0, -32.0, 0.0, 1.0, smooth=False),
                   [(0.0, (0.88, 0.63, 0.40)), (0.08, (0.86, 0.60, 0.38)), (0.16, (0.80, 0.52, 0.30)), (0.22, (0.86, 0.55, 0.30)),
                    (0.27, (0.58, 0.30, 0.22)), (0.38, (0.84, 0.80, 0.70)), (0.62, (0.74, 0.48, 0.32)), (0.80, (0.38, 0.33, 0.45)),
                    (1.0, (0.14, 0.14, 0.26))])
    on_wall = s.mr(z, -0.5, -0.66)
    # finer bedding inside each band: beds about 1.1 m thick, uneven (noise-warped), slightly lighter and darker
    bvec = s.n("ShaderNodeCombineXYZ"); s.L.new(s.op("MULTIPLY", x, 1.2), bvec.inputs[0]); s.L.new(s.op("MULTIPLY", y, 1.2), bvec.inputs[1])
    s.L.new(s.op("MULTIPLY", wz, 0.35), bvec.inputs[2])
    bwarp = E.noise(s.N, s.L, bvec.outputs[0], 1.4, 3, 0.6).outputs["Fac"]
    bph = s.op("ADD", s.op("MULTIPLY", wob_z, 2 * math.pi / 1.1), s.op("MULTIPLY", s.op("SINE", s.op("MULTIPLY", wob_z, 0.83)), 2.4))
    beds = s.op("SINE", s.op("ADD", bph, s.op("MULTIPLY", bwarp, 4.0)))
    wall = s.scale_col(bands.outputs[0], s.mr(beds, -1.0, 1.0, 0.70, 0.84))      # in the throat's shade: a little darker
    col = s.mix(on_wall, sand, wall)
    b = E.principled(s.N, None, 0.9, 0.0, 0.3)
    b.inputs["Sheen Weight"].default_value = 0.4
    s.L.new(col, b.inputs["Base Color"])
    b.inputs["Emission Strength"].default_value = 0.0          # lit, never glowing: no bright rings in the throat
    s.L.new(E.bump(s.N, s.L, s.op("ADD", s.op("ADD", s.op("MULTIPLY", s.op("MULTIPLY", slump, patch), 0.25), st.outputs["Fac"]),
                                    s.op("MULTIPLY", s.op("MULTIPLY", beds, on_wall), 0.5)), 0.25, 0.02), b.inputs["Normal"])
    hz = s.n("ShaderNodeGroup"); hz.node_tree = E.haze_group(); s.L.new(b.outputs[0], hz.inputs[0])
    rim = s.mr(rr, 0.92, 0.80)           # 0 on the brink and outside (ground), 1 inside the funnel
    fin = s.n("ShaderNodeMixShader"); s.L.new(rim, fin.inputs[0]); s.L.new(ground_sh, fin.inputs[1]); s.L.new(hz.outputs[0], fin.inputs[2])
    s.L.new(fin.outputs[0], s.N["Material Output"].inputs["Surface"])
    me.materials.append(m)
    ob = bpy.data.objects.new("TL_Funnel", me); coll.objects.link(ob)
    ob.location = (X97, SY, z0)
    for i in range(3):
        drive(ob, "scale", scene, "funnel_r", "max(0.001, v)", index=i)
    funnel_grains(scene, coll, z0)
    return ob


FUNNEL_CYCLE = 8.0       # s: one grain's journey, 70 % sliding down its chute, 30 % (2.4 s, about 28 m) falling


def funnel_grains(scene, coll, z0):
    """Sand sliding down the nine chutes of the slope at a natural avalanche pace (about 0.7 m/s), then falling from
    the neck into the chamber in nine streams that lean inwards as they fall (the grains keep the inward speed they had
    on the slope), so the streams converge below the throat like sand in an hourglass. Analytic, no cache; no motion
    blur on the grains (it smeared them into pale streaks)."""
    g = sc01_fx.G("TL_FunnelGrains")
    Rr, ident = gn_input(g, "R")
    n = 90000
    chute = g.op("FLOOR", g.rnd(0.0, 8.999, g.idx, 30))
    # chute angles as a smooth function of the chute index (matches FUNNEL_CHUTES)
    th0 = g.op("ADD", g.op("MULTIPLY", chute, 2 * math.pi / 9), g.op("MULTIPLY", g.op("SINE", g.op("MULTIPLY", chute, 2.3)), 0.21))
    ph = g.op("FRACT", g.op("ADD", g.op("DIVIDE", g.time, FUNNEL_CYCLE), g.rnd(0, 1, g.idx, 31)))
    slope_ph = g.op("MINIMUM", g.op("DIVIDE", ph, 0.7), 1.0)            # 0..1 down the slope
    tf = g.op("MULTIPLY", g.op("MAXIMUM", g.op("SUBTRACT", ph, 0.7), 0.0), FUNNEL_CYCLE)    # seconds of free fall
    r_u = g.op("SUBTRACT", 1.0, g.op("MULTIPLY", g.op("POWER", slope_ph, 1.5), 0.575))
    th = g.op("ADD", th0, g.rnd(-0.07, 0.07, g.idx, 32))
    z_u = g.op("MULTIPLY", g.op("POWER", slope_ph, 1.7), -0.64)
    v_in = g.rnd(0.3, 0.6, g.idx, 34)                                   # m/s inwards, kept from the slope
    r_w = g.op("MAXIMUM", g.op("SUBTRACT", g.op("MULTIPLY", Rr, r_u), g.op("MULTIPLY", v_in, tf)), 0.15)
    z_w = g.op("SUBTRACT", g.op("ADD", g.op("MULTIPLY", Rr, z_u), z0 + 0.03), g.op("MULTIPLY", g.op("MULTIPLY", tf, tf), 4.905))
    # a falling stream widens a little as it falls
    spread = g.op("MULTIPLY", tf, g.rnd(-0.09, 0.09, g.idx, 35))
    th = g.op("ADD", th, g.op("DIVIDE", spread, g.op("MAXIMUM", r_w, 0.3)))
    rad = g.op("MULTIPLY", g.op("MINIMUM", g.op("DIVIDE", Rr, 2.0), 1.0), g.rnd(0.004, 0.010, g.idx, 33))
    rad = g.op("MULTIPLY", rad, g.op("MINIMUM", g.op("DIVIDE", slope_ph, 0.15), 1.0))   # grains gather below the brink
    rad = g.op("MULTIPLY", rad, g.op("SUBTRACT", 1.0, g.op("MULTIPLY", g.op("MINIMUM", g.op("DIVIDE", tf, 2.4), 1.0), 0.4)))
    gm = sc01_fx.mat_grain("TL_FunnelGrain", (0.72, 0.45, 0.24), 0.7, 0.0)     # warm and matt: in the crater's
    #                                                         shade, a sheen picks up the blue sky and the streams read as smoke
    pts = g.points(n, g.xyz(g.op("ADD", X97, g.op("MULTIPLY", r_w, g.op("COSINE", th))),
                            g.op("ADD", SY, g.op("MULTIPLY", r_w, g.op("SINE", th))), z_w), rad, gm)
    # the camera dives through the throat: no grain within 3 m of the lens (they would be huge out-of-focus discs or
    # streaks), and they shrink away between 8 m and 3 m.
    # CAMREF is pointed at the journey camera by the build script.
    cr = g.N.new("GeometryNodeObjectInfo"); cr.name = "CAMREF"; cr.transform_space = "ORIGINAL"
    dv = g.N.new("ShaderNodeVectorMath"); dv.operation = "DISTANCE"
    g.L.new(g.N.new("GeometryNodeInputPosition").outputs[0], dv.inputs[0]); g.L.new(cr.outputs["Location"], dv.inputs[1])
    srd = g.N.new("GeometryNodeSetPointRadius"); g.L.new(pts, srd.inputs["Points"])
    g.L.new(g.op("MULTIPLY", g.N.new("GeometryNodeInputRadius").outputs[0],
                 g.op("MINIMUM", g.op("MAXIMUM", g.op("DIVIDE", g.op("SUBTRACT", dv.outputs["Value"], 3.0), 5.0), 0.0), 1.0)),
            srd.inputs["Radius"])
    dl = g.N.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
    g.L.new(srd.outputs[0], dl.inputs["Geometry"]); g.L.new(g.op("LESS_THAN", dv.outputs["Value"], 3.0), dl.inputs["Selection"])
    ng = g.out([dl.outputs[0]])
    ob = gn_object("TL_FunnelGrains", ng, coll, drivers=((ident, "funnel_r", "v"),), scene=scene, shadow=True)
    ob.cycles.use_motion_blur = False
    return ob


# ------------------------------------------------------------------------------------------------ the hourglass chamber
CH_HEAD = 30.0           # deg (from +x, anticlockwise): the direction the camera looks as it enters the hourglass
CH_SINK = 10.0           # the wall's beds sit 10 m deeper than on the section line (illustrative)
CH_FLOOR = -50.0         # m below the brink: the sand floor; the sand cone under the throat peaks at CH_CONE
CH_CONE = -30.0
THROAT_Z = -3.9          # m below the brink: the chamber roof (the funnel's flare tucks under it)
CH_ON = 726              # the chamber is rendered from this frame (before it, it is never seen)


def _wall_plan():
    """The long wall (plan: world x, metres north of the seam), west to east: a natural cliff ~23 m north of the
    throat whose line wanders a few metres (no corners), running east and then curving round to the south-east, so
    that seen along CH_HEAD it sweeps away to the right and closes the far end of the chamber in haze."""
    pts = [(x, 23.0 + 1.6 * math.sin(0.11 * x + 0.5) + 0.9 * math.sin(0.31 * x + 1.3) + 0.35 * math.sin(0.83 * x))
           for x in range(-115, 16)]
    (xe, ye) = pts[-1]
    cx, cy, rr = xe, ye - 28.0, 28.0
    for i in range(1, 76):
        a = math.radians(90.0 - 2.0 * i)
        w = 1.0 + 0.05 * math.sin(3.0 * a) + 0.03 * math.sin(7.0 * a + 1.0)
        pts.append((cx + rr * w * math.cos(a), cy + rr * w * math.sin(a)))
    sm = [pts[0]] + [tuple((pts[i - 1][k] + 2 * pts[i][k] + pts[i + 1][k]) / 4 for k in (0, 1))
                     for i in range(1, len(pts) - 1)] + [pts[-1]]
    return sm


def _pillar_plan(cx, cy, r):
    """A free-standing rock pillar (plan), traced anticlockwise (so the laid section faces outwards), starting and
    ending at the back (the side turned away from the throat)."""
    a0 = math.atan2(cy, cx - X97)
    pts = []
    for i in range(0, 121):
        a = a0 + math.radians(3.0 * i)
        w = 1.0 + 0.18 * math.sin(2.0 * a + 0.7) + 0.09 * math.sin(3.0 * a + 2.1) + 0.05 * math.sin(7.0 * a + 0.3)
        pts.append((cx + r * w * math.cos(a), cy + r * w * math.sin(a)))
    return pts


CH_BED_RELIEF = (-0.4, 0.5, 0.2, -0.9, 0.7, 0.0, -1.1, -0.9)   # m, beds L01..L08: + stands out, - weathered back
CH_PLAN = _wall_plan()
CH_PILLAR = (-30.0, 9.0, 5.5)                  # centre (x, m north of the seam) and mean radius
CH_PILLAR_PLAN = _pillar_plan(*CH_PILLAR)
CH_XB = -170.0           # the section window used for the wall ends here (sculpted, 0.1-0.25 m columns; its start
                         # is set by the plan's length); the pillar uses its own window
CH_PILLAR_XB = -110.0


def plan_length(plan=None):
    plan = plan or CH_PLAN
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(plan, plan[1:]))


def _kd(plans):
    from mathutils import kdtree
    pts = []
    for plan in plans:
        for (x0, y0), (x1, y1) in zip(plan, plan[1:]):
            n_ = max(1, int(math.hypot(x1 - x0, y1 - y0) / 0.5))
            pts += [(x0 + (x1 - x0) * t / n_, y0 + (y1 - y0) * t / n_) for t in range(n_)]
    kd = kdtree.KDTree(len(pts))
    for i, (x, y) in enumerate(pts):
        kd.insert((x, y, 0.0), i)
    kd.balance()
    return kd


def rock_copy(name):
    """A local copy of one of Scene 01's section materials, switched on for the 1997 world: always visible (cut_on 1),
    every bed awake (as after Scene 01's light sweep), with no travelling band, no glowing contact lines and no glow."""
    src = bpy.data.materials[name]
    m = src.copy(); m.name = "TL_Ch_" + name.replace("Rock_", "")
    nt = m.node_tree

    def const(v):
        n_ = nt.nodes.new("ShaderNodeValue"); n_.outputs[0].default_value = v
        return n_.outputs[0]
    for n_ in list(nt.nodes):
        if n_.bl_idname != "ShaderNodeAttribute" or n_.attribute_type != "VIEW_LAYER":
            continue
        for l_ in list(n_.outputs["Fac"].links):
            to, tn = l_.to_socket, l_.to_node
            v = {"cut_on": 1.0, "sweep_z": -400.0, "seam_glow": 0.0}.get(n_.attribute_name)
            if n_.attribute_name == "sweep_amt":
                v = 1.0 if tn.bl_idname == "ShaderNodeMapRange" else 0.0     # beds awake; emission off
            if v is None:
                continue
            nt.links.remove(l_); nt.links.new(const(v), to)
    return m


def chamber_plan(coll, name, plan):
    """A plan as a poly curve (world coordinates), in the order the section is laid along it."""
    cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"
    sp = cu.splines.new("POLY"); sp.points.add(len(plan) - 1)
    for pt, (x, y) in zip(sp.points, plan):
        pt.co = (x, SY + y, 0.0, 1.0)
    ob = bpy.data.objects.new(name, cu); coll.objects.link(ob)
    ob.hide_render = True
    return ob


def chamber_wall(name, coll, mats, plan, xa, xb, zlo, zhi, z0, sink=CH_SINK):
    """Scene 01's sculpted section face (the linked mesh itself, not a copy), cut down to the window xa..xb of its
    own coordinates and laid along a plan curve by arc length (no stretching): every point keeps its relief, now
    standing out to the right of the direction of travel. The object sits `sink` lower, so the rock materials' own
    depth (object z) stays the section's."""
    ob = bpy.data.objects.new(name, bpy.data.meshes["GEO_Section_CutFace"]); coll.objects.link(ob)
    g = sc01_fx.G(name + "_Lay")
    pos = g.N.new("GeometryNodeInputPosition").outputs[0]
    sp = g.N.new("ShaderNodeSeparateXYZ"); g.L.new(pos, sp.inputs[0])
    px, py, pz = sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]
    outside = g.op("ADD", g.op("ADD", g.op("LESS_THAN", px, xa), g.op("GREATER_THAN", px, xb)),
                   g.op("ADD", g.op("LESS_THAN", pz, zlo), g.op("GREATER_THAN", pz, zhi)))
    dl = g.N.new("GeometryNodeDeleteGeometry"); dl.domain = "POINT"
    g.L.new(g.gi.outputs[0], dl.inputs["Geometry"]); g.L.new(g.op("GREATER_THAN", outside, 0.5), dl.inputs["Selection"])
    oi = g.N.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = plan; oi.transform_space = "ORIGINAL"
    sc_ = g.N.new("GeometryNodeSampleCurve"); sc_.mode = "LENGTH"
    g.L.new(oi.outputs["Geometry"], sc_.inputs["Curves"]); g.L.new(g.op("SUBTRACT", px, xa), sc_.inputs["Length"])
    tsep = g.N.new("ShaderNodeSeparateXYZ"); g.L.new(sc_.outputs["Tangent"], tsep.inputs[0])
    psep = g.N.new("ShaderNodeSeparateXYZ"); g.L.new(sc_.outputs["Position"], psep.inputs[0])
    tl = g.op("MAXIMUM", g.op("SQRT", g.op("ADD", g.op("MULTIPLY", tsep.outputs[0], tsep.outputs[0]),
                                              g.op("MULTIPLY", tsep.outputs[1], tsep.outputs[1]))), 1e-6)
    relief = g.op("SUBTRACT", SY, py)                 # + towards the viewer on the section
    # differential erosion: the hard beds (gravel crust, limestone, sandstone) stand out as ledges, the soft ones
    # (mudstone, shale, loose sand) are weathered back; by bed (material index), softened across the contacts
    mi = g.N.new("GeometryNodeInputMaterialIndex").outputs[0]
    rec = None
    for i_, v_ in enumerate(CH_BED_RELIEF):
        t_ = g.op("MULTIPLY", g.op("MAXIMUM", g.op("SUBTRACT", 1.0, g.op("ABSOLUTE", g.op("SUBTRACT", mi, float(i_)))), 0.0), v_)
        rec = t_ if rec is None else g.op("ADD", rec, t_)
    bl = g.N.new("GeometryNodeBlurAttribute"); bl.data_type = "FLOAT"
    g.L.new(rec, bl.inputs[0]); bl.inputs["Iterations"].default_value = 6
    relief = g.op("ADD", relief, bl.outputs[0])
    # the right-hand normal of the travel direction (towards the throat for the wall, outwards for the pillar)
    nx, ny = g.op("DIVIDE", tsep.outputs[1], tl), g.op("DIVIDE", g.op("MULTIPLY", tsep.outputs[0], -1.0), tl)
    spn = g.N.new("GeometryNodeSetPosition"); g.L.new(dl.outputs[0], spn.inputs["Geometry"])
    g.L.new(g.xyz(g.op("ADD", psep.outputs[0], g.op("MULTIPLY", nx, relief)),
                  g.op("ADD", psep.outputs[1], g.op("MULTIPLY", ny, relief)), pz), spn.inputs["Position"])
    g.L.new(spn.outputs[0], g.go.inputs[0])
    md = ob.modifiers.new("Lay", "NODES"); md.node_group = g.ng
    for i, ms in enumerate(ob.material_slots):
        ms.link = "OBJECT"; ms.material = mats[i]
    ob.location = (0.0, 0.0, z0 - sink)
    return ob


def mat_cave_sand():
    """Sand that has poured into the chamber: the 1997 sand colour, soft wind-free ripples, a little darker in the
    hollows."""
    m, s = new_mat("TL_Ch_Sand")
    co = s.world()[0]
    n1 = E.noise(s.N, s.L, co, 0.35, 3, 0.55).outputs["Fac"]
    n2 = E.noise(s.N, s.L, co, 3.0, 3, 0.6).outputs["Fac"]
    col = s.mix(s.op("ADD", s.op("MULTIPLY", n1, 0.6), s.op("MULTIPLY", n2, 0.4)), (0.62, 0.40, 0.24), (0.86, 0.62, 0.40))
    b = E.principled(s.N, None, 0.92, 0.0, 0.3); b.inputs["Sheen Weight"].default_value = 0.5
    s.L.new(col, b.inputs["Base Color"])
    s.L.new(E.bump(s.N, s.L, n2, 0.3, 0.03), b.inputs["Normal"])
    return out(m, s, b.outputs[0])


def chamber(scene, coll, z0):
    """The lower bulb of the hourglass: a natural chamber under the 1997 sand, entered through the funnel's throat.
    Its long wall is Scene 01's own sculpted section face (the same beds, fractures, nodules and relief: the linked mesh,
    not a copy), laid along a natural cliff line ~23 m north of the throat that runs east and curves round to close the
    far end, so that seen along CH_HEAD the beds sweep away to the right into the haze; a free-standing pillar of the
    same beds stands in the middle distance. The beds are Scene 01's, illustrative and not to scale (see geology.py). A rough rock roof
    drops from the throat to meet the wall; the sand that has poured in lies on the floor, in a cone under the throat
    and banked against the foot of the wall. The rest is closed in dark rock. Light: daylight falls through the throat
    onto the cone; broad soft lights from high on the left rake along the wall, so its ledges and joints model; a weak
    cool fill. Rendered only from CH_ON."""
    mats = [rock_copy(n_) for n_ in ("Rock_L01_SurfaceSand", "Rock_L02_GravelCrust", "Rock_L03_Sandstone", "Rock_L04_Mudstone",
                                     "Rock_L05_Limestone", "Rock_L06_Sandstone", "Rock_L07_Shale", "Rock_L08_Deeper")]
    plan = chamber_plan(coll, "TL_Ch_Plan", CH_PLAN)
    pplan = chamber_plan(coll, "TL_Ch_PillarPlan", CH_PILLAR_PLAN)
    obs = [chamber_wall("TL_Ch_Wall", coll, mats, plan, CH_XB - plan_length(), CH_XB, -58.0, -3.8, z0),
           chamber_wall("TL_Ch_Pillar", coll, mats, pplan, CH_PILLAR_XB - plan_length(CH_PILLAR_PLAN), CH_PILLAR_XB,
                        -58.0, -0.5, z0, sink=6.0)]
    kd_w, kd_p = _kd([CH_PLAN]), _kd([CH_PILLAR_PLAN])

    def dw(x, y):
        return kd_w.find((x, y, 0.0))[2]

    def dp(x, y):
        return kd_p.find((x, y, 0.0))[2]

    def grid(name, fz, mat, hole=0.0, flip=False):
        me = bpy.data.meshes.new(name); bm = bmesh.new()
        xs = [-250.0 + 1.5 * i for i in range(267)]; ys = [-55.0 + 1.5 * j for j in range(87)]
        vs = {}
        for i, x in enumerate(xs):
            for j, y in enumerate(ys):
                if math.hypot(x - X97, y) < hole:
                    continue
                vs[i, j] = bm.verts.new((x, SY + y, z0 + fz(x, y)))
        for i in range(len(xs) - 1):
            for j in range(len(ys) - 1):
                q = [vs.get(k) for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
                if all(q):
                    bm.faces.new(q[::-1] if flip else q).smooth = True
        bm.normal_update(); bm.to_mesh(me); bm.free(); me.materials.append(mat)
        ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
        return ob

    def roof_z(x, y):     # level round the throat, dropping towards the wall (and the pillar) to meet them
        r = math.hypot(x - X97, y)
        k = min(max((r - 3.0) / max(r - 3.0 + dw(x, y) - 1.0, 1e-3), 0.0), 1.0)
        kp = max(0.0, 1.0 - dp(x, y) / 9.0) ** 2
        return (THROAT_Z - 12.0 * k ** 1.4 - 5.0 * kp - 0.35 * math.sin(x * 0.21 + y * 0.13)
                - 0.2 * math.sin(x * 0.53 - y * 0.41))
    obs.append(grid("TL_Ch_Roof", roof_z, mats[7], hole=3.3, flip=True))        # dark deep rock, faces down        # faces down (seen from below)

    def floor_z(x, y):    # the cone under the throat (angle of repose ~31 deg), sand banked against the wall and
        r = math.hypot(x - X97, y)                    # round the pillar's foot, drifts
        talus = 5.0 * max(0.0, 1.0 - dw(x, y) / 8.0) ** 1.3 + 3.0 * max(0.0, 1.0 - dp(x, y) / 6.0) ** 1.3
        dune = 0.5 * math.sin(x * 0.17 + 1.0) * math.sin(y * 0.23) + 0.25 * math.sin(x * 0.61 + y * 0.37)
        return max(CH_CONE - 0.6 * r, CH_FLOOR + talus + dune)
    obs.append(grid("TL_Ch_Floor", floor_z, mat_cave_sand()))
    # closed in: dark rock all round and below (no light but through the throat)
    me = bpy.data.meshes.new("TL_Ch_Shell"); bm = bmesh.new()
    lo, hi = z0 - 110.0, z0 + THROAT_Z - 0.3
    c = [bm.verts.new((X97 + sx, SY + sy, zz)) for zz in (lo, hi) for sx, sy in ((-175, -60), (285, -60), (285, 85), (-175, 85))]
    for f_ in ((0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([c[k] for k in f_])
    bm.normal_update(); bm.to_mesh(me); bm.free()
    me.materials.append(mats[7])
    shell = bpy.data.objects.new("TL_Ch_Shell", me); coll.objects.link(shell)
    obs.append(shell)
    # light
    lights = []
    ld = bpy.data.lights.new("TL_Ch_Daylight", "SPOT"); ld.color = (1.0, 0.90, 0.74); ld.energy = 70000.0
    ld.spot_size = math.radians(26.0); ld.spot_blend = 0.6; ld.shadow_soft_size = 0.5
    lo_ = bpy.data.objects.new("TL_Ch_Daylight", ld); coll.objects.link(lo_); lo_.location = (X97, SY, z0 + THROAT_Z - 0.5)
    # (below the roof: it must not light the funnel from inside, which would read as a glowing ring from above)
    hd, dn = math.radians(CH_HEAD), math.radians(50.0)     # down the throat and on along the camera's heading
    lo_.rotation_euler = Vector((math.cos(hd) * math.cos(dn), math.sin(hd) * math.cos(dn), -math.sin(dn))).to_track_quat("-Z", "Y").to_euler()
    lights.append(lo_)

    def area(name, size, energy, col, x, y, z, ax, ay, az):
        la = bpy.data.lights.new(name, "AREA"); la.shape = "DISK"; la.size = size; la.color = col; la.energy = energy
        ao = bpy.data.objects.new(name, la); coll.objects.link(ao)
        ao.location = (x, SY + y, z0 + z)
        ao.rotation_euler = (Vector((ax, SY + ay, z0 + az)) - ao.location).to_track_quat("-Z", "Y").to_euler()
        ao.visible_camera = False
        lights.append(ao)
        return ao
    area("TL_Ch_RakeLight", 10.0, 20000.0, (1.0, 0.85, 0.68), -98.0, 13.0, -9.0, -40.0, 21.0, -32.0)
    area("TL_Ch_RakeLight2", 8.0, 9000.0, (1.0, 0.82, 0.64), -58.6, -18.0, -9.0, -30.0, 20.0, -34.0)
    area("TL_Ch_FarLight", 12.0, 40000.0, (1.0, 0.80, 0.58), -10.0, 2.0, -12.0, 40.0, -3.0, -38.0)
    area("TL_Ch_FillLight", 6.0, 1200.0, (1.0, 0.90, 0.80), -86.0, -8.0, -6.5, -50.0, 22.0, -26.0)
    for o_ in obs + lights:
        o_.hide_render = True; o_.keyframe_insert("hide_render", frame=1)
        o_.hide_render = False; o_.keyframe_insert("hide_render", frame=CH_ON)
    return obs, lights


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
            # an irregular toe: the spread of the heap varies along and across the figures (never a straight edge)
            k = 1.0 + 0.38 * math.sin(1.7 * u + 0.4) + 0.24 * math.sin(3.1 * u + 1.3 * w + 2.0) + 0.16 * math.sin(5.3 * u - 2.1 * w)
            dout = math.hypot(du, dw) * max(0.45, k)
            h = 0.30 * math.exp(-(dout / 0.75) ** 1.6)
            h *= 1.0 + sum(a * math.sin(f * u + p) * math.sin(f * 1.3 * w + p * 0.7) for p, f, _, a in
                           [(p_, f_, q_, a_ * 6) for p_, f_, q_, a_ in waves])
            h = max(0.0, h)
            X = cx + u * ux + w * wx_; Y = cy + u * uy + w * wy_
            # the heap's edge dips below the ground, so the flat margin of the grid never shows as a patch
            row.append(bm.verts.new((X, Y, -0.09))); heights.append((X, Y, h - 0.005 - 0.08 * max(0.0, 1.0 - h / 0.06)))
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
