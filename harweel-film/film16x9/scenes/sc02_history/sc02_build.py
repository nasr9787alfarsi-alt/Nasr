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
# (final corrections) the Y1997 layer gets its own local copy of the Scene 01 sun: the same light data (linked from the
# environment library, unchanged), the same position and angle. The copy lets the sun leave the glass 2004 out of its
# light (light linking, set where the 2004 is made, below), which a linked object cannot keep in this file. The
# 'Present' layer and Scene 01 still use the library sun itself.
SUN97 = bpy.data.objects["Sun"].copy(); SUN97.name = "TL_Sun_1997"
C_L97.objects.link(SUN97)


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

# time ring: born as the pulse sinks in; it crosses the plant (40-350 m) slowly enough to see it crumble (about f322-352),
# passes the camera about f332, then rushes out to the horizon by f358
RING0, RING1, RMAX = 312, 358, 900.0
RING_KEYS = [(312, 0.0), (318, 10.0), (326, 42.0), (336, 118.0), (346, 225.0), (352, 360.0), (358, 900.0)]


def monotone_cubic(pts):
    """Fritsch-Carlson monotone cubic through (x, y) points: smooth, never overshoots (the ring never moves back)."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; n = len(pts)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else (d[i - 1] + d[i]) / 2 for i in range(1, n - 1)] + [d[-1]]
    for i in range(n - 1):
        if d[i] == 0:
            m[i] = m[i + 1] = 0.0
        else:
            a, b = m[i] / d[i], m[i + 1] / d[i]
            h = a * a + b * b
            if h > 9:
                t_ = 3 / math.sqrt(h); m[i] = t_ * a * d[i]; m[i + 1] = t_ * b * d[i]

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = max(j for j in range(n - 1) if xs[j] <= x)
        h = xs[i + 1] - xs[i]; t = (x - xs[i]) / h
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i]
                + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1])
    return f


ring_fn = monotone_cubic(RING_KEYS)
bake("ring_r", [1, RING0 - 1] + list(range(RING0, RING1 + 1)) + [F1], lambda f: 0.0 if f < RING0 else ring_fn(f))
RING_FRAMES = [f + s_ / 10.0 for f in range(RING0, RING1) for s_ in range(10)] + [RING1]
RING_RADII = [ring_fn(f) for f in RING_FRAMES]
T.keys(sc, "ring_glow", [(1, 0), (F_STOP, 0), (RING0 + 2, 1.0), (346, 0.7), (360, 0.0)])
T.keys(sc, "seam_on", [(1, 1.0)])
T.keys(sc, "now_x", [(1, X97), (505, X97), (552, X04)])
# 1997: rise (linear 0..1, shaped by smoothstep in the driver and in the spill grains), glow, light pool
Y97_A, Y97_B = 370, 456      # the year lifts on its baseline (lid-like) over 3.6 s
bake("y97_rise", [1, Y97_A, Y97_B, F1], lambda f: min(1.0, max(0.0, (f - Y97_A) / (Y97_B - Y97_A))))
T.keys(sc, "y97_glow", [(1, 0), (356, 0), (368, 1.0), (456, 0.8), (500, 0.6), (560, 0.35)])
T.keys(sc, "y97_pool", [(1, 0), (352, 0), (364, 1.0), (470, 0.75), (500, 1.0), (552, 0.3),
                        (600, 0.3), (660, 0.12)])   # (final polish) dimmer once out of view: 1997 stands out in the wide
# 2004
T.keys(sc, "draw_H", [(1, 0), (540, 0), (572, 1)])
T.keys(sc, "draw_Z", [(1, 0), (546, 0), (578, 1)])
T.keys(sc, "draw_S", [(1, 0), (552, 0), (584, 1)])
T.keys(sc, "draw_D", [(1, 0), (558, 0), (590, 1)])
T.keys(sc, "labels_on", [(1, 0), (572, 0), (592, 1)])
T.keys(sc, "y04_shell", [(1, 0), (538, 0), (562, 1)])   # the glass vessel forms from the sand up
T.keys(sc, "oil_fill", [(1, 0), (576, 0), (606, 1)])     # the Zalzala outline warms to amber
T.keys(sc, "pipe_draw", [(1, 0), (552, 0), (578, 1)])   # the glass pipe draws itself from the well to the inlet
# first oil comes up out of the ground and runs along the pipe (f580-616). (final corrections) The camera watches the
# pipe side-on from the inlet end: its first 8.5 m (up out of the sand at the well, then towards the camera) are
# foreshortened, its last 5 m (along the base's end, to the inlet) are seen broadside. So the front runs quickly up
# the riser and the near-end-on stretch, then at a steady 0.21 m/frame along the broadside stretch, so that on screen
# it travels at a fairly even pace the whole way; it eases out as it reaches the inlet.
def _oil_front():
    v = [(0.70 + (0.215 - 0.70) * ss(588.0, 595.0, f + 0.5)) * ss(579.0, 585.0, f + 0.5) * (1.0 - 0.6 * ss(611.0, 616.0, f + 0.5))
         for f in range(580, 616)]
    tot, acc, out = sum(v), 0.0, {580: 0.0}
    for i, v_ in enumerate(v):
        acc += v_; out[581 + i] = acc / tot
    return out
OIL_FRONT = _oil_front()
bake("oil_flow", [1] + list(range(580, 617)), lambda f: OIL_FRONT.get(f, 0.0))
T.keys(sc, "base_fill", [(1, 0), (615, 0), (639, 1)])   # ... into the base: the front runs along its floor
# ... (revision 3b: three readable stages, metres above the base bottom) a 23-25 cm layer while the front runs along
# the floor (f615-639; final polish: was 19-21 cm, a fuller stream of amber in the base); the oil collects until the
# base is full (f634-645, 0.32 m); then it rises into the figures, to about nine tenths of their height (f644-665).
# (final corrections: the run along the pipe takes 1.5 s, was 1.1 s, so it can be followed at normal speed; the
# stages after it moved 6 frames later, the rise in the figures compressed by two frames to end as before)
bake("y04_level", [1, 613] + list(range(614, 667)) + [F1],
     lambda f: 0.0 if f < 614 else 0.23 + 0.02 * ss(615, 636, f) + 0.07 * ss(634, 645, f) + 2.12 * ss(644, 665, f))
T.keys(sc, "amber_amt", [(1, 0), (640, 0), (676, 1)])    # the seam ahead turns amber
# the hourglass
T.keys(sc, "funnel_r", [(1, 0), (692, 0), (744, T.FUNNEL_R)])
T.keys(sc, "cave_fog", [(1, 0), (751, 0), (758, 1.0)])   # the chamber's air (compositor depth fog; final corrections: was f744-749)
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
m_sand, m_dorm = T.mat_sandcast(), T.mat_dormant()
y97 = T.year_object("1997", "TL_Year_1997", C_TL, m_sand, disp=0.015)
T.place(y97, 1997)
Z0 = -0.32                    # lying face-up just under the sand before it lifts
bpy.context.view_layer.update()
T.sand_slide(sc, C_TL, y97, Y97_A / 24.0, Y97_B / 24.0, Z0)
# lid-like lift: rotation about its own baseline from flat (face up) to upright, origin rising from Z0 to the ground
T.drive(y97, "rotation_euler", sc, "y97_rise", "1.570796*(v*v*(3-2*v))", index=0)
T.drive(y97, "location", sc, "y97_rise", f"{Z0:.3f}*(1-v*v*(3-2*v))", index=2)
T.sand_collar(sc, C_TL, y97, ground97)
T.uplight(sc, C_TL, 1997, "y97_glow", 450.0)
# revision 3: a soft warm key from the front-left, linked to the year alone (the sand around it keeps the scene's
# light): the low sun only grazes 1997's face, so its figures read flat; this models their bevels and courses
k97d = bpy.data.lights.new("TL_Key_1997", "AREA"); k97d.shape = "DISK"; k97d.size = 5.0; k97d.color = (1.0, 0.88, 0.74)
k97 = bpy.data.objects.new("TL_Key_1997", k97d); C_TL.objects.link(k97)
k97.location = (T.XY[1997] - 3.5, T.SY + T.Y_OFF - 11.5, 5.0)
k97.rotation_euler = (Vector((T.XY[1997], T.SY + T.Y_OFF, 1.4)) - k97.location).to_track_quat("-Z", "Y").to_euler()
k97.visible_camera = False
rcv = bpy.data.collections.new("TL_Key_1997_Receivers"); rcv.objects.link(y97)
k97.light_linking.receiver_collection = rcv
for f_, e_ in ((1, 0.0), (378, 0.0), (404, 900.0), (520, 900.0), (540, 0.0)):
    k97d.energy = e_; k97d.keyframe_insert("energy", frame=f_)
y04, y04o = T.y2004_vessel(sc, C_TL)       # the glass vessel on its base, and the oil inside it
# (final corrections) the sun does not light the glass 2004 directly. At f623-629 its low disc caught the faceted top
# edge of the base as a hot spot that flickered on and off from frame to frame (a three-frame sparkle that read as a
# rendering artefact). The glass still reflects and refracts the sky, the sand and the oil, and still casts its shadow;
# the sand, the oil, the pipe and every other object keep the sun as before.
sxc = bpy.data.collections.new("TL_Sun_1997_Receivers"); sxc.objects.link(y04)
for co_ in sxc.collection_objects:
    co_.light_linking.link_state = "EXCLUDE"
SUN97.light_linking.receiver_collection = sxc
# 2014 / 2019 / 2024, dormant: the same sand-cast family as 1997, unlit and dusted, set a little into the sand (sunk
# deeper, the base bar of each "2" would disappear). They are seen only in the wide view, so each is turned to face that
# camera (no foreshortening) and sized so that it reads at about the height of 2004 on screen, slightly smaller
# (T.DORMANT: forced perspective, computed from the wide camera). Not yet real, they cast no shadow: at the 8 deg sun
# their 25 m shadows would lie between the years and read as doubled type.
for yr in (2014, 2019, 2024):
    ob = T.year_object(str(yr), f"TL_Year_{yr}", C_TL, m_dorm, disp=0.015)
    sc_, yaw_ = T.DORMANT[yr]
    T.place(ob, yr, z=-0.03 * T.H_YEAR * sc_)
    ob.rotation_euler.z = math.radians(yaw_)
    ob.scale = (sc_,) * 3
    ob.visible_shadow = False
    # not rendered before the crane up to the wide view (they are out of frame when they appear): earlier, far off by
    # the horizon, they would only be small, cut-off shapes competing with 1997 and 2004
    ob.hide_render = True; ob.keyframe_insert("hide_render", frame=1)
    ob.hide_render = False; ob.keyframe_insert("hide_render", frame=664)
# the cluster, first oil, the hourglass funnel, the ring front
T.cluster(sc, C_TL)
T.first_oil(sc, C_TL, height, y04)
# (revision 3b) 2004 in the wide view: the vessel, its oil and the pipe are enlarged 1.5x about the ground under the
# vessel's centre while the camera cranes up and away from it (f666-696). Hidden by the move (2004 shrinks on screen
# about eight times over those frames), it lets 2004 read in the wide view at the size of the other years. Nothing
# returns to 2004 after the wide view.
from mathutils import Matrix
piv = bpy.data.objects.new("TL_Y2004_WideScale", None); C_TL.objects.link(piv)
piv.location = (T.XY[2004], SY + T.Y_OFF, height(T.XY[2004], SY + T.Y_OFF))
for n_ in ("TL_Year_2004", "TL_Year_2004_Oil", "TL_OilPipe", "TL_OilPipe_Oil"):
    o_ = bpy.data.objects[n_]; o_.parent = piv; o_.matrix_parent_inverse = Matrix.Translation(piv.location).inverted()
piv.scale = (1.0,) * 3; piv.keyframe_insert("scale", frame=666)
piv.scale = (T.Y04_WIDE_SCALE,) * 3; piv.keyframe_insert("scale", frame=696)
T.funnel(sc, C_TL, z0=height(X97, SY))
_ch_obs, _ch_lights = T.chamber(sc, C_TL, height(X97, SY))
# (final corrections) Seen from above, through the neck, the lit chamber floor 32 m below read as a pale disc: a
# shallow, closed pit, then a pale blur as the camera went through. The chamber stays dim (15 %) while the camera
# looks down through the neck, so the opening reads as a deep, dark way in; its light comes up as the camera passes
# through and lifts its eyes (f750-758), and its haze with it (cave_fog, f751-758). From f758 on, nothing changes:
# the end of the scene (f761-768, where Scene 03 starts) is exactly as before.
# The throat's spot lamp is also hidden from the camera (seen from above through the neck, its bulb could show as a
# bright dot on the floor), and it is fully off until the camera is through: the falling sand passes within
# centimetres of it, and from straight above those few grains showed as a glowing dot in the dark neck.
for lo_ in _ch_lights:
    lo_.visible_camera = False
    e_ = lo_.data.energy
    lo_.data.energy = e_ * (0.0 if lo_.data.type == "SPOT" else 0.15); lo_.data.keyframe_insert("energy", frame=750)
    lo_.data.energy = e_; lo_.data.keyframe_insert("energy", frame=758)
T.ring_front(sc, C_RING)
T.ring_curtain(sc, C_RING)
# the plant crumbles into sand as the ring reaches it (1997 layer: the grains appear where the plant has just dissolved)
FAC = [o for o in bpy.data.collections["FACILITY"].all_objects if o.type == "MESH" and not o.name.startswith("Road_")
       and "ChainLink" not in o.name and "GaugeFace" not in o.name]
T.plant_crumble(sc, C_TL, FAC, RING_FRAMES, RING_RADII, cam_ref=(-185.0, SY - 18.0, 6.0))
# glass inside glass, and oil: enough bounces for the 2004 vessel
sc.cycles.max_bounces = max(sc.cycles.max_bounces, 12)
sc.cycles.transmission_bounces = max(sc.cycles.transmission_bounces, 12)
sc.cycles.transparent_max_bounces = max(sc.cycles.transparent_max_bounces, 16)
sc.cycles.glossy_bounces = max(sc.cycles.glossy_bounces, 4)
# a soft point of light at the 1997 base for the 'hidden' beat (the glow under the sand)
bl = bpy.data.lights.new("TL_Y1997_BaseGlow", "POINT"); bl.color = (1.0, 0.62, 0.28); bl.shadow_soft_size = 1.5
blo = bpy.data.objects.new("TL_Y1997_BaseGlow", bl); C_TL.objects.link(blo); blo.location = (X97 - 0.8, SY + T.Y_OFF - 1.6, 0.25)
T.drive(bl, "energy", sc, "y97_pool", "v*900.0")
blo.visible_camera = False
tplo.visible_camera = False
# (final polish) 1997 in the wide view: seen from the wide camera it stood about 50 deg off its face, so its figures
# overlapped. While it is out of view (f600-660, the camera is on 2004 and looking away from it) the year, its sand
# mound, its sand slide and its key light turn 28 deg about the year's centre to face the wide camera more squarely;
# the reveal (f289-559) is untouched. The uplight and the base glow stay where they are (turned with the year, the
# uplight would light the funnel's far wall in the dive). The soft front key stays off in the wide view (tested at 700
# and 900 W: it filled the turned faces to the tone of the sand and the figures went flat; without it the low sun
# models them and they read clearly).
piv97 = bpy.data.objects.new("TL_Y1997_WideTurn", None); C_TL.objects.link(piv97)
piv97.location = (X97, SY + T.Y_OFF, 0.0)
for n_ in ("TL_Year_1997", "TL_Y1997_SandCollar", "TL_Y1997_SandSlide", "TL_Key_1997"):
    o_ = bpy.data.objects[n_]; o_.parent = piv97; o_.matrix_parent_inverse = Matrix.Translation(piv97.location).inverted()
piv97.rotation_euler.z = 0.0; piv97.keyframe_insert("rotation_euler", index=2, frame=600)
piv97.rotation_euler.z = math.radians(-28.0); piv97.keyframe_insert("rotation_euler", index=2, frame=660)
# ... and the side of its sand mound that the turn brings over the funnel's rim settles flat into the sand (a shape key,
# while out of view), so in the dive (f730-745) the mound tapers off before the rim instead of being cut off by the hole
# (turned in place, its front toe would hang over the funnel as a ledge). The figures themselves stay clear of the rim.
col97 = bpy.data.objects["TL_Y1997_SandCollar"]
kb97 = col97.data.shape_keys.key_blocks
clr97 = col97.shape_key_add(name="FunnelClear", from_mix=False)
ca_, sa_ = math.cos(math.radians(-28.0)), math.sin(math.radians(-28.0))
cx_, cy_ = X97, SY + T.Y_OFF
for k_, (b_, h_) in enumerate(zip(kb97["Basis"].data, kb97["Heap"].data)):
    x_, y_ = h_.co.x - cx_, h_.co.y - cy_
    dx_, dy_ = cx_ + ca_ * x_ - sa_ * y_ - X97, cy_ + sa_ * x_ + ca_ * y_ - SY      # turned position, from the funnel centre
    th_ = math.atan2(dy_, dx_)
    w_ = 1.0 + sum(a * math.sin(th_ * kk + p) for kk, a, p in T.FUNNEL_WOB)
    c_ = math.hypot(dx_, dy_) - T.FUNNEL_R * 0.985 * w_                              # clearance from the hole's edge (m)
    t_ = min(1.0, max(0.0, (1.2 - c_) / 1.0)); f_ = t_ * t_ * (3.0 - 2.0 * t_)        # 1 within 0.2 m of the edge
    tz_ = h_.co.z * (1.0 - f_) - 0.09 * f_
    clr97.data[k_].co = (b_.co.x, b_.co.y, b_.co.z + tz_ - h_.co.z)
clr97.value = 0.0; clr97.keyframe_insert("value", frame=600)
clr97.value = 1.0; clr97.keyframe_insert("value", frame=660)

# ---------------------------------------------------------------- camera: one continuous journey from the Sc01 frame
cams = bpy.data.collections["CAMERAS"]
cd = bpy.data.cameras.new("CAM_2_Journey"); cd.lens = 35; cd.sensor_width = 36; cd.clip_start = 0.04; cd.clip_end = 60000
cam = bpy.data.objects.new("CAM_2_Journey", cd); cams.objects.link(cam)
tgt = bpy.data.objects.new("CAM_2_Journey_Target", None); cams.objects.link(tgt)
con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
cd.dof.use_dof = True; cd.dof.focus_object = tgt; cd.dof.aperture_fstop = 11.0
# The camera path (motion pass). Waypoints: frame, camera, target (SY-relative y), tangent factor.
# Tangent factor 1 = pass through at the natural speed (time-scaled Catmull-Rom), 0 = come to rest. The path is baked
# per frame from cubic Hermite segments: velocity is continuous everywhere (no hidden stops, no snaps), it starts at rest
# (the settled last frame of Scene 01), comes to rest once on purpose (the wide view, f724), and still moves at f768,
# descending, so Scene 03 can carry on the same move.
# f466 keeps the tangent it had (m/frame, camera and target): the reveal before it (f392-466) is unchanged
T466 = ((0.08, 0.062857, 0.025), (0.001429, -0.022857, -0.027143))
CAM = [
    (288, (-226.0, -24.0, 8.0), (-168.0, 8.0, -4.0), 0.0),    # = last frame of Scene 01 (CAM_1D at rest)
    (300, (-219.0, -22.6, 7.7), (-146.0, 7.0, -2.0), 1.0),    # 2A: the camera sets off after the pulse
    (312, (-206.0, -20.5, 7.0), (-108.0, 8.0, -0.2), 1.0),    #     the pulse stops on 1997; the ring is born
    (330, (-176.0, -17.0, 5.0), (-86.0, 8.0, 0.6), 1.0),      #     the plant crumbles to sand; the ring passes the camera
    (356, (-118.0, -14.0, 2.4), (-80.0, 3.0, 1.0), 1.0),      #     1997 desert; gliding in low
    (392, (-92.0, -6.8, 0.7), (-80.5, 5.5, 1.3), 1.0),        # 2B: at sand level as 1997 breaks out of the sand
    (430, (-85.2, -8.6, 0.85), (-80.3, 5.6, 1.7), 1.0),       #     arcing round the lifting year
    (466, (-78.8, -9.2, 1.2), (-80.3, 5.8, 1.9), T466),        #     square on: the low sun rakes across its face
    # (final corrections) the end of 2B no longer pushes in under the year (its figures ran out of the top and side of
    # the frame, smeared, at f480-505): the camera eases back and up a little, so the whole year stays in frame with
    # its glow at its foot ('hidden') and the subtitle area above it clear, ...
    (500, (-78.6, -10.6, 1.45), (-80.0, 5.4, 1.15), 1.0),
    # ... then turns east along the seam, low (about 1.5 m, 9-10 m south of the seam, so the seam stays in the lower
    # middle of the frame): 1997 leaves on the left as a whole, in about five frames, and the seam leads on to 2004
    (522, (-69.0, -9.6, 1.5), (-54.0, 7.0, 0.9), 1.0),
    (538, (-50.0, -8.6, 1.7), (-25.0, 10.0, 1.0), 1.0),       # 2C: along the seam, the year marks lighting up, to 2004
    # 2D: the first oil, one continuous move that keeps the whole of 2004 in frame. Final corrections: the oil is the
    # story here. The pipe runs straight back from the inlet, so from in front of the year it was seen end-on (a few
    # pixels long). The camera now comes round to the inlet end while the pipe draws itself, and watches the oil come up
    # at the well and run the whole length of the pipe side-on (the year whole on the right, seen at about 40 deg); as
    # the oil pours into the base it swings round square on for the run along the base and the rise in the figures.
    (566, (-42.5, -1.0, 3.0), (-22.5, 10.2, 0.6), 1.0),       #     the vessel has formed; the pipe draws itself
    (584, (-38.8, 3.9, 3.4), (-21.8, 10.2, 0.4), 1.0),        #     side-on to the pipe: first oil comes up at the well
    (612, (-37.4, 4.9, 3.3), (-21.2, 10.3, 0.3), 1.0),        #     ... and runs the length of the pipe to the inlet
    (636, (-32.4, -2.6, 1.5), (-24.2, 6.4, 1.15), 1.0),       #     round to the front: the run along the base fills it
    (660, (-31.0, -2.4, 1.1), (-24.0, 6.0, 1.45), 0.06),     #     square on: 2004 in oil, backlit by the low sun (held)
    (704, T.WIDE_CAM, T.WIDE_TGT, 0.35),                     # 2E: crane up and back: the whole road of time, five years
    (718, T.along(0.04), T.WIDE_TGT, 1.0),                   #     held (drifting): the dormant years' notes; sand drains
    # 2F: the dive. These keys only shape the exit from the held wide view (the velocity at f718) and the fixed last
    # segment (f761-768, the frame Scene 03 starts from: kept exactly as approved). Frames 718-760 are replaced below
    # by one continuous, steady dive (final corrections): see DIVE.
    (730, (-104.0, -56.0, 44.0), (-80.0, 0.0, -1.0), 1.0),
    (740, (-86.9, -16.9, 18.3), (-80.0, 0.0, -4.0), 1.0),
    (745, (-82.4, -5.8, 5.4), (-79.5, 1.2, -10.0), 1.0),
    (749, (-80.0, 0.0, -3.6), T.look((-80.0, 0.0, -3.6), 66.0, 60.0), 1.0),     # through the neck
    (755, (-78.6, 3.6, -9.5), T.look((-78.6, 3.6, -9.5), 58.0, 45.0), 1.0),     # lifting its eyes, turning ...
    (761, (-77.5, 6.0, -12.8), T.look((-77.5, 6.0, -12.8), 50.0, 29.0), 1.0),
    (768, T.CH_END_CAM, T.look(T.CH_END_CAM, T.CH_HEAD, T.CH_PITCH), 0.35),    # ... to the cliff receding into the haze
]


def hermite_path(keys):
    """Per-frame positions through the waypoints: cubic Hermite, time-scaled Catmull-Rom tangents times each key's
    factor; the last key keeps the velocity of the last segment (the move continues into Scene 03)."""
    fr = [k[0] for k in keys]; P = [Vector(k[1]) for k in keys]; n = len(keys)
    M = []
    for i in range(n):
        if i == 0:
            m = (P[1] - P[0]) / (fr[1] - fr[0])
        elif i == n - 1:
            m = (P[-1] - P[-2]) / (fr[-1] - fr[-2])
        else:
            m = (P[i + 1] - P[i - 1]) / (fr[i + 1] - fr[i - 1])
        w = keys[i][2]
        M.append(Vector(w) if isinstance(w, (tuple, list)) else m * w)      # an explicit tangent, or a factor
    outp = {}
    for i in range(n - 1):
        h = fr[i + 1] - fr[i]
        for f in range(fr[i], fr[i + 1] + 1):
            t = (f - fr[i]) / h
            h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
            outp[f] = P[i] * h00 + M[i] * (h10 * h) + P[i + 1] * h01 + M[i + 1] * (h11 * h)
    return outp


cw_ = lambda w: w[0] if isinstance(w, tuple) else w      # a pinned key holds (camera tangent, target tangent)
tw_ = lambda w: w[1] if isinstance(w, tuple) else w
cpath = hermite_path([(f, (c[0], SY + c[1], c[2]), cw_(w)) for f, c, t, w in CAM])
tpath = hermite_path([(f, (t[0], SY + t[1], t[2]), tw_(w)) for f, c, t, w in CAM])
# From the held wide view down into the shaft the camera tilts through ~80 deg. Interpolating the target position
# would put most of that rotation in the last few frames (the target comes close to the camera); here the aim
# DIRECTION is interpolated instead (Hermite on unit vectors, same tangent factors), so the tilt is even and smooth.
AIM_FROM = 718
ak = [(f, cpath[f], tpath[f], w) for f, c, t, w in CAM if f >= AIM_FROM]
dirs = hermite_path([(f, tuple((tt - cc).normalized()), w) for f, cc, tt, w in ak])
dist = hermite_path([(f, ((tt - cc).length, 0.0, 0.0), w) for f, cc, tt, w in ak])
for f in dirs:
    tpath[f] = cpath[f] + dirs[f].normalized() * dist[f].x


# DIVE (final corrections). The old dive ran at a growing rate: the hourglass doubled on screen every 2 frames as the
# camera neared it (speed / distance went from 0.05 to 1.0 per frame), and it entered the neck at a slant, so the
# funnel, a blur of sand and the rock followed each other like cuts. Now:
#  A (f718-746) the camera swoops from the wide view towards the hourglass with the hole held at the centre of the
#    frame. Its distance to the neck shrinks by a steady 11 % a frame (after an easy start from the drift of the held
#    view), so the hole grows at an even rate, and its path curves from the 25 deg line of the wide view to nearly
#    straight down over the funnel (76 deg), so it can enter the neck along its axis.
#  B (f746-761) down the axis through the neck (the walls pass round the edge of the frame), then out into the
#    chamber, lifting its eyes to the cliff; it joins the approved last segment (f761-768) in position, speed and aim.
def _ss(x):
    x = min(1.0, max(0.0, x)); return x * x * (3 - 2 * x)


def _slerp(a, b, t):
    a = a.normalized(); b = b.normalized()
    om = math.acos(max(-1.0, min(1.0, a.dot(b))))
    if om < 1e-6:
        return a
    return (a * math.sin((1 - t) * om) + b * math.sin(t * om)) / math.sin(om)


DIVE = dict(F0=718, F1=746, F2=761, d1=8.0, elev1=76.0, ramp=10, neck_f=752, neck_z=-4.4, aim_blend=12)


def dive(cp, tp, T_, F0, F1, F2, d1, elev1, ramp, neck_f, neck_z, aim_blend):
    S0 = cp[F0]; V0 = cp[F0 + 1] - cp[F0]
    d0 = (S0 - T_).length; n0 = (S0 - T_) / d0
    az = math.atan2(n0.y, n0.x); e1 = math.radians(elev1)
    n1 = Vector((math.cos(az) * math.cos(e1), math.sin(az) * math.cos(e1), math.sin(e1)))
    r0 = max(0.0, -V0.dot(n0) / d0)                   # the rate of approach the held view already has at F0
    L = math.log(d0 / d1); N = F1 - F0
    prof = [_ss((k + 0.5) / ramp) for k in range(N)]
    c = (L - sum(r0 * (1 - p) for p in prof)) / sum(prof)
    lnd = [math.log(d0)]
    for p in prof:
        lnd.append(lnd[-1] - (r0 * (1 - p) + c * p))
    sw = math.log(d0 / 7.0)
    C, A = {}, {}
    aim0 = (tp[F0] - S0).normalized()
    for k in range(N + 1):
        f = F0 + k
        C[f] = T_ + _slerp(n0, n1, _ss((math.log(d0) - lnd[k]) / sw)) * math.exp(lnd[k])
        A[f] = _slerp(aim0, (T_ - C[f]).normalized(), _ss(k / aim_blend))
    P1, V1, P2, V2 = C[F1], C[F1] - C[F1 - 1], cp[F2], cp[F2 + 1] - cp[F2]
    Pn = Vector((T_.x, T_.y, neck_z))
    Vn = (Pn - P1) / (neck_f - F1) * 0.5 + (P2 - Pn) / (F2 - neck_f) * 0.5
    for (fa, pa, va), (fb, pb, vb) in (((F1, P1, V1), (neck_f, Pn, Vn)), ((neck_f, Pn, Vn), (F2, P2, V2))):
        h = fb - fa
        for f in range(fa, fb + 1):
            t = (f - fa) / h
            h00, h10, h01, h11 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t, -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
            C[f] = pa * h00 + va * (h10 * h) + pb * h01 + vb * (h11 * h)
    aF1, aF2, dist2 = A[F1], (tp[F2] - cp[F2]).normalized(), (tp[F2] - cp[F2]).length
    for f in range(F1, F2):
        A[f] = _slerp(aF1, aF2, _ss((f - F1) / (F2 - F1)))
    for f in range(F0, F2):
        cp[f] = C[f]; tp[f] = C[f] + A[f] * dist2


dive(cpath, tpath, Vector((T.THROAT[0], SY + T.THROAT[1], T.THROAT[2])), **DIVE)
for f in sorted(cpath):
    cam.location = cpath[f]; cam.keyframe_insert("location", frame=f)
    tgt.location = tpath[f]; tgt.keyframe_insert("location", frame=f)
for ob in (cam, tgt):
    cb_ = anim_utils.action_get_channelbag_for_slot(ob.animation_data.action, ob.animation_data.action_slot)
    for fc in cb_.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
        fc.update()
mk = sc.timeline_markers.new("CAM_2_J", frame=F0); mk.camera = cam
for n_ in ("TL_FunnelGrains", "TL_ChDust"):
    bpy.data.objects[n_].modifiers["GN"].node_group.nodes["CAMREF"].inputs["Object"].default_value = cam
# one focal length (35 mm) for the whole journey, every change of framing a real camera move, until the dive: there the
# lens widens to 28 mm (while the camera is moving fast, so it is not read as a zoom) to open up the chamber below
cd.lens = 35.0; cd.keyframe_insert("lens", frame=726)
cd.lens = 28.0; cd.keyframe_insert("lens", frame=748)
# Motion blur (shutter, in frames). 0.5 by default. (final corrections) Shorter where the camera turns or travels fast,
# so nothing smears: 0.25 while 1997 leaves the frame and the camera runs low along the seam (f490-546; it was the
# smearing the director saw at about 10 s); 0.3 for the first oil (f584-660, the oil front must stay crisp) and the
# start of the crane up to the wide view (f660-680, where the aim turns fastest); 0.15 in the dive.
for f_, v_ in ((476, 0.5), (490, 0.25), (546, 0.25), (560, 0.5), (576, 0.5), (584, 0.3), (680, 0.3), (692, 0.5),
               (714, 0.5), (726, 0.15)):
    sc.render.motion_blur_shutter = v_; sc.render.keyframe_insert("motion_blur_shutter", frame=f_)
# report the motion (speed per frame) so the pass can be checked numerically
sp = [((cpath[f + 1] - cpath[f]).length, f) for f in range(288, 768)]
print("CAM speed m/frame: max %.2f at f%d; f288 %.3f; f723-725 %.3f; f767 %.3f" %
      (max(sp)[0], max(sp)[1], sp[0][0], (cpath[725] - cpath[723]).length / 2, sp[-1][0]))

# ---------------------------------------------------------------- view layers
vlP = sc.view_layers[0]; vlP.name = "Present"; vlP.use_pass_position = True; vlP.use_pass_normal = True
vlY = sc.view_layers.new("Y1997"); vlY.use_pass_position = True; vlY.use_pass_z = True
for vl_ in (vlP, vlY):
    vl_.pass_alpha_threshold = 0.5    # the dust curtain (alpha <= 0.42) is never written into the Position pass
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


R = op("ADD", 0.0, 0.0, name="RING_R")             # set per frame by render_sc02.py (= scene ring_r)
# the fine edge noise (1.1 m features) is pixel-sized on the far plant, where it only stipples: it fades out as the
# ring passes 80-140 m (the near front, the ground light and the dust curtain keep it)
fineK = node("ShaderNodeMapRange"); fineK.clamp = True; Lk.new(R, fineK.inputs["Value"])
fineK.inputs["From Min"].default_value = 140.0; fineK.inputs["From Max"].default_value = 80.0


def ring_dist(rl, pos=None):
    pos = pos or rl.outputs["Position"]
    s = node("ShaderNodeSeparateXYZ"); Lk.new(pos, s.inputs[0])
    dx = op("SUBTRACT", s.outputs["X"], X97); dy = op("SUBTRACT", s.outputs["Y"], SY)
    dh = op("SQRT", op("ADD", op("MULTIPLY", dx, dx), op("MULTIPLY", dy, dy)))
    # the front leans outward: higher parts are reached first, so structures erode from the top down into the sand
    # (T.ring_metric: the crumbling grains use the same distance)
    deff = op("SUBTRACT", dh, op("MULTIPLY", op("MAXIMUM", s.outputs["Z"], 0.0), T.RING_TOP_FIRST))
    # an organic, world-fixed irregularity: the front is never a clean circle; the edge breaks up as it crumbles
    # (T.RING_NOISE: the ground light, the dust curtain and the front grains follow the same edge)
    for sc_, det, amp in T.RING_NOISE:
        n_ = node("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = sc_; n_.inputs["Detail"].default_value = det
        Lk.new(pos, n_.inputs["Vector"])
        dn = op("MULTIPLY", op("SUBTRACT", n_.outputs["Fac"], 0.5), amp)
        deff = op("ADD", deff, dn if sc_ < 0.5 else op("MULTIPLY", dn, fineK.outputs[0]))
    has = op("GREATER_THAN", op("ADD", op("ABSOLUTE", s.outputs["X"]), op("ABSOLUTE", s.outputs["Y"])), 0.001)
    above = op("GREATER_THAN", s.outputs["Z"], -0.05)
    return deff, op("MULTIPLY", has, above), has


dP, useP, hasP = ring_dist(rP)
dY, _, hasY = ring_dist(rY)
# A pixel whose present-day surface stands on or above the ground (plant, roads, sand) switches when the ring reaches
# that surface. A pixel that looks into the open section (strata wall, void below the cut) switches when the ring
# reaches the 1997 ground seen at that pixel: the cut heals exactly where the ring crosses the sand.
d = op("ADD", op("MULTIPLY", dP, useP), op("MULTIPLY", dY, op("SUBTRACT", 1.0, useP)))
# A present-day pixel on a silhouette against the sky holds a Position averaged with the sky's (0, 0, 0): p = a * P,
# a = the surface's coverage of the pixel, so its distance reads too far and a dissolved structure would stay as faint
# ghost outlines. On those pixels (next to a sky pixel), the averaged Normal has length ~a too, so P = p / |n| puts
# the edge back on its surface. Everywhere else the Position is used as it is.
hasMin = hasP
hasNb = op("ADD", 0.0, 0.0)       # how many of the 8 neighbours show a present-day surface
for ox, oy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
    tn = node("CompositorNodeTranslate"); Lk.new(hasP, tn.inputs["Image"])
    tn.inputs["X"].default_value = ox; tn.inputs["Y"].default_value = oy
    tn.inputs["Interpolation"].default_value = "Nearest"
    tn.inputs["Extension X"].default_value = "Extend"; tn.inputs["Extension Y"].default_value = "Extend"
    hasMin = op("MINIMUM", hasMin, tn.outputs["Image"])
    hasNb = op("ADD", hasNb, tn.outputs["Image"])
skyEdge = op("MULTIPLY", op("MULTIPLY", hasP, op("SUBTRACT", 1.0, hasMin)), op("SUBTRACT", 1.0, hasY))   # (sky in 1997 too)
nS = node("ShaderNodeSeparateXYZ"); Lk.new(rP.outputs["Normal"], nS.inputs[0])
nl = op("SQRT", op("ADD", op("ADD", op("MULTIPLY", nS.outputs["X"], nS.outputs["X"]), op("MULTIPLY", nS.outputs["Y"], nS.outputs["Y"])),
                  op("MULTIPLY", nS.outputs["Z"], nS.outputs["Z"])))
inv = op("DIVIDE", 1.0, op("MINIMUM", op("MAXIMUM", nl, 0.08), 1.0))
pS = node("ShaderNodeSeparateXYZ"); Lk.new(rP.outputs["Position"], pS.inputs[0])
pc = node("ShaderNodeCombineXYZ")
for ax in ("X", "Y", "Z"):
    Lk.new(op("MULTIPLY", pS.outputs[ax], op("ADD", 1.0, op("MULTIPLY", skyEdge, op("SUBTRACT", inv, 1.0)))), pc.inputs[ax])
dPc, _, _ = ring_dist(rP, pc.outputs[0])
d = op("ADD", op("MULTIPLY", dPc, useP), op("MULTIPLY", dY, op("SUBTRACT", 1.0, useP)))
# Revision 3: the band in which a surface changes widens as the ring travels out (1.2 m at the camera, ~13 m on the far
# plant at R = 225 m): far away, where a structure is a few pixels across, it now sinks into a sand haze over a few
# frames instead of breaking up into stippled fragments
W = op("ADD", 1.2, op("MULTIPLY", op("MAXIMUM", op("SUBTRACT", R, 30.0), 0.0), 0.06))
k = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
Lk.new(d, k.inputs["Value"]); Lk.new(op("SUBTRACT", R, W), k.inputs["From Min"]); Lk.new(op("ADD", R, W), k.inputs["From Max"])
# a slight blur of the mask: motion blur averages the Position pass, which would otherwise stipple the ring edge
kb = node("CompositorNodeBlur"); kb.inputs["Size"].default_value = (4, 4); Lk.new(k.outputs[0], kb.inputs["Image"])
# just ahead of the front the present-day surfaces turn to sand (their own light and shade, the colour of sand), so a
# structure becomes sand first and then crumbles: nothing simply disappears
R_ = op("ADD", 0.0, 0.0, name="RING_R2")           # = RING_R (set per frame by render_sc02.py)
sf = node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
Lk.new(dP, sf.inputs["Value"]); Lk.new(op("ADD", op("ADD", R_, 12.0), W), sf.inputs["From Min"]); Lk.new(op("ADD", R_, op("MULTIPLY", W, 0.5)), sf.inputs["From Max"])
lum = node("CompositorNodeRGBToBW"); Lk.new(rP.outputs["Image"], lum.inputs[0])
sandc = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); sandc.inputs["Factor"].default_value = 1.0
Lk.new(op("MULTIPLY", lum.outputs[0], 1.3), sandc.inputs["A"]); sandc.inputs["B"].default_value = (0.98, 0.74, 0.50, 1)
farK = node("ShaderNodeMapRange"); farK.clamp = True; Lk.new(R, farK.inputs["Value"])
farK.inputs["From Min"].default_value = 60.0; farK.inputs["From Max"].default_value = 110.0
# revision 3: far out (farK), a structure about to go does not turn to sand (which kept its outline, pale, like a
# ghost) but melts into the dust haze: the 1997 view behind it, heavily blurred (HAZE_BLUR, sized per frame to the
# resolution by render_sc02.py). The soft crossfade that follows is then from haze to the same view, unseen.
hz = node("CompositorNodeBlur"); hz.name = hz.label = "HAZE_BLUR"; hz.inputs["Size"].default_value = (24, 24)
Lk.new(rY.outputs["Image"], hz.inputs["Image"])
sandhz = node("ShaderNodeMix", data_type="RGBA"); Lk.new(farK.outputs[0], sandhz.inputs["Factor"])
Lk.new(sandc.outputs["Result"], sandhz.inputs["A"]); Lk.new(hz.outputs["Image"], sandhz.inputs["B"])
pres = node("ShaderNodeMix", data_type="RGBA")
pf = op("MULTIPLY", op("MULTIPLY", sf.outputs[0], useP), op("ADD", 0.85, op("MULTIPLY", farK.outputs[0], 0.15)))
# far out, the factor itself is softened (8 px): per-pixel distances on pixel-sized structures speckled the melt
pfb = node("CompositorNodeBlur"); pfb.inputs["Size"].default_value = (8, 8); Lk.new(pf, pfb.inputs["Image"])
pf = op("ADD", op("MULTIPLY", pf, op("SUBTRACT", 1.0, farK.outputs[0])), op("MULTIPLY", pfb.outputs["Image"], farK.outputs[0]))
Lk.new(pf, pres.inputs["Factor"])
Lk.new(rP.outputs["Image"], pres.inputs["A"]); Lk.new(sandhz.outputs["Result"], pres.inputs["B"])
# ... but not within 3 px of the sky: there the blur would leak a dissolved structure's present-day edge back in
# (a faint outline against the sky); the mask is used sharp there (separable minimum of the sky test)
def shifted_min(img, offs, axis):
    m_ = img
    for o_ in offs:
        tn = node("CompositorNodeTranslate"); Lk.new(img, tn.inputs["Image"])
        tn.inputs["X" if axis == 0 else "Y"].default_value = o_
        tn.inputs["Interpolation"].default_value = "Nearest"
        tn.inputs["Extension X"].default_value = "Extend"; tn.inputs["Extension Y"].default_value = "Extend"
        m_ = op("MINIMUM", m_, tn.outputs["Image"])
    return m_


# Only on present-day surface pixels: where the present day shows nothing at all (the sky, or the open cut of the
# section) the two layers differ only in the cut, and there the sharp mask would stipple (motion-blurred Position).
# Isolated specks (Scene 01's floating dust motes write single pixels into the Position pass) are not silhouettes: a
# structure's edge pixel, even on a thin pipe rack, has at least two surface neighbours. Specks keep the blurred mask,
# or over the open cut they would show as a dotted panel.
# And only where the 1997 world also shows sky behind the pixel (a silhouette against the sky in both worlds): where
# it shows ground (the open cut, the plain) the blurred mask is right, and a sharp one would stipple.
solid = op("MULTIPLY", op("GREATER_THAN", hasNb, 1.5), op("SUBTRACT", 1.0, hasY))
nearSky = op("MULTIPLY", op("MULTIPLY", hasP, solid),
             op("SUBTRACT", 1.0, shifted_min(shifted_min(hasP, (1, -1, 2, -2, 3, -3), 0), (1, -1, 2, -2, 3, -3), 1)))
kf = op("ADD", op("MULTIPLY", k.outputs[0], nearSky), op("MULTIPLY", kb.outputs["Image"], op("SUBTRACT", 1.0, nearSky)))
# revision 3: once the front is out on the far plant (R 60 -> 110 m), where the structures are a few pixels across and
# their Position samples are mixed with the sky's, the sharp mask stippled them into fragments: there the mask is
# softened everywhere (8 px), so the plant sinks evenly into the haze (with the wide band, no outline lingers)
kb2 = node("CompositorNodeBlur"); kb2.inputs["Size"].default_value = (8, 8); Lk.new(k.outputs[0], kb2.inputs["Image"])
kf = op("ADD", op("MULTIPLY", kf, op("SUBTRACT", 1.0, farK.outputs[0])), op("MULTIPLY", kb2.outputs["Image"], farK.outputs[0]))
# ... and as the ring races out past the plant (R 250 -> 700 m, f347-356) whatever is still standing far beyond it (the
# distant flare stack, 750 m out) fades with it, rather than standing alone in the 1997 sky until the ring reaches it
gF = node("ShaderNodeMapRange"); gF.clamp = True; Lk.new(R, gF.inputs["Value"])
gF.inputs["From Min"].default_value = 250.0; gF.inputs["From Max"].default_value = 700.0
gF.inputs["To Min"].default_value = 1.0; gF.inputs["To Max"].default_value = 0.0
kf = op("MULTIPLY", kf, gF.outputs[0])
mix = node("ShaderNodeMix", data_type="RGBA"); Lk.new(kf, mix.inputs["Factor"])
Lk.new(rY.outputs["Image"], mix.inputs["A"]); Lk.new(pres.outputs["Result"], mix.inputs["B"])
# the light of the ring front on the surfaces it is changing (thin, warm, fading with the ring; never on the sky)
g = op("EXPONENT", op("MULTIPLY", op("POWER", op("DIVIDE", op("SUBTRACT", d, R), 1.8), 2.0), -1.0))
G = op("MULTIPLY", op("MULTIPLY", g, op("ADD", 0.0, 0.0, name="RING_GLOW")), op("MAXIMUM", hasP, hasY))
glow = node("ShaderNodeMix", data_type="RGBA", blend_type="ADD"); Lk.new(op("MULTIPLY", G, 0.3), glow.inputs["Factor"])
Lk.new(mix.outputs["Result"], glow.inputs["A"]); glow.inputs["B"].default_value = (1.0, 0.72, 0.42, 1)
# before the ring and after it: one layer only (set per frame by render_sc02.py)
fP = node("ShaderNodeMix", data_type="RGBA"); fP.name = fP.label = "ONLY_PRESENT"
Lk.new(glow.outputs["Result"], fP.inputs["A"]); Lk.new(rP.outputs["Image"], fP.inputs["B"])
fY = node("ShaderNodeMix", data_type="RGBA"); fY.name = fY.label = "ONLY_1997"
Lk.new(fP.outputs["Result"], fY.inputs["A"]); Lk.new(rY.outputs["Image"], fY.inputs["B"])
# the hourglass chamber's air: depth fog (from the Y1997 Depth pass), only below ground (CAVE_FOG, set per frame by
# render_sc02.py from the scene's cave_fog). Noise-free, unlike a volume at animatic sample counts.
CF = op("ADD", 0.0, 0.0, name="CAVE_FOG")
fz = op("SUBTRACT", 1.0, op("EXPONENT", op("MULTIPLY", op("MAXIMUM", op("SUBTRACT", rY.outputs["Depth"], 3.0), 0.0), -0.0068)))
fogm = node("ShaderNodeMix", data_type="RGBA"); Lk.new(op("MULTIPLY", fz, CF), fogm.inputs["Factor"])
# revision 3: a warm, dust-lit haze (not a dark one): the far reaches of the cliff fade lighter, as in air
Lk.new(fY.outputs["Result"], fogm.inputs["A"]); fogm.inputs["B"].default_value = (0.34, 0.245, 0.165, 1)
# the Scene 01 grade, unchanged
gl = node("CompositorNodeGlare")
gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Quality"].default_value = "Medium"
gl.inputs["Threshold"].default_value = 1.0; gl.inputs["Strength"].default_value = 0.35; gl.inputs["Size"].default_value = 0.55
Lk.new(fogm.outputs["Result"], gl.inputs["Image"])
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
