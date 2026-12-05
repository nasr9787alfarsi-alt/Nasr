import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import bpy, supplied
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
obs = supplied.load(sys.argv[1])
out = {}
for o in sorted(obs, key=lambda o: o.name):
    mn, mx = supplied.bbox([o])
    c = (mn + mx) / 2
    out[o.name] = [round(x, 3) for x in (*c, *(mx - mn))]
    print(f"{o.name:34s} c=({c.x:6.3f},{c.y:6.3f},{c.z:6.3f}) size=({mx.x-mn.x:5.3f},{mx.y-mn.y:5.3f},{mx.z-mn.z:5.3f}) v={len(o.data.vertices)}")
json.dump(out, open(sys.argv[2], "w"))
m = obs[0].data.materials[0]
print("mat nodes", [n.type for n in m.node_tree.nodes], [a.name for a in obs[0].data.color_attributes])
