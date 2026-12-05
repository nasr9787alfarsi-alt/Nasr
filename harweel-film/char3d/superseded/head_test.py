import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import bpy, math
import studio, heads
OUT = sys.argv[1]; kinds = sys.argv[2].split(",")
studio.reset()
sc = studio.render_settings(900, 900, samples=24)
studio.studio(floor=False)
coll = bpy.context.scene.collection
x = 0
for k in kinds:
    m, hm = heads.head_materials(k)
    R = (0.134, 0.139, 0.157) if k == "teacher" else (0.122, 0.131, 0.149)
    ho = heads.build_head(k, coll, (x, 0, 1.6), R, m)
    heads.groom(k, ho, coll, hm, density=float(os.environ.get("DENS", "1")))
    x += 1.6
for k, xx in zip(kinds, [0, 1.6]):
    for name, loc in (("front", (xx, -1.05, 1.62)), ("q", (xx + 0.62, -0.85, 1.66)), ("side", (xx - 1.05, 0.0, 1.6))):
        cam = studio.camera(loc, (xx, 0, 1.585), lens=70)
        sc.render.filepath = f"{OUT}/head_{k}_{name}.png"
        bpy.ops.render.render(write_still=True)
