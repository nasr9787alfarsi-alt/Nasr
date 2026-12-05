"""Phase 1 character presentation renders of the supplied (approved) characters, rigged.

Usage: python3 present.py OUT EMBLEM_PNG TEACHER_GLB ENGINEER_GLB [SAMPLES]
Renders turnarounds, face close-ups, expressions, hands and clothing/accessory details,
then saves OUT/presentation.blend.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import studio, supplied, prepare, rig_supplied as RS, rigkit as K
from posing import P, merge, over, hand, rest_pose, explain_open, EXPR, point_side

OUT, EMB, TG, EG = sys.argv[1:5]
SAMPLES = int(sys.argv[5]) if len(sys.argv) > 5 else 32
os.makedirs(OUT, exist_ok=True)

studio.reset()
sc = studio.render_settings(1200, 1600, samples=SAMPLES)
studio.studio(bg=(0.60, 0.62, 0.66))
# extra back light so rear views read
bl = bpy.data.lights.new("Back", "AREA"); bl.energy = 380; bl.size = 3; bl.color = (0.95, 0.97, 1.0)
bo = bpy.data.objects.new("Back", bl); sc.collection.objects.link(bo); bo.location = (1.5, 4.0, 3.0); studio.aim(bo, (0, 0, 1.1))
coll = sc.collection
tc = bpy.data.collections.new("Teacher"); coll.children.link(tc)
ec = bpy.data.collections.new("Engineer"); coll.children.link(ec)
T = prepare.prepare(supplied.load(TG, tc), EMB, tc)
ta, _ = RS.build(T, "Teacher", tc)
E = prepare.prepare(supplied.load(EG, ec), EMB, ec)
ea, _ = RS.build(E, "Engineer", ec)
ta.name, ea.name = "Teacher_Rig", "Engineer_Rig"
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); coll.objects.link(cam); sc.camera = cam


def apply(arm, p):
    K.set_pose(arm, {b: list(a.items()) for b, a in p["rot"].items()}, loc=p["loc"])
    for s in "LR":
        arm.pose.bones[f"Eye.{s}"].scale = p["scale"].get(f"Eye.{s}", (1, 1, 1))
    f = {k: 0.0 for k in ("mouth_open", "mouth_wide", "mouth_round", "smile", "frown", "closed")}
    f.update(p["face"])
    K.set_face(arm, f)
    # feet at rest, eyes forward
    for s in "LR":
        K.place_ctrl(arm, f"IK.Foot.{s}", arm.data.bones[f"IK.Foot.{s}"].head_local)
    K.place_ctrl(arm, "Look.Target", V((0, -1.5, 1.67)))
    bpy.context.view_layer.update()


def show(which):
    tc.hide_render = which != "T"
    ec.hide_render = which != "E"
    for o in tc.all_objects:
        o.hide_render = which != "T"
    for o in ec.all_objects:
        o.hide_render = which != "E"


def shot(name, loc, target, lens, w=1200, h=1600, turn=0.0):
    """turn: spin the characters on the spot (degrees) so the camera stays in front of the backdrop."""
    only = os.environ.get("ONLY")
    if only and not any(tok in name for tok in only.split(",")):
        return
    for a in (ta, ea):
        a.rotation_euler = (0, 0, math.radians(turn))
    bpy.context.view_layer.update()
    sc.render.resolution_x, sc.render.resolution_y = w, h
    cam.location = loc
    cam.rotation_euler = (V(target) - V(loc)).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name, flush=True)


def wpos(arm, bone, tail=True):
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


base = {"T": over(rest_pose(), hand("R", "grip"), EXPR["neutral"]), "E": over(rest_pose(), EXPR["neutral"])}
ARM = {"T": ta, "E": ea}
for who in ("T", "E"):
    arm = ARM[who]
    show(who)
    apply(ta, base["T"]); apply(ea, base["E"])
    zc = 0.98 if who == "T" else 1.02
    shot(f"{who}_front", (0, -3.7, zc), (0, 0, zc), 50)
    shot(f"{who}_side", (0, -3.7, zc), (0, 0, zc), 50, turn=-90)
    shot(f"{who}_back", (0, -3.7, zc), (0, 0, zc), 50, turn=180)
    shot(f"{who}_q", (2.55, -2.7, zc + 0.15), (0, 0, zc), 50)
    shot(f"{who}_rside", (0, -3.7, zc), (0, 0, zc), 50, turn=90)
    # faces
    hz = 1.64
    shot(f"{who}_face", (0, -1.25, hz + 0.02), (0, -0.1, hz), 85, 1200, 1200)
    shot(f"{who}_face_q", (0.85, -0.95, hz + 0.06), (0, -0.05, hz), 85, 1200, 1200)
    for ex in ("smile", "happy", "surprised", "thinking", "serious", "explaining"):
        p = over(base[who], EXPR[ex])
        if ex == "explaining":
            p = over(p, P(face={"smile": 0.45, "mouth_open": 0.55, "mouth_wide": 0.4}, rot={"Jaw": {"open": 6}}))
        apply(arm, p)
        shot(f"{who}_expr_{ex}", (0.25, -1.2, hz + 0.03), (0, -0.1, hz), 85, 900, 900)
    for vis, props, jaw in (("AEI", {"mouth_open": 0.8, "mouth_wide": 0.5}, 8), ("O", {"mouth_open": 0.7, "mouth_round": 0.9}, 6),
                            ("BMP", {"closed": 1.0}, 0), ("U", {"mouth_open": 0.25, "mouth_round": 1.1}, 3)):
        apply(arm, over(base[who], P(face=props, rot={"Jaw": {"open": jaw}})))
        shot(f"{who}_vis_{vis}", (0.12, -0.75, 1.55), (0, -0.15, 1.53), 85, 700, 700)
    # blink + eye look
    p = over(base[who], P(scale={"Eye.L": (1, 1, 0.12), "Eye.R": (1, 1, 0.12)}))
    apply(arm, p)
    shot(f"{who}_blink", (0, -1.0, 1.68), (0, -0.1, 1.67), 85, 900, 600)
    # hands: left arm raised in front, fingers posed
    for hp in ("open", "point", "fist", "relaxed", "grip"):
        # forearm raised, palm toward camera (same arm setup as the wave)
        g = P(rot={"Shoulder.L": {"down": 8, "fwdx": 20}, "Elbow.L": {"raise": 100}, "Wrist.L": {"twist": 180.0}})
        p = over(base[who], g, hand("L", hp))
        apply(arm, p)
        c = (wpos(arm, "Wrist.L") + wpos(arm, "Middle.02.L")) / 2
        shot(f"{who}_hand_{hp}", c + V((0.12, -0.7, 0.0)), c, 60, 800, 800)
    apply(arm, base[who])
    # clothing / accessory details
    if who == "T":
        shot("T_detail_collar", (0.2, -1.0, 1.42), (0, -0.15, 1.34), 70, 1000, 1000)
        shot("T_detail_jacket", (0.35, -1.5, 1.05), (0, -0.1, 1.1), 50, 1000, 1000)
        c = wpos(ta, "Wrist.R")
        shot("T_detail_book", c + V((-0.35, -0.55, 0.15)), c + V((0, 0, -0.05)), 60, 1000, 1000)
        shot("T_detail_shoes", (0.55, -1.15, 0.45), (0, -0.05, 0.12), 50, 1000, 800)
        shot("T_detail_glasses", (0.3, -0.7, 1.7), (0, -0.15, 1.67), 85, 1000, 800)
    else:
        shot("E_detail_helmet", (0.3, -0.85, 2.0), (0, -0.15, 1.85), 85, 1000, 1000)
        shot("E_detail_chest", (0.1, -1.1, 1.32), (0, -0.18, 1.25), 60, 1000, 1000)
        fl = [o for o in bpy.data.objects if "Oman_Flag" in o.name and o.type == "MESH"]
        cs = [o.matrix_world @ V(cc) for o in fl for cc in o.bound_box]
        fc = sum(cs, V()) / len(cs)
        out = V((fc.x, fc.y, 0)).normalized()
        shot("E_detail_flag", fc + out * 0.7 + V((0, -0.25, 0.12)), fc, 70, 1000, 1000)
        shot("E_detail_boots", (0.6, -1.25, 0.5), (0, -0.05, 0.2), 50, 1000, 800)
        shot("E_detail_back", (-0.4, -1.6, 1.3), (0, -0.1, 1.2), 50, 1000, 1000, turn=180)
        shot("E_detail_glasses", (0.3, -0.7, 1.7), (0, -0.15, 1.67), 85, 1000, 800)
# both together
show("T")
for o in ec.all_objects:
    o.hide_render = False
ec.hide_render = False
ta.location.x, ea.location.x = -0.55, 0.55
apply(ta, base["T"]); apply(ea, base["E"])
shot("both_front", (0, -4.6, 1.0), (0, 0, 1.0), 45, 1920, 1080)
ta.location.x = ea.location.x = 0
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/presentation.blend")
