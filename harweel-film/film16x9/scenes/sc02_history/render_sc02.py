"""Render frames of sc02.blend.  Usage: python3 render_sc02.py SC02.blend OUTDIR START END [STEP] [SCALE%] [SAMPLES]
START may also be a comma-separated frame list (END is then ignored).

Per frame it decides which view layers are needed for the time ring (scene property ring_r):
  ring_r == 0           -> 'Present' only (Scene 01 world; frames before the ring)
  0 < ring_r < RMAX     -> both layers, mixed in the compositor by the ring radius (Position pass)
  ring_r >= RMAX        -> 'Y1997' only (the timeline world)
and copies ring_r / ring_glow into the compositor (nodes RING_R, RING_R2, RING_GLOW, ONLY_PRESENT, ONLY_1997).
Env: EXPOSURE (tuning), NO_MBLUR=1 (stills without motion blur, for blocking checks only), SKIP_EXISTING=1 (resume:
frames already in OUTDIR are not rendered again)."""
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
if "EXPOSURE" in os.environ:
    sc.view_settings.exposure = float(os.environ["EXPOSURE"])
if os.environ.get("NO_MBLUR") == "1":
    sc.render.use_motion_blur = False
if "RES" in os.environ:                       # e.g. RES=640x360 for the animatic (overrides SCALE%)
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in os.environ["RES"].split("x"))
    sc.render.resolution_percentage = 100
sc.render.use_persistent_data = True          # keep the static scene between frames (much faster sequences)
if "THREADS" in os.environ:                        # several renders in parallel share the cores
    sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ["THREADS"])
RMAX = 880.0
ng = sc.compositing_node_group
nP, nY = sc.view_layers["Present"], sc.view_layers["Y1997"]
os.makedirs(outdir, exist_ok=True)
for f in frames:
    if os.environ.get("SKIP_EXISTING") == "1" and os.path.exists(f"{outdir}/f_{f:04d}.png"):
        continue                               # resumable master render: frames already finished are kept
    sc.frame_set(f)
    cam = None
    for m in sorted(sc.timeline_markers, key=lambda m: m.frame):
        if m.frame <= f and m.camera:
            cam = m.camera
    sc.camera = cam
    R = float(sc["ring_r"]); RG = float(sc.get("ring_glow", 0.0))
    only_p = R <= 0.0
    only_y = R >= RMAX
    nP.use = not only_y
    nY.use = not only_p
    ng.nodes["RING_R"].inputs[0].default_value = R
    ng.nodes["RING_R2"].inputs[0].default_value = R
    ng.nodes["RING_GLOW"].inputs[0].default_value = RG
    if "HAZE_BLUR" in ng.nodes:                # 24 px at 640 wide, in proportion at other sizes
        hb = 24.0 * sc.render.resolution_x * sc.render.resolution_percentage / 100.0 / 640.0
        ng.nodes["HAZE_BLUR"].inputs["Size"].default_value = (hb, hb)
    if "CAVE_FOG" in ng.nodes:
        ng.nodes["CAVE_FOG"].inputs[0].default_value = float(sc.get("cave_fog", 0.0))
    ng.nodes["ONLY_PRESENT"].inputs["Factor"].default_value = 1.0 if only_p else 0.0
    ng.nodes["ONLY_1997"].inputs["Factor"].default_value = 1.0 if only_y else 0.0
    sc.render.filepath = f"{outdir}/f_{f:04d}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} R={R:.1f} layers={'P' if nP.use else ''}{'Y' if nY.use else ''} {time.time() - t:.1f}s", flush=True)
    open(outdir + "/progress.log", "a").write(f"{f} {time.time() - t:.1f}\n")
