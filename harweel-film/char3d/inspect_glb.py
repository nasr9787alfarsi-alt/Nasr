import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import studio, supplied
GLB, OUT = sys.argv[1], sys.argv[2]
studio.reset()
sc = studio.render_settings(900, 1200, samples=20)
studio.studio()
obs = supplied.load(GLB)
mn, mx = supplied.bbox(obs)
print("objects", len(obs), "verts", sum(len(o.data.vertices) for o in obs), "bbox", tuple(round(x, 3) for x in mn), tuple(round(x, 3) for x in mx))
c = (mn + mx) / 2; h = mx.z - mn.z
for name, d in (("front", (0, -1, 0)), ("side", (-1, 0, 0)), ("back", (0, 1, 0)), ("q", (0.7, -0.7, 0))):
    studio.camera(c + Vector(d) * h * 2.3 + Vector((0, 0, 0.1 * h)), c, lens=50)
    sc.render.filepath = f"{OUT}_{name}.png"
    bpy.ops.render.render(write_still=True)
