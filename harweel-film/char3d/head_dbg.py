"""Quick debug render of one V3 head. env: KIND, RES, HELMET; argv OUT"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, studio, heads_v3 as H
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
studio.reset(); sc = studio.render_settings(700, 700, samples=int(os.environ.get("SAMPLES", 12)))
studio.studio(bg=(0.6, 0.62, 0.66))
kind = os.environ.get("KIND", "Teacher")
t0 = time.time()
H.build_head(kind, sc.collection, helmet=os.environ.get("HELMET", "0") == "1", res=float(os.environ.get("RES", 0.002)))
for o in sc.collection.all_objects:
    if o.type in ("MESH", "CURVE") and not o.name.startswith(("Floor", "Backdrop", "Cyc")):
        o.location.z += 1.6
print("built", round(time.time() - t0), flush=True)
for nm, loc, tgt, lens in (("front", (0, -0.9, 1.6), (0, 0, 1.58), 70), ("q", (0.55, -0.72, 1.63), (0, 0, 1.58), 70),
                           ("side", (0.9, -0.02, 1.6), (0, -0.02, 1.58), 70), ("eyes", (0.08, -0.5, 1.62), (0, -0.09, 1.61), 110)):
    studio.camera(loc, tgt, lens=lens)
    sc.render.filepath = f"{OUT}/{kind}_{nm}.png"; bpy.ops.render.render(write_still=True)
print("done", round(time.time() - t0), flush=True)
