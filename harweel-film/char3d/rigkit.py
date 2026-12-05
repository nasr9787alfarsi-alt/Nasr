"""Shared toolkit: procedural character geometry, armature, skin weights, pose engine.

Conventions: characters face -Y, character's LEFT is +X (Blender .L suffix), Z up, metres.
Pose deltas are rotations expressed in REST armature axes and are inherited down the
hierarchy, so "Shoulder.R": [("X", -80)] always means "swing the right arm forward 80 deg"
whatever the bone roll is.
"""
import math
import bpy, bmesh
from mathutils import Vector, Matrix, Quaternion

V = Vector


# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.6, sss=0.0, metal=0.0, sheen=0.0, spec=0.5, emit=None, bump=0.0, coat=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.9, 0.35, 0.2)
        b.inputs["Subsurface Scale"].default_value = 0.012
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    b.inputs["Specular IOR Level"].default_value = spec
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1)
        b.inputs["Emission Strength"].default_value = emit[1]
    if bump:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 260; n.inputs["Detail"].default_value = 4
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.002
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def image_mat(name, path):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path)
    tx.interpolation = "Cubic"
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.55
    m.blend_method = "HASHED" if hasattr(m, "blend_method") else None
    return m


# ---------------------------------------------------------------- mesh helpers
def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def mesh_obj(name, verts, faces, coll=None, smooth=True, mats=()):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    for m in mats:
        me.materials.append(m)
    return link(ob, coll)


def ellipsoid(name, c, r, coll=None, mats=(), seg=32, rings=16, keep=None, push=None):
    """UV ellipsoid; keep(v_local_unit)->bool drops vertices (open shells); push deforms."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    if keep:
        dead = [v for v in bm.verts if not keep(v.co.copy())]
        bmesh.ops.delete(bm, geom=dead, context="VERTS")
    for v in bm.verts:
        u = v.co.copy()
        p = V((u.x * r[0], u.y * r[1], u.z * r[2]))
        if push:
            p = push(u, p)
        v.co = p + V(c)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    for m in mats:
        me.materials.append(m)
    return link(ob, coll)


def rounded_box(name, size, coll=None, mats=(), levels=2, center=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = V((v.co.x * size[0] * 2, v.co.y * size[1] * 2, v.co.z * size[2] * 2))  # size = half extents
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), coll)
    for m in mats:
        me.materials.append(m)
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = levels; sub.render_levels = levels
    apply_mods(ob)
    for v in ob.data.vertices:
        v.co += V(center)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    ev = ob.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(ev)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)


def transform_obj(ob, M):
    for v in ob.data.vertices:
        v.co = M @ v.co


def tube(name, pts, radii, coll=None, mats=(), seg=12, step=0.004, cap=True, flat=1.0, up=V((0, 0, 1))):
    """Smooth tube along polyline pts with per-point radii; returns obj and arc param per ring."""
    pts = [V(p) for p in pts]
    L = [0.0]
    for a, b in zip(pts, pts[1:]):
        L.append(L[-1] + (b - a).length)
    n = max(2, int(L[-1] / step) + 1)
    rings, verts, params = [], [], []
    prev_side = None
    for i in range(n):
        s = L[-1] * i / (n - 1)
        k = max(0, min(len(pts) - 2, next((j for j in range(len(L) - 1) if L[j + 1] >= s), len(L) - 2)))
        f = (s - L[k]) / max(L[k + 1] - L[k], 1e-9)
        p = pts[k].lerp(pts[k + 1], f)
        r = radii[k] + (radii[k + 1] - radii[k]) * f
        d = (pts[k + 1] - pts[k]).normalized()
        side = d.cross(up)
        if side.length < 1e-4:
            side = d.cross(V((1, 0, 0)))
        side.normalize()
        if prev_side is not None and side.dot(prev_side) < 0:
            side = -side
        prev_side = side
        upv = side.cross(d).normalized()
        # rounded tip: shrink radius on the last few mm
        if cap:
            tail = L[-1] - s
            if tail < r:
                r = math.sqrt(max(r * r - (r - tail) ** 2, 0)) + 1e-5
            head = s
            if head < r * 0.6 and i == 0:
                pass
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            verts.append(p + side * (math.cos(a) * r) + upv * (math.sin(a) * r * flat))
            ring.append(len(verts) - 1)
        rings.append(ring); params.append(s)
    faces = []
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            faces.append((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    # caps
    c0 = len(verts); verts.append(pts[0] - (pts[1] - pts[0]).normalized() * 0.0)
    for j in range(seg):
        faces.append((rings[0][(j + 1) % seg], rings[0][j], c0))
    c1 = len(verts); verts.append(pts[-1])
    for j in range(seg):
        faces.append((rings[-1][j], rings[-1][(j + 1) % seg], c1))
    ob = mesh_obj(name, verts, faces, coll, mats=mats)
    ring_param = []
    for ri, ring in enumerate(rings):
        for _ in ring:
            ring_param.append(params[ri])
    ring_param += [0.0, L[-1]]
    return ob, ring_param, L


def skin_body(name, nodes, coll=None, mats=()):
    """nodes: list of (key, pos, parent_key, (rx, ry)). Returns applied mesh object."""
    keys = [n[0] for n in nodes]
    verts = [n[1] for n in nodes]
    edges = [(keys.index(n[2]), i) for i, n in enumerate(nodes) if n[2]]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    ob = link(bpy.data.objects.new(name, me), coll)
    sk = ob.modifiers.new("skin", "SKIN")
    sk.branch_smoothing = 0.6
    sk.use_smooth_shade = True
    ob.data.skin_vertices[0].data[0].use_root = True
    for i, n in enumerate(nodes):
        ob.data.skin_vertices[0].data[i].radius = n[3]
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = 2
    apply_mods(ob)
    for m in mats:
        ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


# ---------------------------------------------------------------- armature
def build_armature(name, bones, coll=None):
    """bones: list of dict(name, head, tail, parent, connect, deform, roll_z)"""
    arm = bpy.data.armatures.new(name)
    ob = link(bpy.data.objects.new(name, arm), coll)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.edit_bones
    for b in bones:
        e = eb.new(b["name"])
        e.head, e.tail = V(b["head"]), V(b["tail"])
        if b.get("roll_z") is not None:
            e.align_roll(V(b["roll_z"]))
        e.use_deform = b.get("deform", True)
    for b in bones:
        if b.get("parent"):
            e = eb[b["name"]]
            e.parent = eb[b["parent"]]
            e.use_connect = b.get("connect", False)
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.display_type = "STICK"
    return ob


def seg_dist(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length, t


def weight_by_bones(ob, arm, bone_names, power=6.0, top=2, falloff=None):
    """Distance-to-bone-segment skinning (smooth, deterministic)."""
    bs = [(n, arm.data.bones[n].head_local.copy(), arm.data.bones[n].tail_local.copy()) for n in bone_names]
    groups = {n: (ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)) for n in bone_names}
    for v in ob.data.vertices:
        ds = sorted(((seg_dist(v.co, a, b)[0], n) for n, a, b in bs))[:top]
        ws = [1.0 / (d ** power + 1e-12) for d, _ in ds]
        s = sum(ws)
        for (d, n), w in zip(ds, ws):
            if w / s > 0.01:
                groups[n].add([v.index], w / s, "REPLACE")


def rigid(ob, arm, bone):
    """Parent an accessory rigidly to a bone, keeping its current world placement."""
    Mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.parent_type = "BONE"
    ob.parent_bone = bone
    bpy.context.view_layer.update()
    ob.matrix_world = Mw


def skin_to(ob, arm, groups=None):
    """Attach mesh with an Armature modifier; groups: dict bone->[(vidx, w)] or None."""
    ob.parent = arm
    ob.matrix_parent_inverse = arm.matrix_world.inverted()
    if groups:
        for bn, lst in groups.items():
            g = ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn)
            for i, w in lst:
                g.add([i], w, "REPLACE")
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = arm
    # keep subdivision after deformation
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    return m


# ---------------------------------------------------------------- pose engine
def axis_vec(arm, bone, name):
    """Resolve a named axis to a REST armature-space vector."""
    if isinstance(name, (tuple, list, Vector)):
        return V(name).normalized()
    if name in ("X", "Y", "Z"):
        return V({"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}[name])
    ax = arm.get("axes", {}).get(bone, {}).get(name)
    if ax is None:
        b = arm.data.bones[bone]
        if name == "twist":
            return (b.tail_local - b.head_local).normalized()
        raise KeyError(f"{bone}:{name}")
    return V(ax).normalized()


def set_pose(arm, spec, frame=None, keep_unlisted=False, loc=None, extra_bones=()):
    """spec: {bone: [(axis, degrees), ...]}; loc: {bone: armature-space translation}.
    Bones not listed reset to rest (unless keep_unlisted). Optionally keyframe."""
    loc = loc or {}
    names = set(spec) | set(loc) | set(extra_bones)
    pbs = arm.pose.bones
    targets = [pb for pb in pbs if pb.name in names] if keep_unlisted else \
        [pb for pb in pbs if not pb.name.startswith(("IK.", "Pole.", "Look"))]
    for pb in targets:
        R = Matrix.Identity(3)
        for ax, deg in spec.get(pb.name, []):
            R = R @ Matrix.Rotation(math.radians(deg), 3, axis_vec(arm, pb.name, ax))
        rest = pb.bone.matrix_local.to_3x3()
        q = (rest.inverted() @ R @ rest).to_quaternion()
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = q
        t = loc.get(pb.name)
        pb.location = (rest.inverted() @ V(t)) if t is not None else V((0, 0, 0))
        if frame is not None:
            pb.keyframe_insert("rotation_quaternion", frame=frame)
            if t is not None or pb.name in ("Root", "Hips") or pb.name.startswith("Brow"):
                pb.keyframe_insert("location", frame=frame)


def place_ctrl(arm, bone, pos, yaw=0.0, pitch=0.0, frame=None):
    """Put an unparented control bone (IK target, look target) at armature-space pos."""
    pb = arm.pose.bones[bone]
    rest = pb.bone.matrix_local
    R = (Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(pitch), 4, "X"))
    des = Matrix.Translation(V(pos)) @ R @ Matrix.Translation(-rest.translation) @ rest
    par = pb.bone.parent
    if par:
        # parented controls: express relative to the parent's current pose
        ppb = arm.pose.bones[par.name]
        Mp = ppb.matrix @ par.matrix_local.inverted() @ rest
        basis = Mp.inverted() @ des
    else:
        basis = rest.inverted() @ des
    pb.rotation_mode = "QUATERNION"
    pb.location = basis.translation
    pb.rotation_quaternion = basis.to_quaternion()
    if frame is not None:
        pb.keyframe_insert("location", frame=frame)
        pb.keyframe_insert("rotation_quaternion", frame=frame)


def set_face(arm, props, frame=None):
    pb = arm.pose.bones["Face"]
    for k, v in props.items():
        pb[k] = float(v)
        if frame is not None:
            pb.keyframe_insert(f'["{k}"]', frame=frame)


def add_shape_driver(key_block, arm, prop, expr_scale=1.0):
    fc = key_block.driver_add("value")
    d = fc.driver
    d.type = "SUM"
    var = d.variables.new(); var.name = "v"; var.type = "SINGLE_PROP"
    var.targets[0].id = arm
    var.targets[0].data_path = f'pose.bones["Face"]["{prop}"]'
    if expr_scale != 1.0:
        m = fc.modifiers[0] if fc.modifiers else fc.modifiers.new("GENERATOR")
        m.coefficients = (0.0, expr_scale)
    return fc


def apply_world(ob):
    M = ob.matrix_world.copy()
    for v in ob.data.vertices:
        v.co = M @ v.co
    ob.matrix_world = Matrix.Identity(4)
