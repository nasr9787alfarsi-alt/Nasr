"""SCENE 01 - THE DESERT REVEAL (0:00-0:12, 288 frames @ 24 fps).

Links the Harweel environment asset (assets/env_harweel/Harweel_Environment.blend) and adds the four shots:
  1A  f1-108    extreme wide aerial, slow push over the plain towards the distant plant     35 mm
  1B  f109-192  lower descending track towards the plant (gate, racks, modules, flare)      35 mm
  1C  f193-252  close-up lateral dolly along the export-line valve manifold, shallow DOF     50 mm
  1D  f253-288  tilt down along the pipe elbows to where the lines enter the sand           35 mm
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
    dst.collections = [c for c in src.collections if c in ("TERRAIN", "FACILITY", "LIGHTING_ENV")]
    dst.worlds = ["World_HarweelMorning"]
for c in dst.collections:
    sc.collection.children.link(c)
sc.world = dst.worlds[0]

cams = bpy.data.collections.new("CAMERAS"); sc.collection.children.link(cams)
FPS = 24
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, 288


def camera(name, lens, keys, ease="LINEAR", dof=None):
    """keys: [(frame, cam_loc, target_loc)]"""
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.sensor_width = 36; cd.clip_start = 0.05; cd.clip_end = 60000
    cam = bpy.data.objects.new(name, cd); cams.objects.link(cam)
    tgt = bpy.data.objects.new(name + "_Target", None); cams.objects.link(tgt); tgt.empty_display_size = 0.5
    con = cam.constraints.new("TRACK_TO"); con.target = tgt; con.track_axis = "TRACK_NEGATIVE_Z"; con.up_axis = "UP_Y"
    for f, cl, tl in keys:
        cam.location = cl; cam.keyframe_insert("location", frame=f)
        tgt.location = tl; tgt.keyframe_insert("location", frame=f)
    for ob in (cam, tgt):
        ad = ob.animation_data
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        for fc in cb.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER" if ease != "LINEAR" else "LINEAR"
                if ease == "EASE":
                    kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_object = dof[0]; cd.dof.aperture_fstop = dof[1]
    return cam


MY = -132.0
c1a = camera("CAM_1A_ExtremeWide", 35, [(1, (-1480, -2330, 70), (-260, -330, -55)), (108, (-1320, -2090, 60), (-240, -310, -50))])
c1b = camera("CAM_1B_TrackIn", 35, [(109, (-440, -520, 48), (-60, -20, 12)), (192, (-300, -335, 24), (-90, -45, 12))])
focus = bpy.data.objects.new("CAM_1C_Focus", None); cams.objects.link(focus)
focus.location = (-203.5, MY, 1.4)
focus.keyframe_insert("location", frame=193); focus.location = (-198.0, MY, 1.0); focus.keyframe_insert("location", frame=252)
c1c = camera("CAM_1C_ManifoldDolly", 50, [(193, (-208.6, MY - 4.4, 2.75), (-204.4, MY + 0.2, 1.05)), (252, (-203.2, MY - 4.4, 2.8), (-199.0, MY + 0.2, 1.0))],
             dof=(focus, 4.0))
c1d = camera("CAM_1D_TiltIntoSand", 35, [(253, (-189.6, MY - 2.6, 1.6), (-187.2, MY + 0.2, 0.55)), (288, (-187.0, MY - 0.9, 1.25), (-186.95, MY - 0.55, -0.4))], ease="EASE")
for f, cam in ((1, c1a), (109, c1b), (193, c1c), (253, c1d)):
    m = sc.timeline_markers.new(cam.name[:7], frame=f); m.camera = cam
sc.camera = c1a

# render settings (preview quality is chosen in the render script; these are the defaults saved in the file)
r = sc.render
r.engine = "CYCLES"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1920, 1080, 100
cy = sc.cycles
cy.device = "CPU"; cy.samples = 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.035; cy.adaptive_min_samples = 8
cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 3; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8
cy.volume_bounces = 0; cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 1.0; cy.sample_clamp_indirect = 8.0
r.use_persistent_data = True
r.film_transparent = False
vs = sc.view_settings
vs.view_transform = "AgX"
try:
    vs.look = "AgX - Punchy"
except TypeError:
    pass
vs.exposure = 0.0
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=OUT, relative_remap=True)
print("SC01 SAVED", OUT, [l.filepath for l in bpy.data.libraries], "look", vs.look)
