"""Export a final V3 character to .glb and .fbx and verify the .blend is self-contained.

Usage: python3 export_v3.py BLEND OUT_DIR
Facial shape keys are exported as morph targets (blend shapes). The Blender drivers that link them to the
`Face` bone's custom properties do not exist in glTF/FBX, so in other packages the morphs are set directly.
"""
import sys, os, json
import bpy

path, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=path)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
kind = arm["kind"]
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# self-containment check
missing = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file]
libs = [l.filepath for l in bpy.data.libraries]
report = {"kind": kind, "unpacked_images": missing, "linked_libraries": libs,
          "meshes": {}, "bones": len(arm.data.bones)}
for o in bpy.data.objects:
    if o.type == "MESH":
        sk = o.data.shape_keys
        report["meshes"][o.name] = dict(faces=len(o.data.polygons), verts=len(o.data.vertices),
                                        quads=all(len(p.vertices) == 4 for p in o.data.polygons),
                                        shape_keys=[k.name for k in sk.key_blocks][1:] if sk else [],
                                        groups=len(o.vertex_groups))

# select the character only (no studio objects)
coll = bpy.data.collections.get(kind)
for o in bpy.data.objects:
    o.select_set(False)
objs = list(coll.all_objects) if coll else list(bpy.data.objects)
for o in objs:
    if o.type in ("MESH", "ARMATURE"):
        o.hide_set(False); o.hide_viewport = False; o.select_set(True)
bpy.context.view_layer.objects.active = arm

bpy.ops.export_scene.gltf(filepath=f"{out}/{kind}_Final.glb", export_format="GLB", use_selection=True,
                          export_skins=True, export_morph=True, export_animations=False, export_apply=False)
bpy.ops.export_scene.fbx(filepath=f"{out}/{kind}_Final.fbx", use_selection=True, add_leaf_bones=False,
                         object_types={"ARMATURE", "MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE",
                         path_mode="COPY", embed_textures=True, bake_anim=False)
for ext in ("glb", "fbx"):
    report[f"{ext}_bytes"] = os.path.getsize(f"{out}/{kind}_Final.{ext}")
json.dump(report, open(f"{out}/{kind}_export_report.json", "w"), indent=1)
print("exported", kind, report["glb_bytes"], report["fbx_bytes"], "unpacked:", missing, "libs:", libs)
