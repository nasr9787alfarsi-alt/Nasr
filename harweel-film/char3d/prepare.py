"""Technical preparation of the supplied, approved character meshes (no redesign).

1. Colour encoding fix: the GLB stores sRGB colour bytes as COLOR_0 (which glTF defines as linear),
   so Blender showed them washed out. Converting sRGB->linear reproduces the pack's own hex colours
   (olive #46582D, blue #174F91, ...).
2. Surface response per material family (cloth matte with sheen, skin with subsurface, helmet and
   lenses glossy). Colours are untouched.
3. Placeholder PDO badge spheres are replaced with decals cut directly from the official PDO logo
   file (emblem pixels only, no redraw), same position and size.
"""
import math
import bpy
from mathutils import Vector, Matrix

def s2l(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


CLOTH = ("Thigh", "Knee", "LowerLeg", "Shin", "Jacket", "Sleeve", "Elbow", "Lapel", "Pocket", "Flap",
         "Coverall", "Collar", "Waist", "Cargo")
SKIN = ("Head", "Ear", "Cheek", "Nose", "Neck", "Palm", "Finger", "Thumb", "BaldCrown", "Nostril")
HAIR = ("Beard", "Moustache", "Brow", "Hair")


def family(name):
    n = name.split("_", 1)[1] if "_" in name else name
    if "Glove" in n:
        return "glove"
    if "Reflect" in n:
        return "reflect"
    if any(k in n for k in ("Shoe", "Boot", "Sole", "Lace", "Tongue")):
        return "shoe"
    if any(k in n for k in HAIR):
        return "hair"
    if any(k in n for k in ("Helmet",)):
        return "helmet"
    if "DarkLens" in n:
        return "lens"
    if any(k in n for k in ("Frame", "Temple", "Bridge")):
        return "frame"
    if any(k in n for k in ("EyeWhite", "Iris", "Pupil", "EyeGlint")):
        return "eye"
    if any(k in n for k in SKIN):
        return "skin"
    if any(k in n for k in CLOTH):
        return "cloth"
    return "other"


def fix_object(o):
    me = o.data
    for ca in me.color_attributes:
        for d in ca.data:
            c = d.color
            d.color = (s2l(c[0]), s2l(c[1]), s2l(c[2]), c[3])
    fam = family(o.name)
    for i, m in enumerate(me.materials):
        if m is None:
            continue
        m = m.copy(); me.materials[i] = m
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Metallic"].default_value = 0.0
        if fam in ("cloth",):
            b.inputs["Roughness"].default_value = 0.78
            b.inputs["Sheen Weight"].default_value = 0.35
            b.inputs["Specular IOR Level"].default_value = 0.35
        elif fam == "skin":
            b.inputs["Roughness"].default_value = 0.48
            b.inputs["Subsurface Weight"].default_value = 0.12
            b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
            b.inputs["Subsurface Scale"].default_value = 0.01
        elif fam == "hair":
            b.inputs["Roughness"].default_value = 0.7
            b.inputs["Sheen Weight"].default_value = 0.4
        elif fam == "glove":
            b.inputs["Roughness"].default_value = 0.62
            b.inputs["Sheen Weight"].default_value = 0.2
        elif fam == "shoe":
            b.inputs["Roughness"].default_value = 0.3
            b.inputs["Coat Weight"].default_value = 0.3
        elif fam == "helmet":
            b.inputs["Roughness"].default_value = 0.25
            b.inputs["Coat Weight"].default_value = 0.5
        elif fam == "lens":
            b.inputs["Roughness"].default_value = 0.08
            b.inputs["Coat Weight"].default_value = 1.0
        elif fam == "reflect":
            b.inputs["Roughness"].default_value = 0.35
        elif fam == "eye":
            b.inputs["Roughness"].default_value = 0.12
            b.inputs["Coat Weight"].default_value = 0.6
        else:
            b.inputs["Roughness"].default_value = 0.5
    for p in me.polygons:
        p.use_smooth = True
    o["family"] = fam


def emblem_decal(name, center, radius, normal, png, coll):
    seg = 64
    verts = [(0, 0, 0)] + [(radius * math.cos(2 * math.pi * i / seg), 0, radius * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    faces = [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)]
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (0.5 + co.x / (2 * radius), 0.5 + co.z / (2 * radius))
    m = bpy.data.materials.new(name + "_Mat")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(png); tx.interpolation = "Cubic"; tx.extension = "CLIP"
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.45
    me.materials.append(m)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    q = Vector((0, -1, 0)).rotation_difference(Vector(normal).normalized())
    ob.matrix_world = Matrix.Translation(Vector(center)) @ q.to_matrix().to_4x4()
    me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4)
    ob["family"] = "emblem"
    return ob


def prepare(objs, emblem_png, coll):
    out = list(objs)
    for o in objs:
        fix_object(o)
    byname = {o.name: o for o in objs}
    # replace placeholder badges: helmet front and left chest (engineer)
    for prefix, nrm in (("Engineer_PDO_Badge", (0, -1, 0.1)), ("Engineer_Chest_PDO_Badge", (0, -1, 0))):
        base = byname.get(prefix + "_Base")
        if not base:
            continue
        vs = [base.matrix_world @ v.co for v in base.data.vertices]
        c = sum(vs, Vector()) / len(vs)
        r = (max(v.x for v in vs) - min(v.x for v in vs)) / 2
        front = min(v.y for v in vs)
        dec = emblem_decal(prefix.replace("_Badge", "_Emblem_Official"), (c.x, front - 0.0015, c.z), r, nrm, emblem_png, coll)
        out.append(dec)
        for suf in ("_Base", "_Green", "_Red"):
            o = byname.get(prefix + suf)
            if o:
                out.remove(o)
                bpy.data.objects.remove(o)
    return out
