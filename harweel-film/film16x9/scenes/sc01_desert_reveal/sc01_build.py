"""SCENE 01 - THE DESERT REVEAL (0:00-0:12, 288 frames @ 24 fps, 1920x1080) - revision 3.

Links the Harweel environment asset (assets/env_harweel/Harweel_Environment.blend) and adds the four shots:
  1A  f1-84     low glide over the sand drifts on the flat gravel plain towards the plant at sunrise           65 mm
  1B  f85-156   descending track along the access road, over the fence, settling above the south row of process
                modules: caged ladders, stairs, grating, vessels, a column (Frame A is the settled end of this move) 35 mm
  1C  f157-204  close-up arc around the hero gate valve: handwheel, threaded stem, yoke, bonnet bolting, flanges  40 mm
  1D  f205-288  TRANSITION (cut at f236): a spark on the sand where the export lines enter the ground draws out into a line of
                light; the camera dives through the surface (the world is sliced open along that line: cut_on);
                sand trickles over the cut edge, dust drifts in the light; a warm band of light travels down the
                layers and each bed responds as it passes; the camera pulls back and rises to the final composed
                frame (plant above, glowing lip line, layered earth below), which Scene 02 continues from.        35 mm
Usage: python3 sc01_build.py ENV.blend OUT.blend
"""
import sys, os, math
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sc01_fx

ENV, OUT = (os.path.abspath(p) for p in sys.argv[1:3])
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
sc = bpy.context.scene
sc.name = "SC01_DesertReveal"
bpy.ops.wm.save_as_mainfile(filepath=OUT)  # so the library path can be stored relative

with bpy.data.libraries.load(ENV, link=True, relative=True) as (src, dst):
    dst.collections = [c for c in src.collections if c in ("TERRAIN", "FACILITY", "LIGHTING_ENV")]
    dst.worlds = ["World_HarweelMorning"]
for c in dst.collections:
    sc.collection.children.link(c)
sc.world = dst.worlds[0]
# the sculpted section lives in its own library next to the environment; it is linked under FX_SectionLit (its own
# lights), below
GEO_LIB = os.path.join(os.path.dirname(ENV), "Harweel_GeoSection.blend")
with bpy.data.libraries.load(GEO_LIB, link=True, relative=True) as (src, dst):
    dst.collections = ["GEO_SectionTeaser"]

cams = bpy.data.collections.new("CAMERAS"); sc.collection.children.link(cams)
fx = bpy.data.collections.new("FX_Transition"); sc.collection.children.link(fx)
FPS = 24
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 288
MY = -132.0
SY = -134.2          # section plane (must equal envlib.SECTION_Y)


def set_interp(ob, mode, prop_filter=None):
    from bpy_extras import anim_utils
    ad = ob.animation_data if isinstance(ob, bpy.types.ID) else None
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in cb.fcurves:
        if prop_filter and prop_filter not in fc.data_path:
            continue
        for kp in fc.keyframe_points:
            if mode == "EASE":
                kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            else:
                kp.interpolation = mode
        fc.update()


def camera(name, lens, keys, ease="LINEAR", dof=None):
    """keys: [(frame, cam_loc, target_loc)]"""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.04; cd.clip_end = 60000
    cam = bpy.data.objects.new(name, cd); cams.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_Target", None); cams.objects.link(tgt); tgt.empty_display_size = 0.5
    con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    for f, cl, tl in keys:
        cam.location = cl; cam.keyframe_insert("location", frame=f)
        tgt.location = tl; tgt.keyframe_insert("location", frame=f)
    for ob in (cam, tgt):
        set_interp(ob, "EASE" if ease == "EASE" else "LINEAR")
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_object = dof[0]; cd.dof.aperture_fstop = dof[1]
    return cam


# 1A - low glide over the sand drifts; plant, flare and lit columns on the flat horizon; clouds catching the sunrise
c1a = camera("CAM_1A_DesertGlide", 65, [(1, (-800, -1040, 13), (-20, -10, 24)), (84, (-668, -868, 11.2), (-20, -10, 21.3))])
# 1B - along the access road, over the fence, settling above the south row of process modules (Frame A: the plant in detail)
c1b = camera("CAM_1B_TrackIn", 35, [(85, (-330, -330, 38), (-150, -80, 10)), (156, (-120.0, -85.0, 14.0), (-190.0, -20.0, 6.0))], ease="EASE")
# 1C - close-up arc around the hero gate valve (Frame B)
focus = bpy.data.objects.new("CAM_1C_Focus", None); cams.objects.link(focus)
focus.location = (-203.5, MY, 1.75); focus.keyframe_insert("location", frame=157)
focus.location = (-203.5, MY, 1.5); focus.keyframe_insert("location", frame=204)
# elevated (~20-25 deg down) so the handwheel reads as a dished five-spoke wheel, not an edge-on line
c1c = camera("CAM_1C_ValveCloseUp", 40, [(157, (-206.06, MY - 3.52, 3.58), (-203.45, MY, 1.65)),
                                        (204, (-200.84, MY - 3.78, 3.16), (-203.4, MY, 1.55))], dof=(focus, 4.0))
# 1D - spark, line, dive through the surface, the opened earth, pull back to the final composed frame
EX = -187.0
k1d = [
    (205, (-191.0, MY - 8.6, 3.0), (EX, SY + 0.4, 0.3)),
    (223, (-188.4, MY - 7.9, 2.4), (EX + 0.4, SY + 0.1, 0.0)),
    (235, (-186.2, SY - 1.05, 0.2), (EX + 1.7, SY + 1.2, -0.45)),
    (236, (-186.4, SY - 1.9, -0.55), (EX + 0.8, SY + 1.5, -1.2)),
    # after the impact the camera settles at the lip for a moment (sand pours over the edge, dust bursts out), then one
    # eased pull-back opens out the layers and stops (Frame C) as the light band crosses the mudstone / limestone contact
    (245, (-186.6, SY - 2.4, -0.72), (EX + 0.8, SY + 1.5, -0.12)),   # just below the lip, looking up at it
    (266, (-209.75, SY - 30.1, 6.25), (EX + 1.0, SY + 0.5, -10.0)),
    # revision 3b: from Frame C the camera swings west and round to look along the glowing line towards the sunrise
    # (the final composed frame, Frame D), where Scene 02 is proposed to continue: the line becomes its timeline rail
    (281, (-225.0, SY - 24.6, 7.85), (-168.5, SY + 7.6, -4.2)),
    (288, (-226.0, SY - 24.0, 8.0), (-168.0, SY + 8.0, -4.0)),
]
c1d = camera("CAM_1D_SectionDive", 35, k1d, ease="EASE", dof=None)
c1d.data.dof.use_dof = True; c1d.data.dof.aperture_fstop = 11.0; c1d.data.dof.focus_object = bpy.data.objects["CAM_1D_SectionDive_Target"]
# Frame 235 is the last frame above the sand. Its motion-blur interval (234.75-235.25) must stay above the surface, or
# buried parts ghost through. An extra height key at 235.5 holds the camera ~10 cm up until the cut. Key 235 keeps its
# original left handle and slope, and key 236 is a clamped minimum, so the move before 235 and after 236 is unchanged.
from bpy_extras import anim_utils
_ad = c1d.animation_data
fz = [fc for fc in anim_utils.action_get_channelbag_for_slot(_ad.action, _ad.action_slot).fcurves
      if fc.data_path == "location" and fc.array_index == 2][0]
kc = [k for k in fz.keyframe_points if abs(k.co.x - 235) < 1e-3][0]
hl, hr, co = tuple(kc.handle_left), tuple(kc.handle_right), tuple(kc.co)
kp = fz.keyframe_points.insert(235.5, 0.10)
kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
kc = [k for k in fz.keyframe_points if abs(k.co.x - 235) < 1e-3][0]
kc.handle_left_type = kc.handle_right_type = "FREE"
slope = (hr[1] - co[1]) / (hr[0] - co[0])
kc.handle_left = hl; kc.handle_right = (co[0] + 0.5 / 3, co[1] + slope * 0.5 / 3)
fz.update()
# camera and target come to a real stop at the settle (f245) and at Frame C (f266): flat handles on every channel
HOLDS = (245, 266)
for ob in (c1d, bpy.data.objects["CAM_1D_SectionDive_Target"]):
    _ad = ob.animation_data
    for fc in anim_utils.action_get_channelbag_for_slot(_ad.action, _ad.action_slot).fcurves:
        if fc.data_path != "location":
            continue
        kps = list(fc.keyframe_points)
        for i, kp in enumerate(kps):
            if int(round(kp.co.x)) in HOLDS and abs(kp.co.x - round(kp.co.x)) < 1e-3:
                dl = (kp.co.x - kps[i - 1].co.x) / 3.0; dr = (kps[i + 1].co.x - kp.co.x) / 3.0
                kp.handle_left_type = kp.handle_right_type = "FREE"
                kp.handle_left = (kp.co.x - dl, kp.co.y); kp.handle_right = (kp.co.x + dr, kp.co.y)
        fc.update()
for f, cam in ((1, c1a), (85, c1b), (157, c1c), (205, c1d)):
    m = sc.timeline_markers.new(cam.name[:7], frame=f); m.camera = cam
sc.camera = c1a

# ---------------------------------------------------------------- transition FX (scene-level custom properties read by the linked materials)
CUT = 236            # first frame below the surface: the world is cut open
SW0, SW1 = 240, 281  # the light band leaves the surface at SW0, reaches the base of the visible layers (z -40) at SW1
SWEEP = [(SW0, 0.0), (266, -12.0), (SW1, -40.0), (288, -58.0)]  # slow through the upper beds, then sinking into the dark
sc["cut_on"] = 0.0; sc.keyframe_insert('["cut_on"]', frame=1); sc.keyframe_insert('["cut_on"]', frame=CUT - 1)
sc["cut_on"] = 1.0; sc.keyframe_insert('["cut_on"]', frame=CUT)
sc["sweep_amt"] = 0.0; sc.keyframe_insert('["sweep_amt"]', frame=1); sc.keyframe_insert('["sweep_amt"]', frame=SW0 - 1)
sc["sweep_amt"] = 1.6; sc.keyframe_insert('["sweep_amt"]', frame=SW0 + 5)
for f, z in SWEEP:
    sc["sweep_z"] = z; sc.keyframe_insert('["sweep_z"]', frame=f)
# revision 3b ending: the contacts glow once the layers are awake, and a pulse runs along the line (Scene 02 hand-off)
SEAM = [(266, 0.0), (284, 1.0)]
PULSE = [(274, -246.0), (288, -172.0)]   # head position along the lip (x, m)
for f, v in SEAM:
    sc["seam_glow"] = v; sc.keyframe_insert('["seam_glow"]', frame=f)
sc["seam_glow"] = 0.0; sc.keyframe_insert('["seam_glow"]', frame=1)
sc["pulse_amt"] = 0.0; sc.keyframe_insert('["pulse_amt"]', frame=1); sc.keyframe_insert('["pulse_amt"]', frame=PULSE[0][0] - 1)
sc["pulse_amt"] = 1.0; sc.keyframe_insert('["pulse_amt"]', frame=PULSE[0][0] + 1)
sc["pulse_x"] = -600.0; sc.keyframe_insert('["pulse_x"]', frame=1); sc.keyframe_insert('["pulse_x"]', frame=PULSE[0][0] - 1)
for f, x in PULSE:
    sc["pulse_x"] = x; sc.keyframe_insert('["pulse_x"]', frame=f)
set_interp(sc, "CONSTANT", '["cut_on"]'); set_interp(sc, "EASE", '["sweep'); set_interp(sc, "LINEAR", '["sweep_z"]')
set_interp(sc, "EASE", '["seam_glow"]'); set_interp(sc, "LINEAR", '["pulse'); set_interp(sc, "CONSTANT", '["pulse_amt"]')

# glowing section line (the cutaway's signature edge; it becomes the top outline of the section after the cut)
lm = bpy.data.materials.new("FX_SectionLine_Glow"); nt = lm.node_tree
for n in list(nt.nodes):
    if n.bl_idname != "ShaderNodeOutputMaterial":
        nt.nodes.remove(n)
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.80, 0.45, 1); em.inputs["Strength"].default_value = 30
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])


def _n(t, **kw):
    n = nt.nodes.new(t)
    for k_, v_ in kw.items():
        setattr(n, k_, v_)
    return n


def _op(o, a, b_=None):
    n = _n("ShaderNodeMath", operation=o)
    for i, v in enumerate((a, b_)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


# Revision 3b ending: a bright pulse runs along the line, away from the camera towards the sunrise (scene properties
# pulse_x = head position, pulse_amt = 0..1). Scene 02 is proposed to continue from it: the markers rise where it passed.
gp_ = _n("ShaderNodeNewGeometry"); sx_ = _n("ShaderNodeSeparateXYZ"); nt.links.new(gp_.outputs["Position"], sx_.inputs[0])
px_ = _n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="pulse_x")
pa_ = _n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="pulse_amt")
d_ = _op("SUBTRACT", sx_.outputs["X"], px_.outputs["Fac"])
head = _op("EXPONENT", _op("MULTIPLY", _op("POWER", _op("DIVIDE", d_, 1.4), 2.0), -1.0))
tail = _op("MULTIPLY", _op("LESS_THAN", d_, 0.0), _op("EXPONENT", _op("DIVIDE", d_, 18.0)))  # fading trail behind the head
pulse = _op("MULTIPLY", _op("ADD", head, _op("MULTIPLY", tail, 0.3)), pa_.outputs["Fac"])
em.inputs["Strength"].default_value = 30
nt.links.new(_op("ADD", 30.0, _op("MULTIPLY", pulse, 2500.0)), em.inputs["Strength"])
pc_ = _n("ShaderNodeMix", data_type="RGBA"); nt.links.new(_op("MINIMUM", head, 1.0), pc_.inputs["Factor"])
pc_.inputs["A"].default_value = (1.0, 0.80, 0.45, 1); pc_.inputs["B"].default_value = (1.0, 0.95, 0.85, 1)
nt.links.new(pc_.outputs["Result"], em.inputs["Color"])
me = bpy.data.meshes.new("FX_SectionLine")
L0, L1, H0, H1, D = -600.0, 600.0, 0.0, 0.035, 0.03
vs = [(x, SY + 0.025 + dy, z) for z in (H0, H1) for x, dy in ((L0, 0), (L1, 0), (L1, D), (L0, D))]
me.from_pydata(vs, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); me.materials.append(lm)
line = bpy.data.objects.new("FX_SectionLine", me); fx.objects.link(line)
line.location = (EX + 0.5, 0, 0.04)
line.scale = (0.0, 1, 1); line.keyframe_insert("scale", frame=208)
line.scale = (1.0, 1, 1); line.keyframe_insert("scale", frame=223)
set_interp(line, "EASE", "scale")
line.hide_render = True; line.keyframe_insert("hide_render", frame=1)
line.hide_render = False; line.keyframe_insert("hide_render", frame=207)  # appears as a spark, then draws out
line.visible_shadow = False

# lights for the opened earth only (light linking): the face points south, away from the sunrise
lit = bpy.data.collections.new("FX_SectionLit"); fx.children.link(lit)
lit.children.link(bpy.data.collections["GEO_SectionTeaser"])
T_CUT = CUT / FPS
sc01_fx.sand_trickle(lit, SY, T_CUT, x_core=(EX - 2.5, EX + 4.0))  # the dense streams pour where the camera settles
sc01_fx.dust(lit, SY, T_CUT)
# falling sand that reads in the wide shots (Frame C and the final frame): pours along the near half of the final view
sc["fx_time"] = 1.0 / FPS; sc.keyframe_insert('["fx_time"]', frame=1)
sc["fx_time"] = 288.0 / FPS; sc.keyframe_insert('["fx_time"]', frame=288)
set_interp(sc, "LINEAR", '["fx_time"]')  # scene time in seconds, for shaders
POURS = [(-214.5, 0.6, 0.25, 0.75), (-209.0, 0.42, 0.6, 0.6), (-205.2, 0.8, 0.1, 0.9), (-200.6, 0.5, 0.9, 0.7),
         (-196.8, 0.7, 0.4, 0.8), (-191.5, 0.4, 1.2, 0.65), (-186.2, 0.55, 0.5, 0.7), (-180.4, 0.38, 0.8, 0.6)]
sc01_fx.sand_ribbons(lit, SY, T_CUT, POURS)


def section_light(name, shape_xy, color, loc, aim, keys=()):
    """Rectangular area light aimed at `aim`. Its local Y (size_y) is kept as close to world up as the aim allows, so
    `size` (local X) always lies horizontal, along the face (x) for the top and sweep lights."""
    ld = bpy.data.lights.new(name, "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = shape_xy; ld.color = color
    lo = bpy.data.objects.new(name, ld); fx.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(aim) - lo.location).to_track_quat("-Z", "Y").to_euler()
    lo.light_linking.receiver_collection = lit
    for f, e in keys:
        ld.energy = e; ld.keyframe_insert("energy", frame=f)
    for fc in anim_utils.action_get_channelbag_for_slot(ld.animation_data.action, ld.animation_data.action_slot).fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return lo


# warm key raking along the face from the west
key = section_light("FX_SectionKey", (60, 30), (1.0, 0.78, 0.55), (-300.0, SY - 18.0, 4.0), (EX, SY, -8.0),
                    keys=((1, 0.0), (CUT, 1.4e5), (270, 1.4e5), (286, 0.5e5)))
# cool skylight spilling into the opening from above: lights the ledges, shadows under them
section_light("FX_SectionTop", (90, 14), (0.85, 0.9, 1.0), (EX, SY - 9.0, 16.0), (EX, SY, -6.0), keys=((1, 0.0), (CUT, 3500.0)))
# the travelling light: a long thin warm strip just in front of the face, riding the band down (rakes every ledge)
sw = section_light("FX_SweepLight", (90, 0.15), (1.0, 0.72, 0.42), (EX, SY - 1.4, 0.45), (EX, SY, -0.1), keys=((1, 0.0),))
swd = sw.data
for f, e in ((SW0 - 1, 0.0), (SW0 + 5, 4000.0), (SW1 - 4, 4000.0), (288, 0.0)):
    swd.energy = e; swd.keyframe_insert("energy", frame=f)
for f, z in SWEEP:
    sw.location.z = z + 0.45; sw.keyframe_insert("location", index=2, frame=f)
set_interp(sw, "LINEAR")
for fc in anim_utils.action_get_channelbag_for_slot(swd.animation_data.action, swd.animation_data.action_slot).fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

# revision 3b ending light: the broad key dims (above) while a warm spill from the glowing lip lights the upper beds,
# so the face falls from warm light at the top to navy in the depths and the glowing contacts read
for fc in anim_utils.action_get_channelbag_for_slot(key.data.animation_data.action, key.data.animation_data.action_slot).fcurves:
    for kp in fc.keyframe_points:
        if kp.co.x >= 270:  # the dimming from f270 is a ramp, not a step
            kp.interpolation = "LINEAR"
spill = section_light("FX_LipSpill", (240, 0.3), (1.0, 0.74, 0.46), (EX, SY - 1.1, 0.7), (EX, SY, -3.0),
                      keys=((1, 0.0), (266, 0.0), (284, 9000.0)))
for fc in anim_utils.action_get_channelbag_for_slot(spill.data.animation_data.action, spill.data.animation_data.action_slot).fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
# a warm light travels with the pulse head: a moving pool of light on the lip, the sand and the rock (not light-linked)
pl = bpy.data.lights.new("FX_PulseLight", "POINT"); pl.color = (1.0, 0.76, 0.46); pl.shadow_soft_size = 0.25
plo = bpy.data.objects.new("FX_PulseLight", pl); fx.objects.link(plo)
pl.energy = 0.0; pl.keyframe_insert("energy", frame=PULSE[0][0] - 1)
pl.energy = 6000.0; pl.keyframe_insert("energy", frame=PULSE[0][0] + 1)
for f, x in PULSE:
    plo.location = (x, SY - 0.45, 0.55); plo.keyframe_insert("location", frame=f)
set_interp(plo, "LINEAR")

# ---------------------------------------------------------------- PROPOSAL ONLY: Scene 01 -> Scene 02 bridge (Frame E)
# Not part of Scene 01: the collection is excluded from every Scene 01 render (hide_render). It shows how Scene 02 is
# proposed to continue from the final frame: the glowing lip line becomes the timeline rail and markers rise along it
# for the verified years 1997, 2004, 2014, 2019 and 2024 (PREPRODUCTION.md, Scene 02). Text: years only.
prop = bpy.data.collections.new("PROPOSAL_Sc02Bridge"); sc.collection.children.link(prop)
prop.hide_render = True
FONT = "/usr/share/fonts/opentype/inter/Inter-SemiBold.otf"
font = bpy.data.fonts.load(FONT) if os.path.exists(FONT) else None


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name); nt = m.node_tree
    for n in list(nt.nodes):
        if n.bl_idname != "ShaderNodeOutputMaterial":
            nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = tuple(color) + (1,); e.inputs["Strength"].default_value = strength
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


m_post = emit_mat("PROP_MarkerGlow", (1.0, 0.78, 0.48), 9.0)
m_year = emit_mat("PROP_YearGlow", (1.0, 0.92, 0.80), 5.0)
m_post_on = emit_mat("PROP_MarkerGlow_Ignited", (1.0, 0.80, 0.50), 48.0)
m_year_on = emit_mat("PROP_YearGlow_Ignited", (1.0, 0.94, 0.84), 16.0)
# Frame E is seen from the final frame's camera (Scene 02 opens on the identical frame): labels turn towards it
EYE = Vector(k1d[-1][1])
# spaced along the lip so they spread evenly across the final frame (nearest = 1997, the first stop of the rail ride)
YEARS = [(1997, -205.0), (2004, -194.0), (2014, -183.0), (2019, -170.0), (2024, -152.0)]
D_1997 = (EYE - Vector((YEARS[0][1], SY, 1.2))).length
for i, (yr, x) in enumerate(YEARS):
    on = i == 0  # 1997 ignites first: the camera rides the rail to it
    h = 2.2
    me = bpy.data.meshes.new(f"PROP_Marker_{yr}")
    segs = 16
    vs, fs = [], []
    for k in range(segs):
        a_ = 2 * math.pi * k / segs
        vs += [(0.05 * math.cos(a_), 0.05 * math.sin(a_), 0.0), (0.05 * math.cos(a_), 0.05 * math.sin(a_), h)]
    for k in range(segs):
        k2 = (k + 1) % segs
        fs.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
    me.from_pydata(vs, [], fs); me.materials.append(m_post_on if on else m_post)
    po = bpy.data.objects.new(f"PROP_Marker_{yr}", me); prop.objects.link(po)
    po.location = (x, SY + 0.04, 0.075)
    rd = bpy.data.meshes.new(f"PROP_MarkerRing_{yr}")
    ro_, ri_ = (0.62, 0.5) if on else (0.42, 0.34)
    rv = [(ro_ * math.cos(2 * math.pi * k / 48), ro_ * math.sin(2 * math.pi * k / 48), 0.0) for k in range(48)]
    rv += [(ri_ * math.cos(2 * math.pi * k / 48), ri_ * math.sin(2 * math.pi * k / 48), 0.0) for k in range(48)]
    rd.from_pydata(rv, [], [(k, (k + 1) % 48, 48 + (k + 1) % 48, 48 + k) for k in range(48)])
    rd.materials.append(m_post_on if on else m_post)
    ro = bpy.data.objects.new(f"PROP_MarkerRing_{yr}", rd); prop.objects.link(ro); ro.location = (x, SY + 0.04, 0.085)
    if font:
        cu = bpy.data.curves.new(f"PROP_Year_{yr}", "FONT"); cu.body = str(yr); cu.font = font
        # text grows gently with distance, so the far years stay legible in the wide frame
        cu.size = 0.95 * math.sqrt((EYE - Vector((x, SY, 1.2))).length / D_1997); cu.align_x = "CENTER"; cu.extrude = 0.03
        to = bpy.data.objects.new(f"PROP_Year_{yr}", cu); prop.objects.link(to)
        to.data.materials.append(m_year_on if on else m_year)
        to.location = (x, SY + 0.04, 0.075 + h + 0.25)
        v = EYE - Vector(to.location)
        yaw = math.atan2(v.x, -v.y)
        pitch = math.atan2(v.z, math.hypot(v.x, v.y))
        to.rotation_euler = (math.radians(90) - pitch, 0, yaw)

# ---------------------------------------------------------------- render settings
r = sc.render
r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
r.pixel_aspect_x = r.pixel_aspect_y = 1.0
cy = sc.cycles
cy.device = "CPU"; cy.samples = 16; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 8
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 12
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 1.0; cy.sample_clamp_indirect = 8.0
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True
r.film_transparent = False
vs_ = sc.view_settings
vs_.view_transform = "AgX"
try:
    vs_.look = "AgX - Punchy"
except TypeError:
    pass
vs_.exposure = 0.15
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"

# ---------------------------------------------------------------- compositor: bloom, gentle teal/amber grade, vignette
ng = bpy.data.node_groups.new("SC01_Post", "CompositorNodeTree")
ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
N, Lk = ng.nodes, ng.links
rl = N.new("CompositorNodeRLayers")
gl = N.new("CompositorNodeGlare")
gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Quality"].default_value = "Medium"
gl.inputs["Threshold"].default_value = 1.0; gl.inputs["Strength"].default_value = 0.35; gl.inputs["Size"].default_value = 0.55
Lk.new(rl.outputs["Image"], gl.inputs["Image"])
hs = N.new("CompositorNodeHueSat")
hs.inputs["Saturation"].default_value = 1.2; hs.inputs["Value"].default_value = 1.0
Lk.new(gl.outputs["Image"], hs.inputs["Image"])
cb = N.new("CompositorNodeColorBalance")
cb.inputs["Type"].default_value = "Lift/Gamma/Gain"
cb.inputs["Factor"].default_value = 1.0
lift = [s for s in cb.inputs if s.name == "Lift" and s.type == "RGBA"][0]; lift.default_value = (0.97, 0.99, 1.04, 1)
gain = [s for s in cb.inputs if s.name == "Gain" and s.type == "RGBA"][0]; gain.default_value = (1.03, 1.0, 0.965, 1)
Lk.new(hs.outputs["Image"], cb.inputs["Image"])
el = N.new("CompositorNodeEllipseMask"); el.inputs["Size"].default_value = (1.25, 1.15)
bl = N.new("CompositorNodeBlur"); bl.inputs["Size"].default_value = (260, 260)
Lk.new(el.outputs["Mask"], bl.inputs["Image"])
vg = N.new("ShaderNodeMix"); vg.data_type = "RGBA"; vg.blend_type = "MULTIPLY"
vgf = N.new("ShaderNodeMath"); vgf.operation = "MULTIPLY_ADD"; vgf.inputs[1].default_value = 0.22; vgf.inputs[2].default_value = 0.78
Lk.new(bl.outputs["Image"], vgf.inputs[0])
vg.inputs["Factor"].default_value = 1.0
Lk.new(cb.outputs["Image"], vg.inputs["A"]); Lk.new(vgf.outputs[0], vg.inputs["B"])
out = N.new("NodeGroupOutput"); Lk.new(vg.outputs["Result"], out.inputs[0])
sc.compositing_node_group = ng
r.use_compositing = True

if font:
    font.pack()
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
print("SC01 SAVED", OUT, [l.filepath for l in bpy.data.libraries], "look", vs_.look, r.resolution_x, r.resolution_y, r.fps)
