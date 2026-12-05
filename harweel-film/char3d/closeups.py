import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import studio, supplied, prepare
OUT, EMB = sys.argv[1], sys.argv[2]
studio.reset()
sc = studio.render_settings(1000, 1000, samples=24)
studio.studio(bg=(0.55, 0.57, 0.6))
coll = bpy.context.scene.collection
T = prepare.prepare(supplied.load(sys.argv[3]), EMB, coll)
E = prepare.prepare(supplied.load(sys.argv[4]), EMB, coll)
for o in E:
    o.location.x += 2.0
shots = {"t_face": ((0.35, -1.0, 1.70), (0, 0, 1.63), 85), "e_face": ((2.35, -1.0, 1.74), (2.0, 0, 1.67), 85),
         "t_hand": ((0.55, -0.55, 1.33), (0.75, -0.04, 1.23), 85), "e_hand": ((2.55, -0.55, 1.33), (2.75, -0.05, 1.23), 85),
         "t_shoe": ((0.35, -0.9, 0.35), (0.0, -0.05, 0.12), 60), "e_body": ((2.4, -1.6, 1.3), (2.0, 0, 1.2), 50)}
for k, (loc, tgt, lens) in shots.items():
    studio.camera(loc, tgt, lens=lens)
    sc.render.filepath = f"{OUT}/cu_{k}.png"
    bpy.ops.render.render(write_still=True)
