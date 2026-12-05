"""Re-open the delivered files and check that the rigs actually work.

Usage: python3 verify_chars.py DELIVERY_DIR  -> prints a report and writes DELIVERY_DIR/VERIFICATION_REPORT.md
Checks: required bones, every mesh skinned, no unweighted vertices, joint rotation really deforms
the skin, IK foot moves the leg, face controls drive shape keys, eye blink, action library present,
FBX and GLB re-import (bones / meshes / shape keys / animations).
"""
import sys, os, math
import bpy
from mathutils import Vector as V, Quaternion

D = sys.argv[1]
REQ = ["Root", "Hips", "Spine", "Chest", "Neck", "Head", "Jaw"] + [f"{b}.{s}" for b in
       ("Clavicle", "Shoulder", "Elbow", "Wrist", "Hip", "Knee", "Ankle", "Toe", "Eye", "Brow",
        "Index.01", "Index.02", "Middle.01", "Middle.02", "Ring.01", "Ring.02", "Pinky.01", "Pinky.02",
        "Thumb.01", "Thumb.02", "IK.Foot", "IK.Hand", "Pole.Knee", "Pole.Elbow") for s in "LR"]
rep = []


def ok(cond, msg):
    rep.append(("PASS" if cond else "FAIL") + " - " + msg)
    print(rep[-1], flush=True)
    return cond


def eval_verts(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    vs = [ob.matrix_world @ v.co for v in me.vertices]
    e.to_mesh_clear()
    return vs


def moved(objs, fn):
    before = {o.name: eval_verts(o) for o in objs}
    fn(); bpy.context.view_layer.update()
    after = {o.name: eval_verts(o) for o in objs}
    return max((max((a - b).length for a, b in zip(after[n], before[n])) if before[n] else 0) for n in before)


for P in ("Teacher", "Engineer"):
    rep.append(f"\n## {P}")
    path = f"{D}/{P}_3D/{P}.blend"
    bpy.ops.wm.open_mainfile(filepath=path)
    ok(True, f"{path} opens")
    arm = bpy.data.objects[f"{P}_Rig"]
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    names = set(b.name for b in arm.data.bones)
    miss = [b for b in REQ if b not in names]
    ok(not miss, f"required bones present ({len(arm.data.bones)} bones){' missing: ' + str(miss) if miss else ''}")
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    unskinned = [o.name for o in meshes if not any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers)]
    ok(not unskinned, f"{len(meshes)} meshes all bound to the armature{' unbound: ' + str(unskinned) if unskinned else ''}")
    bad = []
    for o in meshes:
        groups = {g.index: g.name for g in o.vertex_groups}
        for v in o.data.vertices:
            if sum(g.weight for g in v.groups if groups.get(g.group) in names) <= 1e-4:
                bad.append(o.name); break
    ok(not bad, f"every vertex weighted to at least one bone{' problems: ' + str(bad) if bad else ''}")
    byn = {o.name: o for o in meshes}

    def rot(bone, axis, deg):
        def f():
            pb = arm.pose.bones[bone]
            pb.rotation_mode = "QUATERNION"
            pb.rotation_quaternion = Quaternion(V(axis), math.radians(deg))
        return f

    def reset():
        for pb in arm.pose.bones:
            pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        bpy.context.view_layer.update()
    hand_parts = [o for n, o in byn.items() if "Finger" in n or "Thumb" in n]
    sleeve = [o for n, o in byn.items() if "ForeSleeve" in n or "Cuff" in n]
    for bone, objs, label in (("Elbow.L", sleeve, "elbow bend moves forearm sleeve/cuff"),
                              ("Shoulder.L", sleeve, "shoulder rotation moves the arm"),
                              ("Index.01.L", hand_parts, "finger curl deforms finger mesh"),
                              ("Head", [byn[f"{P}_Head"]], "head bone moves head"),
                              ("Jaw", [byn[f"{P}_BeardChin"]], "jaw opens chin/beard"),
                              ("Knee.L", [o for n, o in byn.items() if "LowerLeg" in n or "Shin" in n], "knee bend (FK, leg IK off) moves lower leg")):
        reset()
        ikc = arm.pose.bones["Knee.L"].constraints.get("IK")
        if bone == "Knee.L":
            ikc.influence = 0.0
        d = moved(objs, rot(bone, (1, 0, 0), 35))
        ikc.influence = 1.0
        ok(d > 0.01, f"{label} (max displacement {d * 100:.1f} cm)")
    reset()
    legs = [o for n, o in byn.items() if "Shoe" in n or "Boot" in n]

    def ik():
        pb = arm.pose.bones["IK.Foot.L"]; pb.location = (0, 0.25, 0)   # bone-local: lifts/moves foot
    d = moved(legs, ik)
    ok(d > 0.05, f"IK foot control moves the foot/leg chain ({d * 100:.1f} cm)")
    reset()
    mouth = byn[f"{P}_MouthOpening"]
    kb = mouth.data.shape_keys.key_blocks
    face = arm.pose.bones["Face"]
    for k in ("mouth_open", "smile", "mouth_round", "closed"):
        def setp(k=k):
            face[k] = 1.0
            arm.update_tag()
        d = moved([mouth], setp)
        drv = [f for f in mouth.data.shape_keys.animation_data.drivers if f'"{k}"' in f.data_path]
        ok(d > 0.002 and drv and drv[0].driver.is_valid,
           f"Face control '{k}' drives the mouth shape key through a valid driver (mouth moves {d * 1000:.1f} mm)")
        face[k] = 0.0; arm.update_tag(); bpy.context.view_layer.update()
    d = moved([o for n, o in byn.items() if "EyeWhite" in n], lambda: setattr(arm.pose.bones["Eye.L"], "scale", (1, 1, 0.1)))
    ok(d > 0.003, f"eye blink control (Eye.L scale) closes the eye ({d * 1000:.1f} mm)")
    acts = sorted(a.name for a in bpy.data.actions if a.name.startswith(P))
    ok(len(acts) >= 10, f"action library: {', '.join(a.replace(P + '_', '') for a in acts)}")
    # FBX / GLB re-import in a clean file
    for ext in ("fbx", "glb"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        import addon_utils
        for m in ("io_scene_fbx", "io_scene_gltf2"):
            addon_utils.enable(m, default_set=True)
        f = f"{D}/{P}_3D/{P}.{ext}"
        if ext == "fbx":
            bpy.ops.import_scene.fbx(filepath=f)
        else:
            bpy.ops.import_scene.gltf(filepath=f)
        arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
        ms = [o for o in bpy.data.objects if o.type == "MESH"]
        sk = sum(len(o.data.shape_keys.key_blocks) - 1 for o in ms if o.data.shape_keys)
        skinned = sum(1 for o in ms if any(m.type == "ARMATURE" for m in o.modifiers) or (o.parent and o.parent.type == "ARMATURE"))
        ok(arms and len(arms[0].data.bones) >= len(REQ),
           f"{P}.{ext} re-imports: {len(arms[0].data.bones) if arms else 0} bones, {len(ms)} meshes "
           f"({skinned} skinned), {sk} shape keys, {len(bpy.data.actions)} animations")

open(f"{D}/VERIFICATION_REPORT.md", "w").write("# Rig verification report\n\nGenerated by char3d/verify_chars.py, "
                                                  "which re-opens every delivered file.\n" + "\n".join(rep) + "\n")
print("FAILS:", sum(1 for r in rep if r.startswith("FAIL")))
