"""Procedural 3D builds of the two Harweel characters, with full skeletal rigs.

build_character("teacher"|"engineer", coll, emblem_png) -> armature object
Everything is generated from the parameter tables below (no external meshes).
"""
import math
import bpy
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import rigkit as K
from rigkit import V

SIDES = (("L", 1), ("R", -1))

# ------------------------------------------------------------------ proportions
CFG = {
    "teacher": dict(
        pelvis=0.90, spine=1.06, chest=1.245, neckb=1.395, neckt=1.445, head_c=1.615, head_r=(0.134, 0.139, 0.157), hs=1.14,
        hip=(0.085, 0.86), knee=(0.092, -0.015, 0.48), ankle=(0.092, 0.015, 0.10),
        sh=(0.215, 0.0, 1.35), el=(0.305, 0.02, 1.105), wr=(0.37, -0.01, 0.885),
        body=dict(pelvis=(0.18, 0.15), spine=(0.225, 0.21), chest=(0.215, 0.165), shl=(0.19, 0.125),
                  neckb=(0.066, 0.066), neckt=(0.058, 0.058), hip=(0.1, 0.1), knee=(0.075, 0.075),
                  ankle=(0.062, 0.062), sh=(0.074, 0.074), el=(0.063, 0.063), wr=(0.052, 0.052)),
        belly=-0.045, finger_r=0.0098, palm=(0.078, 0.088, 0.028), shoe=(0.105, 0.27, 0.085),
        cloth=(0.075, 0.085, 0.022), cloth2=(0.05, 0.058, 0.014), skin=(0.80, 0.47, 0.32), hand=None,
        shoe_col=(0.025, 0.025, 0.028),
    ),
    "engineer": dict(
        pelvis=0.96, spine=1.12, chest=1.31, neckb=1.465, neckt=1.515, head_c=1.685, head_r=(0.122, 0.131, 0.149), hs=1.12,
        hip=(0.095, 0.91), knee=(0.105, -0.015, 0.515), ankle=(0.105, 0.015, 0.115),
        sh=(0.228, 0.0, 1.43), el=(0.318, 0.02, 1.18), wr=(0.39, -0.01, 0.958),
        body=dict(pelvis=(0.178, 0.132), spine=(0.18, 0.135), chest=(0.208, 0.142), shl=(0.195, 0.122),
                  neckb=(0.062, 0.062), neckt=(0.056, 0.056), hip=(0.106, 0.106), knee=(0.086, 0.086),
                  ankle=(0.074, 0.074), sh=(0.082, 0.082), el=(0.07, 0.07), wr=(0.058, 0.058)),
        belly=0.0, finger_r=0.0112, palm=(0.084, 0.092, 0.032), shoe=(0.115, 0.285, 0.10),
        cloth=(0.018, 0.085, 0.52), cloth2=(0.011, 0.055, 0.36), skin=(0.62, 0.34, 0.20), hand=(0.018, 0.018, 0.02),
        shoe_col=(0.03, 0.03, 0.032),
    ),
}

FINGERS = [  # name, lateral offset (toward thumb +), segment lengths, radius scale
    ("Index", 0.030, (0.040, 0.026, 0.022), 1.0),
    ("Middle", 0.010, (0.044, 0.029, 0.024), 1.04),
    ("Ring", -0.011, (0.041, 0.026, 0.022), 0.98),
    ("Pinky", -0.030, (0.032, 0.021, 0.019), 0.88),
]


def frame_hand(c, sgn):
    """Rest frame of a hand: d = finger dir, n = palm normal (faces body), s = thumb side."""
    el, wr = V(c["el"]), V(c["wr"])
    el.x *= sgn; wr.x *= sgn
    d = (wr - el).normalized()
    n = V((-sgn, 0.0, 0.0))
    n = (n - d * n.dot(d)).normalized()
    s = n.cross(d) if sgn > 0 else d.cross(n)   # thumb side points forward (-Y)
    if s.y > 0:
        s = -s
    return wr, d, n, s


# ------------------------------------------------------------------ skeleton
def joints(c):
    J = {}
    J["pelvis"] = V((0, 0, c["pelvis"]))
    J["spine"] = V((0, c["belly"] * 0.4, c["spine"]))
    J["chest"] = V((0, 0, c["chest"]))
    J["neckb"] = V((0, 0.005, c["neckb"]))
    J["neckt"] = V((0, 0.0, c["neckt"]))
    J["headtop"] = V((0, 0.0, c["head_c"] + c["head_r"][2]))
    for s, g in SIDES:
        J[f"sh.{s}"] = V((g * c["sh"][0], c["sh"][1], c["sh"][2]))
        J[f"clav.{s}"] = V((g * 0.035, 0.0, c["sh"][2] + 0.01))
        J[f"el.{s}"] = V((g * c["el"][0], c["el"][1], c["el"][2]))
        wr, d, n, sv = frame_hand(c, g)
        J[f"wr.{s}"] = wr
        J[f"hand.{s}"] = wr + d * 0.095
        J[f"hip.{s}"] = V((g * c["hip"][0], 0.0, c["hip"][1]))
        J[f"kn.{s}"] = V((g * c["knee"][0], c["knee"][1], c["knee"][2]))
        J[f"an.{s}"] = V((g * c["ankle"][0], c["ankle"][1], c["ankle"][2]))
        J[f"ball.{s}"] = V((g * c["ankle"][0], -0.105, 0.035))
        J[f"toe.{s}"] = V((g * c["ankle"][0], -0.19, 0.035))
    return J


def head_frame(c):
    """Head geometry is authored at base size then scaled by hs about the neck top (stylised big heads)."""
    hs = c.get("hs", 1.0)
    P = V((0, 0, c["neckt"]))
    hc = P.z + (c["head_c"] - P.z) / hs
    hr = tuple(x / hs for x in c["head_r"])
    return hs, P, hc, hr


def SC(c, p):
    hs, P, _, _ = head_frame(c)
    return tuple(P + (V(p) - P) * hs)


def bone_table(c, J):
    _, _, hc, hr = head_frame(c)
    eye_z = hc + 0.02
    mouth_z = hc - 0.068
    B = [
        dict(name="Root", head=(0, 0, 0), tail=(0, 0.3, 0), deform=False),
        dict(name="Hips", head=J["pelvis"], tail=J["spine"], parent="Root"),
        dict(name="Spine", head=J["spine"], tail=J["chest"], parent="Hips", connect=True),
        dict(name="Chest", head=J["chest"], tail=J["neckb"], parent="Spine", connect=True),
        dict(name="Neck", head=J["neckb"], tail=J["neckt"], parent="Chest", connect=True),
        dict(name="Head", head=J["neckt"], tail=J["headtop"], parent="Neck", connect=True),
        dict(name="Jaw", head=SC(c, (0, 0.01, mouth_z + 0.035)), tail=SC(c, (0, -hr[1] * 0.85, mouth_z - 0.03)), parent="Head",
             roll_z=(0, 0, 1)),
        dict(name="Face", head=(0, 0.25, hc + 0.1), tail=(0, 0.25, hc + 0.2), parent="Head", deform=False),
        dict(name="Look.Target", head=(0, -1.4, SC(c, (0, 0, eye_z))[2]), tail=(0, -1.4, SC(c, (0, 0, eye_z))[2] + 0.1), deform=False),
    ]
    for s, g in SIDES:
        ex = g * 0.043
        B += [
            dict(name=f"Eye.{s}", head=SC(c, (ex, -hr[1] * 0.80, eye_z)), tail=SC(c, (ex, -hr[1] * 0.80 - 0.04, eye_z)), parent="Head",
                 roll_z=(0, 0, 1)),
            dict(name=f"Lid.{s}", head=SC(c, (ex, -hr[1] * 0.80, eye_z)), tail=SC(c, (ex, -hr[1] * 0.80 - 0.03, eye_z)),
                 parent="Head", roll_z=(0, 0, 1)),
            dict(name=f"Brow.{s}", head=SC(c, (ex, -hr[1] * 0.93, eye_z + 0.035)), tail=SC(c, (ex, -hr[1] * 0.93, eye_z + 0.055)),
                 parent="Head"),
            dict(name=f"Clavicle.{s}", head=J[f"clav.{s}"], tail=J[f"sh.{s}"], parent="Chest"),
            dict(name=f"Shoulder.{s}", head=J[f"sh.{s}"], tail=J[f"el.{s}"], parent=f"Clavicle.{s}", connect=True),
            dict(name=f"Elbow.{s}", head=J[f"el.{s}"], tail=J[f"wr.{s}"], parent=f"Shoulder.{s}", connect=True),
            dict(name=f"Wrist.{s}", head=J[f"wr.{s}"], tail=J[f"hand.{s}"], parent=f"Elbow.{s}", connect=True),
            dict(name=f"Hip.{s}", head=J[f"hip.{s}"], tail=J[f"kn.{s}"], parent="Hips"),
            dict(name=f"Knee.{s}", head=J[f"kn.{s}"], tail=J[f"an.{s}"], parent=f"Hip.{s}", connect=True),
            dict(name=f"Ankle.{s}", head=J[f"an.{s}"], tail=J[f"ball.{s}"], parent=f"Knee.{s}", connect=True,
                 roll_z=(0, 0, 1)),
            dict(name=f"Toe.{s}", head=J[f"ball.{s}"], tail=J[f"toe.{s}"], parent=f"Ankle.{s}", connect=True,
                 roll_z=(0, 0, 1)),
            # controls
            dict(name=f"IK.Foot.{s}", head=J[f"an.{s}"], tail=J[f"ball.{s}"], deform=False, roll_z=(0, 0, 1)),
            dict(name=f"Pole.Knee.{s}", head=(g * c["knee"][0], -0.6, c["knee"][2]),
                 tail=(g * c["knee"][0], -0.6, c["knee"][2] + 0.08), parent="Root", deform=False),
            dict(name=f"IK.Hand.{s}", head=J[f"wr.{s}"], tail=J[f"hand.{s}"], parent="Root", deform=False),
            dict(name=f"Pole.Elbow.{s}", head=(g * c["el"][0], 0.5, c["el"][2]),
                 tail=(g * c["el"][0], 0.5, c["el"][2] + 0.08), parent="Root", deform=False),
        ]
        wr, d, n, sv = frame_hand(c, g)
        back = -n
        for fname, off, segs, _ in FINGERS:
            p = wr + d * 0.088 + sv * off + back * 0.002
            dd = (d + sv * off * 1.2).normalized()
            for k, L in enumerate(segs):
                q = p + dd * L
                B.append(dict(name=f"{fname}.0{k + 1}.{s}", head=tuple(p), tail=tuple(q),
                              parent=(f"Wrist.{s}" if k == 0 else f"{fname}.0{k}.{s}"), connect=k > 0, roll_z=tuple(back)))
                p = q
        p = wr + d * 0.022 + sv * 0.026 + n * 0.012
        td = (d * 0.55 + sv * 0.75 + n * 0.35).normalized()
        for k, L in enumerate((0.034, 0.028, 0.024)):
            q = p + td * L
            B.append(dict(name=f"Thumb.0{k + 1}.{s}", head=tuple(p), tail=tuple(q),
                          parent=(f"Wrist.{s}" if k == 0 else f"Thumb.0{k}.{s}"), connect=k > 0, roll_z=tuple(back)))
            p = q
            td = (td + d * 0.25).normalized()
    return B


def named_axes(c, arm):
    """Artist-friendly rotation axes in rest armature space, stored on the armature."""
    ax = {}
    f = V((0, -1, 0))
    for s, g in SIDES:
        wr, d, n, sv = frame_hand(c, g)
        ax[f"Shoulder.{s}"] = {"fwd": (-1, 0, 0), "out": (0, -g, 0), "in": (0, g, 0)}
        ax[f"Clavicle.{s}"] = {"up": (0, g, 0), "fwd": (0, 0, -g)}
        b = arm.data.bones[f"Elbow.{s}"]
        fd = (b.tail_local - b.head_local).normalized()
        ax[f"Elbow.{s}"] = {"hinge": tuple(fd.cross(f).normalized())}
        ax[f"Wrist.{s}"] = {"flex": tuple(d.cross(n).normalized()), "side": tuple(n), "twist": tuple(d)}
        for fname, *_ in FINGERS:
            for k in range(1, 4):
                bn = f"{fname}.0{k}.{s}"
                bd = (arm.data.bones[bn].tail_local - arm.data.bones[bn].head_local).normalized()
                ax[bn] = {"curl": tuple(bd.cross(n).normalized()), "spread": tuple(n)}
        for k in range(1, 4):
            bn = f"Thumb.0{k}.{s}"
            bd = (arm.data.bones[bn].tail_local - arm.data.bones[bn].head_local).normalized()
            ax[bn] = {"curl": tuple(bd.cross(sv.cross(n) * -1 if g > 0 else sv.cross(n)).normalized() if False
                                    else bd.cross(n).normalized()),
                      "across": tuple(bd.cross(sv).normalized())}
    for bn in ("Hips", "Spine", "Chest", "Neck", "Head", "Root"):
        ax[bn] = {"nod": (1, 0, 0), "turn": (0, 0, 1), "tilt": (0, 1, 0)}
    ax["Jaw"] = {"open": (1, 0, 0)}
    ax["Lid.L"] = ax["Lid.R"] = {"close": (1, 0, 0)}
    ax["Brow.L"] = {"tilt": (0, 1, 0)}
    ax["Brow.R"] = {"tilt": (0, -1, 0)}
    arm["axes"] = ax


# ------------------------------------------------------------------ helpers
def surf_point(bvh, x, z, y_from=-1.0):
    hit = bvh.ray_cast(V((x, y_from, z)), V((0, 1, 0)))
    return hit[0], hit[1]


def orient_to(ob, loc, normal):
    """Orient a flat object (made in XZ plane, facing -Y) to a surface normal."""
    q = V((0, -1, 0)).rotation_difference(normal.normalized())
    ob.matrix_world = Matrix.Translation(loc) @ q.to_matrix().to_4x4()


def disc(name, r, coll, mats, seg=48, thick=0.0):
    verts = [(0, 0, 0)] + [(r * math.cos(2 * math.pi * i / seg), 0, r * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    faces = [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)]
    ob = K.mesh_obj(name, verts, faces, coll, mats=mats)
    me = ob.data
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (0.5 + co.x / (2 * r), 0.5 + co.z / (2 * r))
    return ob


def shape_mouth(c, coll, m_in, m_lip, m_teeth, face_y, mz, R=0.085, wscale=1.0):
    """Mouth = lip ring + dark interior + upper teeth, with shape keys driven by Face props."""
    N = 24

    def contour(op, wide, rnd, smile, frown):
        w = 0.021 * wscale * (1 + 0.32 * wide - 0.42 * rnd)
        hu = 0.0007 + 0.0045 * op + 0.003 * rnd
        hl = 0.0005 + 0.0175 * op + 0.006 * rnd
        pts = []
        for i in range(N):
            a = 2 * math.pi * i / N
            x = math.cos(a)
            y = math.sin(a)
            sq = 1.0 - 0.45 * rnd  # rounder when round
            px = w * math.copysign(abs(x) ** sq, x)
            pz = (hu if y > 0 else hl) * y
            pz += (smile * 0.007 - frown * 0.006) * (abs(x) ** 2.2)
            pts.append((px, pz))
        return pts, w, hu, hl

    def build(op=0.0, wide=0.0, rnd=0.0, smile=0.0, frown=0.0):
        pts, w, hu, hl = contour(op, wide, rnd, smile, frown)
        verts = []

        def put(x, z, dy):
            y = face_y + (x * x) / (2 * R) + dy
            verts.append((x, y, mz + z))
        # interior (centre + ring)
        put(0, (hu - hl) * 0.5 - 0.001 * op, 0.0016)
        for x, z in pts:
            put(x, z, 0.0012)
        # lip ring: inner = contour, outer = expanded contour
        for x, z in pts:
            put(x, z, -0.0002)
        for x, z in pts:
            sx = x * 1.16 + math.copysign(0.0016, x)
            sz = z + (0.0034 if z >= 0 else -0.0042) + (smile * 0.007 - frown * 0.006) * (abs(x / w) ** 2.2) * 0.15 * 0
            put(sx, sz, 0.0003)
        # upper teeth: band below the upper contour
        th = 0.0045 * min(1.0, op * 1.0)
        for i in range(9):
            x = -w * 0.62 + w * 1.24 * i / 8
            zt = hu * math.sqrt(max(0.0, 1 - (x / w) ** 2)) * 0.95 + (smile * 0.007 - frown * 0.006) * (abs(x / w) ** 2.2)
            put(x, zt, 0.0009)
            put(x, zt - th - 0.0004 * op, 0.0009)
        return verts

    base = build()
    faces = []
    for i in range(N):
        faces.append((0, 1 + i, 1 + (i + 1) % N))
    o_in, o_out = 1 + N, 1 + 2 * N
    for i in range(N):
        j = (i + 1) % N
        faces.append((o_in + i, o_out + i, o_out + j, o_in + j))
    t0 = 1 + 3 * N
    for i in range(8):
        a, b = t0 + 2 * i, t0 + 2 * (i + 1)
        faces.append((a, a + 1, b + 1, b))
    ob = K.mesh_obj(f"{c['name']}_Mouth", base, faces, coll, mats=(m_in, m_lip, m_teeth))
    for p in ob.data.polygons:
        p.material_index = 0 if p.index < N else (1 if p.index < 2 * N else 2)
    ob.shape_key_add(name="Basis")
    keys = {"mouth_open": dict(op=1.0), "mouth_wide": dict(wide=1.0), "mouth_round": dict(rnd=1.0),
            "smile": dict(smile=1.0), "frown": dict(frown=1.0)}
    for kname, kw in keys.items():
        kb = ob.shape_key_add(name=kname)
        for i, co in enumerate(build(**kw)):
            kb.data[i].co = co
        kb.slider_max = 1.5
    return ob


# ------------------------------------------------------------------ build
def build_character(kind, coll, emblem_png=None):
    c = dict(CFG[kind]); c["name"] = kind.capitalize()
    nm = c["name"]
    J = joints(c)

    skin = K.mat(f"{nm}_Skin", c["skin"], rough=0.5, sss=0.12)
    cloth = K.mat(f"{nm}_Cloth", c["cloth"], rough=0.82, sheen=0.35, bump=0.15)
    cloth2 = K.mat(f"{nm}_Cloth2", c["cloth2"], rough=0.85, sheen=0.3, bump=0.15)
    shoe = K.mat(f"{nm}_Shoes", c["shoe_col"], rough=0.35, coat=0.3)
    white = K.mat(f"{nm}_White", (0.92, 0.92, 0.9), rough=0.5)
    dark = K.mat(f"{nm}_Dark", (0.02, 0.02, 0.022), rough=0.25)
    m_in = K.mat(f"{nm}_MouthIn", (0.18, 0.03, 0.035), rough=0.6, spec=0.2)
    m_lip = K.mat(f"{nm}_Lips", (0.62, 0.30, 0.27) if kind == "teacher" else (0.66, 0.36, 0.30), rough=0.45, sss=0.1)
    m_teeth = K.mat(f"{nm}_Teeth", (0.95, 0.94, 0.9), rough=0.3)
    eye_w = K.mat(f"{nm}_EyeWhite", (0.95, 0.95, 0.94), rough=0.15, coat=0.6)
    iris = K.mat(f"{nm}_Iris", (0.22, 0.13, 0.06), rough=0.2)
    hair_col = (0.16, 0.16, 0.165) if kind == "teacher" else (0.035, 0.028, 0.025)
    hair = K.mat(f"{nm}_Hair", hair_col, rough=0.75, sheen=0.05, bump=0.4)

    # ---- body (one continuous skinned mesh: clothing silhouette)
    b = c["body"]
    nodes = [("pelvis", J["pelvis"], None, b["pelvis"]),
             ("spine", J["spine"] + V((0, c["belly"], 0)), "pelvis", b["spine"]),
             ("chest", J["chest"], "spine", b["chest"]),
             ("shl", V((0, 0.005, c["sh"][2] + 0.005)), "chest", b["shl"]),
             ("neckb", J["neckb"], "shl", b["neckb"]),
             ("neckt", V((0, 0.012, c["head_c"] - c["head_r"][2] * 0.55)), "neckb", b["neckt"])]
    for s, g in SIDES:
        nodes += [(f"sh.{s}", J[f"sh.{s}"], "shl", b["sh"]), (f"el.{s}", J[f"el.{s}"], f"sh.{s}", b["el"]),
                  (f"wr.{s}", J[f"wr.{s}"], f"el.{s}", b["wr"]),
                  (f"hip.{s}", J[f"hip.{s}"], "pelvis", b["hip"]), (f"kn.{s}", J[f"kn.{s}"], f"hip.{s}", b["knee"]),
                  (f"an.{s}", J[f"an.{s}"] + V((0, 0, 0.02)), f"kn.{s}", b["ankle"])]
    body = K.skin_body(f"{nm}_Body", nodes, coll, mats=(cloth, skin, cloth2))
    bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())
    # neck is skin
    for p in body.data.polygons:
        if p.center.z > c["neckb"] + 0.035:
            p.material_index = 1

    # ---- armature
    arm = K.build_armature(f"{nm}_Rig", bone_table(c, J), coll)
    named_axes(c, arm)
    arm["character"] = kind

    deform = ["Hips", "Spine", "Chest", "Neck", "Head"] + [f"{p}.{s}" for s, _ in SIDES for p in
                                                             ("Clavicle", "Shoulder", "Elbow", "Hip", "Knee")]
    K.weight_by_bones(body, arm, deform, power=5.0, top=2)
    K.skin_to(body, arm)

    # ---- hands (separate meshes, each finger one smooth tube weighted along its 3 bones)
    for s, g in SIDES:
        wr, d, n, sv = frame_hand(c, g)
        hmat = K.mat(f"{nm}_Glove", c["hand"], rough=0.75, bump=0.25) if c["hand"] else skin
        pw, pl, pt = c["palm"]
        palm = K.rounded_box(f"{nm}_Palm.{s}", (pw * 0.5, pl * 0.5, pt * 0.5), coll, mats=(hmat,))
        M = Matrix((sv, d, -n)).transposed().to_4x4()
        M.translation = wr + d * (pl * 0.5 + 0.004)
        K.transform_obj(palm, M)
        K.skin_to(palm, arm, {f"Wrist.{s}": [(v.index, 1.0) for v in palm.data.vertices]})
        fr = c["finger_r"]
        for fname, off, segs, rs in FINGERS + [("Thumb", 0, (0.034, 0.028, 0.024), 1.12)]:
            bn = [f"{fname}.0{k}.{s}" for k in (1, 2, 3)]
            pts = [arm.data.bones[bn[0]].head_local.copy()] + [arm.data.bones[x].tail_local.copy() for x in bn]
            pts[0] = pts[0] - (pts[1] - pts[0]).normalized() * 0.012
            r = fr * rs
            ob, par, L = K.tube(f"{nm}_{fname}.{s}", pts, [r * 1.08, r, r * 0.95, r * 0.88], coll, mats=(hmat,),
                                seg=12, step=0.0035, up=-n)
            cum = [0.0]
            for x in bn:
                cum.append(cum[-1] + arm.data.bones[x].length)
            off0 = 0.012
            groups = {x: [] for x in bn + [f"Wrist.{s}"]}
            for vi, t in enumerate(par):
                t = t - off0
                if t < 0:
                    groups[f"Wrist.{s}"].append((vi, 1.0)); continue
                k = 0
                while k < 2 and t > cum[k + 1]:
                    k += 1
                blend = 0.006
                dist_next = cum[k + 1] - t
                if k < 2 and dist_next < blend:
                    w = 0.5 + 0.5 * (blend - dist_next) / blend * 0.0
                    groups[bn[k]].append((vi, 0.5 + 0.5 * dist_next / blend))
                    groups[bn[k + 1]].append((vi, 0.5 - 0.5 * dist_next / blend))
                elif k > 0 and t - cum[k] < blend:
                    dd = t - cum[k]
                    groups[bn[k]].append((vi, 0.5 + 0.5 * dd / blend))
                    groups[bn[k - 1]].append((vi, 0.5 - 0.5 * dd / blend))
                else:
                    groups[bn[k]].append((vi, 1.0))
            K.skin_to(ob, arm, groups)
        # sleeve cuff
        if kind == "teacher":
            cuff, *_ = K.tube(f"{nm}_Cuff.{s}", [wr - d * 0.012, wr + d * 0.006], [b["wr"][0] * 0.98, b["wr"][0] * 0.95],
                              coll, mats=(white,), seg=20, step=0.003, cap=False)
            K.skin_to(cuff, arm, {f"Elbow.{s}": [(v.index, 1.0) for v in cuff.data.vertices]})
        else:
            cuff, *_ = K.tube(f"{nm}_Cuff.{s}", [wr - d * 0.03, wr + d * 0.004], [b["wr"][0] * 1.02, b["wr"][0] * 1.06],
                              coll, mats=(cloth2,), seg=20, step=0.003, cap=False)
            K.skin_to(cuff, arm, {f"Elbow.{s}": [(v.index, 1.0) for v in cuff.data.vertices]})

        # ---- shoes / boots
        sw, sl, sh_ = c["shoe"]
        an = J[f"an.{s}"]
        sh_ob = K.rounded_box(f"{nm}_Shoe.{s}", (sw * 0.5, sl * 0.5, sh_ * 0.5), coll, mats=(shoe,), levels=3)
        for v in sh_ob.data.vertices:
            co = v.co
            # taper toe, flatten sole
            t = (-co.y / (sl * 0.5) + 1) * 0.5        # 0 heel .. 1 toe
            co.z = max(co.z, -sh_ * 0.5)
            if co.z > 0:
                co.z *= 1.0 - 0.55 * max(0.0, t - 0.35) / 0.65
            co.x *= 1.0 + 0.08 * math.sin(t * math.pi)
        sh_ob.location = (an.x, an.y - sl * 0.5 + 0.075, sh_ * 0.5)
        K.apply_mods(sh_ob) if sh_ob.modifiers else None
        bpy.context.view_layer.update()
        mw = sh_ob.matrix_world.copy()
        for v in sh_ob.data.vertices:
            v.co = mw @ v.co
        sh_ob.matrix_world = Matrix.Identity(4)
        sole = K.mat(f"{nm}_Sole", (0.06, 0.05, 0.045), rough=0.9)
        sh_ob.data.materials.append(sole)
        for p in sh_ob.data.polygons:
            if p.center.z < 0.018:
                p.material_index = 1
        ball_y = J[f"ball.{s}"].y
        grp = {f"Ankle.{s}": [], f"Toe.{s}": []}
        for v in sh_ob.data.vertices:
            w = max(0.0, min(1.0, (ball_y + 0.01 - v.co.y) / 0.03))
            if w < 1:
                grp[f"Ankle.{s}"].append((v.index, 1 - w))
            if w > 0:
                grp[f"Toe.{s}"].append((v.index, w))
        K.skin_to(sh_ob, arm, grp)
        if kind == "engineer":
            # boot shaft under the trouser hem
            bs, *_ = K.tube(f"{nm}_BootShaft.{s}", [an + V((0, 0.01, -0.04)), an + V((0, 0.01, 0.07))], [0.055, 0.055],
                            coll, mats=(shoe,), seg=20, cap=False)
            K.skin_to(bs, arm, {f"Ankle.{s}": [(v.index, 1.0) for v in bs.data.vertices]})

    # ---- head
    hs, P, hc, hr = head_frame(c)
    head_parts = []

    def hp(ob, bone="Head"):
        head_parts.append((ob, bone))
        return ob

    if kind == "teacher":
        skull = hp(K.ellipsoid(f"{nm}_Head", (0, 0, hc), hr, coll, mats=(skin,), seg=48, rings=24,
                               push=lambda u, p: p + V((0, 0, 0)) * 0 + (V((0, -0.012, 0)) * max(0, -u.z) if u.y < 0 else V((0, 0, 0)))))
    else:
        skull = hp(K.ellipsoid(f"{nm}_Head", (0, 0, hc), hr, coll, mats=(skin,), seg=48, rings=24,
                               push=lambda u, p: V((p.x * (1 - 0.12 * max(0, -u.z)), p.y, p.z))))
    face_y = -hr[1]
    for s, g in SIDES:
        hp(K.ellipsoid(f"{nm}_Ear.{s}", (g * hr[0] * 0.98, 0.005, hc), (0.016, 0.026, 0.036), coll, mats=(skin,), seg=16, rings=10))
        ex = g * 0.043
        ez = hc + 0.02
        ey = -hr[1] * 0.80
        hp(K.ellipsoid(f"{nm}_Eye.{s}", (ex, ey, ez), (0.023, 0.023, 0.023), coll, mats=(eye_w,), seg=24, rings=14),
           f"Eye.{s}")
        hp(K.ellipsoid(f"{nm}_Iris.{s}", (ex, ey - 0.0195, ez), (0.0125, 0.006, 0.0125), coll, mats=(iris,), seg=20, rings=10),
           f"Eye.{s}")
        hp(K.ellipsoid(f"{nm}_Pupil.{s}", (ex, ey - 0.0232, ez), (0.0062, 0.003, 0.0062), coll, mats=(dark,), seg=16, rings=8),
           f"Eye.{s}")
        lid = K.ellipsoid(f"{nm}_Lid.{s}", (ex, ey, ez), (0.0252, 0.0252, 0.0252), coll, mats=(skin,), seg=24, rings=14,
                          keep=lambda u: u.z > -0.05)
        # rotate lid up/back so the eye is open at rest (lid shell covers the top only)
        R = Matrix.Translation(V((ex, ey, ez))) @ Matrix.Rotation(math.radians(-62), 4, "X") @ Matrix.Translation(-V((ex, ey, ez)))
        K.transform_obj(lid, R)
        hp(lid, f"Lid.{s}")
        brow_col = hair if kind == "teacher" else K.mat(f"{nm}_Brow", (0.03, 0.025, 0.02), rough=0.8)
        br = K.ellipsoid(f"{nm}_Brow.{s}", (ex + g * 0.002, -hr[1] * 0.93, ez + 0.038),
                         (0.026, 0.008, 0.0075 if kind == "teacher" else 0.0055), coll, mats=(brow_col,), seg=16, rings=8)
        K.transform_obj(br, Matrix.Translation(V((ex, -hr[1] * 0.93, ez + 0.038))) @ Matrix.Rotation(math.radians(-g * 8), 4, "Y")
                        @ Matrix.Translation(-V((ex, -hr[1] * 0.93, ez + 0.038))))
        hp(br, f"Brow.{s}")
    # nose
    hp(K.ellipsoid(f"{nm}_Nose", (0, -hr[1] * 1.0, hc - 0.012), (0.019, 0.024, 0.026) if kind == "teacher" else
                   (0.015, 0.02, 0.022), coll, mats=(skin,), seg=20, rings=12))
    mouth_z = hc - 0.066

    if kind == "teacher":
        # side/back hair (balding top), beard, moustache, round glasses
        hp(K.ellipsoid(f"{nm}_Hair", (0, 0.004, hc + 0.005), (hr[0] * 1.06, hr[1] * 1.05, hr[2] * 1.0), coll, mats=(hair,),
                       seg=40, rings=20, keep=lambda u: u.z < 0.42 and u.y > -0.25 and u.z > -0.55))
        beard = K.ellipsoid(f"{nm}_Beard", (0, -0.012, hc - 0.045), (hr[0] * 1.03, hr[1] * 1.0, 0.105), coll, mats=(hair,),
                            seg=40, rings=20, keep=lambda u: u.y < 0.3 and u.z < 0.35,
                            push=lambda u, p: p + V((0, -0.012 * max(0, -u.z), -0.03 * max(0, -u.z) ** 2)))
        mouth_y = face_y - 0.022
        # moustache
        for s, g in SIDES:
            mo = K.ellipsoid(f"{nm}_Moustache.{s}", (g * 0.017, mouth_y - 0.002, mouth_z + 0.012), (0.024, 0.012, 0.009),
                             coll, mats=(hair,), seg=16, rings=8)
            K.transform_obj(mo, Matrix.Translation(V((g * 0.017, mouth_y, mouth_z + 0.012))) @
                            Matrix.Rotation(math.radians(g * 14), 4, "Y") @ Matrix.Translation(-V((g * 0.017, mouth_y, mouth_z + 0.012))))
            hp(mo)
        rim = K.mat(f"{nm}_GlassRim", (0.06, 0.045, 0.035), rough=0.3, coat=0.5)
        for s, g in SIDES:
            ring, *_ = K.tube(f"{nm}_GlassRing.{s}",
                              [(g * 0.044 + 0.031 * math.cos(a), -hr[1] - 0.012 + 0.004 * math.cos(a) * g * 0 - 0.0, hc + 0.02 + 0.029 * math.sin(a))
                               for a in [2 * math.pi * i / 40 for i in range(41)]], [0.0032] * 41, coll, mats=(rim,), seg=8,
                              step=0.003, cap=False, up=V((0, -1, 0)))
            hp(ring)
            tm, *_ = K.tube(f"{nm}_GlassTemple.{s}", [(g * 0.075, -hr[1] - 0.008, hc + 0.024), (g * (hr[0] + 0.004), -0.03, hc + 0.022),
                                                       (g * (hr[0] + 0.002), 0.01, hc + 0.005)], [0.0025] * 3, coll, mats=(rim,), seg=8)
            hp(tm)
        br_, *_ = K.tube(f"{nm}_GlassBridge", [(-0.013, -hr[1] - 0.014, hc + 0.028), (0, -hr[1] - 0.018, hc + 0.031),
                                               (0.013, -hr[1] - 0.014, hc + 0.028)], [0.0028] * 3, coll, mats=(rim,), seg=8)
        hp(br_)
    else:
        mouth_y = face_y - 0.012
        hp(K.ellipsoid(f"{nm}_Hair", (0, 0.006, hc + 0.008), (hr[0] * 1.05, hr[1] * 1.03, hr[2] * 1.0), coll, mats=(hair,),
                       seg=40, rings=20, keep=lambda u: u.y > -0.35 and u.z > -0.45 and u.z < 0.6))
        beard = K.ellipsoid(f"{nm}_Beard", (0, -0.006, hc - 0.03), (hr[0] * 1.01, hr[1] * 0.99, 0.1), coll, mats=(hair,),
                            seg=40, rings=20, keep=lambda u: u.y < 0.15 and u.z < 0.25,
                            push=lambda u, p: p + V((0, -0.006 * max(0, -u.z), -0.012 * max(0, -u.z) ** 2)))
        for s, g in SIDES:
            mo = K.ellipsoid(f"{nm}_Moustache.{s}", (g * 0.015, mouth_y - 0.001, mouth_z + 0.011), (0.019, 0.007, 0.0055),
                             coll, mats=(hair,), seg=16, rings=8)
            K.transform_obj(mo, Matrix.Translation(V((g * 0.015, mouth_y, mouth_z + 0.011))) @
                            Matrix.Rotation(math.radians(g * 12), 4, "Y") @ Matrix.Translation(-V((g * 0.015, mouth_y, mouth_z + 0.011))))
            hp(mo)
        # helmet (white hard hat) - follows the Head bone
        hel = K.mat(f"{nm}_Helmet", (0.93, 0.93, 0.92), rough=0.28, coat=0.6)
        hp(K.ellipsoid(f"{nm}_Helmet", (0, 0.008, hc + 0.045), (hr[0] * 1.30, hr[1] * 1.27, hr[2] * 0.98), coll, mats=(hel,),
                       seg=48, rings=24, keep=lambda u: u.z > -0.02))
        brim = K.ellipsoid(f"{nm}_HelmetBrim", (0, -0.012, hc + 0.044), (hr[0] * 1.42, hr[1] * 1.55, 0.008), coll,
                           mats=(hel,), seg=48, rings=12)
        hp(brim)
        if emblem_png:
            el = math.radians(28)
            hcen = V((0, 0.008, hc + 0.045)); hrad = V((hr[0] * 1.30, hr[1] * 1.27, hr[2] * 0.98))
            u = V((0, -math.cos(el), math.sin(el)))
            pnt = hcen + V((u.x * hrad.x, u.y * hrad.y, u.z * hrad.z))
            nrm = V((u.x / hrad.x, u.y / hrad.y, u.z / hrad.z)).normalized()
            he = disc(f"{nm}_PDO_HelmetEmblem", 0.021, coll, (K.image_mat(f"{nm}_HelmetEmblemMat", emblem_png),))
            he.matrix_world = Matrix.Translation(pnt + nrm * 0.002) @ V((0, -1, 0)).rotation_difference(nrm).to_matrix().to_4x4()
            K.apply_world(he)
            hp(he)
        ridge, *_ = K.tube(f"{nm}_HelmetRidge", [(0, -hr[1] * 1.2 * math.cos(a) - 0.0, hc + 0.045 + hr[2] * 0.98 * math.sin(a))
                                                 for a in [math.radians(x) for x in range(25, 160, 5)]],
                           [0.012] * 27, coll, mats=(hel,), seg=10, cap=True, up=V((1, 0, 0)), flat=0.6)
        hp(ridge)
        # eyewear: dark sunglasses (default) and clear safety glasses (original 2D sheet) - switchable
        sun = K.mat(f"{nm}_SunLens", (0.004, 0.005, 0.007), rough=0.12, coat=0.6, spec=0.5)
        frame = K.mat(f"{nm}_Frame", (0.02, 0.02, 0.02), rough=0.3)
        for s, g in SIDES:
            lens = K.ellipsoid(f"{nm}_SunLens.{s}", (g * 0.041, -hr[1] - 0.006, hc + 0.019), (0.034, 0.009, 0.022), coll,
                               mats=(sun,), seg=24, rings=10,
                               push=lambda u, p, g=g: p + V((0, 0.03 * (p.x * g + 0.0) ** 2 * 40 * 0 + 0.0, 0)))
            K.transform_obj(lens, Matrix.Translation(V((g * 0.042, -hr[1] - 0.006, hc + 0.017))) @
                            Matrix.Rotation(math.radians(-g * 14), 4, "Z") @ Matrix.Translation(-V((g * 0.042, -hr[1] - 0.006, hc + 0.017))))
            hp(lens)
            tm, *_ = K.tube(f"{nm}_SunTemple.{s}", [(g * 0.072, -hr[1] + 0.008, hc + 0.024), (g * (hr[0] + 0.004), -0.02, hc + 0.022),
                                                     (g * (hr[0] + 0.002), 0.02, hc + 0.008)], [0.0028] * 3, coll, mats=(frame,), seg=8)
            hp(tm)
        hp(K.tube(f"{nm}_SunBridge", [(-0.012, -hr[1] - 0.012, hc + 0.026), (0.012, -hr[1] - 0.012, hc + 0.026)], [0.003] * 2,
                  coll, mats=(frame,), seg=8)[0])

    # beard: upper part follows Head, chin part follows Jaw (smooth blend)
    jaw_z = mouth_z
    grp = {"Head": [], "Jaw": []}
    for v in beard.data.vertices:
        w = max(0.0, min(1.0, (jaw_z + 0.004 - v.co.z) / 0.02)) * (1.0 if v.co.y < 0.03 else max(0.0, 1 - (v.co.y - 0.03) / 0.05))
        if w < 1:
            grp["Head"].append((v.index, 1 - w))
        if w > 0:
            grp["Jaw"].append((v.index, w))
    K.skin_to(beard, arm, grp)

    mouth = shape_mouth(c, coll, m_in, m_lip, m_teeth, mouth_y, mouth_z, wscale=1.0 if kind == "teacher" else 0.95)
    grp = {"Head": [], "Jaw": []}
    for v in mouth.data.vertices:
        w = max(0.0, min(1.0, (mouth_z - 0.001 - v.co.z) / 0.006))
        if w < 1:
            grp["Head"].append((v.index, 1 - w))
        if w > 0:
            grp["Jaw"].append((v.index, w * 0.0))
    K.skin_to(mouth, arm, {"Head": [(v.index, 1.0) for v in mouth.data.vertices]})

    # scale the whole head assembly to its stylised size (bones were scaled identically)
    S = Matrix.Translation(P) @ Matrix.Scale(hs, 4) @ Matrix.Translation(-P)
    for ob in [o for o, _ in head_parts] + [beard, mouth]:
        K.transform_obj(ob, S)
        if ob.data.shape_keys:
            for kb in ob.data.shape_keys.key_blocks:
                for d in kb.data:
                    d.co = S @ d.co

    for ob, bone in head_parts:
        if bone in ("Head",):
            K.skin_to(ob, arm, {"Head": [(v.index, 1.0) for v in ob.data.vertices]})
        else:
            K.rigid(ob, arm, bone)

    # ---- face control properties + shape-key drivers
    pb = arm.pose.bones["Face"]
    for k in ("mouth_open", "mouth_wide", "mouth_round", "smile", "frown"):
        pb[k] = 0.0
        pb.id_properties_ui(k).update(min=0.0, max=1.5, soft_min=0.0, soft_max=1.0)
        K.add_shape_driver(mouth.data.shape_keys.key_blocks[k], arm, k)

    # ---- accessories
    if kind == "teacher":
        # shirt front, lapels, bow tie, buttons, book
        shirt = K.ellipsoid(f"{nm}_ShirtFront", (0, -0.02, c["neckb"] - 0.07), (0.07, 0.12, 0.11), coll, mats=(white,),
                            seg=24, rings=12, keep=lambda u: u.y < -0.2)
        _place_on_body(shirt, bvh, 0.0, c["neckb"] - 0.07, inset=0.003)
        K.skin_to(shirt, arm, {"Chest": [(v.index, 1.0) for v in shirt.data.vertices]})
        red = K.mat(f"{nm}_BowTie", (0.55, 0.03, 0.03), rough=0.5, sheen=0.4)
        hit, nrm = K_surf(bvh, 0.0, c["neckb"] - 0.012)
        for s, g in SIDES:
            w = K.ellipsoid(f"{nm}_BowWing.{s}", (g * 0.028, hit.y - 0.012, c["neckb"] - 0.012), (0.03, 0.012, 0.02), coll,
                            mats=(red,), seg=16, rings=10,
                            push=lambda u, p, g=g: V((p.x, p.y, p.z * (0.55 + 0.6 * abs(u.x if g > 0 else -u.x)))))
            K.rigid(w, arm, "Neck")
        kn = K.ellipsoid(f"{nm}_BowKnot", (0, hit.y - 0.016, c["neckb"] - 0.012), (0.011, 0.01, 0.012), coll, mats=(red,), seg=12, rings=8)
        K.rigid(kn, arm, "Neck")
        for s, g in SIDES:   # lapels (darker panels hugging the chest)
            lp = K.ellipsoid(f"{nm}_Lapel.{s}", (g * 0.06, -0.02, c["chest"] + 0.05), (0.04, 0.1, 0.13), coll, mats=(cloth2,),
                             seg=20, rings=12, keep=lambda u: u.y < -0.35)
            _place_on_body(lp, bvh, g * 0.06, c["chest"] + 0.05, inset=0.002, tilt=g * 18)
            K.skin_to(lp, arm, {"Chest": [(v.index, 1.0) for v in lp.data.vertices]})
        btn = K.mat(f"{nm}_Button", (0.08, 0.06, 0.03), rough=0.3)
        for i, z in enumerate((c["spine"] + 0.06, c["spine"] - 0.03)):
            hit, nrm = K_surf(bvh, 0.012, z)
            bt = K.ellipsoid(f"{nm}_Button{i}", hit - V((0, 0.004, 0)), (0.009, 0.004, 0.009), coll, mats=(btn,), seg=12, rings=8)
            K.skin_to(bt, arm, {"Spine" if z > c["spine"] else "Hips": [(v.index, 1.0) for v in bt.data.vertices]})
        # book (held in the left hand)
        bk = K.mat(f"{nm}_BookCover", (0.42, 0.28, 0.16), rough=0.6)
        pg = K.mat(f"{nm}_BookPages", (0.93, 0.89, 0.78), rough=0.8)
        wr, d, n, sv = frame_hand(c, 1)
        book = K.rounded_box(f"{nm}_Book", (0.019, 0.085, 0.118), coll, mats=(bk,), levels=1)
        pages = K.rounded_box(f"{nm}_BookPages", (0.016, 0.08, 0.113), coll, mats=(pg,), levels=1, center=(0, -0.008, 0))
        for ob in (book, pages):
            K.transform_obj(ob, Matrix.Translation(wr + d * 0.07 - n * 0.032 + V((0, 0.03, 0.0))) @
                            Matrix.Rotation(math.radians(-12), 4, "Y"))
            K.rigid(ob, arm, "Wrist.L")
    else:
        # zip, chest pockets, collar, PDO emblem (left chest), reflective strips via shader
        for s, g in SIDES:
            pk = K.rounded_box(f"{nm}_Pocket.{s}", (0.04, 0.004, 0.045), coll, mats=(cloth2,), levels=1)
            hit, nrm = K_surf(bvh, g * 0.085, c["chest"] + 0.03)
            K.transform_obj(pk, Matrix.Translation(hit + V((0, -0.002, 0))) @ V((0, -1, 0)).rotation_difference(-nrm).to_matrix().to_4x4())
            K.skin_to(pk, arm, {"Chest": [(v.index, 1.0) for v in pk.data.vertices]})
        zp = []
        for i in range(30):
            z = c["pelvis"] - 0.05 + (c["neckb"] - c["pelvis"]) * i / 29
            hit, nrm = K_surf(bvh, 0.0, z)
            zp.append(hit - V((0, 0.0025, 0)))
        zip_, *_ = K.tube(f"{nm}_Zip", zp, [0.0035] * 30, coll, mats=(cloth2,), seg=6, step=0.01, flat=0.4, up=V((0, -1, 0)))
        K.weight_by_bones(zip_, arm, ["Hips", "Spine", "Chest"], power=5, top=2)
        K.skin_to(zip_, arm)
        col_, *_ = K.tube(f"{nm}_Collar", [(0.07 * math.sin(a), 0.055 * math.cos(a) - 0.005, c["neckb"] + 0.012)
                                            for a in [math.radians(x) for x in range(-150, 151, 10)]],
                          [0.016] * 31, coll, mats=(cloth,), seg=10, cap=True, flat=0.35, up=V((0, 0, 1)))
        K.skin_to(col_, arm, {"Chest": [(v.index, 1.0) for v in col_.data.vertices]})
        if emblem_png:
            em = disc(f"{nm}_PDO_Emblem", 0.036, coll, (K.image_mat(f"{nm}_EmblemMat", emblem_png),))
            hit, nrm = K_surf(bvh, 0.085, c["chest"] + 0.06)
            q = V((0, -1, 0)).rotation_difference(nrm)
            em.matrix_world = Matrix.Translation(hit + nrm * 0.0035) @ q.to_matrix().to_4x4()
            K.apply_world(em)
            K.skin_to(em, arm, {"Chest": [(v.index, 1.0) for v in em.data.vertices]})
        _reflective_strips(body, cloth, c, J, arm)
        for o in coll.objects:
            if o.name.startswith(f"{nm}_SunLens") or o.name.startswith(f"{nm}_SunTemple") or o.name == f"{nm}_SunBridge":
                o["eyewear"] = "sunglasses"
        for o in coll.objects:
            if o.name.startswith(f"{nm}_Beard") or o.name.startswith(f"{nm}_Moustache"):
                o["beard"] = True

    # ---- IK + constraints
    setup_constraints(arm)
    arm["build"] = "procedural v1"
    return arm


def K_surf(bvh, x, z):
    hit = bvh.ray_cast(V((x, -1.0, z)), V((0, 1, 0)))
    return hit[0], hit[1]


def _place_on_body(ob, bvh, x, z, inset=0.002, tilt=0.0):
    """Conform a front panel to the body's front surface (project every vertex)."""
    for v in ob.data.vertices:
        h = bvh.ray_cast(V((v.co.x, -1.0, v.co.z)), V((0, 1, 0)))
        if h[0] is not None:
            v.co.y = h[0].y - inset - max(0.0, (-0.4 - 0) * 0)
    if tilt:
        c = V((x, 0, z))
        K.transform_obj(ob, Matrix.Translation(c) @ Matrix.Rotation(math.radians(tilt), 4, "Y") @ Matrix.Translation(-c))
        for v in ob.data.vertices:
            h = bvh.ray_cast(V((v.co.x, -1.0, v.co.z)), V((0, 1, 0)))
            if h[0] is not None:
                v.co.y = h[0].y - inset


def _reflective_strips(body, cloth, c, J, arm):
    """Crisp reflective bands: a UV map stores (coordinate along limb, limb id); the shader masks bands."""
    me = body.data
    uv = me.uv_layers.new(name="Bands")
    limbs = {1: ("sh.L", "wr.L"), 2: ("sh.R", "wr.R"), 3: ("hip.L", "an.L"), 4: ("hip.R", "an.R")}
    vid = {}
    for v in me.vertices:
        best = (0, v.co.z)
        bestd = 9
        for k, (a, b_) in limbs.items():
            d, t = K.seg_dist(v.co, J[a], J[b_])
            if d < bestd:
                bestd, best = d, (k, t)
        # torso if closer to the body axis than to any limb
        dt, _ = K.seg_dist(v.co, J["pelvis"], J["neckb"])
        lim = 0.0
        if dt * 0.85 < bestd or v.co.z > J["sh.L"].z - 0.02 and abs(v.co.x) < J["sh.L"].x - 0.02:
            vid[v.index] = (0, v.co.z)
        else:
            vid[v.index] = best
    for poly in me.polygons:
        ks = [vid[me.vertices[i].index][0] for i in poly.vertices]
        k = max(set(ks), key=ks.count)
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            kk, t = vid[vi]
            if kk != k:   # vertex belongs to another region: recompute its coordinate in this face's region
                t = me.vertices[vi].co.z if k == 0 else K.seg_dist(me.vertices[vi].co, J[limbs[k][0]], J[limbs[k][1]])[1]
            uv.data[li].uv = (t, k / 10.0)
    # shader: mix strip colour where bands match
    nt = cloth.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    base = bsdf.inputs["Base Color"].default_value[:]
    uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "Bands"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uvn.outputs["UV"], sep.inputs["Vector"])
    # bands: (limb id, centre, half width)   arms: t 0..1 along shoulder->wrist; legs t 0..1 hip->ankle; torso: z
    bands = [(1, 0.40, 0.035), (2, 0.40, 0.035), (1, 0.80, 0.035), (2, 0.80, 0.035),
             (3, 0.47, 0.022), (4, 0.47, 0.022), (3, 0.80, 0.022), (4, 0.80, 0.022),
             (0, c["chest"] + 0.075, 0.016), (0, c["pelvis"] + 0.13, 0.014)]
    acc = None
    for lid, cen, hw in bands:
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "COMPARE"
        m1.inputs[1].default_value = lid / 10.0; m1.inputs[2].default_value = 0.04
        nt.links.new(sep.outputs["Y"], m1.inputs[0])
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "COMPARE"
        m2.inputs[1].default_value = cen; m2.inputs[2].default_value = hw
        nt.links.new(sep.outputs["X"], m2.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"
        nt.links.new(m1.outputs[0], mm.inputs[0]); nt.links.new(m2.outputs[0], mm.inputs[1])
        if acc is None:
            acc = mm
        else:
            mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
            nt.links.new(acc.outputs[0], mx.inputs[0]); nt.links.new(mm.outputs[0], mx.inputs[1]); acc = mx
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = base
    mix.inputs["B"].default_value = (0.78, 0.8, 0.8, 1)
    nt.links.new(acc.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    rmix = nt.nodes.new("ShaderNodeMath"); rmix.operation = "MULTIPLY_ADD"
    rmix.inputs[1].default_value = -0.5; rmix.inputs[2].default_value = 0.82
    nt.links.new(acc.outputs[0], rmix.inputs[0]); nt.links.new(rmix.outputs[0], bsdf.inputs["Roughness"])


def setup_constraints(arm):
    pbs = arm.pose.bones
    for s, g in SIDES:
        ik = pbs[f"Knee.{s}"].constraints.new("IK")
        ik.target = arm; ik.subtarget = f"IK.Foot.{s}"
        ik.pole_target = arm; ik.pole_subtarget = f"Pole.Knee.{s}"
        ik.chain_count = 2
        cr = pbs[f"Ankle.{s}"].constraints.new("COPY_ROTATION")
        cr.target = arm; cr.subtarget = f"IK.Foot.{s}"
        ika = pbs[f"Elbow.{s}"].constraints.new("IK")
        ika.target = arm; ika.subtarget = f"IK.Hand.{s}"
        ika.pole_target = arm; ika.pole_subtarget = f"Pole.Elbow.{s}"
        ika.chain_count = 2; ika.influence = 0.0; ika.name = "IK_Arm"
        for e in ("Eye",):
            dt = pbs[f"{e}.{s}"].constraints.new("DAMPED_TRACK")
            dt.target = arm; dt.subtarget = "Look.Target"; dt.track_axis = "TRACK_Y"
    # calibrate pole angles so the IK chain reproduces the rest pose exactly
    for s, _ in SIDES:
        for chain, ikname, bones in ((f"Knee.{s}", "IK", (f"Hip.{s}", f"Knee.{s}")),
                                     (f"Elbow.{s}", "IK_Arm", (f"Shoulder.{s}", f"Elbow.{s}"))):
            con = pbs[chain].constraints[ikname]
            infl = con.influence
            con.influence = 1.0
            best = None
            for deg in range(-180, 181, 5):
                con.pole_angle = math.radians(deg)
                bpy.context.view_layer.update()
                err = sum((pbs[b].matrix.to_3x3() - arm.data.bones[b].matrix_local.to_3x3()).median_scale
                          if False else _merr(pbs[b], arm.data.bones[b]) for b in bones)
                if best is None or err < best[0]:
                    best = (err, deg)
            for deg in [best[1] + x * 0.5 for x in range(-10, 11)]:
                con.pole_angle = math.radians(deg)
                bpy.context.view_layer.update()
                err = sum(_merr(pbs[b], arm.data.bones[b]) for b in bones)
                if err < best[0]:
                    best = (err, deg)
            con.pole_angle = math.radians(best[1])
            con.influence = infl
    bpy.context.view_layer.update()


def _merr(pb, b):
    return (pb.matrix.to_3x3().to_quaternion().rotation_difference(b.matrix_local.to_3x3().to_quaternion())).angle
