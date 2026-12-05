import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import bpy
import studio, characters
OUT = sys.argv[1]; EMB = sys.argv[2]
studio.reset()
sc = studio.render_settings(1600, 1000, samples=16)
studio.studio()
coll = bpy.context.scene.collection
t = characters.build_character("teacher", coll)
e = characters.build_character("engineer", coll, EMB)
t.location = (-0.45, 0, 0); e.location = (0.45, 0, 0)
cam = studio.camera((0, -6.2, 1.05), (0, 0, 0.95), lens=40)
for name, rot in (("front", 0), ("side", -90), ("back", 180)):
    t.rotation_euler = (0, 0, __import__("math").radians(rot)); e.rotation_euler = t.rotation_euler
    sc.render.filepath = f"{OUT}/rest_{name}.png"
    bpy.ops.render.render(write_still=True)
cam.location = (0.45, -1.4, 1.75); studio.aim(cam, (0.45, 0, 1.68)); cam.data.lens = 60
e.rotation_euler = (0, 0, 0); t.rotation_euler = (0, 0, 0)
sc.render.filepath = f"{OUT}/eng_face.png"; bpy.ops.render.render(write_still=True)
cam.location = (-0.45, -1.4, 1.70); studio.aim(cam, (-0.45, 0, 1.62))
sc.render.filepath = f"{OUT}/tea_face.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/test.blend")
