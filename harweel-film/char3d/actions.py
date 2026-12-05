"""Reusable action library stored in each character file (Blender Actions, fake-user protected).

Actions (30 fps): Idle, Walk_Cycle (in place, loops), Turn_Left_45, Talk (lip-sync demo line),
Explain, Point, Wave, Thumbs_Up, Nod_Yes, Expressions (one pose every 10 frames), Visemes.
"""
import math, json
import bpy
from mathutils import Vector as V
import rigkit as K
from posing import P, merge, over, hand, rest_pose, explain_open, raise_finger, EXPR, VISEME, viseme_pose, ease

FACE_KEYS = ("mouth_open", "mouth_wide", "mouth_round", "smile", "frown", "closed")


def _mix(pose, g, w):
    if w <= 0:
        return pose
    out = merge(pose)
    for b, ax in g["rot"].items():
        base = pose["rot"].get(b, {})
        out["rot"][b] = {a: (1 - w) * base.get(a, 0.0) + w * ax.get(a, 0.0) for a in list(ax) + [a for a in base if a not in ax]}
    for b, v in g["loc"].items():
        o = pose["loc"].get(b, (0, 0, 0)); out["loc"][b] = tuple((1 - w) * x + w * y for x, y in zip(o, v))
    for b, v in g["scale"].items():
        o = pose["scale"].get(b, (1, 1, 1)); out["scale"][b] = tuple((1 - w) * x + w * y for x, y in zip(o, v))
    for k, v in g["face"].items():
        out["face"][k] = (1 - w) * pose["face"].get(k, 0.0) + w * v
    return out


def win(t, a, b, fi=0.3, fo=0.3):
    if t < a or t > b:
        return 0.0
    return min(ease((t - a) / fi), ease((b - t) / fo))


class Keyer:
    def __init__(self, arm, who):
        self.arm, self.who = arm, who
        self.rest_feet = {s: arm.data.bones[f"IK.Foot.{s}"].head_local.copy() for s in "LR"}

    def base(self):
        p = rest_pose()
        if self.who == "Teacher":
            p = over(p, hand("R", "grip"))
        return over(p, EXPR["neutral"])

    def key(self, pose, f, feet=None, look=None, blink=1.0, root=(0, 0, 0), psi=0.0):
        arm = self.arm
        pose = merge(pose)
        pose["rot"]["Root"] = {"turn": psi}
        pose["loc"]["Root"] = tuple(root)
        for b in ("Hips", "Brow.L", "Brow.R", "Cheek.L", "Cheek.R"):
            pose["loc"].setdefault(b, (0, 0, 0))
        K.set_pose(arm, {b: list(a.items()) for b, a in pose["rot"].items()}, frame=f, loc=pose["loc"])
        face = {k: 0.0 for k in FACE_KEYS}
        face.update({k: max(0.0, min(1.4, v)) for k, v in pose["face"].items()})
        K.set_face(arm, face, frame=f)
        for s in "LR":
            pb = arm.pose.bones[f"Eye.{s}"]
            sc = pose["scale"].get(f"Eye.{s}", (1, 1, 1))
            pb.scale = (sc[0], sc[1], sc[2] * blink)
            pb.keyframe_insert("scale", frame=f)
        for s in "LR":
            if feet and s in feet:
                p, yaw, pitch = feet[s]
            else:
                p, yaw, pitch = self.rest_feet[s], 0.0, 0.0
            K.place_ctrl(arm, f"IK.Foot.{s}", p, yaw=yaw, pitch=pitch, frame=f)
        K.place_ctrl(arm, "Look.Target", look or V((0, -1.5, 1.67)), frame=f)


def new_action(arm, name):
    arm.animation_data_create()
    act = bpy.data.actions.new(f"{arm['character']}_{name}")
    act.use_fake_user = True
    arm.animation_data.action = act
    return act


def breathe(p, t, amp=1.0):
    p = merge(p)
    br = math.sin(2 * math.pi * t / 3.6)
    p["rot"].setdefault("Chest", {})["nod"] = p["rot"].get("Chest", {}).get("nod", 0) - 0.9 * br * amp
    p["rot"].setdefault("Spine", {})["tilt"] = 0.6 * math.sin(2 * math.pi * t / 5.1) * amp
    return p


def blink_at(t, times):
    bk = 1.0
    for tb in times:
        x = (t - tb) / 0.16
        if 0 <= x <= 1:
            bk = min(bk, 0.12 + 0.88 * abs(2 * x - 1) ** 1.4)
    return bk


def make_actions(arm, who, talk_line=None):
    k = Keyer(arm, who)
    made = []

    # ---- Idle (4 s loop)
    act = new_action(arm, "Idle"); made.append(act.name)
    for f in range(1, 121):
        t = (f - 1) / 30
        p = breathe(k.base(), t)
        p["rot"].setdefault("Head", {})["turn"] = 4 * math.sin(2 * math.pi * t / 4.0)
        k.key(p, f, blink=blink_at(t, [1.1, 3.2]), look=V((0.25 * math.sin(2 * math.pi * t / 4), -1.5, 1.67)))

    # ---- Walk cycle in place (2 steps, 32 frames, loops; feet slide back during stance)
    act = new_action(arm, "Walk_Cycle"); made.append(act.name)
    N, L, sw = 32, 0.46, 0.42
    for f in range(1, N + 2):
        u = (f - 1) / N
        feet, rel = {}, {}
        for s, off in (("L", 0.0), ("R", 0.5)):
            fr = (u + off) % 1.0
            if fr < sw:
                g = ease(fr / sw); r = -0.58 * L + 1.16 * L * g
                lift = 0.065 * math.sin(math.pi * fr / sw)
                pitch = 18 * math.sin(math.pi * fr / sw) * (1 - 2 * fr / sw)
            else:
                r = 0.58 * L - 1.16 * L * (fr - sw) / (1 - sw); lift = pitch = 0.0
            rel[s] = r
            rp = k.rest_feet[s]
            feet[s] = (V((rp.x, rp.y - r, rp.z + lift)), 0.0, pitch)
        p = k.base()
        for s in "LR":
            sh = p["rot"][f"Shoulder.{s}"]
            p["rot"][f"Shoulder.{s}"] = {"swing": -34 * rel[s] / L, **sh}
            p["rot"][f"Elbow.{s}"]["bend"] = 14 + max(0, -rel[s] / L) * 22
        p["rot"].setdefault("Hips", {})["turn"] = -6 * (rel["L"] - rel["R"]) / L
        p["rot"].setdefault("Chest", {})["turn"] = 5 * (rel["L"] - rel["R"]) / L
        p["rot"].setdefault("Spine", {})["nod"] = 3.0
        bob = -0.022 * (0.5 + 0.5 * math.cos(2 * math.pi * (2 * u - 0.84)))
        p["loc"]["Hips"] = (0.014 * math.sin(2 * math.pi * u), 0, bob)
        if who == "Teacher":
            p = over(p, P(rot={"Shoulder.R": {"swing": -12 * rel["R"] / L, "down": 72, "fwdx": 4}}))
        k.key(p, f, feet=feet)

    # ---- Turn 45 deg to the left in place (stepping)
    act = new_action(arm, "Turn_Left_45"); made.append(act.name)
    for f in range(1, 31):
        t = (f - 1) / 29
        psi = 45 * ease(t)
        feet = {}
        for s, (lo, hi) in (("L", (0.0, 0.62)), ("R", (0.38, 1.0))):
            uu = min(max((t - lo) / (hi - lo), 0), 1)
            fp = 45 * ease(uu)
            rp = k.rest_feet[s]
            c, sn = math.cos(math.radians(fp)), math.sin(math.radians(fp))
            feet[s] = (V((c * rp.x - sn * rp.y, sn * rp.x + c * rp.y, rp.z + 0.035 * math.sin(math.pi * uu))), fp, 0.0)
        k.key(breathe(k.base(), t), f, feet=feet, psi=psi)

    # ---- Explain (open-palm explaining gesture with beats, 2.5 s)
    act = new_action(arm, "Explain"); made.append(act.name)
    for f in range(1, 76):
        t = (f - 1) / 30
        w = win(t, 0.0, 2.5, 0.45, 0.5)
        g = merge(explain_open("L"), hand("L", "open"),
                  P(rot={"Elbow.L": {"bend": 9 * math.sin(t * 7)}, "Wrist.L": {"flex": 8 * math.sin(t * 7 + 1)}}))
        p = _mix(breathe(k.base(), t), g, w)
        p = _mix(p, EXPR["explaining"], w)
        p["rot"].setdefault("Head", {})["nod"] = 3 * math.sin(t * 7) * w
        k.key(p, f, blink=blink_at(t, [1.4]))

    # ---- Point (to the character's front-left, 2 s)
    act = new_action(arm, "Point"); made.append(act.name)
    for f in range(1, 61):
        t = (f - 1) / 30
        w = win(t, 0.0, 2.0, 0.45, 0.5)
        g = merge(P(rot={"Shoulder.L": {"down": 8, "fwd": 20}, "Elbow.L": {"bend": 8}, "Wrist.L": {"twist": -60},
                         "Head": {"turn": 28, "nod": 4}, "Neck": {"turn": 12}}), hand("L", "point"))
        k.key(_mix(breathe(k.base(), t), g, w), f, look=V((1.2, -1.2, 1.3)) if w > 0.3 else None)

    # ---- Wave (right hand, 2 s)
    act = new_action(arm, "Wave"); made.append(act.name)
    for f in range(1, 61):
        t = (f - 1) / 30
        w = win(t, 0.0, 2.0, 0.4, 0.45)
        sw_ = math.sin(t * 2 * math.pi * 1.6)
        g = merge(P(rot={"Shoulder.R": {"down": 8, "fwdx": 20}, "Elbow.R": {"raise": 100 + 14 * sw_},
                         "Wrist.R": {"twist": 0.0, "flex": 8 * sw_}}), hand("R", "wave"), EXPR["happy"])
        k.key(_mix(breathe(k.base(), t), g, w), f)

    # ---- Thumbs up (right hand)
    act = new_action(arm, "Thumbs_Up"); made.append(act.name)
    for f in range(1, 46):
        t = (f - 1) / 30
        w = win(t, 0.0, 1.5, 0.35, 0.4)
        g = merge(raise_finger("R"), hand("R", "thumbs"), EXPR["smile"])
        k.key(_mix(k.base(), g, w), f)

    # ---- Nod yes
    act = new_action(arm, "Nod_Yes"); made.append(act.name)
    for f in range(1, 31):
        t = (f - 1) / 29
        p = over(k.base(), EXPR["smile"])
        p["rot"].setdefault("Head", {})["nod"] = 9 * math.sin(2 * math.pi * t) * (1 - t)
        k.key(p, f)

    # ---- Expressions: one held pose every 10 frames
    act = new_action(arm, "Expressions"); made.append(act.name)
    names = ["neutral", "smile", "happy", "surprised", "curious", "thinking", "serious", "explaining", "listening", "concerned"]
    for i, ex in enumerate(names):
        for d in (0, 9):
            k.key(over(k.base(), EXPR[ex]), 1 + i * 10 + d)
    act["poses"] = json.dumps({ex: 1 + i * 10 for i, ex in enumerate(names)})

    # ---- Visemes: one mouth shape every 6 frames
    act = new_action(arm, "Visemes"); made.append(act.name)
    for i, (v, (props, jaw)) in enumerate(VISEME.items()):
        for d in (0, 5):
            k.key(over(k.base(), P(face=props, rot={"Jaw": {"open": jaw}})), 1 + i * 6 + d)
    act["visemes"] = json.dumps({v: 1 + i * 6 for i, v in enumerate(VISEME)})

    # ---- Talk: the character's line from the test, lip-synced
    if talk_line:
        act = new_action(arm, "Talk"); made.append(act.name)
        n = len(talk_line["vis"]) + 10
        for f in range(1, n + 1):
            i = f - 1
            p = breathe(over(k.base(), EXPR["explaining"]), i / 30)
            if i < len(talk_line["vis"]):
                vp = viseme_pose(talk_line["vis"], i, talk_line["env"])
                for kk, v in vp["face"].items():
                    p["face"][kk] = p["face"].get(kk, 0) * 0.3 + v
                p["rot"]["Jaw"] = vp["rot"]["Jaw"]
                e = talk_line["env"][i]
                p["rot"].setdefault("Head", {})["nod"] = 2.5 * e * math.sin(i / 30 * 9)
            k.key(p, f)
        act["audio"] = talk_line.get("text", "")

    for a in bpy.data.actions:
        if a.name.startswith(arm["character"]):
            for fc in getattr(a, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
    return made
