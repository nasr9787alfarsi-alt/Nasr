"""Load the user's approved GLB characters (unchanged geometry/colours), upright in Blender.

The supplied files were written Z-up into glTF (which is Y-up), so Blender's importer lays them
on their back. We apply the exact inverse axis rotation (-90 deg about X); nothing else changes.
"""
import math
import bpy
from mathutils import Matrix, Vector

FIX = Matrix.Rotation(math.radians(-90), 4, "X")


def load(path, coll=None):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    for o in meshes:
        M = FIX @ o.matrix_world
        o.parent = None
        o.data.transform(M)          # bake into the mesh data
        o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o.type != "MESH":
            bpy.data.objects.remove(o)
    if coll is not None:
        for o in meshes:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
    return meshes


def bbox(objs):
    mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in objs:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co
            mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
    return mn, mx
