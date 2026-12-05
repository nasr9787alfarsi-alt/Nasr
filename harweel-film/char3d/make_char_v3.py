"""Build one final V3 character: sculpt -> quad retopology -> rig + facial controls -> save .blend (textures packed).
Usage: python3 make_char_v3.py KIND OUT_BLEND   (env RES)"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import studio, char_v3 as C, rig_v3 as R

kind, out = sys.argv[1], sys.argv[2]
studio.reset()
sc = bpy.context.scene
t0 = time.time()
coll = bpy.data.collections.new(kind); sc.collection.children.link(coll)
ch = C.build_character(kind, coll, res=float(os.environ.get("RES", 0.0034)))
print("sculpted", round(time.time() - t0), flush=True)
RT = {"head": 26000, "hand.L": 7000, "hand.R": 7000}
RT.update({"jacket": 30000, "trousers": 16000, "shirt": 7000} if kind == "Teacher" else {"coverall": 46000})
arm = R.build(ch, coll, retopo_targets=RT)
print("rigged", round(time.time() - t0), flush=True)
arm.show_in_front = True
for o in coll.all_objects:
    if o.type == "MESH":
        o.data.update()
bpy.ops.file.pack_all()
sc.frame_set(1)
stats = {o.name: (len(o.data.vertices), len(o.data.polygons), sorted({len(p.vertices) for p in o.data.polygons})) for o in coll.all_objects if o.type == "MESH"}
import json
arm["mesh_stats"] = json.dumps(stats)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("saved", out, round(time.time() - t0), flush=True)
for k, v in sorted(stats.items()):
    print("  ", k, v)
