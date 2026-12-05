"""V3 approval package renders. Loads the two final .blend files and renders, with identical lighting and cameras:
turnarounds, face close-ups, hand close-up, clothing/accessory details, expressions, visemes, hand gestures,
the side-by-side comparison and the black silhouette comparison.

Usage: python3 present_v3.py TEACHER_BLEND ENGINEER_BLEND OUT   (env SAMPLES, ONLY=comma tokens)
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V
import studio, rigkit as K
import posing_v3 as PV
from posing import P, merge, over

TB, EB, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
SAMPLES = int(os.environ.get("SAMPLES", 28))
ONLY = [t for t in os.environ.get("ONLY", "").split(",") if t]

studio.reset()
sc = studio.render_settings(1000, 1400, samples=SAMPLES)
studio.studio(bg=(0.6, 0.62, 0.66))
bl = bpy.data.lights.new("Back", "AREA"); bl.energy = 300; bl.size = 3
bo = bpy.data.objects.new("Back", bl); sc.collection.objects.link(bo); bo.location = (-1.5, 4.0, 3.0); studio.aim(bo, (0, 0, 1.1))
cam = studio.camera((0, -4, 1), (0, 0, 1), 50)


def load(path, kind):
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == kind]
    c = dst.collections[0]
    sc.collection.children.link(c)
    arm = next(o for o in c.all_objects if o.type == "ARMATURE")
    return c, arm


TC, TA = load(TB, "Teacher")
EC, EA = load(EB, "Engineer")
for nm in ("Teacher_Book", "Teacher_BookPages"):
    ob = bpy.data.objects.get(nm)
    if ob is not None and ob.parent is None:      # older builds: attach the book to the right hand
        K.rigid(ob, TA, "Wrist.R")
if os.environ.get("NOSUN"):          # eye-rig check: hide the Engineer's dark safety glasses
    for nm in ("Engineer_SunFrame", "Engineer_SunLens"):
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            ob.hide_render = True
ARM = {"T": TA, "E": EA}
COL = {"T": TC, "E": EC}
KIND = {"T": "Teacher", "E": "Engineer"}
FACE0 = {k: 0.0 for k in ("smile", "frown", "wide", "round", "press", "fv", "upper_up", "brow_inner_up", "brow_down", "sneer")}


def eye_z(arm):
    return arm.data.bones["Eye.L"].head_local.z


def apply(arm, p, look=None):
    K.set_pose(arm, {b: list(a.items()) for b, a in p["rot"].items()}, loc=p["loc"])
    f = dict(FACE0); f.update(p["face"]); K.set_face(arm, f)
    for s in "LR":
        K.place_ctrl(arm, f"IK.Foot.{s}", arm.data.bones[f"IK.Foot.{s}"].head_local)
    ez = eye_z(arm)
    K.place_ctrl(arm, "Look.Target", V(look) if look else V((0, -1.5, ez)))
    bpy.context.view_layer.update()


def show(which):
    for k, c in COL.items():
        vis = which in (k, "both")
        c.hide_render = not vis
        for o in c.all_objects:
            if o is not None:
                o.hide_render = not vis or (bool(os.environ.get("NOSUN")) and o.name in ("Engineer_SunFrame", "Engineer_SunLens"))


def shot(name, loc, target, lens, w=1000, h=1400, turn=0.0, who=None):
    if ONLY and not any(t in name for t in ONLY):
        return
    for a in ARM.values():
        a.rotation_euler = (0, 0, math.radians(turn))
    bpy.context.view_layer.update()
    sc.render.resolution_x, sc.render.resolution_y = w, h
    cam.location = loc; studio.aim(cam, target); cam.data.lens = lens
    sc.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True)
    print("rendered", name, flush=True)


def bone_world(arm, bone, tail=False):
    pb = arm.pose.bones[bone]
    return arm.matrix_world @ (pb.tail if tail else pb.head)


REST = {"T": over(PV.rest_pose(), PV.hand("R", "grip")), "E": PV.rest_pose()}

for who in ("T", "E"):
    arm = ARM[who]; show(who)
    base = REST[who]
    apply(arm, base)
    zc = 0.92 if who == "T" else 0.97
    D = 4.6
    # ---- turnaround (characters turn; camera and lights stay fixed)
    for nm, t in (("front", 0), ("q", -40), ("side", -90), ("back", 180)):
        shot(f"{who}_{nm}", (0, -D, zc + 0.05), (0, 0, zc), 50, turn=t)
    hz = eye_z(arm) - 0.03
    # ---- face
    shot(f"{who}_face", (0, -1.15, hz + 0.02), (0, 0, hz), 85, 1100, 1100)
    shot(f"{who}_face_q", (0.75, -0.9, hz + 0.05), (0, -0.05, hz), 85, 1100, 1100)
    # ---- expressions (+ blink, eye direction)
    ex_cam = ((0.18, -0.95, hz + 0.03), (0, -0.05, hz), 85, 800, 800)
    for ex in ("neutral", "smile", "wide_smile", "surprise", "confusion", "concern", "thinking", "talking"):
        p = over(base, PV.EXPR[ex])
        if ex == "thinking":
            p = over(p, PV.chin_touch("L"), PV.hand("L", "relaxed"))
            apply(arm, p, look=(0.5, -1.2, hz + 0.45))
        else:
            apply(arm, p)
        shot(f"{who}_expr_{ex}", *ex_cam)
    up, low = PV.BLINK[KIND[who]]
    apply(arm, over(base, PV.lids(up, low)))
    shot(f"{who}_expr_blink", *ex_cam)
    apply(arm, base, look=(0.9, -1.2, hz + 0.15))
    shot(f"{who}_expr_look_side", *ex_cam)
    # ---- visemes
    for v in ("AA", "EE", "OO", "OH", "MBP", "FV", "L", "CH"):
        apply(arm, over(base, PV.viseme(v)))
        shot(f"{who}_vis_{v}", (0.1, -0.7, hz - 0.06), (0, -0.05, hz - 0.08), 85, 700, 700)
    # ---- hand gestures (left forearm raised, palm to camera)
    for hp in ("open", "point", "fist", "thumbs_up", "ok", "grip", "wave"):
        armp = PV.forearm_fwd("L") if hp == "thumbs_up" else PV.hand_up("L")
        p = over(base, armp, PV.hand("L", hp))
        apply(arm, p)
        c = (bone_world(arm, "Wrist.L") + bone_world(arm, "Middle.01.L", True)) / 2
        off = V((0.42, -0.45, 0.06)) if hp == "thumbs_up" else V((0.45, -0.3, 0.05)) if hp == "ok" else V((0.08, -0.55, 0.02))
        shot(f"{who}_hand_{hp}", c + off, c, 70, 800, 800)
    # ---- presentation hand close-up in the relaxed pose (hanging hand)
    apply(arm, base)
    c = bone_world(arm, "Middle.01.R", True)
    shot(f"{who}_hand_closeup", c + V((-0.25, -0.45, 0.05)), c, 70, 900, 900)
    # ---- details
    if who == "T":
        shot("T_detail_collar", (0.18, -0.85, 1.36), (0, -0.05, 1.32), 70, 1000, 1000)
        shot("T_detail_jacket", (0.35, -1.5, 1.05), (0, -0.05, 1.03), 50, 1000, 1000)
        shot("T_detail_shoes", (0.5, -1.1, 0.4), (0, -0.05, 0.1), 50, 1000, 800)
        apply(arm, over(base, PV.book_hold(), PV.hand("R", "grip")))
        c = bone_world(arm, "Wrist.R")
        shot("T_detail_book", c + V((-0.25, -0.75, 0.15)), c + V((0, 0, -0.03)), 55, 1000, 1000)
        apply(arm, base)
        shot("T_detail_glasses", (0.3, -0.7, hz + 0.08), (0, -0.05, hz + 0.03), 85, 1000, 800)
    else:
        shot("E_detail_helmet", (0.45, -1.0, 1.9), (0, -0.04, 1.84), 60, 1000, 1000)
        shot("E_detail_chest", (0.12, -1.05, 1.36), (0, -0.1, 1.31), 60, 1000, 1000)
        fl = bpy.data.objects.get("Engineer_OmanFlag")
        fc = sum((fl.matrix_world @ V(cc) for cc in fl.bound_box), V()) / 8
        shot("E_detail_flag", fc + V((-0.55, -0.5, 0.12)), fc, 70, 1000, 1000)
        shot("E_detail_flag_q", (0, -D, zc + 0.05), (0, 0, zc), 50, turn=40)
        shot("E_detail_boots", (0.6, -1.2, 0.45), (0, -0.05, 0.15), 50, 1000, 800)
        shot("E_detail_back", (-0.4, -1.6, 1.25), (0, 0, 1.15), 50, 1000, 1000, turn=180)
        shot("E_detail_radio_gloves", (-0.35, -0.95, 1.2), (-0.12, -0.1, 1.2), 55, 1000, 1000)
        shot("E_detail_glasses", (0.3, -0.7, hz + 0.08), (0, -0.05, hz + 0.03), 85, 1000, 800)
        # tight decal close-ups for the branding comparison: camera on the decal normal
        for nm, ob_name, dist in (("E_brand_helmet", "Engineer_HelmetEmblem", 0.32), ("E_brand_chest", "Engineer_ChestEmblem", 0.32),
                                  ("E_brand_flag", "Engineer_OmanFlag", 0.36)):
            ob = bpy.data.objects.get(ob_name)
            me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
            pts = [ob.matrix_world @ v.co for v in me.vertices]
            ctr = sum(pts, V()) / len(pts)
            nrm_ = sum(((ob.matrix_world.to_3x3() @ p.normal) for p in me.polygons), V()).normalized()
            ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
            shot(nm, ctr + nrm_ * dist, ctr, 85, 900, 900)

# ---- both together + silhouettes
show("both")
TA.location.x, EA.location.x = -0.5, 0.5
apply(TA, REST["T"]); apply(EA, REST["E"])
shot("both_front", (0, -5.4, 0.98), (0, 0, 0.96), 50, 1800, 1300)
shot("both_q", (0, -5.4, 0.98), (0, 0, 0.96), 50, 1800, 1300, turn=-35)
if not ONLY or "silhouette" in ONLY:
    blk = bpy.data.materials.new("Black"); blk.use_nodes = True
    nt = blk.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (0, 0, 0, 1)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], out.inputs[0])
    for o in sc.objects:
        if o.type == "MESH" and o.name == "Cyc":
            o.hide_render = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.0
    sc.view_settings.view_transform = "Standard"
    sc.view_layers[0].material_override = blk
    ONLY = []
    for nm, t in (("silhouette_front", 0), ("silhouette_side", -90), ("silhouette_q", -35)):
        shot(nm, (0, -5.4, 0.98), (0, 0, 0.96), 50, 1800, 1300, turn=t)
    sc.view_layers[0].material_override = None
TA.location.x = EA.location.x = 0
bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/presentation.blend")
