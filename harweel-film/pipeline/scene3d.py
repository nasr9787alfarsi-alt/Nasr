"""Blender (bpy) 3D sets and shots for the Harweel film.

Usage: python3 scene3d.py OUTDIR SHOT [--test] [--frames a:b]
Shots: aerial dive reveal geo meet drive finale h2s inject rhip
Each shot renders PNG frames (15 fps for moving shots) into OUTDIR/SHOT/
and writes OUTDIR/SHOT/proj.json with screen-space positions of named points.
"""
import json, math, os, random, sys
import bpy
from mathutils import Vector, Euler
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT, SHOT = args[0], args[1]
TEST = "--test" in args
FR = None
if "--frames" in args:
    a, b = args[args.index("--frames") + 1].split(":")
    FR = (int(a), int(b))
RIG = os.environ.get("RIG_OUT", "")
RES = (720, 1280)

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 8 if TEST else 12
sc.cycles.use_adaptive_sampling = True
sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = RES
sc.render.resolution_percentage = 50 if TEST else 100
sc.render.fps = 15
sc.render.image_settings.file_format = "PNG"
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass


# ------------------------------------------------------------------ helpers
def mat(name, color, rough=0.6, metal=0.0, emit=None, emit_s=0.0, noise=0.0, noise_scale=8.0, bump=0.0,
        color2=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = emit_s
    if noise > 0 or bump > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = noise_scale
        nz.inputs["Detail"].default_value = 8
        nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
        if noise > 0:
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            c2 = color2 or tuple(max(0, c * (1 - noise)) for c in color)
            mix.inputs[6].default_value = (*color, 1)
            mix.inputs[7].default_value = (*c2, 1)
            nt.links.new(nz.outputs["Fac"], mix.inputs[0])
            nt.links.new(mix.outputs[2], p.inputs["Base Color"])
        if bump > 0:
            bp = nt.nodes.new("ShaderNodeBump")
            bp.inputs["Strength"].default_value = bump
            nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
            nt.links.new(bp.outputs["Normal"], p.inputs["Normal"])
    return m


def obj_add(o, m=None, coll=None):
    if m:
        o.data.materials.clear()
        o.data.materials.append(m)
    return o


def box(name, loc, size, m, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("bv", "BEVEL"); b.width = bevel; b.segments = 2
    return obj_add(o, m)


def cyl(name, loc, r, h, m, rot=(0, 0, 0), verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth()
    return obj_add(o, m)


def sphere(name, loc, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=24, ring_count=12)
    o = bpy.context.object; o.name = name
    bpy.ops.object.shade_smooth()
    return obj_add(o, m)


def cam(name, lens=28):
    c = bpy.data.cameras.new(name)
    c.lens = lens
    c.clip_start = 0.05
    c.clip_end = 6000
    o = bpy.data.objects.new(name, c)
    sc.collection.objects.link(o)
    sc.camera = o
    return o


def look_at(o, target):
    d = Vector(target) - o.location
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def key_cam(o, keys):
    """keys: list of (frame, location, target, lens)"""
    for f, loc, tgt, lens in keys:
        o.location = loc
        look_at(o, tgt)
        o.data.lens = lens
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        o.data.keyframe_insert("lens", frame=f)
    smooth_keys(o); smooth_keys(o.data)


def smooth_keys(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return
    try:
        fcs = ad.action.fcurves
    except AttributeError:  # Blender 4.4+/5 layered actions
        fcs = [fc for l in ad.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.easing = "AUTO"
            kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"


def world_sky(sun_el=18, sun_rot=200, strength=1.0, dark=False):
    w = bpy.data.worlds.new("W"); sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    if dark:
        grad = nt.nodes.new("ShaderNodeTexGradient")
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0, math.radians(-90), 0)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = (0.006, 0.012, 0.025, 1)
        ramp.color_ramp.elements[1].color = (0.03, 0.06, 0.1, 1)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], grad.inputs["Vector"])
        nt.links.new(grad.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
        bg.inputs["Strength"].default_value = 1.0
        return
    sky = nt.nodes.new("ShaderNodeTexSky")
    ok = False
    for t in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA", "HOSEK_WILKIE", "PREETHAM"):
        try:
            sky.sky_type = t; ok = True; print("SKY", t); break
        except Exception:
            continue
    for attr, val in (("sun_elevation", math.radians(sun_el)), ("sun_rotation", math.radians(sun_rot)),
                      ("altitude", 300), ("air_density", 1.2), ("dust_density", 2.5)):
        try:
            setattr(sky, attr, val)
        except Exception:
            pass
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength


def sun(el=18, rot=200, strength=4.0, color=(1, 0.86, 0.68), angle=1.5):
    l = bpy.data.lights.new("Sun", "SUN")
    l.energy = strength; l.color = color; l.angle = math.radians(angle)
    o = bpy.data.objects.new("Sun", l); sc.collection.objects.link(o)
    o.rotation_euler = Euler((math.radians(90 - el), 0, math.radians(rot + 180)))
    return o


def area(loc, target, energy, size=5, color=(1, 1, 1)):
    l = bpy.data.lights.new("A", "AREA"); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new("A", l); sc.collection.objects.link(o)
    o.location = loc; look_at(o, target)
    return o


def displaced_grid(name, size, subdiv, strength, nscale, m, loc=(0, 0, 0), tex="CLOUDS", depth=3, flat=None):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=subdiv, y_subdivisions=subdiv, size=size, location=loc)
    o = bpy.context.object; o.name = name
    t = bpy.data.textures.new(name + "_t", type=tex)
    try:
        t.noise_scale = nscale; t.noise_depth = depth
    except Exception:
        pass
    d = o.modifiers.new("disp", "DISPLACE"); d.texture = t; d.strength = strength; d.texture_coords = "GLOBAL"
    if flat:
        vg = o.vertex_groups.new(name="w")
        fx, fy, ramp = flat
        for v in o.data.vertices:
            p = o.matrix_world @ v.co
            dd = max(abs(p.x + 40) - fx, abs(p.y + 60) - fy, 0)
            vg.add([v.index], min(1.0, dd / ramp), "REPLACE")
        d.vertex_group = "w"
    bpy.ops.object.shade_smooth()
    return obj_add(o, m)


# ------------------------------------------------------------------ materials
M = {}
def mats():
    M["sand"] = mat("sand", (0.62, 0.42, 0.24), 0.9, noise=0.25, noise_scale=0.08, bump=0.08,
                    color2=(0.72, 0.52, 0.32))
    M["mount"] = mat("mount", (0.30, 0.20, 0.13), 0.9, noise=0.4, noise_scale=0.02, bump=0.3)
    M["gravel"] = mat("gravel", (0.55, 0.50, 0.44), 0.95, noise=0.2, noise_scale=3, bump=0.1)
    M["asphalt"] = mat("asphalt", (0.07, 0.07, 0.075), 0.8)
    M["white"] = mat("white", (0.85, 0.85, 0.83), 0.35)
    M["steel"] = mat("steel", (0.55, 0.57, 0.6), 0.3, 0.8)
    M["pipe"] = mat("pipe", (0.75, 0.72, 0.62), 0.4, 0.3)
    M["yellow"] = mat("yellow", (0.9, 0.62, 0.05), 0.4)
    M["red"] = mat("red", (0.7, 0.05, 0.04), 0.4)
    M["green"] = mat("green", (0.1, 0.35, 0.2), 0.5)
    M["blue"] = mat("blue", (0.05, 0.16, 0.42), 0.4)
    M["dark"] = mat("dark", (0.02, 0.02, 0.025), 0.5)
    M["glass"] = mat("glass", (0.02, 0.04, 0.06), 0.05, 0.6)
    M["rubber"] = mat("rubber", (0.015, 0.015, 0.015), 0.7)
    M["flame"] = mat("flame", (1, 0.5, 0.1), 0.5, emit=(1, 0.45, 0.08), emit_s=40)
    M["beacon"] = mat("beacon", (1, 0.45, 0.0), 0.3, emit=(1, 0.4, 0.0), emit_s=6)
    M["orange"] = mat("orange", (0.95, 0.35, 0.02), 0.5)
    # geology
    M["g_sand"] = mat("g_sand", (0.78, 0.56, 0.32), 0.9, noise=0.2, noise_scale=6, bump=0.15)
    M["g_rock1"] = mat("g_rock1", (0.55, 0.40, 0.26), 0.9, noise=0.3, noise_scale=5, bump=0.2)
    M["g_rock2"] = mat("g_rock2", (0.42, 0.33, 0.25), 0.9, noise=0.3, noise_scale=5, bump=0.2)
    M["g_rock3"] = mat("g_rock3", (0.33, 0.30, 0.28), 0.9, noise=0.3, noise_scale=5, bump=0.2)
    M["g_salt"] = mat("g_salt", (0.86, 0.84, 0.86), 0.45, noise=0.12, noise_scale=3, bump=0.1,
                      color2=(0.80, 0.74, 0.78))
    M["g_oil"] = mat("g_oil", (0.10, 0.055, 0.02), 0.35, noise=0.5, noise_scale=14, bump=0.35,
                     color2=(0.28, 0.16, 0.06))
    M["g_src"] = mat("g_src", (0.06, 0.06, 0.065), 0.8, noise=0.3, noise_scale=7, bump=0.2)
    M["g_res"] = mat("g_res", (0.45, 0.33, 0.20), 0.6, noise=0.45, noise_scale=16, bump=0.3,
                     color2=(0.16, 0.09, 0.03))
    if RIG and os.path.exists(f"{RIG}/pdo_logo.png"):
        m = bpy.data.materials.new("decal"); m.use_nodes = True
        nt = m.node_tree; p = nt.nodes["Principled BSDF"]
        im = nt.nodes.new("ShaderNodeTexImage"); im.image = bpy.data.images.load(f"{RIG}/pdo_logo.png")
        nt.links.new(im.outputs["Color"], p.inputs["Base Color"])
        nt.links.new(im.outputs["Alpha"], p.inputs["Alpha"])
        p.inputs["Roughness"].default_value = 0.4
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
        M["decal"] = m


# ------------------------------------------------------------------ builders
def build_desert(extent=5000, with_mountains=True):
    displaced_grid("dunes", extent, 500, 22, 110, M["sand"], tex="CLOUDS", depth=2, flat=(420, 380, 250))
    # finer ripples
    o = displaced_grid("dunes2", extent, 2, 0, 1, M["sand"], loc=(0, 0, -50))
    o.hide_render = True
    bpy.ops.mesh.primitive_plane_add(size=60000, location=(0, 0, -6)); obj_add(bpy.context.object, M["sand"])
    if with_mountains:
        for i, (x, y, s) in enumerate([(-900, 2300, 1.0), (300, 2600, 1.3), (1500, 2200, 1.0), (2400, 1200, 1.1),
                                       (-2000, 1700, 0.9)]):
            displaced_grid(f"mtn{i}", 1500 * s, 160, 520 * s, 260, M["mount"], loc=(x, y, -120), depth=5)


def tank(loc, r, h, m=None):
    cyl("tank", (loc[0], loc[1], loc[2] + h / 2), r, h, m or M["white"], verts=40)
    cyl("roof", (loc[0], loc[1], loc[2] + h + 0.15), r * 1.01, 0.3, M["steel"], verts=40)


def process_unit(loc, w, d, h):
    x, y, z = loc
    box("pu_base", (x, y, z + 0.2), (w, d, 0.4), M["gravel"])
    for i in range(3):
        for j in range(2):
            cyl("col", (x - w / 3 + i * w / 3, y - d / 4 + j * d / 2, z + h / 2), 0.6, h, M["pipe"])
    box("rack", (x, y, z + h * 0.55), (w, 0.8, 0.25), M["steel"])
    for k in range(4):
        cyl("pp", (x, y - 0.3 + k * 0.2, z + h * 0.62), 0.12, w, M["pipe"], rot=(0, math.pi / 2, 0), verts=12)
    for i in range(4):
        box("post", (x - w / 2 + i * w / 3, y, z + h * 0.28), (0.25, 0.25, h * 0.55), M["steel"])


def shed(loc, w, d, h, m=None):
    x, y, z = loc
    box("shed", (x, y, z + h / 2), (w, d, h), m or M["white"], bevel=0.05)
    rh = d * 0.18; o = 0.4
    vs = [(-w/2-o, -d/2-o, 0), (w/2+o, -d/2-o, 0), (w/2+o, d/2+o, 0), (-w/2-o, d/2+o, 0), (-w/2-o, 0, rh), (w/2+o, 0, rh)]
    fs = [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (0, 3, 2, 1)]
    me = bpy.data.meshes.new("roof"); me.from_pydata(vs, [], fs); me.update()
    r = bpy.data.objects.new("roof", me); sc.collection.objects.link(r); r.location = (x, y, z + h)
    obj_add(r, M["steel"])


def wellhead(loc, m_valve=None):
    x, y, z = loc
    box("pad", (x, y, z + 0.05), (6, 6, 0.1), M["gravel"])
    cyl("wh1", (x, y, z + 0.6), 0.28, 1.2, M["steel"])
    cyl("wh2", (x, y, z + 1.5), 0.18, 0.8, M["green"])
    cyl("wv", (x, y, z + 1.1), 0.12, 1.1, m_valve or M["red"], rot=(0, math.pi / 2, 0), verts=12)
    cyl("wf", (x + 1.4, y, z + 0.7), 0.1, 2.0, M["pipe"], rot=(0, math.pi / 2, 0), verts=10)


def flare(loc, h=26):
    x, y, z = loc
    cyl("flare", (x, y, z + h / 2), 0.35, h, M["steel"], verts=12)
    for k in range(3):
        a = k * 2 * math.pi / 3
        cyl("guy", (x + 3 * math.cos(a), y + 3 * math.sin(a), z + h / 2), 0.03, h * 1.03, M["dark"],
            rot=(math.sin(a) * 0.12, -math.cos(a) * 0.12, 0), verts=6)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.9, radius2=0.05, depth=4, location=(x, y, z + h + 2))
    f = bpy.context.object; obj_add(f, M["flame"])
    pl = bpy.data.lights.new("fl", "POINT"); pl.energy = 4000; pl.color = (1, 0.5, 0.15)
    po = bpy.data.objects.new("fl", pl); sc.collection.objects.link(po); po.location = (x, y, z + h + 2)


def facility(origin=(0, 0, 0), scale=1.0, wells=True):
    ox, oy, oz = origin
    s = scale
    box("site", (ox, oy, oz + 0.05), (150 * s, 110 * s, 0.1), M["gravel"])
    # big white process halls (as seen at the Rabab Harweel facility)
    for i in range(3):
        shed((ox - 40 * s + i * 22 * s, oy + 30 * s, oz), 18 * s, 34 * s, 9 * s)
    # process trains
    for i in range(4):
        process_unit((ox - 45 * s + i * 20 * s, oy - 5 * s, oz), 14 * s, 9 * s, 10 * s)
    # tanks
    for i in range(3):
        tank((ox + 35 * s + i * 14 * s, oy + 25 * s, oz), 5.5 * s, 9 * s)
    for i in range(2):
        tank((ox + 42 * s + i * 14 * s, oy + 5 * s, oz), 4 * s, 7 * s)
    # spheres (gas storage)
    for i in range(2):
        sphere("sph", (ox + 40 * s + i * 12 * s, oy - 20 * s, oz + 6 * s), 5 * s, M["white"])
    # main pipe rack
    box("mainrack", (ox, oy - 22 * s, oz + 5 * s), (130 * s, 3 * s, 0.4 * s), M["steel"])
    for k in range(5):
        cyl("mp", (ox, oy - 23 * s + k * 0.55 * s, oz + 5.6 * s), 0.25 * s, 130 * s, M["pipe"],
            rot=(0, math.pi / 2, 0), verts=12)
    for i in range(14):
        box("rp", (ox - 63 * s + i * 9.7 * s, oy - 22 * s, oz + 2.5 * s), (0.4 * s, 3 * s, 5 * s), M["steel"])
    # control buildings
    for i in range(3):
        box("bld", (ox - 60 * s + i * 9 * s, oy - 42 * s, oz + 2 * s), (7 * s, 5 * s, 4 * s), M["white"], bevel=0.1)
    flare((ox + 70 * s, oy + 45 * s, oz), 30 * s)
    # export pipelines leaving the site (towards the coast)
    for k in range(2):
        cyl("export", (ox - 40 * s - 400, oy - 55 * s - 120 - k * 2.5, oz + 0.5), 0.6, 800, M["pipe"],
            rot=(0, math.pi / 2, math.radians(14)), verts=12)
    if wells:
        random.seed(3)
        for i in range(10):
            a = random.uniform(0, 2 * math.pi); r = random.uniform(110, 260) * s
            wellhead((ox + r * math.cos(a), oy + r * math.sin(a), oz))


def pickup(name="truck"):
    """Stylised white company double-cab pickup with roof beacon and whip flag."""
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
    parts = []
    def add(o):
        o.parent = root; parts.append(o); return o
    W = mat("truckwhite", (0.9, 0.9, 0.9), 0.25)
    add(box("chassis", (0, 0, 0.75), (5.4, 1.9, 0.7), W, bevel=0.08))
    add(box("hood", (1.75, 0, 1.18), (1.9, 1.86, 0.25), W, bevel=0.1))
    add(box("cab", (0.0, 0, 1.55), (2.4, 1.84, 1.0), W, bevel=0.12))
    add(box("wshield", (1.2, 0, 1.6), (0.12, 1.6, 0.75), M["glass"], rot=(0, math.radians(-28), 0)))
    for sgn in (-1, 1):
        add(box("winS", (0.0, sgn * 0.93, 1.65), (2.1, 0.03, 0.55), M["glass"]))
        add(box("bedwall", (-1.95, sgn * 0.9, 1.35), (1.7, 0.1, 0.5), W))
        if "decal" in M:
            # complete official logo at its original aspect ratio (478 x 76)
            bpy.ops.mesh.primitive_plane_add(size=1, location=(0.25, sgn * 0.962, 0.92),
                                             rotation=(math.pi / 2, 0, 0 if sgn < 0 else math.pi))
            d = bpy.context.object; d.scale = (1.6, 1.6 * 76 / 478, 1); obj_add(d, M["decal"]); add(d)
    add(box("tail", (-2.78, 0, 1.3), (0.1, 1.9, 0.5), W))
    add(box("grille", (2.72, 0, 1.0), (0.08, 1.6, 0.45), M["dark"]))
    add(box("bumper", (2.75, 0, 0.6), (0.15, 1.95, 0.22), M["steel"]))
    add(box("beacon", (0.0, 0, 2.1), (0.3, 1.2, 0.12), M["beacon"]))
    add(cyl("whip", (-2.6, -0.8, 3.2), 0.02, 4.0, M["white"], verts=6))
    add(box("flag", (-2.85, -0.8, 5.0), (0.5, 0.02, 0.32), M["orange"]))
    for x in (1.7, -1.75):
        for sgn in (-1, 1):
            add(cyl("wheel", (x, sgn * 0.88, 0.45), 0.45, 0.35, M["rubber"], rot=(math.pi / 2, 0, 0)))
            add(cyl("hub", (x, sgn * 1.06, 0.45), 0.2, 0.03, M["steel"], rot=(math.pi / 2, 0, 0), verts=12))
    return root


def geology_block(cx=0, cy=0, W=12.0, D=7.0, top_city=True):
    """Layered cut-away block (Z up, top at z=0). Units: 1 = ~0.65 km of depth."""
    L = []
    def layer(name, z0, z1, m, inset=0.0):
        o = box(name, (cx, cy, (z0 + z1) / 2), (W - inset, D - inset, abs(z1 - z0)), m)
        L.append(o); return o
    # top surface: slightly undulating sand
    layer("sand", 0.0, -0.45, M["g_sand"])
    layer("rockA", -0.45, -1.5, M["g_rock1"])
    layer("rockB", -1.5, -2.6, M["g_rock2"])
    layer("rockC", -2.6, -3.6, M["g_rock3"])
    salt = layer("salt", -3.6, -7.4, M["g_salt"])
    layer("src", -7.4, -9.0, M["g_src"])
    # oil-bearing carbonate "stringers" encased in salt: slightly tilted slabs, flush with cut faces
    stringers = []
    for i, (z, th, tilt) in enumerate([(-4.65, 0.55, 2.5), (-6.1, 0.5, -2.0)]):
        o = box(f"stringer{i}", (cx, cy, z), (W + 0.02, D + 0.02, th), M["g_res"], rot=(0, math.radians(tilt), 0))
        # clip into the block: boolean intersect with a slightly larger salt-shaped box
        stringers.append(o)
    clip = box("clip", (cx, cy, -5.5), (W + 0.03, D + 0.03, 3.8), M["g_salt"])
    for o in stringers:
        b = o.modifiers.new("cl", "BOOLEAN"); b.operation = "INTERSECT"; b.object = clip
    clip.hide_render = True; clip.hide_viewport = True
    if top_city:
        random.seed(5)
        for i in range(5):
            tank((cx - 3 + i * 0.6, cy + 2.2, 0), 0.22, 0.4)
        for i in range(3):
            box("mini", (cx - 4 + i * 0.9, cy - 1.8, 0.2), (0.6, 0.4, 0.4), M["white"])
        for i in range(8):
            x = cx + random.uniform(-5.3, 5.3); y = cy + random.uniform(-3, 3)
            cyl("miniwh", (x, y, 0.12), 0.05, 0.24, M["green"], verts=8)
    return L, stringers


# ------------------------------------------------------------------ projection export
PROJ = {}
def track(name, co):
    PROJ[name] = Vector(co)


NOUT = {"geo": 160, "reveal": 80, "aerial": 70, "dive": 56, "meet": 40, "drive": 80, "rhip": 40, "finale": 110}


def positions(f0, f1):
    n = NOUT.get(SHOT, f1 - f0 + 1)
    if n <= 1 or f1 == f0:
        return [float(f0)]
    return [f0 + (f1 - f0) * i / (n - 1) for i in range(n)]


def setf(x):
    sc.frame_set(int(math.floor(x)), subframe=x - math.floor(x))


def export_proj(c, pos, d):
    data = {}
    for i, x in enumerate(pos, 1):
        setf(x)
        data[i] = {k: list(world_to_camera_view(sc, c, v))[:3] for k, v in PROJ.items()}
    json.dump(data, open(f"{d}/proj.json", "w"))


def render(c, f0, f1):
    d = f"{OUT}/{SHOT}"
    os.makedirs(d, exist_ok=True)
    sc.frame_start, sc.frame_end = f0, f1
    pos = positions(f0, f1)
    export_proj(c, pos, d)
    for i, x in enumerate(pos, 1):
        if FR and not (FR[0] <= i <= FR[1]):
            continue
        p = f"{d}/{i:04d}.png"
        if os.path.exists(p) and not TEST:
            continue
        setf(x)
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        print("FRAME", SHOT, i, flush=True)


def still(c, frame=1, res=None):
    if res:
        sc.render.resolution_x, sc.render.resolution_y = res
    render(c, frame, frame)


# ------------------------------------------------------------------ shots
mats()

if SHOT in ("aerial", "dive", "meet", "drive", "finale", "h2s", "rhip"):
    golden = SHOT in ("finale",)
    el = 9 if golden else 24
    world_sky(sun_el=el, sun_rot=235, strength=float(os.environ.get("SKY_S", "0.05")))
    sun(el=el, rot=235, strength=float(os.environ.get("SUN_S", "2.0")) * (0.8 if golden else 1),
        color=(1, 0.80, 0.58) if golden else (1, 0.9, 0.78))
    build_desert()
    facility((0, 0, 0.0), 1.5)
    # field roads
    box("road", (-300, -125, 0.15), (900, 7, 0.1), M["asphalt"])
    box("road2", (90, -300, 0.15), (7, 500, 0.1), M["asphalt"])
    # level the ground around the site so the facility sits on it
    box("pad_area", (-40, -60, -0.3), (600, 420, 1.0), M["sand"])
    box("road3", (-100, -170, 0.15), (600, 6, 0.1), M["asphalt"])

    if SHOT == "aerial":
        c = cam("C", 24)
        key_cam(c, [(1, (-700, -760, 160), (-60, 60, 0), 24), (90, (-330, -400, 85), (0, 0, 8), 26)])
        track("field", (0, 0, 10))
        render(c, 1, 90)
    elif SHOT == "dive":
        c = cam("C", 28)
        key_cam(c, [(1, (-330, -400, 85), (0, 0, 8), 26), (40, (-250, -300, 45), (-160, -180, 0), 30),
                    (72, (-175, -205, 5), (-165, -190, -10), 34)])
        render(c, 1, 72)
    elif SHOT == "meet":
        c = cam("C", 30)
        c.location = (-60, -194, 1.7); look_at(c, (-40, 100, 9))
        tr = pickup()
        tr.location = (-90, -170, 0.2); tr.keyframe_insert("location", frame=1)
        tr.location = (-56, -170, 0.2); tr.keyframe_insert("location", frame=34)
        smooth_keys(tr)
        track("truck_door", (-55.5, -171.0, 1.0))
        render(c, 1, 40)
    elif SHOT == "drive":
        c = cam("C", 30)
        tr = pickup()
        for f, x in ((1, -300), (105, -170)):
            tr.location = (x, -125, 0.2); tr.keyframe_insert("location", frame=f)
        smooth_keys(tr)
        key_cam(c, [(1, (-318, -146, 5), (-295, -125, 1.5), 30), (105, (-175, -170, 16), (-60, -30, 8), 26)])
        render(c, 1, 105)
    elif SHOT == "h2s":
        c = cam("C", 35)
        c.location = (-95, -62, 20); look_at(c, (-45, -8, 9))
        still(c)
    elif SHOT == "rhip":
        c = cam("C", 26)
        key_cam(c, [(1, (-230, -290, 140), (0, 10, 0), 26), (60, (-170, -230, 105), (0, 10, 0), 28)])
        render(c, 1, 60)
    elif SHOT == "finale":
        c = cam("C", 30)
        key_cam(c, [(1, (-190, -290, 30), (0, 0, 10), 32), (100, (-170, -265, 36), (0, 0, 10), 33),
                    (150, (-480, -620, 280), (0, 0, 0), 24)])
        render(c, 1, 150)

elif SHOT in ("reveal", "geo", "inject"):
    world_sky(dark=True)
    area((8, -14, 10), (0, 0, -4), 2500, 10, (1, 0.95, 0.88))
    area((-14, -6, 4), (0, 0, -4), 900, 8, (0.7, 0.8, 1.0))
    area((0, 12, 8), (0, 0, -4), 800, 8, (1, 0.9, 0.8))
    L, S = geology_block()
    # labels anchored at front-face points (block front face is y = -3.5)
    for name, z in (("lbl_sand", -0.2), ("lbl_rock", -2.0), ("lbl_salt", -3.95), ("lbl_oil1", -4.65),
                    ("lbl_oil2", -6.1), ("lbl_src", -8.2)):
        track(name, (6.0, -3.5, z))
    track("depth_top", (-6.0, -3.5, 0)); track("depth_3km", (-6.0, -3.5, -4.4)); track("depth_5km", (-6.0, -3.5, -6.6))
    track("surface", (0, 0, 0))
    if SHOT == "reveal":
        c = cam("C", 30)
        key_cam(c, [(1, (1.0, -5.2, -4.7), (1.5, 0, -4.8), 26), (40, (4, -11, -3.5), (0, 0, -4.5), 30),
                    (105, (13, -19, 4), (0, 0, -4.2), 32)])
        render(c, 1, 105)
    elif SHOT == "geo":
        c = cam("C", 32)
        key_cam(c, [(1, (13, -19, 4), (0, 0, -4.2), 32), (90, (6, -21, 1), (0, 0, -4.6), 32),
                    (160, (-3, -17, -3), (0, 0, -6.5), 34), (240, (-11, -18, 2), (0, 0, -4.5), 32)])
        render(c, 1, 240)
    elif SHOT == "inject":
        # two wells into the upper stringer; injection (left) and production (right)
        FY = -3.52  # wells drawn on the cut face, as in a cutaway diagram
        tilt = math.tan(math.radians(2.5))
        for name, x, m in (("inj", -3.5, M["yellow"]), ("prod", 3.5, M["steel"])):
            zb = -4.65 - x * tilt
            cyl(name, (x, FY, zb / 2 + 0.3), 0.13, abs(zb) + 0.6, m, verts=16)
            cyl(name + "_top", (x, FY + 0.3, 0.55), 0.22, 1.1, M["green"] if name == "prod" else M["yellow"])
            box(name + "_pad", (x, FY + 0.3, 0.05), (1.2, 1.2, 0.1), M["gravel"])
            track(name + "_top", (x, FY, 1.0)); track(name + "_bot", (x, FY, zb))
        track("res_l", (-5.8, FY, -4.65 + 5.8 * tilt)); track("res_r", (5.8, FY, -4.65 - 5.8 * tilt))
        track("res_c", (0, FY, -4.65)); track("res_th", (0, FY, -4.65 + 0.27))
        c = cam("C", 30)
        c.location = (0.3, -19.5, -1.2); look_at(c, (0, -3.5, -3.8))
        still(c, 1, (1080, 1920))
