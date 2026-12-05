"""Build the delivery files for each supplied character: rigged .blend (with action library), .fbx, .glb.

Usage: python3 export_chars.py DELIVERY_DIR EMBLEM_PNG TEACHER_GLB ENGINEER_GLB LINES_JSON
Writes DELIVERY_DIR/{Teacher_3D,Engineer_3D}/{X.blend, X.fbx, X.glb, Textures/, Rig/, Reference/}
and DELIVERY_DIR/Combined/Harweel_Characters_Combined.blend
"""
import sys, os, json, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import studio, supplied, prepare, rig_supplied as RS, rigkit as K, actions as A

D, EMB, TG, EG, LINES = sys.argv[1:6]
lines = json.load(open(LINES))
talk = {"Teacher": lines[0], "Engineer": lines[1]}


def build_char(P, path, coll):
    objs = prepare.prepare(supplied.load(path, coll), EMB, coll)
    arm, J = RS.build(objs, P, coll)
    arm.name = f"{P}_Rig"
    made = A.make_actions(arm, P, talk[P])
    # leave the file in the Idle action at frame 1 with the rest of the library on fake users
    arm.animation_data.action = bpy.data.actions[f"{P}_Idle"]
    return arm, objs, made


for P, path in (("Teacher", TG), ("Engineer", EG)):
    studio.reset()
    sc = bpy.context.scene
    sc.render.fps = 30
    coll = bpy.data.collections.new(P); sc.collection.children.link(coll)
    arm, objs, made = build_char(P, path, coll)
    sc.frame_start, sc.frame_end = 1, 120
    out = f"{D}/{P}_3D"
    for sub in ("Textures", "Rig", "Reference"):
        os.makedirs(f"{out}/{sub}", exist_ok=True)
    tex = f"{out}/Textures/PDO_emblem_from_official_logo.png"
    shutil.copy(EMB, tex)
    for im in bpy.data.images:
        im.filepath = tex
        im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=f"{out}/{P}.blend")
    # FBX: armature + meshes + all actions baked
    bpy.ops.object.select_all(action="DESELECT")
    for o in coll.all_objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.fbx(filepath=f"{out}/{P}.fbx", use_selection=True, object_types={"ARMATURE", "MESH"},
                             add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True,
                             bake_anim_use_nla_strips=False, bake_anim_simplify_factor=0.0,
                             path_mode="COPY", embed_textures=True, use_armature_deform_only=False)
    # GLB: skins, morph targets, every action as a glTF animation
    kw = dict(filepath=f"{out}/{P}.glb", export_format="GLB", use_selection=True, export_skins=True,
              export_morph=True, export_animations=True, export_yup=True)
    try:
        bpy.ops.export_scene.gltf(**kw, export_animation_mode="ACTIONS", export_force_sampling=True)
    except TypeError:
        bpy.ops.export_scene.gltf(**kw)
    print("exported", P, made, flush=True)

# combined scene: both rigs side by side
studio.reset()
sc = bpy.context.scene; sc.render.fps = 30
for P, path, x in (("Teacher", TG, -0.6), ("Engineer", EG, 0.6)):
    coll = bpy.data.collections.new(P); sc.collection.children.link(coll)
    arm, objs, made = build_char(P, path, coll)
    arm.location.x = x
os.makedirs(f"{D}/Combined", exist_ok=True)
for im in bpy.data.images:
    im.pack()
studio.render_settings(1920, 1080, samples=32)
studio.studio(bg=(0.6, 0.62, 0.66))
studio.camera((0, -4.8, 1.05), (0, 0, 1.0), lens=45)
bpy.ops.wm.save_as_mainfile(filepath=f"{D}/Combined/Harweel_Characters_Combined.blend")
print("combined saved")
