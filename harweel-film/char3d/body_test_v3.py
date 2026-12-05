"""Build both V3 characters and render a quick turnaround + black silhouette comparison.
Usage: python3 body_test_v3.py OUT   (env SAMPLES, RES, ONLY=Teacher|Engineer)"""
import sys, os, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import studio, char_v3 as C

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
studio.reset()
sc = studio.render_settings(900, 1400, samples=int(os.environ.get("SAMPLES", 16)))
studio.studio(bg=(0.6, 0.62, 0.66))
kinds = os.environ.get("ONLY", "Teacher,Engineer").split(",")
chars = {}
for kind, x in (("Teacher", -0.5), ("Engineer", 0.5)):
    if kind not in kinds:
        continue
    t0 = time.time()
    c = bpy.data.collections.new(kind); sc.collection.children.link(c)
    chars[kind] = C.build_character(kind, c, res=float(os.environ.get("RES", 0.0034)))
    root = bpy.data.objects.new(f"{kind}_Root", None); c.objects.link(root)
    for o in c.all_objects:
        if o is not root and o.parent is None:
            o.parent = root
    root.location.x = x if len(kinds) > 1 else 0
    chars[kind]["root"] = root
    print(kind, "built", round(time.time() - t0), "s", sum(len(o.data.polygons) for o in c.all_objects if o.type == "MESH"), "faces", flush=True)


def shot(name, loc, tgt, lens, w=900, h=1400):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    studio.camera(loc, tgt, lens=lens)
    sc.render.filepath = f"{OUT}/{name}.png"; bpy.ops.render.render(write_still=True); print("rendered", name, flush=True)


if len(kinds) > 1:
    shot("both_front", (0, -5.2, 0.95), (0, 0, 0.92), 50, 1600, 1200)
for kind in kinds:
    r = chars[kind]["root"]
    for k in chars:
        chars[k]["root"].hide_render = k != kind
        for o in chars[k]["root"].children_recursive:
            o.hide_render = k != kind
    x0 = r.location.x; r.location.x = 0
    for nm, rz in (("front", 0), ("q", -35), ("side", -90), ("back", 180)):
        r.rotation_euler = (0, 0, math.radians(rz))
        shot(f"{kind}_{nm}", (0, -4.4, 0.95), (0, 0, 0.93), 50)
    r.rotation_euler = (0, 0, math.radians(-25))
    shot(f"{kind}_face", (0, -1.2, 1.62 if kind == "Teacher" else 1.74), (0, 0, 1.6 if kind == "Teacher" else 1.72), 70, 1000, 1000)
    r.rotation_euler = (0, 0, 0); r.location.x = x0
for k in chars:
    chars[k]["root"].hide_render = False
    for o in chars[k]["root"].children_recursive:
        o.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/bodies.blend")
