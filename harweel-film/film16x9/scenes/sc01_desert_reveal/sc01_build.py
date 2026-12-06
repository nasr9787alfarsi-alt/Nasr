"""SCENE 01 - THE DESERT REVEAL (0:00-0:12, 288 frames @ 24 fps, 1920x1080) - revision 2.

Links the Harweel environment asset (assets/env_harweel/Harweel_Environment.blend) and adds the four shots:
  1A  f1-96     low aerial glide over sand drifts on the flat gravel plain towards the plant at sunrise       35 mm
  1B  f97-168   descending track towards the plant (gate, windsock, racks, modules, columns, flare)            35 mm
  1C  f169-216  close-up lateral dolly along the export-line valve manifold, shallow DOF                     50 mm
  1D  f217-288  TRANSITION: a glowing section line draws across the sand in front of the manifold; the camera
                dives through the surface (the world is sliced open along that line: scene property cut_on) and
                pulls back below ground to reveal the layered earth under the plant; a light sweeps down the layers. 35 mm
Usage: python3 sc01_build.py ENV.blend OUT.blend
"""
import sys, os, math
import bpy
from mathutils import Vector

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
    sc.collection.children.link(c)
sc.world = dst.worlds[0]

cams = bpy.data.collections.new("CAMERAS"); sc.collection.children.link(cams)
fx = bpy.data.collections.new("FX_Transition"); sc.collection.children.link(fx)
FPS = 24
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 288
MY = -132.0
SY = -134.2          # section plane (must equal envlib.SECTION_Y)
EX = -187.0          # x where the export lines enter the ground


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
c1a = camera("CAM_1A_DesertGlide", 65, [(1, (-800, -1040, 13), (-20, -10, 24)), (96, (-660, -860, 11), (-20, -10, 21))])
# 1B - descending track along the access road to the gate; windsock and light poles pass in the foreground
c1b = camera("CAM_1B_TrackIn", 35, [(97, (-470, -560, 42), (-40, -10, 14)), (168, (-268, -300, 15), (-70, -40, 11))])
# 1C - lateral dolly along the valves
focus = bpy.data.objects.new("CAM_1C_Focus", None); cams.objects.link(focus)
focus.location = (-203.5, MY, 1.4); focus.keyframe_insert("location", frame=169)
focus.location = (-199.5, MY, 1.05); focus.keyframe_insert("location", frame=216)
c1c = camera("CAM_1C_ManifoldDolly", 50, [(169, (-208.6, MY - 4.4, 2.75), (-204.4, MY + 0.2, 1.05)), (216, (-204.4, MY - 4.4, 2.8), (-200.2, MY + 0.2, 1.0))],
             dof=(focus, 4.0))
# 1D - section line, dive through the surface, pull back to reveal the layered earth
k1d = [
    (217, (-180.6, MY - 8.2, 3.7), (EX - 0.4, MY - 0.4, 0.25)),
    (238, (-182.4, MY - 6.2, 2.6), (EX + 0.2, SY + 0.4, 0.0)),
    (251, (-184.8, SY - 1.05, 0.2), (EX + 1.4, SY + 1.2, -0.45)),
    (252, (-184.9, SY - 1.35, -0.5), (EX + 1.3, SY + 2.0, -0.95)),
    (264, (-192.0, SY - 14.0, 2.5), (EX + 4.0, SY + 2.0, -3.0)),
    (288, (-232.0, SY - 56.0, 18.0), (-165.0, SY + 16.0, -4.0)),
]
c1d = camera("CAM_1D_SectionDive", 35, k1d, ease="EASE", dof=None)
c1d.data.dof.use_dof = True; c1d.data.dof.aperture_fstop = 11.0; c1d.data.dof.focus_object = bpy.data.objects["CAM_1D_SectionDive_Target"]
# Frame 251 is the last frame above the sand. Its motion-blur interval (250.75-251.25) must stay above the surface, or the
# buried pipe legs ghost through. An extra height key at 251.5 holds the camera ~10 cm up until the cut. Key 251 keeps its
# original left handle and slope, and key 252 is a clamped minimum, so the move before 251 and after 252 is unchanged.
from bpy_extras import anim_utils
_ad = c1d.animation_data
fz = [fc for fc in anim_utils.action_get_channelbag_for_slot(_ad.action, _ad.action_slot).fcurves
      if fc.data_path == "location" and fc.array_index == 2][0]
k251 = [k for k in fz.keyframe_points if abs(k.co.x - 251) < 1e-3][0]
hl, hr, co = tuple(k251.handle_left), tuple(k251.handle_right), tuple(k251.co)
kp = fz.keyframe_points.insert(251.5, 0.10)
kp.interpolation = "BEZIER"; kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
k251 = [k for k in fz.keyframe_points if abs(k.co.x - 251) < 1e-3][0]
k251.handle_left_type = k251.handle_right_type = "FREE"
slope = (hr[1] - co[1]) / (hr[0] - co[0])
k251.handle_left = hl; k251.handle_right = (co[0] + 0.5 / 3, co[1] + slope * 0.5 / 3)
fz.update()
for f, cam in ((1, c1a), (97, c1b), (169, c1c), (217, c1d)):
    m = sc.timeline_markers.new(cam.name[:7], frame=f); m.camera = cam
sc.camera = c1a

# ---------------------------------------------------------------- transition FX (scene-level custom properties read by the linked materials)
sc["cut_on"] = 0.0; sc.keyframe_insert('["cut_on"]', frame=1); sc.keyframe_insert('["cut_on"]', frame=251)
sc["cut_on"] = 1.0; sc.keyframe_insert('["cut_on"]', frame=252)
sc["sweep_amt"] = 0.0; sc.keyframe_insert('["sweep_amt"]', frame=1); sc.keyframe_insert('["sweep_amt"]', frame=258)
sc["sweep_amt"] = 1.6; sc.keyframe_insert('["sweep_amt"]', frame=266)
sc["sweep_z"] = 0.0; sc.keyframe_insert('["sweep_z"]', frame=258)
sc["sweep_z"] = -34.0; sc.keyframe_insert('["sweep_z"]', frame=288)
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
line.scale = (0.0, 1, 1); line.keyframe_insert("scale", frame=221)
line.scale = (1.0, 1, 1); line.keyframe_insert("scale", frame=241)
set_interp(line, "EASE", "scale")
line.hide_render = True; line.keyframe_insert("hide_render", frame=1)
line.hide_render = False; line.keyframe_insert("hide_render", frame=220)  # appears as a spark, then draws out
line.visible_shadow = False

# warm key light for the section face only (light linking): the face points south, away from the sunrise
kl = bpy.data.lights.new("FX_SectionKey", "AREA"); kl.shape = "RECTANGLE"; kl.size = 60; kl.size_y = 30
kl.color = (1.0, 0.78, 0.55)
klo = bpy.data.objects.new("FX_SectionKey", kl); fx.objects.link(klo)
klo.location = (-300.0, SY - 18.0, 4.0)
klo.rotation_euler = (Vector((EX, SY, -8.0)) - klo.location).to_track_quat("-Z", "Y").to_euler()
klo.light_linking.receiver_collection = bpy.data.collections["GEO_SectionTeaser"]
kl.energy = 0.0; kl.keyframe_insert("energy", frame=251)
kl.energy = 1.6e5; kl.keyframe_insert("energy", frame=252)
from bpy_extras import anim_utils
for fc in anim_utils.action_get_channelbag_for_slot(kl.animation_data.action, kl.animation_data.action_slot).fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "CONSTANT"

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

bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
print("SC01 SAVED", OUT, [l.filepath for l in bpy.data.libraries], "look", vs_.look, r.resolution_x, r.resolution_y, r.fps)
