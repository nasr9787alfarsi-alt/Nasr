"""Quick rig check renders for one final blend. Usage: python3 rigtest_v3.py BLEND KIND OUT"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import studio, rigkit as K, posing_v3 as PV
from posing import over
B, kind, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
studio.reset(); sc = studio.render_settings(700, 900, samples=int(os.environ.get("SAMPLES", 10))); studio.studio(bg=(0.6, 0.62, 0.66))
with bpy.data.libraries.load(B, link=False) as (s, d):
    d.collections = [c for c in s.collections if c == kind]
c = d.collections[0]; sc.collection.children.link(c)
arm = next(o for o in c.all_objects if o.type == "ARMATURE")
for nm in ("Teacher_Book", "Teacher_BookPages"):
    ob = bpy.data.objects.get(nm)
    if ob is not None and ob.parent is None:
        K.rigid(ob, arm, "Wrist.R")
cam = studio.camera((0, -4, 1), (0, 0, 1), 50)
F0 = {k: 0.0 for k in ("smile", "frown", "wide", "round", "press", "fv", "upper_up", "brow_inner_up", "brow_down", "sneer")}
ez = arm.data.bones["Eye.L"].head_local.z
def apply(p, look=None):
    K.set_pose(arm, {b: list(a.items()) for b, a in p["rot"].items()}, loc=p["loc"])
    f = dict(F0); f.update(p["face"]); K.set_face(arm, f)
    for s in "LR":
        K.place_ctrl(arm, f"IK.Foot.{s}", arm.data.bones[f"IK.Foot.{s}"].head_local)
    K.place_ctrl(arm, "Look.Target", V(look or (0, -1.5, ez))); bpy.context.view_layer.update()
def shot(n, loc, tgt, lens, w=700, h=900):
    sc.render.resolution_x, sc.render.resolution_y = w, h
    cam.location = loc; studio.aim(cam, tgt); cam.data.lens = lens
    sc.render.filepath = f"{OUT}/{n}.png"; bpy.ops.render.render(write_still=True); print("rendered", n, flush=True)
base = PV.rest_pose()
apply(base); shot("rest", (0, -4.3, 1.0), (0, 0, 0.95), 50)
apply(over(base, PV.wave_arm("R"), PV.hand("R", "wave"), PV.point_fwd("L"), PV.hand("L", "point"),
           PV.P(rot={"Hip.L": {"fwd": 30}, "Spine": {"turn": 15}}))); shot("pose", (1.6, -3.6, 1.0), (0, 0, 0.95), 50)
hz = ez - 0.03
for ex in ("wide_smile", "surprise", "concern", "talking"):
    apply(over(base, PV.EXPR[ex])); shot(f"ex_{ex}", (0.15, -0.95, hz + 0.03), (0, -0.05, hz), 85, 600, 600)
apply(over(base, PV.lids(*PV.BLINK[kind]))); shot("ex_blink", (0.15, -0.95, hz + 0.03), (0, -0.05, hz), 85, 600, 600)
for hp in ("fist", "thumbs_up", "ok"):
    apply(over(base, PV.forearm_fwd("L") if hp == "thumbs_up" else PV.hand_up("L"), PV.hand("L", hp)))
    pb = arm.pose.bones; c = (arm.matrix_world @ pb["Wrist.L"].head + arm.matrix_world @ pb["Middle.01.L"].tail) / 2
    off = V((0.42, -0.45, 0.06)) if hp == "thumbs_up" else V((0.08, -0.55, 0.02))
    shot(f"hand_{hp}", c + off, c, 70, 600, 600)
