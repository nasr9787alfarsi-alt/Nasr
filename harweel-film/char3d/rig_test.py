import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
import bpy
from mathutils import Vector
import studio, supplied, prepare, rig_supplied as RS, rigkit as K
from posing import *
OUT, EMB, TG, EG = sys.argv[1:5]
studio.reset()
sc = studio.render_settings(1600, 900, samples=20)
studio.studio(bg=(0.55, 0.57, 0.6))
coll = bpy.context.scene.collection


def apply(arm, p):
    K.set_pose(arm, {b: list(a.items()) for b, a in p["rot"].items()}, loc={b: v for b, v in p["loc"].items()})
    for b, s in p["scale"].items():
        arm.pose.bones[b].scale = s
    K.set_face(arm, {k: v for k, v in p["face"].items()})


T = prepare.prepare(supplied.load(TG), EMB, coll)
ta, tJ = RS.build(T, "Teacher", coll)
E = prepare.prepare(supplied.load(EG), EMB, coll)
ea, eJ = RS.build(E, "Engineer", coll)
ea.location.x = 0.9
ta.location.x = -0.5
for o in E:
    pass
# teacher: left hand explaining, right arm down holding book, smiling, head turned
apply(ta, over(rest_pose(), explain_open("L"), hand("L", "open"), hand("R", "grip"), EXPR["happy"],
                P(rot={"Head": {"turn": 12, "tilt": 4}, "Spine": {"turn": 5}})))
# engineer: right hand pointing, left hand waving-ish, mouth open (AEI)
apply(ea, over(rest_pose(), point_side("R", 1.0, 40), hand("R", "point"), wave("L", 0.5), hand("L", "wave"),
                viseme_pose(["AEI"] * 5, 2), EXPR["explaining"], P(rot={"Head": {"turn": -15}})))
K.place_ctrl(ea, "IK.Foot.L", ea.data.bones["IK.Foot.L"].head_local + Vector((0.03, -0.12, 0)), yaw=8)
bpy.context.view_layer.update()
studio.camera((0.2, -4.2, 1.15), (0.2, 0, 1.0), lens=38)
sc.render.filepath = f"{OUT}/rigtest_front.png"; bpy.ops.render.render(write_still=True)
studio.camera((2.6, -2.6, 1.4), (0.2, 0, 1.05), lens=40)
sc.render.filepath = f"{OUT}/rigtest_q.png"; bpy.ops.render.render(write_still=True)
studio.camera((0.95, -0.75, 1.45), (1.05, 0, 1.3), lens=50)
studio.camera((0.6, -2.4, 1.6), (0.75, 0, 1.3), lens=55)
sc.render.filepath = f"{OUT}/rigtest_hand.png"; bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/rigtest.blend")
