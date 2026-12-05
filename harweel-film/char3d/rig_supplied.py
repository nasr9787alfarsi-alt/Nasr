"""Skeletal rig for the user's supplied (approved) Teacher / Engineer meshes.

- Named hierarchical armature (Root, Hips, Spine, Chest, Neck, Head, Jaw, Eye/EyeLook, Brow, Cheek,
  Clavicle, Shoulder, Elbow, Wrist, Thumb/Index/Middle/Ring/Pinky .01/.02, Hip, Knee, Ankle, Toe)
  + controls (IK.Foot.*, Pole.Knee.*, IK.Hand.*, Pole.Elbow.*, Look.Target, Face).
- Skin weights: every supplied part is bound to its anatomical bones, with distance-blended weights
  across joints (sleeves, legs, torso) and rigid binding for small accessories.
- Face: jaw, eye look, blink (eye scale), brows, cheeks, and mouth shape keys driven by Face props.
- Technical corrections (documented): finger/thumb parts reshaped into bendable two-segment fingers
  in the same rounded style and material; lower trouser legs extended to meet the shoes.
Character faces -Y; character's LEFT = +X (the pack's "R_" parts).
"""
import math
import bpy
from mathutils import Vector, Matrix
import rigkit as K

V = Vector
SIDES = (("L", 1), ("R", -1))


def side_of(name):
    """Map the pack's part naming to anatomical side (.L = +X)."""
    if "_L_" in name or name.endswith("_L") or name.endswith("_-1"):
        return "R" if not name.endswith("_L") else "R"
    if "_R_" in name or name.endswith("_R") or name.endswith("_1"):
        return "L"
    return None


def ctr(o):
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    return sum(vs, V()) / len(vs)


def joints(byname, P):
    g = lambda n: ctr(byname[f"{P}_{n}"])
    J = {}
    waist = g("Jacket_Waist" if P == "Teacher" else "Coverall_Waist")
    J["pelvis"] = V((0, 0, waist.z - 0.07))
    J["spine"] = V((0, 0, waist.z + 0.08))
    J["chest"] = V((0, 0, 1.26))
    J["neckb"] = V((0, 0, 1.43))
    J["neckt"] = V((0, 0, 1.52))
    J["top"] = V((0, 0, 1.88))
    for s, sg in SIDES:
        pk = "R" if s == "L" else "L"            # pack naming is mirrored
        el = g(f"{pk}_Elbow")
        cuff = g(f"{pk}_Cuff" if P == "Teacher" else f"{pk}_GloveCuff")
        palm = g(f"{pk}_Palm" if P == "Teacher" else f"{pk}_GlovePalm")
        knee = g(f"{pk}_Knee")
        J[f"clav.{s}"] = V((sg * 0.03, 0, 1.40))
        J[f"sh.{s}"] = V((sg * 0.19, 0, 1.352))
        J[f"el.{s}"] = V((el.x, el.y, el.z))
        J[f"wr.{s}"] = V((cuff.x + sg * 0.03, cuff.y, cuff.z - 0.01))
        J[f"hand.{s}"] = V((palm.x + sg * 0.065, palm.y, palm.z - 0.02))
        J[f"hip.{s}"] = V((sg * 0.115, 0, waist.z - 0.07))
        J[f"kn.{s}"] = V((knee.x, knee.y, knee.z))
        J[f"an.{s}"] = V((sg * 0.115, -0.01, 0.17))
        J[f"ball.{s}"] = V((sg * 0.115, -0.15, 0.07))
        J[f"toe.{s}"] = V((sg * 0.115, -0.26, 0.07))
    return J


def hand_frame(J, s, sg):
    """T-pose hand: fingers point outward (+/-X) and slightly down; palm faces back (+Y);
    thumb on the lower edge."""
    d = (J[f"hand.{s}"] - J[f"wr.{s}"]).normalized()
    n = V((0, 1, 0))
    n = (n - d * n.dot(d)).normalized()
    lat = d.cross(n).normalized()         # spread axis
    if lat.z > 0:
        lat = -lat                         # 'lat' points down (toward the thumb side)
    return d, n, lat


FINGERS = [("Index", 0.022, (0.042, 0.034), 1.0), ("Middle", 0.0, (0.046, 0.036), 1.03),
           ("Ring", -0.022, (0.042, 0.033), 0.98), ("Pinky", -0.042, (0.033, 0.027), 0.86)]


def bone_table(J):
    B = [dict(name="Root", head=(0, 0, 0), tail=(0, 0.3, 0), deform=False),
         dict(name="Hips", head=J["pelvis"], tail=J["spine"], parent="Root"),
         dict(name="Spine", head=J["spine"], tail=J["chest"], parent="Hips", connect=True),
         dict(name="Chest", head=J["chest"], tail=J["neckb"], parent="Spine", connect=True),
         dict(name="Neck", head=J["neckb"], tail=J["neckt"], parent="Chest", connect=True),
         dict(name="Head", head=J["neckt"], tail=J["top"], parent="Neck", connect=True),
         dict(name="Jaw", head=(0, -0.03, 1.53), tail=(0, -0.17, 1.46), parent="Head", roll_z=(0, 0, 1)),
         dict(name="Face", head=(0, 0.3, 1.9), tail=(0, 0.3, 2.0), parent="Head", deform=False),
         dict(name="Look.Target", head=(0, -1.5, 1.672), tail=(0, -1.5, 1.77), deform=False)]
    for s, sg in SIDES:
        ex = sg * 0.076
        B += [dict(name=f"Eye.{s}", head=(ex, -0.158, 1.672), tail=(ex, -0.21, 1.672), parent="Head", roll_z=(0, 0, 1)),
              dict(name=f"EyeLook.{s}", head=(ex, -0.158, 1.672), tail=(ex, -0.2, 1.672), parent=f"Eye.{s}", roll_z=(0, 0, 1)),
              dict(name=f"Brow.{s}", head=(sg * 0.078, -0.157, 1.717), tail=(sg * 0.078, -0.157, 1.75), parent="Head"),
              dict(name=f"Cheek.{s}", head=(sg * 0.105, -0.137, 1.565), tail=(sg * 0.105, -0.137, 1.6), parent="Head"),
              dict(name=f"Clavicle.{s}", head=J[f"clav.{s}"], tail=J[f"sh.{s}"], parent="Chest"),
              dict(name=f"Shoulder.{s}", head=J[f"sh.{s}"], tail=J[f"el.{s}"], parent=f"Clavicle.{s}", connect=True),
              dict(name=f"Elbow.{s}", head=J[f"el.{s}"], tail=J[f"wr.{s}"], parent=f"Shoulder.{s}", connect=True),
              dict(name=f"Wrist.{s}", head=J[f"wr.{s}"], tail=J[f"hand.{s}"], parent=f"Elbow.{s}", connect=True),
              dict(name=f"Hip.{s}", head=J[f"hip.{s}"], tail=J[f"kn.{s}"], parent="Hips"),
              dict(name=f"Knee.{s}", head=J[f"kn.{s}"], tail=J[f"an.{s}"], parent=f"Hip.{s}", connect=True),
              dict(name=f"Ankle.{s}", head=J[f"an.{s}"], tail=J[f"ball.{s}"], parent=f"Knee.{s}", connect=True, roll_z=(0, 0, 1)),
              dict(name=f"Toe.{s}", head=J[f"ball.{s}"], tail=J[f"toe.{s}"], parent=f"Ankle.{s}", connect=True, roll_z=(0, 0, 1)),
              dict(name=f"IK.Foot.{s}", head=J[f"an.{s}"], tail=J[f"ball.{s}"], deform=False, roll_z=(0, 0, 1)),
              dict(name=f"Pole.Knee.{s}", head=(sg * 0.115, -0.7, J[f"kn.{s}"].z), tail=(sg * 0.115, -0.7, J[f"kn.{s}"].z + 0.08),
                   parent="Root", deform=False),
              dict(name=f"IK.Hand.{s}", head=J[f"wr.{s}"], tail=J[f"hand.{s}"], parent="Root", deform=False),
              dict(name=f"Pole.Elbow.{s}", head=(J[f"el.{s}"].x, 0.5, J[f"el.{s}"].z), tail=(J[f"el.{s}"].x, 0.5, J[f"el.{s}"].z + 0.08),
                   parent="Root", deform=False)]
        d, n, lat = hand_frame(J, s, sg)
        knuck = J[f"hand.{s}"] - d * 0.012
        for fname, off, segs, _ in FINGERS:
            p = knuck - lat * off + n * 0.0
            dd = (d - lat * off * 0.8).normalized()
            for k, L in enumerate(segs):
                q = p + dd * L
                B.append(dict(name=f"{fname}.0{k + 1}.{s}", head=tuple(p), tail=tuple(q),
                              parent=(f"Wrist.{s}" if k == 0 else f"{fname}.0{k}.{s}"), connect=k > 0, roll_z=tuple(-n)))
                p = q
        p = J[f"wr.{s}"] + d * 0.035 + lat * 0.035 + n * 0.012
        td = (d * 0.6 + lat * 0.65 + n * 0.35).normalized()
        for k, L in enumerate((0.036, 0.032)):
            q = p + td * L
            B.append(dict(name=f"Thumb.0{k + 1}.{s}", head=tuple(p), tail=tuple(q),
                          parent=(f"Wrist.{s}" if k == 0 else f"Thumb.0{k}.{s}"), connect=k > 0, roll_z=tuple(-n)))
            p = q
            td = (td + d * 0.3).normalized()
    return B


def named_axes(arm, J):
    ax = {}
    for s, sg in SIDES:
        ax[f"Shoulder.{s}"] = {"down": (0, sg, 0), "fwd": (0, 0, -sg), "fwdx": (-1, 0, 0), "swing": (-1, 0, 0)}
        ax[f"Clavicle.{s}"] = {"up": (0, -sg, 0), "fwd": (0, 0, -sg)}
        ax[f"Elbow.{s}"] = {"bend": (0, 0, -sg), "twist": (sg, 0, 0), "raise": (0, -sg, 0)}
        d, n, lat = hand_frame(J, s, sg)
        ax[f"Wrist.{s}"] = {"twist": tuple(d), "flex": tuple(d.cross(n).normalized()), "side": tuple(n)}
        for fname, *_ in FINGERS + [("Thumb",)]:
            for k in (1, 2):
                bn = f"{fname}.0{k}.{s}"
                b = arm.data.bones[bn]
                bd = (b.tail_local - b.head_local).normalized()
                ax[bn] = {"curl": tuple(bd.cross(n).normalized()), "spread": tuple(n)}
    for bn in ("Root", "Hips", "Spine", "Chest", "Neck", "Head"):
        ax[bn] = {"nod": (1, 0, 0), "turn": (0, 0, 1), "tilt": (0, 1, 0)}
    ax["Jaw"] = {"open": (1, 0, 0)}
    ax["Brow.L"] = {"tilt": (0, 1, 0)}
    ax["Brow.R"] = {"tilt": (0, -1, 0)}
    arm["axes"] = ax


# ------------------------------------------------------------------ technical mesh corrections
def rebuild_fingers(byname, P, arm, J):
    """Reshape the pack's mitten-finger parts into two-segment fingers (same material/colour)."""
    glove = P == "Engineer"
    for s, sg in SIDES:
        pk = "R" if s == "L" else "L"
        names = [f"{P}_{pk}_{'Glove' if glove else ''}Finger_{i}" for i in range(4)]
        tname = f"{P}_{pk}_{'Glove' if glove else ''}Thumb"
        r0 = 0.0145 if glove else 0.0135
        for (fname, off, segs, rs), on in zip(FINGERS, names):
            o = byname[on]
            bn = [f"{fname}.0{k}.{s}" for k in (1, 2)]
            pts = [arm.data.bones[bn[0]].head_local.copy(), arm.data.bones[bn[0]].tail_local.copy(),
                   arm.data.bones[bn[1]].tail_local.copy()]
            pts[0] = pts[0] - (pts[1] - pts[0]).normalized() * 0.03
            _replace_with_tube(o, pts, [r0 * rs * 1.05, r0 * rs, r0 * rs * 0.92], bn, f"Wrist.{s}", 0.03)
        o = byname[tname]
        bn = [f"Thumb.0{k}.{s}" for k in (1, 2)]
        pts = [arm.data.bones[bn[0]].head_local.copy(), arm.data.bones[bn[0]].tail_local.copy(),
               arm.data.bones[bn[1]].tail_local.copy()]
        pts[0] = pts[0] - (pts[1] - pts[0]).normalized() * 0.015
        _replace_with_tube(o, pts, [r0 * 1.25, r0 * 1.12, r0 * 1.0], bn, f"Wrist.{s}", 0.015)


def _replace_with_tube(o, pts, radii, bones, wrist, off0):
    coll = o.users_collection[0]
    t, par, L = K.tube("_tmp", pts, radii, coll, seg=16, step=0.003, up=V((0, 1, 0)))
    old = o.data
    mats = list(old.materials)
    cols = None
    if old.color_attributes:
        ca = old.color_attributes[0]
        cols = (tuple(ca.data[0].color), ca.domain, ca.data_type, ca.name)
    o.data = t.data
    for m in mats:
        o.data.materials.append(m)
    if cols:
        ca = o.data.color_attributes.new(cols[3], cols[2], cols[1])
        for d in ca.data:
            d.color = cols[0]
    bpy.data.objects.remove(t)
    bpy.data.meshes.remove(old)
    for p in o.data.polygons:
        p.use_smooth = True
    # weights along the two finger bones (smooth at the middle joint)
    seg1 = (pts[1] - pts[0]).length
    o.vertex_groups.clear()
    gw = o.vertex_groups.new(name=wrist)
    g = [o.vertex_groups.new(name=b) for b in bones]
    for vi, tt in enumerate(par):
        if tt < off0 * 0.7:
            gw.add([vi], 1.0, "REPLACE"); continue
        x = (tt - seg1) / 0.008
        w2 = max(0.0, min(1.0, 0.5 + 0.5 * x))
        if w2 < 1:
            g[0].add([vi], 1 - w2, "REPLACE")
        if w2 > 0:
            g[1].add([vi], w2, "REPLACE")
    o["corrected"] = "fingers reshaped for articulation"


def extend_trousers(byname, P):
    for s in ("L", "R"):
        o = byname.get(f"{P}_{s}_LowerLeg") or byname.get(f"{P}_{s}_Shin")
        zs = [v.co.z for v in o.data.vertices]
        zmin, zmax = min(zs), max(zs)
        target = 0.155
        cut = zmin + (zmax - zmin) * 0.45
        for v in o.data.vertices:
            if v.co.z < cut:
                t = (cut - v.co.z) / (cut - zmin)
                v.co.z = cut - t * (cut - target)
                # slight flare at the hem so it sits over the shoe
                f = 1 + 0.08 * t
                cx = sum(w.co.x for w in o.data.vertices) / len(o.data.vertices)
                v.co.x = cx + (v.co.x - cx) * f
        o["corrected"] = "hem extended to meet the shoe"


# ------------------------------------------------------------------ binding
def bind(objs, P, arm, J):
    byname = {o.name: o for o in objs}

    def S(o):
        return side_of(o.name)

    for o in objs:
        n = o.name[len(P) + 1:]
        s = S(o)
        allowed, rigid = None, False
        if n.startswith(("L_", "R_")):
            part = n[2:]
            if part.startswith(("Thigh",)):
                allowed = ["Hips", f"Hip.{s}", f"Knee.{s}"]
            elif part.startswith(("Knee",)):
                allowed = [f"Hip.{s}", f"Knee.{s}"]
            elif part.startswith(("LowerLeg", "Shin", "ReflectiveLegBand")):
                allowed = [f"Hip.{s}", f"Knee.{s}"]
            elif part.startswith(("Shoe", "Boot", "Sole", "Tongue", "Lace")):
                allowed = [f"Ankle.{s}", f"Toe.{s}"]
            elif part.startswith(("Cargo",)):
                allowed, rigid = [f"Hip.{s}"], True
            elif part.startswith(("UpperSleeve", "UpperReflect")):
                allowed = [f"Shoulder.{s}", f"Elbow.{s}"]
            elif part.startswith("Elbow"):
                allowed = [f"Shoulder.{s}", f"Elbow.{s}"]
            elif part.startswith(("ForeSleeve", "ForearmReflect")):
                allowed = [f"Shoulder.{s}", f"Elbow.{s}"]
            elif part.startswith(("Cuff", "GloveCuff")):
                allowed = [f"Elbow.{s}", f"Wrist.{s}"]
            elif part.startswith(("Palm", "GlovePalm")):
                allowed, rigid = [f"Wrist.{s}"], True
            elif "Finger" in part or "Thumb" in part:
                continue           # weighted in rebuild_fingers
        elif n.startswith("Book"):
            allowed, rigid = ["Wrist.R"], True
        elif n.startswith(("Jacket_Waist", "Coverall_Waist", "Waist_Seam")):
            allowed = ["Hips", "Spine"]
        elif n.startswith(("Jacket_Torso", "Coverall_Torso")):
            allowed = ["Hips", "Spine", "Chest"]
        elif n.startswith("Neck"):
            allowed = ["Chest", "Neck"]
        elif n.startswith("Oman_Flag"):
            allowed, rigid = ["Shoulder.R"], True
        elif n.startswith("Bow_"):       # bow tie on the collar (see lower_bow_tie)
            allowed, rigid = ["Neck"], True
        elif n.startswith(("BeardChin",)):
            allowed, rigid = ["Jaw"], True
        elif n.startswith(("EyeWhite",)):
            allowed, rigid = [f"Eye.{s}"], True
        elif n.startswith(("Iris", "Pupil", "EyeGlint")):
            allowed, rigid = [f"EyeLook.{s}"], True
        elif n.startswith("Brow"):
            allowed, rigid = [f"Brow.{s}"], True
        elif n.startswith("Cheek"):
            allowed, rigid = [f"Cheek.{s}"], True
        elif n.startswith(("Head", "Ear", "Nose", "Nostril", "Moustache", "Frame", "Temple", "Bridge", "DarkLens",
                           "SideHair", "HairCurl", "BaldCrown", "Helmet", "PDO_Emblem")):
            allowed, rigid = ["Head"], True
        elif n.startswith("BeardJaw"):
            _beard_weights(o)
            K.skin_to(o, arm)
            continue
        elif n.startswith("MouthOpening"):
            _mouth(o, arm)
            continue
        else:   # chest-front accessories: shirt, lapels, bow tie, buttons, pockets, collar, zip, radio, chest emblem
            c = ctr(o)
            allowed = ["Spine", "Chest"] if c.z > 1.1 else ["Hips", "Spine"]
            rigid = o.name.endswith(("Flap_L", "Flap_R")) or "Radio" in n or "Emblem" in n or "Button" in n or "Pocket" in n
        if rigid:
            c = ctr(o)
            if len(allowed) > 1:
                allowed = [min(allowed, key=lambda b: K.seg_dist(c, arm.data.bones[b].head_local, arm.data.bones[b].tail_local)[0])]
            K.skin_to(o, arm, {allowed[0]: [(v.index, 1.0) for v in o.data.vertices]})
        else:
            K.weight_by_bones(o, arm, allowed, power=7.0, top=2)
            K.skin_to(o, arm)


def _beard_weights(o):
    gH = o.vertex_groups.new(name="Head"); gJ = o.vertex_groups.new(name="Jaw")
    for v in o.data.vertices:
        w = max(0.0, min(1.0, (1.53 - v.co.z) / 0.06)) * max(0.0, min(1.0, (0.02 - v.co.y) / 0.06))
        if w < 1:
            gH.add([v.index], 1 - w, "REPLACE")
        if w > 0:
            gJ.add([v.index], w, "REPLACE")


def _mouth(o, arm):
    """Mouth opening: upper half on Head, lower half on Jaw; shape keys for visemes and expressions."""
    c = ctr(o)
    xs = [v.co.x for v in o.data.vertices]
    w = (max(xs) - min(xs)) / 2
    gH = o.vertex_groups.new(name="Head"); gJ = o.vertex_groups.new(name="Jaw")
    for v in o.data.vertices:
        wj = max(0.0, min(1.0, (c.z - v.co.z) / 0.01 + 0.5))
        if wj < 1:
            gH.add([v.index], 1 - wj, "REPLACE")
        if wj > 0:
            gJ.add([v.index], wj, "REPLACE")
    o.shape_key_add(name="Basis")

    def key(name, fn):
        kb = o.shape_key_add(name=name)
        for i, v in enumerate(o.data.vertices):
            p = v.co - c
            kb.data[i].co = c + fn(p)
        kb.slider_max = 1.5
    key("mouth_open", lambda p: V((p.x * 0.92, p.y, p.z * (2.9 if p.z < 0 else 1.6) - 0.004)))
    key("mouth_wide", lambda p: V((p.x * 1.35, p.y, p.z * 0.85)))
    key("mouth_round", lambda p: V((p.x * 0.62, p.y - 0.003, p.z * 1.35)))
    key("smile", lambda p: V((p.x * 1.18, p.y, p.z + 0.011 * (p.x / w) ** 2 - 0.002)))
    key("frown", lambda p: V((p.x * 0.95, p.y, p.z - 0.008 * (p.x / w) ** 2 + 0.002)))
    key("closed", lambda p: V((p.x * 1.02, p.y, p.z * 0.35)))
    K.skin_to(o, arm)
    o["mouth"] = True


def setup_constraints(arm):
    pbs = arm.pose.bones
    for s, _ in SIDES:
        ik = pbs[f"Knee.{s}"].constraints.new("IK")
        ik.target = arm; ik.subtarget = f"IK.Foot.{s}"; ik.pole_target = arm; ik.pole_subtarget = f"Pole.Knee.{s}"
        ik.chain_count = 2
        cr = pbs[f"Ankle.{s}"].constraints.new("COPY_ROTATION"); cr.target = arm; cr.subtarget = f"IK.Foot.{s}"
        ika = pbs[f"Elbow.{s}"].constraints.new("IK"); ika.name = "IK_Arm"
        ika.target = arm; ika.subtarget = f"IK.Hand.{s}"; ika.pole_target = arm; ika.pole_subtarget = f"Pole.Elbow.{s}"
        ika.chain_count = 2; ika.influence = 0.0
    # pole-angle calibration so IK reproduces the rest pose
    for s, _ in SIDES:
        for chain, cname, bones in ((f"Knee.{s}", "IK", (f"Hip.{s}", f"Knee.{s}")),
                                    (f"Elbow.{s}", "IK_Arm", (f"Shoulder.{s}", f"Elbow.{s}"))):
            con = pbs[chain].constraints[cname]
            infl = con.influence; con.influence = 1.0
            best = None
            for deg in list(range(-180, 181, 5)):
                con.pole_angle = math.radians(deg); bpy.context.view_layer.update()
                err = sum(_merr(pbs[b], arm.data.bones[b]) for b in bones)
                if best is None or err < best[0]:
                    best = (err, deg)
            for deg in [best[1] + x * 0.5 for x in range(-10, 11)]:
                con.pole_angle = math.radians(deg); bpy.context.view_layer.update()
                err = sum(_merr(pbs[b], arm.data.bones[b]) for b in bones)
                if err < best[0]:
                    best = (err, deg)
            con.pole_angle = math.radians(best[1]); con.influence = infl
    bpy.context.view_layer.update()


def _merr(pb, b):
    return pb.matrix.to_3x3().to_quaternion().rotation_difference(b.matrix_local.to_3x3().to_quaternion()).angle


def face_props(arm, mouth):
    pb = arm.pose.bones["Face"]
    for k in ("mouth_open", "mouth_wide", "mouth_round", "smile", "frown", "closed"):
        pb[k] = 0.0
        pb.id_properties_ui(k).update(min=0.0, max=1.5, soft_min=0.0, soft_max=1.0)
        K.add_shape_driver(mouth.data.shape_keys.key_blocks[k], arm, k)


def lower_bow_tie(byname, P, dz=-0.105, dy=0.012):
    """Technical placement fix: the pack's bow tie sits inside the beard (z 1.448). The reference sheet shows it on
    the shirt collar just below the beard, so the three bow parts are moved down onto the collar (shape unchanged)."""
    for n in ("Bow_Knot", "Bow_Left", "Bow_Right"):
        o = byname.get(f"{P}_{n}")
        if o:
            for v in o.data.vertices:
                v.co.z += dz
                v.co.y += dy


def place_flag_patch(byname, P):
    """Technical placement fix: the pack's Oman flag patch sits inside the right upper sleeve (invisible).
    The reference sheet shows it on the outside of the upper arm, so the three flag parts are turned 90 degrees
    and seated on the sleeve's outer surface (rest pose: sleeve top), shape and colours unchanged."""
    from mathutils import Matrix
    base = byname.get(f"{P}_Oman_Flag_Base")
    if not base:
        return
    c0 = ctr(base)
    R = Matrix.Rotation(math.radians(90), 3, "Y")
    dst = Vector((-0.30, c0.y, 1.449))
    for n in ("Oman_Flag_Base", "Oman_Flag_Green", "Oman_Flag_Red"):
        o = byname.get(f"{P}_{n}")
        if o:
            for v in o.data.vertices:
                v.co = R @ (v.co - c0) + dst


def build(objs, P, coll):
    byname = {o.name: o for o in objs}
    J = joints(byname, P)
    arm = K.build_armature(f"{P}_Rig", bone_table(J), coll)
    named_axes(arm, J)
    arm["character"] = P
    for b in arm.data.bones:
        if b.name.startswith(("IK.", "Pole.", "Look", "Face", "Root")):
            b.color.palette = "THEME09"
    rebuild_fingers(byname, P, arm, J)
    for s in ("L", "R"):
        pk = "R" if s == "L" else "L"
        for i in range(4):
            K.skin_to(byname[f"{P}_{pk}_{'Glove' if P == 'Engineer' else ''}Finger_{i}"], arm)
        K.skin_to(byname[f"{P}_{pk}_{'Glove' if P == 'Engineer' else ''}Thumb"], arm)
    extend_trousers(byname, P)
    lower_bow_tie(byname, P)
    place_flag_patch(byname, P)
    bind(objs, P, arm, J)
    mouth = byname[f"{P}_MouthOpening"]
    face_props(arm, mouth)
    setup_constraints(arm)
    # Damped-track eyes to Look.Target
    for s, _ in SIDES:
        dt = arm.pose.bones[f"EyeLook.{s}"].constraints.new("DAMPED_TRACK")
        dt.target = arm; dt.subtarget = "Look.Target"; dt.track_axis = "TRACK_Y"; dt.influence = 0.6
    # ground contact: the pack's soles sit a few cm above its origin; drop the whole rig (object level only)
    low = min((o.matrix_world @ v.co).z for o in objs if o.type == "MESH" and
              any(s in o.name for s in ("Shoe", "Boot", "Sole")) for v in o.data.vertices)
    arm.location.z -= low
    arm["ground_offset"] = low
    return arm, J
