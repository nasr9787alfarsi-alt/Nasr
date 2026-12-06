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
    dst.collections = [c for c in src.collections if c in ("TERRAIN", "FACILITY", "LIGHTING_ENV", "GEO_SectionTeaser")]
    dst.worlds = ["World_HarweelMorning"]
for c in dst.collections:
    if c.name != "GEO_SectionTeaser":  # the section is linked under FX_SectionLit (its own lights), below
        sc.collection.children.link(c)
sc.world = dst.worlds[0]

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
focus.location = (-203.5, MY, 1.8); focus.keyframe_insert("location", frame=157)
focus.location = (-203.5, MY, 1.5); focus.keyframe_insert("location", frame=204)
c1c = camera("CAM_1C_ValveCloseUp", 40, [(157, (-206.1, MY - 3.15, 2.5), (-203.45, MY - 0.05, 1.7)),
                                        (204, (-201.3, MY - 3.45, 2.05), (-203.35, MY - 0.05, 1.5))], dof=(focus, 4.0))
# 1D - spark, line, dive through the surface, the opened earth, pull back to the final composed frame
EX = -187.0
k1d = [
    (205, (-191.0, MY - 8.6, 3.0), (EX, SY + 0.4, 0.3)),
    (223, (-188.4, MY - 7.9, 2.4), (EX + 0.4, SY + 0.1, 0.0)),
    (235, (-186.2, SY - 1.05, 0.2), (EX + 1.7, SY + 1.2, -0.45)),
    (236, (-186.4, SY - 1.9, -0.55), (EX + 0.8, SY + 1.5, -1.2)),
    (248, (-187.8, SY - 4.4, -1.2), (EX + 0.8, SY + 0.5, -2.6)),
    (261, (-193.0, SY - 11.0, -1.8), (EX + 2.5, SY + 0.5, -7.0)),
    (279, (-230.5, SY - 42.5, 10.6), (-170.0, SY + 18.0, 1.0)),
    (288, (-232.0, SY - 44.0, 11.0), (-170.0, SY + 18.0, 1.0)),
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
for f, cam in ((1, c1a), (85, c1b), (157, c1c), (205, c1d)):
    m = sc.timeline_markers.new(cam.name[:7], frame=f); m.camera = cam
sc.camera = c1a

# ---------------------------------------------------------------- transition FX (scene-level custom properties read by the linked materials)
CUT = 236            # first frame below the surface: the world is cut open
SW0, SW1 = 240, 278  # the light band leaves the surface at SW0, reaches the base of the visible layers (z -40) at SW1
SWEEP = [(SW0, 0.0), (260, -10.0), (SW1, -40.0), (288, -58.0)]  # slow through the upper beds, then sinking into the dark
sc["cut_on"] = 0.0; sc.keyframe_insert('["cut_on"]', frame=1); sc.keyframe_insert('["cut_on"]', frame=CUT - 1)
sc["cut_on"] = 1.0; sc.keyframe_insert('["cut_on"]', frame=CUT)
sc["sweep_amt"] = 0.0; sc.keyframe_insert('["sweep_amt"]', frame=1); sc.keyframe_insert('["sweep_amt"]', frame=SW0 - 1)
sc["sweep_amt"] = 1.6; sc.keyframe_insert('["sweep_amt"]', frame=SW0 + 5)
for f, z in SWEEP:
    sc["sweep_z"] = z; sc.keyframe_insert('["sweep_z"]', frame=f)
set_interp(sc, "CONSTANT", '["cut_on"]'); set_interp(sc, "EASE", '["sweep'); set_interp(sc, "LINEAR", '["sweep_z"]')

# glowing section line (the cutaway's signature edge; it becomes the top outline of the section after the cut)
lm = bpy.data.materials.new("FX_SectionLine_Glow"); nt = lm.node_tree
for n in list(nt.nodes):
    if n.bl_idname != "ShaderNodeOutputMaterial":
        nt.nodes.remove(n)
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.80, 0.45, 1); em.inputs["Strength"].default_value = 30
nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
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
sc01_fx.sand_trickle(lit, SY, T_CUT)
sc01_fx.dust(lit, SY, T_CUT)


def section_light(name, shape_xy, color, loc, aim, up="Y", keys=()):
    ld = bpy.data.lights.new(name, "AREA"); ld.shape = "RECTANGLE"; ld.size, ld.size_y = shape_xy; ld.color = color
    lo = bpy.data.objects.new(name, ld); fx.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (Vector(aim) - lo.location).to_track_quat("-Z", up).to_euler()
    lo.light_linking.receiver_collection = lit
    for f, e in keys:
        ld.energy = e; ld.keyframe_insert("energy", frame=f)
    for fc in anim_utils.action_get_channelbag_for_slot(ld.animation_data.action, ld.animation_data.action_slot).fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    return lo


# warm key raking along the face from the west
section_light("FX_SectionKey", (60, 30), (1.0, 0.78, 0.55), (-300.0, SY - 18.0, 4.0), (EX, SY, -8.0), keys=((1, 0.0), (CUT, 1.6e5)))
# cool skylight spilling into the opening from above: lights the ledges, shadows under them
section_light("FX_SectionTop", (90, 14), (0.85, 0.9, 1.0), (EX, SY - 9.0, 16.0), (EX, SY, -6.0), up="X", keys=((1, 0.0), (CUT, 14000.0)))
# the travelling light: a long thin warm strip just in front of the face, riding the band down (rakes every ledge)
sw = section_light("FX_SweepLight", (90, 0.15), (1.0, 0.72, 0.42), (EX, SY - 1.4, 0.45), (EX, SY, -0.1), up="X", keys=((1, 0.0),))
swd = sw.data
for f, e in ((SW0 - 1, 0.0), (SW0 + 5, 2500.0), (SW1 - 4, 2500.0), (288, 0.0)):
    swd.energy = e; swd.keyframe_insert("energy", frame=f)
for f, z in SWEEP:
    sw.location.z = z + 0.45; sw.keyframe_insert("location", index=2, frame=f)
set_interp(sw, "LINEAR")
for fc in anim_utils.action_get_channelbag_for_slot(swd.animation_data.action, swd.animation_data.action_slot).fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"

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


m_post = emit_mat("PROP_MarkerGlow", (1.0, 0.78, 0.48), 14.0)
m_year = emit_mat("PROP_YearGlow", (1.0, 0.92, 0.80), 6.0)
YEARS = [(1997, -199.0, 1.0), (2004, -181.0, 0.72), (2014, -163.0, 0.5), (2019, -145.0, 0.32), (2024, -127.0, 0.18)]
for yr, x, rise in YEARS:  # rise: how far each marker has risen at the proposal still (1997 first, the rest following)
    h = 1.7 * rise
    me = bpy.data.meshes.new(f"PROP_Marker_{yr}")
    segs = 16
    vs, fs = [], []
    for k in range(segs):
        a = 2 * math.pi * k / segs
        vs += [(0.022 * math.cos(a), 0.022 * math.sin(a), 0.0), (0.022 * math.cos(a), 0.022 * math.sin(a), h)]
    for k in range(segs):
        k2 = (k + 1) % segs
        fs.append((2 * k, 2 * k2, 2 * k2 + 1, 2 * k + 1))
    me.from_pydata(vs, [], fs); me.materials.append(m_post)
    po = bpy.data.objects.new(f"PROP_Marker_{yr}", me); prop.objects.link(po)
    po.location = (x, SY + 0.04, 0.075)
    rd = bpy.data.meshes.new(f"PROP_MarkerRing_{yr}")
    rv = [(0.16 * math.cos(2 * math.pi * k / 32), 0.16 * math.sin(2 * math.pi * k / 32), 0.0) for k in range(32)]
    rv += [(0.12 * math.cos(2 * math.pi * k / 32), 0.12 * math.sin(2 * math.pi * k / 32), 0.0) for k in range(32)]
    rd.from_pydata(rv, [], [(k, (k + 1) % 32, 32 + (k + 1) % 32, 32 + k) for k in range(32)]); rd.materials.append(m_post)
    ro = bpy.data.objects.new(f"PROP_MarkerRing_{yr}", rd); prop.objects.link(ro); ro.location = (x, SY + 0.04, 0.08)
    if font:
        cu = bpy.data.curves.new(f"PROP_Year_{yr}", "FONT"); cu.body = str(yr); cu.font = font
        cu.size = 0.5; cu.align_x = "CENTER"; cu.extrude = 0.012
        to = bpy.data.objects.new(f"PROP_Year_{yr}", cu); prop.objects.link(to)
        to.data.materials.append(m_year)
        to.location = (x, SY + 0.04, 0.075 + h + 0.12)
        to.rotation_euler = (math.radians(90), 0, math.radians(-8))
        to.scale = (rise ** 0.5,) * 3
# proposed Scene 02 shot 2A (storyboard: low wide, 28 mm, glide along the light rail): first beat of the glide
cd = bpy.data.cameras.new("PROP_CAM_Sc02_2A"); cd.lens = 28; cd.sensor_width = 36; cd.clip_start = 0.04; cd.clip_end = 60000
pc = bpy.data.objects.new("PROP_CAM_Sc02_2A", cd); prop.objects.link(pc)
pc.location = (-213.0, SY - 9.5, 3.4)
pc.rotation_euler = (Vector((-183.0, SY + 2.5, 0.2)) - pc.location).to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.aperture_fstop = 5.6; cd.dof.focus_distance = 15.0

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
vs_.exposure = 0.0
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
hs.inputs["Saturation"].default_value = 1.12; hs.inputs["Value"].default_value = 1.0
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
