"""V3 rig: quad retopology of the deforming meshes, skeleton (body, IK/FK, 3-joint fingers, face), smooth skinning,
facial shape keys (expressions + visemes) driven from the `Face` control bone, eyelid and eye controls."""
import math
import os
import numpy as np
import bpy, bmesh
from mathutils import Vector as V, Matrix
import rigkit as K
import heads_v3 as H
import bodies_v3 as B
from rig_supplied import setup_constraints

SIDES = B.SIDES
nrm = B.nrm

# ------------------------------------------------------------------ retopology


def retopo(ob, target_faces, keep_detail=True, subdiv=1):
    """QuadriFlow quad remesh of a sculpt, then subdivide + project back onto the sculpt so detail is kept.
    Returns the new all-quad object (same name, same materials); the sculpt is removed."""
    name = ob.name
    hi = ob
    lo = ob.copy(); lo.data = ob.data.copy()
    for c in ob.users_collection:
        c.objects.link(lo)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    bpy.context.view_layer.objects.active = lo; lo.select_set(True)
    # QuadriFlow refuses non-manifold input (marching cubes can pinch where two forms touch): voxel-remesh first
    bm = bmesh.new(); bm.from_mesh(lo.data)
    bad = (sum(1 for e in bm.edges if len(e.link_faces) > 2 or not e.link_faces)          # open borders are fine
           + sum(1 for v in bm.verts if not v.is_manifold and not v.is_boundary)
           + sum(1 for e in bm.edges if len(e.link_loops) == 2 and e.link_loops[0].vert == e.link_loops[1].vert))
    bm.free()
    if bad:
        lo.data.remesh_voxel_size = float(os.environ.get("VOXEL", 0.0022))
        lo.data.use_remesh_fix_poles = True
        with bpy.context.temp_override(object=lo, active_object=lo, selected_objects=[lo], selected_editable_objects=[lo]):
            bpy.ops.object.voxel_remesh()
        print(f"retopo {name}: {bad} non-manifold elements -> voxel remesh, {len(lo.data.polygons)} faces", flush=True)
    n_in = len(lo.data.polygons)
    with bpy.context.temp_override(object=lo, active_object=lo, selected_objects=[lo], selected_editable_objects=[lo]):
        bpy.ops.object.quadriflow_remesh(target_faces=int(target_faces), use_mesh_symmetry=False, use_preserve_sharp=False,
                                         use_preserve_boundary=True, smooth_normals=False, seed=1)
    if len(lo.data.polygons) > 3 * target_faces or len(lo.data.polygons) == n_in:
        # retry once on a clean voxel surface (fixes inconsistent normals / pinched vertices)
        lo.data.remesh_voxel_size = float(os.environ.get("VOXEL", 0.0022)) * (0.5 if "Head" in name else 1.0)
        with bpy.context.temp_override(object=lo, active_object=lo, selected_objects=[lo], selected_editable_objects=[lo]):
            bpy.ops.object.voxel_remesh()
            n_in = len(lo.data.polygons)
            print(f"retopo {name}: QuadriFlow retry after voxel remesh ({n_in} faces)", flush=True)
            bpy.ops.object.quadriflow_remesh(target_faces=int(target_faces), use_mesh_symmetry=False, use_preserve_sharp=False,
                                             use_preserve_boundary=True, smooth_normals=False, seed=2)
    if len(lo.data.polygons) > 3 * target_faces or len(lo.data.polygons) == n_in:
        raise RuntimeError(f"QuadriFlow failed on {name}: {n_in} -> {len(lo.data.polygons)} faces")
    if keep_detail:
        if subdiv:
            m = lo.modifiers.new("sub", "SUBSURF"); m.levels = subdiv; m.render_levels = subdiv
        m = lo.modifiers.new("proj", "SHRINKWRAP"); m.target = hi; m.wrap_method = "NEAREST_SURFACEPOINT"
        dg = bpy.context.evaluated_depsgraph_get()
        ev = lo.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        old = lo.data; lo.modifiers.clear(); lo.data = me; bpy.data.meshes.remove(old)
    for p in lo.data.polygons:
        p.use_smooth = True
    # carry over vertex colours by nearest sculpt vertex
    if hi.data.color_attributes:
        src = np.array([v.co for v in hi.data.vertices])
        sa = hi.data.color_attributes[0]
        sc = np.zeros(len(src) * 4, np.float32); sa.data.foreach_get("color", sc); sc = sc.reshape(-1, 4)
        from scipy.spatial import cKDTree
        idx = cKDTree(src).query(np.array([v.co for v in lo.data.vertices]))[1]
        if lo.data.color_attributes:
            for a in list(lo.data.color_attributes):
                lo.data.color_attributes.remove(a)
        at = lo.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", sc[idx].ravel())
    lo.data.materials.clear()
    for m in hi.data.materials:
        lo.data.materials.append(m)
    bpy.data.objects.remove(hi)
    lo.name = name; lo.data.name = name
    return lo


# ------------------------------------------------------------------ skeleton


def bone_table(C):
    J = C["J"]; kind = C["kind"]
    h = J["head"]; hs = C["hs"]
    E = C["eyes"]
    T = lambda p: tuple(np.asarray(p, float))
    B_ = [dict(name="Root", head=(0, 0, 0), tail=(0, 0.3, 0), deform=False),
          dict(name="Hips", head=T(J["pelvis"]), tail=T(J["spine"]), parent="Root"),
          dict(name="Spine", head=T(J["spine"]), tail=T(J["chest"]), parent="Hips", connect=True),
          dict(name="Chest", head=T(J["chest"]), tail=T(J["neckb"]), parent="Spine", connect=True),
          dict(name="Neck", head=T(J["neckb"]), tail=T(J["neckt"]), parent="Chest", connect=True),
          dict(name="Head", head=T(J["neckt"]), tail=T(J["top"]), parent="Neck", connect=True),
          dict(name="Jaw", head=T(h + np.array((0, -0.012, -0.03)) * hs), tail=T(h + np.array((0, -0.11, -0.115)) * hs), parent="Head", roll_z=(0, 0, 1)),
          dict(name="Face", head=T(h + (0, 0.25, 0.25)), tail=T(h + (0, 0.25, 0.32)), parent="Head", deform=False),
          dict(name="Look.Target", head=(0, -1.5, float(h[2] + E.c[0][2] * hs)), tail=(0, -1.5, float(h[2] + E.c[0][2] * hs + 0.08)), deform=False)]
    for s, sg in SIDES:
        ec = h + E.c[0 if s == "L" else 1] * hs
        B_ += [dict(name=f"Eye.{s}", head=T(ec), tail=T(ec + (0, -0.04, 0)), parent="Head", roll_z=(0, 0, 1)),
               dict(name=f"Lid_up.{s}", head=T(ec), tail=T(ec + (0, -0.03, 0.006)), parent="Head", roll_z=(0, 0, 1)),
               dict(name=f"Lid_low.{s}", head=T(ec), tail=T(ec + (0, -0.03, -0.006)), parent="Head", roll_z=(0, 0, 1)),
               dict(name=f"Brow.{s}", head=T(C["brow_c"][s]), tail=T(C["brow_c"][s] + (0, 0, 0.025)), parent="Head"),
               dict(name=f"Clavicle.{s}", head=T(J[f"clav.{s}"]), tail=T(J[f"sh.{s}"]), parent="Chest"),
               dict(name=f"Shoulder.{s}", head=T(J[f"sh.{s}"]), tail=T(J[f"el.{s}"]), parent=f"Clavicle.{s}", connect=True),
               dict(name=f"Elbow.{s}", head=T(J[f"el.{s}"]), tail=T(J[f"wr.{s}"]), parent=f"Shoulder.{s}", connect=True),
               dict(name=f"Hip.{s}", head=T(J[f"hip.{s}"]), tail=T(J[f"kn.{s}"]), parent="Hips"),
               dict(name=f"Knee.{s}", head=T(J[f"kn.{s}"]), tail=T(J[f"an.{s}"]), parent=f"Hip.{s}", connect=True),
               dict(name=f"Ankle.{s}", head=T(J[f"an.{s}"]), tail=T(J[f"ball.{s}"]), parent=f"Knee.{s}", connect=True, roll_z=(0, 0, 1)),
               dict(name=f"Toe.{s}", head=T(J[f"ball.{s}"]), tail=T(J[f"toe.{s}"]), parent=f"Ankle.{s}", connect=True, roll_z=(0, 0, 1)),
               dict(name=f"IK.Foot.{s}", head=T(J[f"an.{s}"]), tail=T(J[f"ball.{s}"]), deform=False, roll_z=(0, 0, 1)),
               dict(name=f"Pole.Knee.{s}", head=(sg * 0.11, -0.7, float(J[f"kn.{s}"][2])), tail=(sg * 0.11, -0.7, float(J[f"kn.{s}"][2]) + 0.08),
                    parent="Root", deform=False)]
        o, d, v, w = B.hand_frame(J, s)
        hp = C["hand_pts"][s]
        hand_end = (hp["Middle"][0][0])
        B_ += [dict(name=f"Wrist.{s}", head=T(J[f"wr.{s}"]), tail=T(hand_end), parent=f"Elbow.{s}", connect=True, roll_z=T(-w)),
               dict(name=f"IK.Hand.{s}", head=T(J[f"wr.{s}"]), tail=T(hand_end), parent="Root", deform=False, roll_z=T(-w)),
               dict(name=f"Pole.Elbow.{s}", head=T(J[f"el.{s}"] + (0, 0.45, 0)), tail=T(J[f"el.{s}"] + (0, 0.45, 0.08)), parent="Root", deform=False)]
        for fname, (pts, r) in hp.items():
            for k in range(3):
                B_.append(dict(name=f"{fname}.0{k + 1}.{s}", head=T(pts[k]), tail=T(pts[k + 1]),
                               parent=(f"Wrist.{s}" if k == 0 else f"{fname}.0{k}.{s}"), connect=k > 0, roll_z=T(-w)))
    return B_


def named_axes(arm, C):
    J = C["J"]
    ax = {}
    for s, sg in SIDES:
        ax[f"Shoulder.{s}"] = {"down": (0, sg, 0), "fwd": (0, 0, -sg), "fwdx": (-1, 0, 0), "swing": (-1, 0, 0)}
        ax[f"Clavicle.{s}"] = {"up": (0, -sg, 0), "fwd": (0, 0, -sg)}
        f = nrm(J[f"wr.{s}"] - J[f"el.{s}"])
        ax[f"Elbow.{s}"] = {"bend": tuple(nrm(np.cross(f, (0, -1, 0)))), "twist": tuple(f * sg), "raise": (0, -sg, 0)}
        o, d, v, w = B.hand_frame(J, s)
        ax[f"Wrist.{s}"] = {"twist": tuple(d * sg), "flex": tuple(nrm(np.cross(d, w))), "side": tuple(nrm(np.cross(d, v)))}
        for fname in ("Index", "Middle", "Ring", "Pinky", "Thumb"):
            for k in (1, 2, 3):
                bn = f"{fname}.0{k}.{s}"
                b = arm.data.bones[bn]
                bd = np.array(b.tail_local - b.head_local); bd = bd / np.linalg.norm(bd)
                ax[bn] = {"curl": tuple(nrm(np.cross(bd, w))), "spread": tuple(nrm(np.cross(bd, v)))}
        ax[f"Hip.{s}"] = {"fwd": (-1, 0, 0), "out": (0, sg, 0), "turn": (0, 0, 1)}
        ax[f"Knee.{s}"] = {"bend": (1, 0, 0)}
        ax[f"Lid_up.{s}"] = {"close": (1, 0, 0)}
        ax[f"Lid_low.{s}"] = {"close": (-1, 0, 0)}
        ax[f"Brow.{s}"] = {"tilt": (0, sg, 0)}
    for bn in ("Root", "Hips", "Spine", "Chest", "Neck", "Head"):
        ax[bn] = {"nod": (1, 0, 0), "turn": (0, 0, 1), "tilt": (0, 1, 0)}
    ax["Jaw"] = {"open": (1, 0, 0), "side": (0, 0, 1)}
    arm["axes"] = ax


# ------------------------------------------------------------------ skinning


def _neighbors(me):
    n = len(me.vertices)
    e = np.zeros(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
    return n, e


def smooth_weights(W, me, iters=8, lam=0.5):
    n, e = _neighbors(me)
    deg = np.bincount(e.ravel(), minlength=n).astype(float)[:, None]
    for _ in range(iters):
        acc = np.zeros_like(W)
        np.add.at(acc, e[:, 0], W[e[:, 1]]); np.add.at(acc, e[:, 1], W[e[:, 0]])
        W = W * (1 - lam) + lam * acc / np.maximum(deg, 1)
    return W


def seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def skin(ob, arm, bones, power=5.0, top=3, smooth=8, extra=None, masks=None):
    """Distance-to-bone weights (top-k, inverse power), Laplacian-smoothed over the mesh. extra(co)->{bone: w} overrides."""
    me = ob.data
    co = np.array([ob.matrix_world @ v.co for v in me.vertices])
    D = np.stack([seg_dist(co, np.array(arm.data.bones[b].head_local), np.array(arm.data.bones[b].tail_local)) for b in bones], 1)
    W = 1.0 / (D ** power + 1e-12)
    if masks:
        for j, b in enumerate(bones):
            if b in masks:
                W[:, j] *= masks[b](co)
    if top < len(bones):
        thr = np.sort(W, axis=1)[:, -top][:, None]
        W = np.where(W >= thr, W, 0.0)
    W = W / W.sum(1, keepdims=True)
    if smooth:
        W = smooth_weights(W, me, smooth)
        W = W / W.sum(1, keepdims=True)
    names = list(bones)
    if extra:
        ex = extra(co)               # {bone: weight array} -> blended over the result
        tot = sum(ex.values())
        tot = np.clip(tot, 0, 1)
        W = W * (1 - tot)[:, None]
        for b, w in ex.items():
            if b not in names:
                names.append(b); W = np.concatenate([W, np.zeros((len(W), 1))], 1)
            W[:, names.index(b)] += w
    for j, b in enumerate(names):
        g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
        idx = np.nonzero(W[:, j] > 0.002)[0]
        for i in idx:
            g.add([int(i)], float(W[i, j]), "REPLACE")
    K.skin_to(ob, arm)


def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def limb_masks(arm):
    """Keep limb influence off the torso: every bone of an arm (or leg) only weights vertices beyond the
    shoulder (or hip) joint plane, with a soft ramp so the armpit/groin blend stays smooth."""
    m = {}
    for s in "LR":
        for root, chain in ((f"Shoulder.{s}", (f"Shoulder.{s}", f"Elbow.{s}", f"Wrist.{s}")),
                            (f"Hip.{s}", (f"Hip.{s}", f"Knee.{s}", f"Ankle.{s}"))):
            bb = arm.data.bones[root]
            h = np.array(bb.head_local); u = np.array(bb.tail_local) - h; u /= np.linalg.norm(u)
            if root.startswith("Shoulder"):
                # beyond the shoulder plane AND out from the torso side (the A-pose arm hangs close to the ribs)
                sg = 1.0 if s == "L" else -1.0
                mode = os.environ.get("ARMMASK", "both")
                # threshold follows the A-pose arm line down (shoulder -> elbow -> wrist), so the hip/jacket skirt
                # beside the hanging forearm is never arm-weighted
                jz = [arm.data.bones[b].head_local for b in (f"Wrist.{s}", f"Elbow.{s}", f"Shoulder.{s}")]
                zs = np.array([p[2] for p in jz]); xs = np.array([abs(p[0]) for p in jz])

                def lat(co, h=h, sg=sg, zs=zs, xs=xs):
                    line = np.interp(co[:, 2], zs, xs)                 # |x| of the arm axis at this height
                    thr = np.maximum(abs(h[0]) - 0.035, line - 0.115)
                    w = 0.035 + (abs(h[0]) + 0.02 - (abs(h[0]) - 0.035) - 0.035) * (thr == abs(h[0]) - 0.035)
                    return ss(thr, thr + w, sg * co[:, 0])
                pln = lambda co, h=h, u=u: ss(-0.045, 0.07, (co - h) @ u)
                if mode == "lateral":
                    f = (lambda co, lat=lat: 0.01 + 0.99 * lat(co))
                elif mode == "plane":
                    f = (lambda co, pln=pln: 0.01 + 0.99 * pln(co))
                else:
                    f = (lambda co, lat=lat, pln=pln: 0.01 + 0.99 * lat(co) * pln(co))
            else:
                f = (lambda co, h=h, u=u: 0.01 + 0.99 * ss(-0.045, 0.07, (co - h) @ u))
            for b in chain:
                m[b] = f
    return m


def jaw_field(C, full_beard=False):
    h = C["J"]["head"]; F = C["face"]; hs = C["hs"]

    def f(co):
        q = (co - h) / hs
        zm = F.mouth_z
        a = ss(zm + 0.004, zm - 0.01, q[:, 2])                    # below the lip line
        b = ss(0.02, -0.03, q[:, 1])                               # in front of the ears
        c = np.ones(len(q)) if full_beard else ss(-0.185, -0.14, q[:, 2])   # neck stays with the neck
        return a * b * c
    return f


# ------------------------------------------------------------------ facial shape keys

def face_fields(C):
    """Displacement fields in head-local space -> {key: fn(q)->(N,3)} shared by head, beard, moustache, brows."""
    F = C["face"]; ym, zm = F.ys_mouth, F.mouth_z
    w = 0.025 if C["kind"] == "Teacher" else 0.0255

    def g(q, c, r):
        return np.exp(-np.sum(((q - np.asarray(c)) / np.asarray(r)) ** 2, axis=1))[:, None]

    def side(q):
        return np.sign(q[:, 0])[:, None]

    def smile(q):
        corner = sum(g(q, (sg * w, ym, zm), (0.016, 0.02, 0.014)) for sg in (1, -1))
        cheek = sum(g(q, (sg * 0.045, ym + 0.01, zm + 0.04), (0.022, 0.03, 0.02)) for sg in (1, -1))
        d = corner * np.array([0, 0.004, 0.0055]) + corner * side(q) * np.array([0.003, 0, 0])
        return d + cheek * np.array([0, -0.0015, 0.0035])

    def frown(q):
        corner = sum(g(q, (sg * w, ym, zm), (0.014, 0.02, 0.014)) for sg in (1, -1))
        return corner * np.array([0, 0.0, -0.0045])

    def wide(q):
        corner = sum(g(q, (sg * w, ym, zm), (0.018, 0.02, 0.016)) for sg in (1, -1))
        return corner * side(q) * np.array([0.0055, 0, 0]) + corner * np.array([0, 0.002, 0])

    def round_(q):
        lips = g(q, (0, ym, zm), (0.035, 0.02, 0.022))
        return lips * np.array([0, -0.006, 0]) - lips * np.stack([q[:, 0] * 0.32, 0 * q[:, 0], (q[:, 2] - zm) * 0.25], 1)

    def press(q):
        up = g(q, (0, ym, zm + 0.007), (0.03, 0.018, 0.007)); lo = g(q, (0, ym, zm - 0.008), (0.03, 0.018, 0.008))
        return up * np.array([0, -0.0008, -0.0015]) + lo * np.array([0, -0.001, 0.0016])

    def fv(q):
        lo = g(q, (0, ym, zm - 0.008), (0.028, 0.018, 0.009))
        return lo * np.array([0, 0.004, 0.0035])

    def upper_up(q):
        up = g(q, (0, ym, zm + 0.007), (0.026, 0.02, 0.008))
        return up * np.array([0, -0.0005, 0.0025])

    def brow_inner_up(q):
        return sum(g(q, (sg * 0.017, -0.11, 0.037), (0.016, 0.03, 0.014)) for sg in (1, -1)) * np.array([0, 0, 0.0055])

    def brow_down(q):
        b = sum(g(q, (sg * 0.02, -0.11, 0.036), (0.018, 0.03, 0.014)) for sg in (1, -1))
        return b * np.array([0, -0.001, -0.004]) - b * side(q) * np.array([0.002, 0, 0])

    def sneer(q):
        return sum(g(q, (sg * 0.017, ym - 0.008, zm + 0.03), (0.012, 0.02, 0.012)) for sg in (1, -1)) * np.array([0, -0.001, 0.0025])

    return {"smile": smile, "frown": frown, "wide": wide, "round": round_, "press": press, "fv": fv,
            "upper_up": upper_up, "brow_inner_up": brow_inner_up, "brow_down": brow_down, "sneer": sneer}


FACE_KEYS = ("smile", "frown", "wide", "round", "press", "fv", "upper_up", "brow_inner_up", "brow_down", "sneer")


def add_face_keys(objs, C, arm):
    h = C["J"]["head"]
    fields = face_fields(C)
    for ob in objs:
        co = np.array([v.co for v in ob.data.vertices])
        Mw = np.array(ob.matrix_world)
        wco = co @ Mw[:3, :3].T + Mw[:3, 3]
        q = (wco - h) / C["hs"]
        if not ob.data.shape_keys:
            ob.shape_key_add(name="Basis", from_mix=False)
        Minv = np.linalg.inv(Mw[:3, :3])
        for k in FACE_KEYS:
            dsp = fields[k](q) * C["hs"]
            if np.abs(dsp).max() < 1e-5:
                continue
            kb = ob.shape_key_add(name=k, from_mix=False)
            kb.data.foreach_set("co", (co + dsp @ Minv.T).astype(np.float32).ravel())
            kb.slider_min, kb.slider_max = 0.0, 1.5
            K.add_shape_driver(kb, arm, k)


# ------------------------------------------------------------------ build

DEFORM_BODY = ["Hips", "Spine", "Chest", "Neck", "Clavicle.L", "Clavicle.R", "Shoulder.L", "Shoulder.R", "Elbow.L", "Elbow.R",
               "Wrist.L", "Wrist.R", "Hip.L", "Hip.R", "Knee.L", "Knee.R", "Ankle.L", "Ankle.R"]


def finger_bones(s):
    return [f"{f}.0{k}.{s}" for f in ("Index", "Middle", "Ring", "Pinky", "Thumb") for k in (1, 2, 3)]


def build(C, coll, retopo_targets=None):
    """C: dict from char_v3.build_character + kind. Returns the armature object."""
    kind = C["kind"]; J = C["J"]; hd = C["head"]; bd = C["body"]
    C["face"] = H.TF if kind == "Teacher" else H.EF
    C["eyes"] = C["face"].eyes
    C["hand_pts"] = {s: {k: (pts, r) for k, (pts, r) in B.hand_world_points(J, s, B.HAND_SCALE[kind]).items()} for s, _ in SIDES}
    bc = {}
    for s in "LR":
        ob = hd[f"brow.{s}"]
        bb = np.array([ob.matrix_world @ V(c) for c in ob.bound_box]); bc[s] = bb.mean(0)
    C["brow_c"] = bc
    # --- retopology of the main deforming surfaces
    rt = retopo_targets or {}
    for key, n in rt.items():
        src = hd if key in hd else bd
        src[key] = retopo(src[key], n)
    # --- armature
    arm = K.build_armature(f"{kind}_Rig", bone_table(C), coll)
    named_axes(arm, C)
    setup_constraints(arm)
    for s in "LR":
        dt = arm.pose.bones[f"Eye.{s}"].constraints.new("DAMPED_TRACK")
        dt.target = arm; dt.subtarget = "Look.Target"; dt.track_axis = "TRACK_Y"; dt.influence = 1.0
    pb = arm.pose.bones["Face"]
    for k in FACE_KEYS:
        pb[k] = 0.0
        pb.id_properties_ui(k).update(min=0.0, max=1.5, soft_min=0.0, soft_max=1.0)
    # --- skinning
    jf = jaw_field(C)
    headbones = ["Head", "Neck"]
    skin(hd["head"], arm, headbones, top=2, smooth=6, extra=lambda co: {"Jaw": jf(co) * 0.98})
    jb = jaw_field(C, full_beard=True)
    skin(hd["beard"], arm, ["Head"], top=1, smooth=4, extra=lambda co: {"Jaw": jb(co)})
    for k in ("moustache", "hair"):
        if k in hd:
            K.rigid(hd[k], arm, "Head")
    for s in "LR":
        K.rigid(hd[f"brow.{s}"], arm, f"Brow.{s}")
    for o, s in zip(hd["eyes"], "LR"):
        K.rigid(o, arm, f"Eye.{s}")
    for o in hd["lids"]:
        s = o.name[-1]; which = "up" if "_up" in o.name else "low"
        K.rigid(o, arm, f"Lid_{which}.{s}")
    cav, tu, tl, tg = hd["mouth"]
    K.rigid(tu, arm, "Head"); K.rigid(tl, arm, "Jaw"); K.rigid(tg, arm, "Jaw")
    skin(cav, arm, ["Head"], top=1, smooth=0, extra=lambda co: {"Jaw": ss(C["face"].mouth_z * C["hs"] + J["head"][2] + 0.004, C["face"].mouth_z * C["hs"] + J["head"][2] - 0.012, co[:, 2])})
    gl = hd["glasses"] if isinstance(hd["glasses"], list) else [hd["glasses"]]
    for o in gl:
        K.rigid(o, arm, "Head")
    for k in ("helmet", "helmet_band"):
        if k in hd:
            K.rigid(hd[k], arm, "Head")
    if "helmet_emblem" in bd:
        K.rigid(bd["helmet_emblem"], arm, "Head")
    # body garments
    for key in ("jacket", "shirt", "trousers", "coverall", "strips", "chest_emblem", "flag", "cuffs"):
        if key in bd:
            skin(bd[key], arm, DEFORM_BODY, top=3, smooth=10)
    for key in ("bowtie", "buttons", "snaps"):
        if key in bd:
            skin(bd[key], arm, ["Neck", "Chest", "Spine", "Hips"], top=2, smooth=0)
    for o in bd.get("book", []):
        K.rigid(o, arm, "Wrist.R")
    if "radio" in bd:
        for o in bd["radio"]:
            K.rigid(o, arm, "Chest")
    for s in "LR":
        skin(bd[f"hand.{s}"], arm, [f"Elbow.{s}", f"Wrist.{s}"] + finger_bones(s), power=6, top=2, smooth=4)
        for k in ("shoe", "sole"):
            skin(bd[f"{k}.{s}"], arm, [f"Knee.{s}", f"Ankle.{s}", f"Toe.{s}"], top=2, smooth=4)
    # face shape keys (head + facial hair + brows move together)
    keyed = [hd["head"], hd["beard"]] + ([hd["moustache"]] if "moustache" in hd else []) + [hd["brow.L"], hd["brow.R"]]
    add_face_keys(keyed, C, arm)
    arm["kind"] = kind
    return arm
