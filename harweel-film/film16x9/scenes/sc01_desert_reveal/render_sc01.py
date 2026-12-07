"""Render frames of sc01.blend.  Usage: python3 render_sc01.py SC01.blend OUTDIR START END [STEP] [SCALE%] [SAMPLES]
START may also be a comma-separated frame list (END is then ignored).
Env overrides: HAZE_STRENGTH, HAZE_DIST, SKY_STRENGTH, FILL_STRENGTH, SUN_STRENGTH, EXPOSURE (tuning without rebuilding assets).
SHOW_PROPOSAL=1 also renders the PROPOSAL_Sc02Bridge collection (Frame E only: never part of a Scene 01 render).
PULSE_X=x holds the lip pulse (and its light) at x: Frame E shows it run on past the markers, as Scene 02 would."""
import sys, os, time
import bpy

blend, outdir = sys.argv[1], os.path.abspath(sys.argv[2])
step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
frames = [int(x) for x in sys.argv[3].split(",")] if "," in sys.argv[3] else list(range(int(sys.argv[3]), int(sys.argv[4]) + 1, step))
pct = int(sys.argv[6]) if len(sys.argv) > 6 else 100
spp = int(sys.argv[7]) if len(sys.argv) > 7 else None
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.resolution_percentage = pct
if spp:
    sc.cycles.samples = spp
ev = os.environ
for k, (path, idx) in {"HAZE_STRENGTH": ("Haze Strength", None), "HAZE_DIST": ("Distance", None)}.items():
    if k in ev:
        ng = bpy.data.node_groups["AerialHaze"]
        ng.interface.items_tree[path].default_value = float(ev[k])
        for m in bpy.data.materials:
            if m.node_tree:
                for n in m.node_tree.nodes:
                    if n.bl_idname == "ShaderNodeGroup" and n.node_tree == ng:
                        n.inputs[path].default_value = float(ev[k])
if "SKY_STRENGTH" in ev:
    sc.world.node_tree.nodes["SkyBackground"].inputs["Strength"].default_value = float(ev["SKY_STRENGTH"])
if "FILL_STRENGTH" in ev:
    sc.world.node_tree.nodes["SkyFill"].inputs["Strength"].default_value = float(ev["FILL_STRENGTH"])
if "SUN_STRENGTH" in ev:
    bpy.data.lights["Sun"].energy = float(ev["SUN_STRENGTH"])
if "EXPOSURE" in ev:
    sc.view_settings.exposure = float(ev["EXPOSURE"])
if ev.get("SHOW_PROPOSAL") == "1":
    bpy.data.collections["PROPOSAL_Sc02Bridge"].hide_render = False
if "PULSE_X" in ev:  # Frame E (Scene 02 opening proposal): the pulse has run on past the markers, towards the sunrise
    from bpy_extras import anim_utils
    ad = sc.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in [fc for fc in cb.fcurves if fc.data_path == '["pulse_x"]']:
        cb.fcurves.remove(fc)
    sc["pulse_x"] = float(ev["PULSE_X"])
    plo = bpy.data.objects["FX_PulseLight"]
    ad = plo.animation_data
    cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
    for fc in [fc for fc in cb.fcurves if fc.data_path == "location"]:
        cb.fcurves.remove(fc)
    plo.location.x = float(ev["PULSE_X"])
os.makedirs(outdir, exist_ok=True)
for f in frames:
    sc.frame_set(f)
    # bind camera from markers
    cam = None
    for m in sorted(sc.timeline_markers, key=lambda m: m.frame):
        if m.frame <= f and m.camera:
            cam = m.camera
    sc.camera = cam
    sc.render.filepath = f"{outdir}/f_{f:04d}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time() - t:.1f}s", flush=True)
    open(outdir + "/progress.log", "a").write(f"{f} {time.time() - t:.1f}\n")
