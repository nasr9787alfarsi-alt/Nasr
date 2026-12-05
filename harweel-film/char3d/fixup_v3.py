"""Post-build pass on a final V3 .blend: smoother garment skinning, book attached to the hand, lens materials,
polygon budget for rigid/accessory meshes. Usage: python3 fixup_v3.py BLEND"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import rigkit as K, rig_v3 as R

path = sys.argv[1]
bpy.ops.wm.open_mainfile(filepath=path)
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
kind = arm["kind"]
for pb in arm.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
for k in R.FACE_KEYS:
    arm.pose.bones["Face"][k] = 0.0
bpy.context.view_layer.update()

# 0. eyeballs: the iris shader works in object space around the origin, so each eye's origin must sit at the
#    eyeball centre (head scaling baked the transform into the mesh and left the origin at the world origin)
from mathutils import Vector as V
for ob in bpy.data.objects:
    if ob.type == "MESH" and ob.name.endswith(("_Eye.L", "_Eye.R")):
        Mw = ob.matrix_world.copy()
        cos = [Mw @ v.co for v in ob.data.vertices]
        c = sum(cos, V()) / len(cos)
        if (Mw.translation - c).length > 1e-4:
            inv = Mw.inverted()
            ob.data.transform(__import__("mathutils").Matrix.Translation(-(inv @ c)))
            new = Mw.copy(); new.translation = Mw @ (inv @ c)
            ob.matrix_world = new
            print("eye origin centred", ob.name, tuple(round(x, 4) for x in c))
bpy.context.view_layer.update()

# 1. book follows the right hand
for nm in ("Teacher_Book", "Teacher_BookPages"):
    ob = bpy.data.objects.get(nm)
    if ob is not None and ob.parent is None:
        K.rigid(ob, arm, "Wrist.R")

# 2. lenses: clear (teacher) / dark tinted see-through sunglasses (engineer), no refraction darkening
for mn, col, alpha in (("T_GlassLens", (0.85, 0.88, 0.92), 0.035), ("E_GlassLens", (0.015, 0.017, 0.02), 0.86)):
    m = bpy.data.materials.get(mn)
    if m:
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Transmission Weight"].default_value = 0.0
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Alpha"].default_value = alpha
        b.inputs["Roughness"].default_value = 0.03
        b.inputs["Coat Weight"].default_value = 0.0 if mn.startswith("T_") else 0.15
        b.inputs["Specular IOR Level"].default_value = 0.35 if mn.startswith("T_") else 0.3
        b.inputs["Roughness"].default_value = 0.03 if mn.startswith("T_") else 0.12

# 3. polygon budget for non-deforming / accessory meshes (decimate before skinning data is used)
for ob in list(bpy.data.objects):
    if ob.type != "MESH" or ob.data.shape_keys:
        continue
    n = len(ob.data.polygons)
    cap = 60000 if any(t in ob.name for t in ("Coverall", "Jacket", "Head")) else 30000
    quads = all(len(p.vertices) == 4 for p in ob.data.polygons)     # retopologised meshes keep their quad layout
    if n > cap and not quads:
        m = ob.modifiers.new("dec", "DECIMATE"); m.ratio = cap / n
        while ob.modifiers.find("dec") > 0:
            with bpy.context.temp_override(object=ob):
                bpy.ops.object.modifier_move_up(modifier="dec")
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier="dec")
        print("decimated", ob.name, n, "->", len(ob.data.polygons))

# 4. smoother garment weights (wider, Laplacian-smoothed transitions at shoulders, armpits, hips)
for nm in ("Teacher_Jacket", "Teacher_Shirt", "Teacher_Trousers", "Teacher_ShirtCuffs", "Engineer_Coverall",
           "Engineer_ReflectiveStrips"):
    ob = bpy.data.objects.get(nm)
    if ob is None:
        continue
    for m in [m for m in ob.modifiers if m.type == "ARMATURE"]:
        ob.modifiers.remove(m)
    ob.vertex_groups.clear()
    Mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = Mw
    R.skin(ob, arm, R.DEFORM_BODY, power=4.0, top=3, smooth=20, masks=R.limb_masks(arm))
    print("reskinned", nm)
# 5. decals take their weights from the nearest coverall vertex, so they ride exactly on the fabric
import numpy as np
from scipy.spatial import cKDTree
cov = bpy.data.objects.get("Engineer_Coverall")
if cov is not None:
    cco = np.array([cov.matrix_world @ v.co for v in cov.data.vertices])
    tree = cKDTree(cco)
    gnames = [g.name for g in cov.vertex_groups]
    W = np.zeros((len(cco), len(gnames)))
    for v in cov.data.vertices:
        for g in v.groups:
            W[v.index, g.group] = g.weight
    for nm in ("Engineer_ChestEmblem", "Engineer_OmanFlag"):
        ob = bpy.data.objects.get(nm)
        if ob is None:
            continue
        for m in [m for m in ob.modifiers if m.type == "ARMATURE"]:
            ob.modifiers.remove(m)
        ob.vertex_groups.clear()
        Mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = Mw
        dco = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
        dist, idx = tree.query(dco, k=4)
        wts = 1.0 / (dist + 1e-6); wts /= wts.sum(1, keepdims=True)
        Wd = (W[idx] * wts[:, :, None]).sum(1)
        for j, gn in enumerate(gnames):
            col = Wd[:, j]
            if col.max() < 0.002:
                continue
            g = ob.vertex_groups.new(name=gn)
            for i in np.nonzero(col > 0.002)[0]:
                g.add([int(i)], float(col[i]), "REPLACE")
        K.skin_to(ob, arm)
        print("decal weights from coverall", nm)
# 6. brand-accurate decals: the supplied PDO emblem / Oman flag images are displayed at their own colours
#    (emission, strength 1) with a 15% share of lit shading, so studio light does not wash them out
mix_lit = 0.15
for nm in ("Engineer_ChestEmblem_Mat", "Engineer_HelmetEmblem_Mat", "Engineer_OmanFlag_Mat"):
    m = bpy.data.materials.get(nm)
    if m is None:
        continue
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b = nt.nodes["Principled BSDF"]
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    for n in [n for n in nt.nodes if n.name.startswith("brand_")]:
        nt.nodes.remove(n)
    b.inputs["Specular IOR Level"].default_value = 0.1
    b.inputs["Roughness"].default_value = 0.85
    em = nt.nodes.new("ShaderNodeEmission"); em.name = "brand_em"
    nt.links.new(tex.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "brand_mix"
    mx.inputs[0].default_value = mix_lit
    nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
    # keep the alpha cut-out (if any) by mixing with transparency driven by alpha
    if tex.outputs["Alpha"].is_linked or b.inputs["Alpha"].is_linked:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.name = "brand_tr"
        ma = nt.nodes.new("ShaderNodeMixShader"); ma.name = "brand_alpha"
        nt.links.new(tex.outputs["Alpha"], ma.inputs[0]); nt.links.new(tr.outputs[0], ma.inputs[1]); nt.links.new(mx.outputs[0], ma.inputs[2])
        nt.links.new(ma.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    print("brand material", nm, "lit share", mix_lit)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
print("fixed", path)
