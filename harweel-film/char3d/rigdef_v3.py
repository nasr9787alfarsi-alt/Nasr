"""Deformation stress tests for the Rig Test Report. Usage: python3 rigdef_v3.py BLEND KIND OUT"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import studio, rigkit as K, posing_v3 as PV
from posing import over, P

path, kind, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
studio.reset(); sc = studio.render_settings(700, 900, samples=int(os.environ.get("SAMPLES", 16)))
studio.studio(bg=(0.6, 0.62, 0.66))
with bpy.data.libraries.load(path, link=False) as (s, d):
    d.collections = [c for c in s.collections if c == kind]
c = d.collections[0]; sc.collection.children.link(c)
arm = next(o for o in c.all_objects if o.type == "ARMATURE")
for nm in ("Teacher_Book", "Teacher_BookPages"):
    ob = bpy.data.objects.get(nm)
    if ob is not None:
        ob.hide_render = True          # keep the hand readable in stress tests
cam = studio.camera((0, -4, 1), (0, 0, 1), 50)
R0 = PV.rest_pose()


def wpos(b, tail=False):
    pb = arm.pose.bones[b]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


TESTS = [
    ("arm_raise", over(R0, PV.wave_arm("R"), PV.point_fwd("L")), None, ((0, -3.4, 1.2), (0, 0, 1.0), 50)),
    ("arm_raise_shoulder", over(R0, PV.wave_arm("R"), PV.point_fwd("L")), None, ("Shoulder.R", V((-0.75, -1.25, -0.1)), 55)),
    ("arm_overhead", over(R0, P(rot={"Shoulder.R": {"down": -75, "fwdx": 10}, "Elbow.R": {"bend": 15}})), None,
     ((-1.0, -2.6, 1.35), (0, 0, 1.2), 50)),
    ("arms_forward_side_view", over(R0, P(rot={f"Shoulder.{s}": {"down": 0, "fwdx": 85} for s in "LR"})), None,
     ((3.0, -0.4, 1.3), (0, 0, 1.05), 50)),
    ("elbow_bend_140", over(R0, P(rot={"Shoulder.R": {"down": 10, "fwdx": 20}, "Elbow.R": {"bend": 140, "twist": 40}})), None,
     ("Elbow.R", V((-0.75, -1.15, 0.05)), 50)),
    ("wrist_fist", over(R0, PV.hand_up("R"), PV.hand("R", "fist"), P(rot={"Wrist.R": {"flex": 45}})), None,
     ("Wrist.R", V((-0.55, -0.95, 0.08)), 55)),
    ("torso_twist_head_turn", over(R0, P(rot={"Spine": {"turn": 18}, "Chest": {"turn": 14}, "Neck": {"turn": 18, "nod": 8}, "Head": {"turn": 15, "tilt": 6}})),
     None, ((0, -3.4, 1.2), (0, 0, 1.0), 50)),
    ("squat_fk_leg", over(R0, P(rot={"Hip.L": {"fwd": 70}, "Knee.L": {"bend": 95}, "Spine": {"nod": 20}})), "fk",
     ((2.4, -2.4, 1.1), (0, 0, 0.8), 50)),
    ("crouch_ik_feet_planted", over(R0, P(rot={"Spine": {"nod": 18}}, loc={"Hips": (0, 0, -0.16)})), "ik",
     ((2.4, -2.4, 1.0), (0, 0, 0.75), 50)),
]
ONLY = [t for t in os.environ.get("ONLY", "").split(",") if t]
for name, p, legs, camspec in TESTS:
    if ONLY and name not in ONLY:
        continue
    K.set_pose(arm, {b: list(a.items()) for b, a in p["rot"].items()}, loc=p.get("loc", {}))
    for s in "LR":
        for con in arm.pose.bones[f"Knee.{s}"].constraints:
            con.influence = 0.0 if (legs == "fk" and s == "L") else 1.0
        K.place_ctrl(arm, f"IK.Foot.{s}", arm.data.bones[f"IK.Foot.{s}"].head_local)
    bpy.context.view_layer.update()
    if isinstance(camspec[0], str):
        t = wpos(camspec[0]); cam.location = t + camspec[1]; studio.aim(cam, t); cam.data.lens = camspec[2]
    else:
        cam.location = camspec[0]; studio.aim(cam, camspec[1]); cam.data.lens = camspec[2]
    sc.render.filepath = f"{out}/{kind}_{name}.png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name, flush=True)
