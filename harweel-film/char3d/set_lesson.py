"""Clean industrial training room for the 'A Lesson Begins' test.

Demonstration area (table with a layered geology cut-away and a small wellhead model) sits at +X,
screen right of the teacher. No text or logos anywhere in the set.
"""
import math
import bpy
from mathutils import Vector as V
import rigkit as K
import studio

TABLE = V((1.85, 0.45, 0.0))
TABLE_TOP = 0.84
DEMO_FOCUS = V((1.85, 0.45, 1.0))


def box(name, c, half, mats, coll, levels=1, bevel=None):
    ob = K.rounded_box(name, half, coll, mats, levels=levels)
    ob.location = c
    return ob


def plain_box(name, c, half, m, coll):
    bpy.ops.mesh.primitive_cube_add(size=2, location=c)
    ob = bpy.context.object; ob.name = name; ob.scale = half
    bpy.ops.object.transform_apply(scale=True)
    bv = ob.modifiers.new("bev", "BEVEL"); bv.width = min(0.006, min(half) * 0.4); bv.segments = 2
    ob.data.materials.append(m)
    for c_ in ob.users_collection:
        c_.objects.unlink(ob)
    coll.objects.link(ob)
    return ob


def cyl(name, c, r, h, m, coll, axis="Z", verts=48):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=c)
    ob = bpy.context.object; ob.name = name
    if axis == "X":
        ob.rotation_euler = (0, math.pi / 2, 0)
    elif axis == "Y":
        ob.rotation_euler = (math.pi / 2, 0, 0)
    bv = ob.modifiers.new("bev", "BEVEL"); bv.width = min(0.004, r * 0.2, h * 0.2); bv.segments = 2
    ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    for c_ in ob.users_collection:
        c_.objects.unlink(ob)
    coll.objects.link(ob)
    return ob


def torus(name, c, R, r, m, coll, axis="Y"):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=c, major_segments=40, minor_segments=12)
    ob = bpy.context.object; ob.name = name
    if axis == "Y":
        ob.rotation_euler = (math.pi / 2, 0, 0)
    elif axis == "X":
        ob.rotation_euler = (0, math.pi / 2, 0)
    ob.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    for c_ in ob.users_collection:
        c_.objects.unlink(ob)
    coll.objects.link(ob)
    return ob


def concrete():
    m = bpy.data.materials.new("PolishedConcrete"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.6; n1.inputs["Detail"].default_value = 6
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 40; n2.inputs["Detail"].default_value = 3
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.30, 0.31, 0.32, 1); ramp.color_ramp.elements[1].color = (0.44, 0.45, 0.46, 1)
    nt.links.new(n1.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.16; rr.inputs["To Max"].default_value = 0.34
    nt.links.new(n2.outputs["Fac"], rr.inputs["Value"]); nt.links.new(rr.outputs["Result"], b.inputs["Roughness"])
    return m


def build(coll):
    sc = bpy.context.scene
    W = bpy.data.worlds.new("World"); sc.world = W; W.use_nodes = True
    W.node_tree.nodes["Background"].inputs["Color"].default_value = (0.55, 0.62, 0.72, 1)
    W.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.12

    floor_m = concrete()
    wall_m = K.mat("WallPaint", (0.46, 0.50, 0.54), rough=0.85)
    dado_m = K.mat("WallDado", (0.16, 0.22, 0.30), rough=0.7)
    yellow = K.mat("SafetyYellow", (0.85, 0.62, 0.04), rough=0.45)
    grey_pipe = K.mat("PipeGrey", (0.45, 0.47, 0.5), rough=0.35, metal=0.6)
    green_pipe = K.mat("PipeGreen", (0.12, 0.35, 0.22), rough=0.4)
    steel = K.mat("Steel", (0.62, 0.63, 0.65), rough=0.28, metal=1.0)
    dark_steel = K.mat("DarkSteel", (0.12, 0.13, 0.14), rough=0.45, metal=0.8)
    red = K.mat("ValveRed", (0.62, 0.05, 0.04), rough=0.35)
    wood = K.mat("TableTop", (0.30, 0.20, 0.12), rough=0.45, coat=0.3)
    frame_m = K.mat("WindowFrame", (0.2, 0.21, 0.23), rough=0.5, metal=0.5)
    glass = K.mat("WindowGlow", (0.8, 0.88, 1.0), rough=0.5, emit=((0.82, 0.9, 1.0), 1.6))
    board = K.mat("Whiteboard", (0.86, 0.87, 0.88), rough=0.25)

    # floor + walls
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    fl = bpy.context.object; fl.name = "Floor"; fl.data.materials.append(floor_m)
    for c_ in fl.users_collection:
        c_.objects.unlink(fl)
    coll.objects.link(fl)
    WY = 3.4
    plain_box("BackWall", (0, WY + 0.1, 2.5), (9, 0.1, 2.5), wall_m, coll)
    plain_box("Dado", (0, WY - 0.005, 0.5), (9, 0.012, 0.5), dado_m, coll)
    plain_box("SideWall", (-6.2, 0, 2.5), (0.1, 8, 2.5), wall_m, coll)
    plain_box("Skirting", (0, WY - 0.02, 0.06), (9, 0.02, 0.06), dark_steel, coll)

    # windows in back wall (emissive panes in frames)
    for i, x in enumerate((-3.6, -1.6, 0.4, 2.4, 4.4)):
        plain_box(f"WinPane{i}", (x, WY + 0.02, 2.15), (0.75, 0.01, 0.8), glass, coll)
        for dz in (-0.8, 0.0, 0.8):
            plain_box(f"WinH{i}_{dz}", (x, WY - 0.01, 2.15 + dz), (0.78, 0.03, 0.025), frame_m, coll)
        for dx in (-0.75, 0.0, 0.75):
            plain_box(f"WinV{i}_{dx}", (x + dx, WY - 0.01, 2.15), (0.025, 0.03, 0.82), frame_m, coll)

    # pipe runs along the back wall
    for z, r, m in ((3.25, 0.09, yellow), (3.5, 0.06, grey_pipe), (1.12, 0.05, green_pipe)):
        cyl(f"Pipe{z}", (0, WY - 0.2, z), r, 18, m, coll, axis="X")
        for x in range(-8, 9, 2):
            cyl(f"Flange{z}_{x}", (x + 0.3, WY - 0.2, z), r * 1.35, 0.04, m, coll, axis="X")
            plain_box(f"Bracket{z}_{x}", (x + 0.9, WY - 0.08, z), (0.025, 0.12, r * 1.2), dark_steel, coll)
    # vertical riser with a valve
    cyl("Riser", (3.4, WY - 0.2, 1.7), 0.07, 3.4, grey_pipe, coll)
    torus("RiserWheel", (3.4, WY - 0.38, 1.55), 0.12, 0.012, red, coll)
    cyl("RiserValve", (3.4, WY - 0.28, 1.55), 0.09, 0.16, red, coll, axis="Y")

    # blank whiteboard + yellow safety cabinet (left background)
    plain_box("Whiteboard", (-2.6, WY - 0.03, 1.55), (1.0, 0.015, 0.55), board, coll)
    plain_box("WhiteboardFrame", (-2.6, WY - 0.01, 1.55), (1.04, 0.012, 0.59), steel, coll)
    plain_box("Cabinet", (-4.8, WY - 0.35, 0.9), (0.5, 0.3, 0.9), yellow, coll)
    plain_box("CabinetSplit", (-4.8, WY - 0.645, 0.9), (0.004, 0.01, 0.86), dark_steel, coll)

    # floor walkway lines
    for y in (-1.9, 1.75):
        plain_box(f"Walkway{y}", (0, y, 0.002), (9, 0.05, 0.002), yellow, coll)

    # ---------------- demonstration table
    T = TABLE
    plain_box("TableTop", (T.x, T.y, TABLE_TOP - 0.025), (0.7, 0.4, 0.025), wood, coll)
    for dx in (-0.64, 0.64):
        for dy in (-0.34, 0.34):
            cyl(f"TableLeg{dx}{dy}", (T.x + dx, T.y + dy, (TABLE_TOP - 0.05) / 2), 0.025, TABLE_TOP - 0.05, steel, coll)
    plain_box("TableRail", (T.x, T.y + 0.34, 0.25), (0.64, 0.012, 0.012), steel, coll)

    # layered geology cut-away block
    layers = [(0.06, (0.33, 0.33, 0.34)), (0.05, (0.20, 0.13, 0.09)), (0.07, (0.92, 0.92, 0.90)),
              (0.05, (0.10, 0.07, 0.05)), (0.05, (0.90, 0.90, 0.88)), (0.06, (0.62, 0.46, 0.30)), (0.03, (0.86, 0.68, 0.42))]
    z = TABLE_TOP
    gx, gy = T.x - 0.25, T.y - 0.02
    for i, (h, col) in enumerate(layers):
        m = K.mat(f"Layer{i}", col, rough=0.75 if i != 3 else 0.3, coat=0.4 if i == 3 else 0.0)
        plain_box(f"GeoLayer{i}", (gx, gy, z + h / 2), (0.26, 0.19, h / 2), m, coll)
        z += h
    # tiny well bore through the block
    cyl("GeoWell", (gx + 0.12, gy - 0.05, TABLE_TOP + (z - TABLE_TOP) / 2 + 0.05), 0.008, z - TABLE_TOP + 0.1, steel, coll)

    # small wellhead ("christmas tree") model
    wx, wy = T.x + 0.35, T.y + 0.02
    zz = TABLE_TOP
    cyl("WH_Base", (wx, wy, zz + 0.015), 0.11, 0.03, dark_steel, coll)
    cyl("WH_Spool", (wx, wy, zz + 0.09), 0.045, 0.12, steel, coll)
    cyl("WH_Flange1", (wx, wy, zz + 0.155), 0.065, 0.018, steel, coll)
    cyl("WH_Master", (wx, wy, zz + 0.21), 0.05, 0.09, red, coll)
    torus("WH_Wheel1", (wx, wy - 0.075, zz + 0.21), 0.04, 0.006, dark_steel, coll)
    cyl("WH_Stem1", (wx, wy - 0.055, zz + 0.21), 0.007, 0.04, steel, coll, axis="Y")
    cyl("WH_Flange2", (wx, wy, zz + 0.265), 0.065, 0.018, steel, coll)
    cyl("WH_Cross", (wx, wy, zz + 0.31), 0.045, 0.07, steel, coll)
    cyl("WH_Wing", (wx + 0.1, wy, zz + 0.31), 0.026, 0.16, steel, coll, axis="X")
    cyl("WH_WingValve", (wx + 0.13, wy, zz + 0.31), 0.04, 0.05, red, coll)
    torus("WH_Wheel2", (wx + 0.13, wy, zz + 0.37), 0.035, 0.006, dark_steel, coll, axis="Z")
    cyl("WH_Swab", (wx, wy, zz + 0.38), 0.04, 0.07, red, coll)
    cyl("WH_Cap", (wx, wy, zz + 0.43), 0.05, 0.025, steel, coll)
    cyl("WH_Gauge", (wx - 0.03, wy - 0.03, zz + 0.48), 0.006, 0.06, steel, coll)
    g = cyl("WH_GaugeFace", (wx - 0.03, wy - 0.035, zz + 0.52), 0.025, 0.012, K.mat("GaugeFace", (0.9, 0.9, 0.86), rough=0.3), coll, axis="Y")

    # ---------------- lights
    def area(name, loc, target, energy, size, color, shape="RECTANGLE", sy=None):
        L = bpy.data.lights.new(name, "AREA"); L.energy = energy; L.size = size; L.color = color
        if sy:
            L.shape = shape; L.size_y = sy
        o = bpy.data.objects.new(name, L); coll.objects.link(o); o.location = loc; studio.aim(o, target)
        return o
    area("Key", (-2.2, -3.6, 3.6), (0, 0.2, 1.2), 330, 2.6, (1.0, 0.92, 0.82))
    area("Fill", (3.6, -3.0, 2.0), (0, 0, 1.1), 70, 4.0, (0.85, 0.9, 1.0))
    area("WindowSpill", (0.4, WY - 0.3, 2.3), (0.2, -1.0, 0.8), 260, 7.0, (0.8, 0.88, 1.0), "RECTANGLE", 1.6)
    area("DemoSpot", (2.3, -0.6, 2.7), DEMO_FOCUS, 120, 0.8, (1.0, 0.9, 0.75))
    area("Ceiling", (0, 0.5, 4.6), (0, 0.5, 0), 260, 6.0, (1.0, 0.97, 0.92))
    return fl
