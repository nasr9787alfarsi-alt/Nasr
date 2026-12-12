"""Scene 03 opening-frame continuity PROPOSAL (not Scene 03 production).

Renders the frames Scene 03 would open on if it continues the last move of Scene 02 without a visible cut, and writes
the hand-off numbers (camera, lens, motion, light and fog state at the cut) to a JSON file.

  python3 sc03_opening_proposal.py SC02.blend OUTDIR [N1,N2,...]      (default frames: 1,48)

Scene 03 frame n is rendered from the Scene 02 world at Scene 02 frame 768 + n (everything that is animated there holds
its last value; the dust keeps drifting), through a camera that continues the last Scene 02 move: it starts with the
exact velocity of the cut (the step from f767 to f768) and eases to rest over EASE frames (quadratic ease-out), with
the heading, pitch, roll, lens and focus of f768. Scene 03 frame 1 is therefore exactly the next frame of the shot.
Per-frame setup (view layers, compositor values) is the same as render_sc02.py. Env: RES (default 1920x1080),
SPP (default: the scene's), THREADS."""
import sys, os, time, json, math
import bpy
from mathutils import Vector

EASE = 48                     # Scene 03 frames over which the continued move comes to rest (2 s)
LAST = 768                    # last frame of Scene 02

blend, outdir = sys.argv[1], os.path.abspath(sys.argv[2])
frames = [int(x) for x in sys.argv[3].split(",")] if len(sys.argv) > 3 else [1, EASE]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in os.environ.get("RES", "1920x1080").split("x"))
sc.render.resolution_percentage = 100
if "SPP" in os.environ:
    sc.cycles.samples = int(os.environ["SPP"])
if "THREADS" in os.environ:
    sc.render.threads_mode = "FIXED"; sc.render.threads = int(os.environ["THREADS"])
sc.render.use_persistent_data = True


def scene_camera(f):
    cam = None
    for m in sorted(sc.timeline_markers, key=lambda m: m.frame):
        if m.frame <= f and m.camera:
            cam = m.camera
    return cam


src = scene_camera(LAST)
sc.frame_set(LAST - 1); m0 = src.matrix_world.copy()
sc.frame_set(LAST); m1 = src.matrix_world.copy()
lens, focus = src.data.lens, src.data.dof.focus_distance
vel = m1.translation - m0.translation                  # metres per frame at the cut
speed = vel.length; vdir = vel.normalized()
fwd = -(m1.to_3x3() @ Vector((0, 0, 1)))               # the camera's view direction
heading = math.degrees(math.atan2(fwd.y, fwd.x)); pitch = math.degrees(math.asin(-fwd.z))


def offset(n):
    """Distance travelled n Scene 03 frames after the cut: speed (1 - k/EASE)^2 per frame k = 1..n."""
    return sum(speed * max(0.0, 1.0 - (k - 1) / EASE) ** 2 for k in range(1, n + 1))


# the proposal camera: a copy of the Scene 02 camera data (lens, sensor, depth of field), keyed every frame from the
# cut onwards so that motion blur sees the same move
cd = src.data.copy(); cd.animation_data_clear()
cd.lens = lens; cd.dof.focus_object = None; cd.dof.focus_distance = focus
cam = bpy.data.objects.new("CAM_3_OpeningProposal", cd); sc.collection.objects.link(cam)
last_n = max(frames) + 1
for n in range(-1, last_n + 1):
    mw = m1.copy()
    mw.translation = m0.translation if n == -1 else m1.translation + vdir * offset(max(n, 0))
    cam.matrix_world = mw
    cam.keyframe_insert("location", frame=LAST + n); cam.keyframe_insert("rotation_euler", frame=LAST + n)
sc.camera = cam
for m in sc.timeline_markers:                          # the markers would switch back to the Scene 02 camera
    m.camera = None

RMAX = 880.0
ng = sc.compositing_node_group
nP, nY = sc.view_layers["Present"], sc.view_layers["Y1997"]
os.makedirs(outdir, exist_ok=True)
spec = {"note": "PROPOSAL ONLY - Scene 03 has not been built. Values at the cut (end of Scene 02 frame 768).",
        "scene02_last_frame": LAST,
        "camera_position_world_m": [round(v, 4) for v in m1.translation],
        "camera_rotation_euler_deg": [round(math.degrees(a), 3) for a in m1.to_euler()],
        "view_heading_deg_from_+x": round(heading, 2), "view_pitch_deg_below_horizon": round(pitch, 2),
        "lens_mm": lens, "sensor_width_mm": cd.sensor_width, "focus_distance_m": round(focus, 3),
        "dof": cd.dof.use_dof, "fstop": cd.dof.aperture_fstop,
        "velocity_m_per_frame": [round(v, 4) for v in vel], "speed_m_per_frame": round(speed, 4),
        "motion_direction": [round(v, 3) for v in vdir],
        "proposed_scene03_move": f"continue along motion_direction from {speed:.3f} m/frame, quadratic ease-out to rest over "
                                 f"{EASE} frames ({offset(EASE):.2f} m in all); heading, pitch, lens and focus held",
        "fps": sc.render.fps, "resolution": [sc.render.resolution_x, sc.render.resolution_y],
        "shutter": round(sc.render.motion_blur_shutter, 3), "view_transform": sc.view_settings.view_transform,
        "look": sc.view_settings.look, "exposure": sc.view_settings.exposure,
        "cave_fog": round(float(sc.get("cave_fog", 0.0)), 4),
        "lights_on_at_cut_W": {}, "frames": {}}
sc.frame_set(LAST)
for o in sc.objects:
    if o.type == "LIGHT" and not o.hide_render and o.data.energy > 0 and ("Ch" in o.name or "Chamber" in o.name or "Cave" in o.name):
        spec["lights_on_at_cut_W"][o.name] = round(o.data.energy, 1)
for n in frames:
    f = LAST + n
    sc.frame_set(f)
    R = float(sc["ring_r"]); RG = float(sc.get("ring_glow", 0.0))
    nP.use = R < RMAX and R > 0.0; nY.use = True
    ng.nodes["RING_R"].inputs[0].default_value = R
    ng.nodes["RING_R2"].inputs[0].default_value = R
    ng.nodes["RING_GLOW"].inputs[0].default_value = RG
    if "HAZE_BLUR" in ng.nodes:
        hb = 24.0 * sc.render.resolution_x / 640.0
        ng.nodes["HAZE_BLUR"].inputs["Size"].default_value = (hb, hb)
    if "CAVE_FOG" in ng.nodes:
        ng.nodes["CAVE_FOG"].inputs[0].default_value = float(sc.get("cave_fog", 0.0))
    ng.nodes["ONLY_PRESENT"].inputs["Factor"].default_value = 0.0
    ng.nodes["ONLY_1997"].inputs["Factor"].default_value = 1.0 if not nP.use else 0.0
    spec["frames"][f"sc03_f{n:03d}"] = {"camera_position_world_m": [round(v, 4) for v in cam.matrix_world.translation],
                                        "travelled_from_cut_m": round(offset(n), 3)}
    sc.render.filepath = f"{outdir}/sc03_f{n:03d}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"SC03 FRAME {n} (sc02 world f{f}) {time.time() - t:.1f}s", flush=True)
json.dump(spec, open(f"{outdir}/sc03_handoff_spec.json", "w"), indent=2)
print(json.dumps(spec, indent=2))
