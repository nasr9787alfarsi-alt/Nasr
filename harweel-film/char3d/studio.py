"""Render setup shared by sheets and tests (Cycles CPU; Eevee is unavailable headless here)."""
import math
import bpy
from mathutils import Vector


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for m in ("io_scene_fbx", "io_scene_gltf2"):
        try:
            import addon_utils
            addon_utils.enable(m, default_set=True)
        except Exception:
            pass


def render_settings(w=720, h=1280, samples=24, fps=30):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.cycles.max_bounces = 6
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.fps = fps
    try:
        sc.view_settings.view_transform = "Khronos PBR Neutral"
    except TypeError:
        sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.file_format = "PNG"
    return sc


def studio(coll=None, floor=True, bg=(0.42, 0.45, 0.50), warm=True):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("World"); sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*bg, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.25
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=1)
        fl = bpy.context.object; fl.name = "Cyc"
        # curved cyclorama
        import bmesh
        me = fl.data
        bm = bmesh.new()
        verts = []
        for j in range(24):
            a = j / 23
            if a < 0.5:
                y, z = -4 + 8 * a * 1.4, 0.0
            else:
                t = (a - 0.5) / 0.5
                y = 1.6 + math.sin(t * math.pi / 2) * 1.2
                z = (1 - math.cos(t * math.pi / 2)) * 1.2 + t * t * 3
            verts.append((y, z))
        rows = []
        for x in (-6, 6):
            rows.append([bm.verts.new((x, y, z)) for y, z in verts])
        for j in range(len(verts) - 1):
            bm.faces.new((rows[0][j], rows[1][j], rows[1][j + 1], rows[0][j + 1]))
        bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        m = bpy.data.materials.new("Cyc"); m.use_nodes = True
        m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*bg, 1)
        m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
        me.materials.append(m)
    key = bpy.data.lights.new("Key", "AREA"); key.energy = 520; key.size = 2.5
    key.color = (1.0, 0.93, 0.85) if warm else (1, 1, 1)
    k = bpy.data.objects.new("Key", key); sc.collection.objects.link(k)
    k.location = (-2.6, -3.2, 3.6); aim(k, (0, 0, 1.2))
    fill = bpy.data.lights.new("Fill", "AREA"); fill.energy = 120; fill.size = 4; fill.color = (0.85, 0.9, 1.0)
    f = bpy.data.objects.new("Fill", fill); sc.collection.objects.link(f)
    f.location = (3.2, -2.6, 1.8); aim(f, (0, 0, 1.1))
    rim = bpy.data.lights.new("Rim", "AREA"); rim.energy = 500; rim.size = 1.5; rim.color = (1.0, 0.95, 0.88)
    r = bpy.data.objects.new("Rim", rim); sc.collection.objects.link(r)
    r.location = (1.5, 3.0, 3.0); aim(r, (0, 0, 1.4))


def aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(loc, target, lens=50, name="Cam"):
    cd = bpy.data.cameras.new(name); cd.lens = lens
    cam = bpy.data.objects.new(name, cd); bpy.context.scene.collection.objects.link(cam)
    cam.location = loc; aim(cam, target)
    bpy.context.scene.camera = cam
    return cam
