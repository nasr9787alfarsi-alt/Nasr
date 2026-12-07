"""SCENE 02 - THE HISTORY OF HARWEEL: build the visual-development scene sc02.blend (pre-production; not a final build).

    python3 sc02_build.py [SC01_BLEND] [OUT_BLEND]

Opens the approved Scene 01 production file (read only: it is never saved over), keeps its world, environment links,
render settings and its last camera move, and continues the same Blender timeline from frame 289 to 768 (0:12-0:32):

  2A f289-360  the pulse runs on along the line, slows, and stops at 1997; light floods into the sand and a TIME RING
               sweeps outward: everything it passes returns to 1997 (plant, roads and the open section are gone)
  2B f361-504  1997 rises out of the sand it was hidden under; light leaks through it; camera tilts down to the base glow
  2C f505-552  the camera tracks along the seam towards 2004; the seam brightens behind it (time passing)
  2D f553-660  2004: the Harweel cluster draws itself on the sand, Zalzala fills with amber, first oil rises,
               the glass 2004 forms and fills with oil; the seam beyond turns amber
  2E f661-712  crane up and back: the road of time ahead, 2014 / 2019 / 2024 set into the sand, waiting towards the sunrise
  2F f713-768  the sand at the 1997 point drains like an hourglass; the camera dives into it (hand-off to Scene 03)

Two view layers render the time ring: 'Present' (the Scene 01 world, unchanged) and 'Y1997' (the same desert before
the plant, plus the timeline). The compositor mixes them by the ring radius, using the Position pass.
"""
import math, os, sys
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].endswith(".blend") else os.path.join(HERE, "..", "sc01_desert_reveal", "sc01.blend")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "sc02.blend")
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC))
import sc02_timeline as T    # noqa: E402  (imports bpy-dependent helpers after the file is open)
from bpy_extras import anim_utils   # noqa: E402

sc = bpy.context.scene
sc.name = "SC02_History"
F0, F1 = 289, 768
sc.frame_end = F1
SY, X97, X04 = T.SY, T.XY[1997], T.XY[2004]

# ---------------------------------------------------------------- remove the Scene 01 'Frame E' proposal props
prop = bpy.data.collections.get("PROPOSAL_Sc02Bridge")
if prop:
    for o in list(prop.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.collections.remove(prop)

# ---------------------------------------------------------------- collections
def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or sc.collection).children.link(c)
    return c


C_T97 = coll("T1997_Terrain")      # the desert before the plant (Y1997 layer only)
C_L97 = coll("L1997_Light")        # the sun without the flare (Y1997 layer only)
C_TL = coll("TL_Timeline")         # the timeline (Y1997 layer only)
C_RING = coll("TL_RingFX")         # the visible front of the time ring (both layers)
C_L97.objects.link(bpy.data.objects["Sun"])


# ---------------------------------------------------------------- scene properties (animation drivers)
def bake(prop, frames, fn, interp="LINEAR"):
    for f in frames:
        sc[prop] = float(fn(f)); sc.keyframe_insert(f'["{prop}"]', frame=f)
    cb = anim_utils.action_get_channelbag_for_slot(sc.animation_data.action, sc.animation_data.action_slot)
    for fc in cb.fcurves:
        if fc.data_path == f'["{prop}"]':
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) in frames:
                    kp.interpolation = interp
            fc.update()


def ss(a, b, f):
    t = min(1.0, max(0.0, (f - a) / (b - a)))
    return t * t * (3 - 2 * t)


# the pulse keeps the speed it had at the end of Scene 01, brakes evenly, and stops exactly on 1997 at F_STOP
V0 = (-172.0 - -246.0) / 14.0                # m per frame (Scene 01: f274 -> f288)
F_STOP = 311
TOT = F_STOP - 288
TB = 2.0 * (TOT - (X97 - -172.0) / V0)       # braking frames, so that cruise + braking ends on X97
TC = TOT - TB


def pulse_x(f):
    t = f - 288
    if t <= TC:
        return -172.0 + V0 * t
    if t >= TOT:
        return X97
    u = t - TC
    return -172.0 + V0 * TC + V0 * u - 0.5 * (V0 / TB) * u * u


bake("pulse_x", list(range(F0, F_STOP + 1)), pulse_x)
bake("pulse_amt", [F_STOP, F_STOP + 7], lambda f: 1.0 if f == F_STOP else 0.0)
# the pulse light (Present layer) follows the same path and dies as the light sinks into the sand
plo = bpy.data.objects["FX_PulseLight"]
for f in range(F0, F_STOP + 1):
    plo.location = (pulse_x(f), SY - 0.45, 0.55); plo.keyframe_insert("location", frame=f)
pl = plo.data
pl.energy = 6000.0; pl.keyframe_insert("energy", frame=F_STOP)
pl.energy = 0.0; pl.keyframe_insert("energy", frame=F_STOP + 7)

# time ring: starts as the pulse sinks in, accelerates outward, passes the camera ~f327, gone beyond the horizon f352
RING0, RING1, RMAX = 312, 352, 900.0
bake("ring_r", [1, RING0 - 1] + list(range(RING0, RING1 + 1)) + [F1],
     lambda f: 0.0 if f < RING0 else RMAX * min(1.0, (f - RING0) / (RING1 - RING0)) ** 2.2)
T.keys(sc, "ring_glow", [(1, 0), (F_STOP, 0), (RING0 + 2, 1.0), (340, 0.6), (356, 0.0)])
T.keys(sc, "seam_on", [(1, 1.0)])
T.keys(sc, "now_x", [(1, X97), (505, X97), (552, X04)])
# 1997: rise (linear 0..1, shaped by smoothstep in the driver and in the spill grains), glow, light pool
Y97_A, Y97_B = 370, 456      # the year lifts on its baseline (lid-like) over 3.6 s
bake("y97_rise", [1, Y97_A, Y97_B, F1], lambda f: min(1.0, max(0.0, (f - Y97_A) / (Y97_B - Y97_A))))
T.keys(sc, "y97_glow", [(1, 0), (356, 0), (368, 1.0), (456, 0.8), (500, 0.6), (560, 0.35)])
T.keys(sc, "y97_pool", [(1, 0), (352, 0), (364, 1.0), (470, 0.75), (500, 1.0), (552, 0.3)])
# 2004
T.keys(sc, "draw_H", [(1, 0), (553, 0), (585, 1)])
T.keys(sc, "draw_Z", [(1, 0), (559, 0), (591, 1)])
T.keys(sc, "draw_S", [(1, 0), (565, 0), (597, 1)])
T.keys(sc, "draw_D", [(1, 0), (571, 0), (603, 1)])
T.keys(sc, "labels_on", [(1, 0), (584, 0), (604, 1)])
T.keys(sc, "y04_shell", [(1, 0), (556, 0), (578, 1)])
T.keys(sc, "oil_fill", [(1, 0), (588, 0), (630, 1)])
T.keys(sc, "oil_rise", [(1, 0), (596, 0), (650, 1)])
T.keys(sc, "y04_fill", [(1, 0), (604, 0), (656, 1)])
T.keys(sc, "amber_amt", [(1, 0), (632, 0), (668, 1)])
# the hourglass
T.keys(sc, "funnel_r", [(1, 0), (700, 0), (748, 4.5)])
# shader clock: extend the Scene 01 linear key to the end of Scene 02
sc["fx_time"] = F1 / 24.0; sc.keyframe_insert('["fx_time"]', frame=F1)
cb = anim_utils.action_get_channelbag_for_slot(sc.animation_data.action, sc.animation_data.action_slot)
for fc in cb.fcurves:
    if fc.data_path == '["fx_time"]':
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.update()

# ---------------------------------------------------------------- the 1997 world and the timeline
ground97, terr97 = T.ground_1997(sc, C_T97)
dg = bpy.context.evaluated_depsgraph_get()
TER = [bpy.data.objects[n] for n in ("Terrain_DesertPlain", "Terrain_DuneField", "Terrain_ManifoldPatch") if n in bpy.data.objects]


def height(x, y=SY):
    best = None
    for ob in TER:
        ev = ob.evaluated_get(dg); inv = ob.matrix_world.inverted()
        o = inv @ Vector((x, y, 300.0)); d = (inv.to_3x3() @ Vector((0, 0, -1))).normalized()
        hit, loc, nrm, idx = ev.ray_cast(o, d)
        if hit:
            z = (ob.matrix_world @ loc).z
            best = z if best is None else max(best, z)
    return best if best is not None else 0.0


T.seam(sc, C_TL, ground97, height)
# the seam's own pulse light (Y1997 layer): only needed while the pulse is alive at the 1997 point
tpl = bpy.data.lights.new("TL_PulseLight", "POINT"); tpl.color = (1.0, 0.76, 0.46); tpl.shadow_soft_size = 0.25
tplo = bpy.data.objects.new("TL_PulseLight", tpl); C_TL.objects.link(tplo); tplo.location = (X97, SY - 0.45, 0.55)
tpl.energy = 6000.0; tpl.keyframe_insert("energy", frame=F_STOP)
tpl.energy = 0.0; tpl.keyframe_insert("energy", frame=F_STOP + 7)
tpl.energy = 0.0; tpl.keyframe_insert("energy", frame=1)

# years
m_sand, m_oil, m_dorm = T.mat_sandcast(), T.mat_oilglass(), T.mat_dormant()
y97 = T.year_object("1997", "TL_Year_1997", C_TL, m_sand, disp=0.035)
T.place(y97, 1997)
Z0 = -0.32                    # lying face-up just under the sand before it lifts
bpy.context.view_layer.update()
T.sand_slide(sc, C_TL, y97, Y97_A / 24.0, Y97_B / 24.0, Z0)
# lid-like lift: rotation about its own baseline from flat (face up) to upright, origin rising from Z0 to the ground
T.drive(y97, "rotation_euler", sc, "y97_rise", "1.570796*(v*v*(3-2*v))", index=0)
T.drive(y97, "location", sc, "y97_rise", f"{Z0:.3f}*(1-v*v*(3-2*v))", index=2)
T.sand_collar(sc, C_TL, y97, ground97)
T.uplight(sc, C_TL, 1997, "y97_glow", 450.0)
y04 = T.year_object("2004", "TL_Year_2004", C_TL, m_oil, extrude=0.22, bevel=0.05, voxel=0.025)
T.place(y04, 2004, z=0.0)
# set into the sand only a little: sunk deeper, the base bar of each "2" disappears and the years read "3014", "3034"
for yr, tilt, sink in ((2014, (2.5, -1.5), 0.035), (2019, (-1.5, 2.0), 0.03), (2024, (2.0, 1.0), 0.035)):
    ob = T.year_object(str(yr), f"TL_Year_{yr}", C_TL, m_dorm, disp=0.035)
    T.place(ob, yr, z=-sink * T.H_YEAR, tilt=tilt)
# the cluster, first oil, the hourglass funnel, the ring front
T.cluster(sc, C_TL)
T.first_oil(sc, C_TL)
T.funnel(sc, C_TL)
T.ring_front(sc, C_RING)
# a soft point of light at the 1997 base for the 'hidden' beat (the glow under the sand)
bl = bpy.data.lights.new("TL_Y1997_BaseGlow", "POINT"); bl.color = (1.0, 0.62, 0.28); bl.shadow_soft_size = 1.5
blo = bpy.data.objects.new("TL_Y1997_BaseGlow", bl); C_TL.objects.link(blo); blo.location = (X97 - 0.8, SY + T.Y_OFF - 1.6, 0.25)
T.drive(bl, "energy", sc, "y97_pool", "v*900.0")
blo.visible_camera = False
tplo.visible_camera = False

# ---------------------------------------------------------------- camera: one continuous journey from the Sc01 frame
cams = bpy.data.collections["CAMERAS"]
cd = bpy.data.cameras.new("CAM_2_Journey"); cd.lens = 35; cd.sensor_width = 36; cd.clip_start = 0.04; cd.clip_end = 60000
cam = bpy.data.objects.new("CAM_2_Journey", cd); cams.objects.link(cam)
tgt = bpy.data.objects.new("CAM_2_Journey_Target", None); cams.objects.link(tgt)
con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = 11.0
CAM = [  # frame, camera, target   (SY-relative y)
    (288, (-226.0, -24.0, 8.0), (-168.0, 8.0, -4.0)),       # = last frame of Scene 01 (CAM_1D at rest)
    (300, (-219.0, -22.6, 7.7), (-146.0, 7.0, -2.0)),       # 2A: the camera turns to follow the pulse
    (312, (-206.0, -20.5, 7.0), (-108.0, 8.0, -0.2)),       #     the pulse stops on 1997; the ring is born
    (330, (-176.0, -17.0, 5.0), (-86.0, 8.0, 0.6)),         #     the ring rushes past the camera
    (356, (-118.0, -14.0, 2.4), (-80.0, 3.0, 1.0)),         #     1997 desert; gliding in low
    (392, (-92.0, -6.8, 0.7), (-80.5, 5.5, 1.3)),           # 2B: low, at sand level, as 1997 breaks through
    (430, (-85.2, -8.6, 0.85), (-80.3, 5.6, 1.7)),          #     arcing south round the rising year (F2)
    (466, (-78.8, -9.2, 1.2), (-80.3, 5.8, 1.9)),           #     square on: the low sun rakes across its face
    (500, (-79.6, -4.2, 2.6), (-80.2, 4.0, -0.2)),          #     tilt down: the light comes from under the sand
    (548, (-50.0, -9.0, 2.8), (-24.0, 8.0, 0.9)),           # 2C: tracking along the seam to 2004
    (600, (-42.5, -13.5, 5.4), (-21.0, 12.0, 0.8)),         # 2D: crane up as the cluster draws itself
    (660, (-44.0, -20.0, 9.0), (-18.0, 12.0, 0.5)),         #     first oil, the glass year full
    (712, (-160.0, -60.0, 18.0), (-10.0, 8.0, 0.0)),        # 2E: up and back: the road of time, towards the sun
    (740, (-112.0, -22.0, 14.0), (-80.0, 0.0, -1.5)),       # 2F: the sand drains at 1997; the camera dives
    (768, (-81.2, -2.4, 6.8), (-80.05, -0.3, -4.0)),        #     into the hourglass (Scene 03 begins below)
]
for f, c, t in CAM:
    cam.location = (c[0], SY + c[1], c[2]); cam.keyframe_insert("location", frame=f)
    tgt.location = (t[0], SY + t[1], t[2]); tgt.keyframe_insert("location", frame=f)
for ob in (cam, tgt):
    cb_ = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action, ob.animation_data.action_slot)
    for fc in cb_.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
        fc.update()
mk = sc.timeline_markers.new("CAM_2_J", frame=F0); mk.camera = cam
# 2E: a slow push from 35 to 55 mm while craning back draws the road ahead together; back to 35 mm for the dive
for f, lens in ((289, 35.0), (660, 35.0), (712, 50.0), (744, 35.0)):
    cd.lens = lens; cd.keyframe_insert("lens", frame=f)

# ---------------------------------------------------------------- view layers
vlP = sc.view_layers[0]; vlP.name = "Present"; vlP.use_pass_position = True
vlY = sc.view_layers.new("Y1997"); vlY.use_pass_position = True
vlY["cut_on"] = 0.0      # the 1997 world is whole: no section cut (VIEW_LAYER attributes read this before the scene's)


def set_excl(vl, names_excluded):
    def walk(lc):
        for ch in lc.children:
            ch.exclude = ch.collection.name in names_excluded
            if not ch.exclude:
                walk(ch)
    walk(vl.layer_collection)


set_excl(vlP, {"T1997_Terrain", "L1997_Light", "TL_Timeline"})
set_excl(vlY, {"TERRAIN", "FACILITY", "LIGHTING_ENV", "FX_Transition", "Collection"})
# T1997_Terrain also holds the linked TERRAIN_Scatter (natural shrubs and pebbles exist in 1997 too)

# ---------------------------------------------------------------- compositor: time-ring wipe + the Scene 01 grade
ng = bpy.data.node_groups.new("SC02_Post", "CompositorNodeTree")
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
N, Lk = ng.nodes, ng.links


def node(t, **kw):
    n = N.new(t)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def op(o, a, b=None, name=None):
    n = node("ShaderNodeMath", operation=o)
    if name:
        n.name = n.label = name
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            Lk.new(v, n.inputs[i])
    return n.outputs[0]


rP = node("CompositorNodeRLayers"); rP.layer = "Present"
rY = node("CompositorNodeRLayers"); rY.layer = "Y1997"


def ring_dist(rl):
    s = node("ShaderNodeSeparateXYZ"); Lk.new(rl.outputs["Position"], s.inputs[0])
    dx = op("SUBTRACT", s.outputs["X"], X97); dy = op("SUBTRACT", s.outputs["Y"], SY)
    dh = op("SQRT", op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dy, dy)))
    # higher points are reached a little later: structures are washed away from the ground up
    deff = op("ADD", dh, op("MULTIPLY", op("MAXIMUM", s.outputs["Z"], 0.0), 0.35))
    has = op("GREATER_THAN", op("ADD", op("ABSOLUTE", s.outputs["X"]), op("ABSOLUTE", s.outputs["Y"])), 0.001)
    above = op("GREATER_THAN", s.outputs["Z"], -0.05)
    return deff, op("MULTIPLY", has, above)


dP, useP = ring_dist(rP)
dY, _ = ring_dist(rY)
# A pixel whose present-day surface stands on or above the ground (plant, roads, sand) switches when the ring reaches
# that surface. A pixel that looks into the open section (strata wall, void below the cut) switches when the ring
# reaches the 1997 ground seen at that pixel: the cut heals exactly where the ring crosses the sand.
d = op("ADD", op("MULTIPLY", dP, useP), op("MULTIPLY", dY, op("SUBTRACT", 1.0, useP)))
R = op("ADD", 0.0, 0.0, name="RING_R")             # set per frame by render_sc02.py (= scene ring_r)
k = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
Lk.new(d, k.inputs["Value"]); Lk.new(op("SUBTRACT", R, 2.5), k.inputs["From Min"]); Lk.new(op("ADD", R, 2.5), k.inputs["From Max"])
# a slight blur of the mask: motion blur averages the Position pass, which would otherwise stipple the ring edge
kb = node("CompositorNodeBlur"); kb.inputs["Size"].default_value = (4, 4); Lk.new(k.outputs[0], kb.inputs["Image"])
mix = node("ShaderNodeMix", data_type="RGBA"); Lk.new(kb.outputs["Image"], mix.inputs["Factor"])
Lk.new(rY.outputs["Image"], mix.inputs["A"]); Lk.new(rP.outputs["Image"], mix.inputs["B"])
# the light of the ring front itself (thin, warm, fading with the ring)
g = op("EXPONENT", op("MULTIPLY", op("POWER", op("DIVIDE", op("SUBTRACT", d, R), 3.0), 2.0), -1.0))
G = op("MULTIPLY", g, op("ADD", 0.0, 0.0, name="RING_GLOW"))
glow = node("ShaderNodeMix", data_type="RGBA", blend_type="ADD"); Lk.new(op("MULTIPLY", G, 0.45), glow.inputs["Factor"])
Lk.new(mix.outputs["Result"], glow.inputs["A"]); glow.inputs["B"].default_value = (1.0, 0.72, 0.42, 1)
# before the ring and after it: one layer only (set per frame by render_sc02.py)
fP = node("ShaderNodeMix", data_type="RGBA"); fP.name = fP.label = "ONLY_PRESENT"
Lk.new(glow.outputs["Result"], fP.inputs["A"]); Lk.new(rP.outputs["Image"], fP.inputs["B"])
fY = node("ShaderNodeMix", data_type="RGBA"); fY.name = fY.label = "ONLY_1997"
Lk.new(fP.outputs["Result"], fY.inputs["A"]); Lk.new(rY.outputs["Image"], fY.inputs["B"])
# the Scene 01 grade, unchanged
gl = node("CompositorNodeGlare")
gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Quality"].default_value = "Medium"
gl.inputs["Threshold"].default_value = 1.0; gl.inputs["Strength"].default_value = 0.35; gl.inputs["Size"].default_value = 0.55
Lk.new(fY.outputs["Result"], gl.inputs["Image"])
hs = node("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = 1.2; hs.inputs["Value"].default_value = 1.0
Lk.new(gl.outputs["Image"], hs.inputs["Image"])
cbn = node("CompositorNodeColorBalance"); cbn.inputs["Type"].default_value = "Lift/Gamma/Gain"; cbn.inputs["Factor"].default_value = 1.0
[s_ for s_ in cbn.inputs if s_.name == "Lift" and s_.type == "RGBA"][0].default_value = (0.97, 0.99, 1.04, 1)
[s_ for s_ in cbn.inputs if s_.name == "Gain" and s_.type == "RGBA"][0].default_value = (1.03, 1.0, 0.965, 1)
Lk.new(hs.outputs["Image"], cbn.inputs["Image"])
el = node("CompositorNodeEllipseMask"); el.inputs["Size"].default_value = (1.25, 1.15)
bl_ = node("CompositorNodeBlur"); bl_.inputs["Size"].default_value = (260, 260); Lk.new(el.outputs["Mask"], bl_.inputs["Image"])
vgf = op("MULTIPLY_ADD", bl_.outputs["Image"], 0.22); N[vgf.node.name].inputs[2].default_value = 0.78
vg = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); vg.inputs["Factor"].default_value = 1.0
Lk.new(cbn.outputs["Image"], vg.inputs["A"]); Lk.new(vgf, vg.inputs["B"])
o_ = node("NodeGroupOutput"); Lk.new(vg.outputs["Result"], o_.inputs[0])
sc.compositing_node_group = ng
sc.render.use_compositing = True

# ---------------------------------------------------------------- save (Scene 01 file untouched)
for f in bpy.data.fonts:
    if f.filepath and not f.packed_file and os.path.exists(bpy.path.abspath(f.filepath)):
        f.pack()
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT), relative_remap=True)
print("SC02 SAVED", OUT, [l.filepath for l in bpy.data.libraries], "frames", sc.frame_start, sc.frame_end,
      "layers", [vl.name for vl in sc.view_layers], "X", T.XY)
