"""Combined scene: both final characters side by side under the presentation studio lighting.

The characters are LINKED (relative paths ../Teacher/Teacher_Final.blend and ../Engineer/Engineer_Final.blend) with
editable library overrides, so the rigs stay poseable while the file stays small: appending both full-resolution
characters would exceed 100 MB. Keep the PDO_Character_Production folder structure intact when copying.
Usage: python3 combine_v3.py PACKAGE_ROOT
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import studio

root = os.path.abspath(sys.argv[1])
out = f"{root}/Combined/Both_Characters.blend"
studio.reset()
sc = studio.render_settings(1800, 1300, samples=32)
studio.studio(bg=(0.6, 0.62, 0.66))
bl = bpy.data.lights.new("Back", "AREA"); bl.energy = 300; bl.size = 3
bo = bpy.data.objects.new("Back", bl); sc.collection.objects.link(bo); bo.location = (-1.5, 4.0, 3.0); studio.aim(bo, (0, 0, 1.1))
cam = studio.camera((0, -5.4, 0.98), (0, 0, 0.96), 50)
# save first so relative library paths resolve against the combined file's folder
bpy.ops.wm.save_as_mainfile(filepath=out)
for kind, x in (("Teacher", -0.5), ("Engineer", 0.5)):
    lib = f"{root}/{kind}/{kind}_Final.blend"
    with bpy.data.libraries.load(lib, link=True, relative=True) as (s, d):
        d.collections = [kind]
    c = d.collections[0]
    sc.collection.children.link(c)
    ov = c.override_hierarchy_create(sc, bpy.context.view_layer, do_fully_editable=True)
    if ov is not None and c.name in [ch.name for ch in sc.collection.children] and ov != c:
        try:
            sc.collection.children.unlink(c)
        except Exception:
            pass
    tgt = ov or c
    arm = next(o for o in tgt.all_objects if o.type == "ARMATURE")
    arm.location.x = x
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True)
print("combined", out, os.path.getsize(out), [l.filepath for l in bpy.data.libraries])
