"""Render the two V3 head sculpts side by side (front, 3/4, profile) + silhouettes. Usage: python3 head_test_v3.py OUT"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import studio, heads_v3 as H
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
studio.reset()
sc = studio.render_settings(1600, 1000, samples=int(os.environ.get("SAMPLES", 32)))
studio.studio(bg=(0.6, 0.62, 0.66))
coll = sc.collection
groups = {}
for kind, x in (("Teacher", -0.2), ("Engineer", 0.2)):
    t0 = time.time()
    c = bpy.data.collections.new(kind); coll.children.link(c)
    parts = H.build_head(kind, c, helmet=os.environ.get("HELMET", "1") == "1")
    for o in c.all_objects:
        o.location.x += x
        o.location.z += 1.6
    groups[kind] = c
    print(kind, "built in", round(time.time() - t0), "s;", len(c.all_objects), "objects", flush=True)
def cam(loc, tgt, lens, name):
    studio.camera(loc, tgt, lens=lens)
    sc.render.filepath = f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True); print("rendered", name, flush=True)
cam((0, -1.6, 1.62), (0, 0, 1.58), 60, "heads_front")
cam((0.95, -1.25, 1.66), (0, 0, 1.58), 60, "heads_q")
for kind, x in (("Teacher", -0.2), ("Engineer", 0.2)):
    for o in groups["Teacher" if kind == "Engineer" else "Engineer"].all_objects:
        o.hide_render = True
    sc.render.resolution_x, sc.render.resolution_y = 1000, 1000
    cam((x + 0.9, -0.05, 1.6), (x, -0.02, 1.58), 75, f"{kind}_profile")
    cam((x + 0.32, -0.7, 1.63), (x, -0.05, 1.6), 85, f"{kind}_face")
    for o in groups["Teacher" if kind == "Engineer" else "Engineer"].all_objects:
        o.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/heads.blend")
