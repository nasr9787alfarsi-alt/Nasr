"""'A Lesson Begins' — 15 s interaction test with the supplied (approved) characters.

Usage:
  python3 scene_lesson.py OUT EMBLEM_PNG TEACHER_GLB ENGINEER_GLB LINES_JSON MODE [W H SAMPLES]
MODE: stills (preview frames at key times) | blend (save .blend only) | anim (render PNG sequence)
Writes OUT/lesson.blend and OUT/events.json (dialogue starts + footstep plants for the sound mix).
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector as V, Matrix
import studio, supplied, prepare, rig_supplied as RS, rigkit as K, set_lesson as SET
from posing import P, merge, over, hand, rest_pose, explain_open, EXPR, viseme_pose, ease

OUT, EMB, TG, EG, LINES = sys.argv[1:6]
MODE = sys.argv[6] if len(sys.argv) > 6 else "stills"
W, H, SAMPLES = (int(x) for x in (sys.argv[7:10] if len(sys.argv) > 9 else (960, 540, 12)))
FPS, DUR = 30, 15.0
NF = int(DUR * FPS)
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------------------------ helpers
def ss(x):
    return ease(x)


def kf(t, keys):
    """Piecewise smoothstep through (time, value) keys; values may be floats or tuples."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = ss((t - t0) / max(t1 - t0, 1e-6))
            if isinstance(v0, (tuple, list, V)):
                return tuple(a + (b - a) * u for a, b in zip(v0, v1))
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def window(t, a, b, fade_in=0.35, fade_out=0.4):
    if t < a or t > b:
        return 0.0
    return min(ss((t - a) / fade_in) if fade_in > 0 else 1.0, ss((b - t) / fade_out) if fade_out > 0 else 1.0)


def mix(pose, g, w):
    """pose <- (1-w)*pose + w*g on the bones/props g touches (gesture order first)."""
    if w <= 0:
        return pose
    out = merge(pose)
    for b, ax in g["rot"].items():
        base = pose["rot"].get(b, {})
        d = {}
        for a in list(ax) + [a for a in base if a not in ax]:
            d[a] = (1 - w) * base.get(a, 0.0) + w * ax.get(a, 0.0)
        out["rot"][b] = d
    for b, v in g["loc"].items():
        o = pose["loc"].get(b, (0, 0, 0))
        out["loc"][b] = tuple((1 - w) * x + w * y for x, y in zip(o, v))
    for b, v in g["scale"].items():
        o = pose["scale"].get(b, (1, 1, 1))
        out["scale"][b] = tuple((1 - w) * x + w * y for x, y in zip(o, v))
    for k, v in g["face"].items():
        out["face"][k] = (1 - w) * pose["face"].get(k, 0.0) + w * v
    return out


def rz(psi, v):
    c, s = math.cos(math.radians(psi)), math.sin(math.radians(psi))
    return V((c * v[0] - s * v[1], s * v[0] + c * v[1], v[2] if len(v) > 2 else 0.0))


def heading_to(src, dst):
    return math.degrees(math.atan2(dst[0] - src[0], -(dst[1] - src[1])))


def wrap(a):
    return (a + 180) % 360 - 180


# ------------------------------------------------------------------ dialogue
LN = json.load(open(LINES))
LINE_T = [2.1, 7.85, 9.35, 12.95]          # start times of the four lines
for l, t0 in zip(LN, LINE_T):
    l["t0"] = t0


def speaking(spk, t):
    for l in LN:
        if l["spk"] == spk and l["t0"] <= t < l["t0"] + l["dur"]:
            return l, int((t - l["t0"]) * FPS)
    return None, 0


def env_at(spk, t):
    l, f = speaking(spk, t)
    if not l:
        return 0.0
    return l["env"][min(f, len(l["env"]) - 1)]


# ------------------------------------------------------------------ camera
CAM = [(0.0, (1.15, -4.7, 0.8), (0.45, 0.35, 1.2), 30),
       (2.0, (0.6, -3.1, 1.3), (0.2, 0.2, 1.4), 36),
       (4.6, (0.3, -2.5, 1.5), (0.0, 0.2, 1.47), 44),
       (6.9, (-0.7, -4.2, 1.45), (-0.78, 0.15, 1.2), 34),
       (9.0, (-0.95, -3.85, 1.45), (-0.8, 0.15, 1.27), 36),
       (11.0, (-0.75, -3.75, 1.5), (-0.45, 0.2, 1.22), 34),
       (13.2, (-1.05, -3.8, 1.8), (0.05, 0.3, 1.12), 30),
       (15.0, (-1.0, -3.75, 2.25), (0.45, 0.35, 1.0), 27)]


def catmull(keys, t, idx):
    ts = [k[0] for k in keys]
    if t <= ts[0]:
        return V(keys[0][idx]) if idx < 3 else keys[0][idx]
    if t >= ts[-1]:
        return V(keys[-1][idx]) if idx < 3 else keys[-1][idx]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    u = (t - ts[i]) / (ts[i + 1] - ts[i])
    g = lambda j: (V(keys[min(max(j, 0), len(keys) - 1)][idx]) if idx < 3 else keys[min(max(j, 0), len(keys) - 1)][idx])
    p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
    u2, u3 = u * u, u * u * u
    return 0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3)


def cam_at(t):
    return catmull(CAM, t, 1), catmull(CAM, t, 2), catmull(CAM, t, 3)


# ------------------------------------------------------------------ locomotion
class Feet:
    """Foot placement: straight-line walk with planted feet + turn-in-place steps."""

    def __init__(self, arm, start, psi0):
        self.rest = {s: arm.data.bones[f"IK.Foot.{s}"].head_local.copy() for s in "LR"}
        self.walks, self.turns = [], []
        self.start, self.psi0 = V(start), psi0
        self.plants = []

    def add_walk(self, t0, t1, A, B, step=0.48, acc=0.55, dec=0.65):
        A, B = V(A), V(B)
        S = (B - A).length
        D = t1 - t0
        vmax = S / (D - acc / 2 - dec / 2)
        psi = heading_to(A, B)
        self.walks.append(dict(t0=t0, t1=t1, A=A, B=B, S=S, D=D, v=vmax, acc=acc, dec=dec, L=step, psi=psi))

    def add_turn(self, t0, t1, psi0, psi1):
        self.turns.append((t0, t1, psi0, psi1))

    # path distance profile
    @staticmethod
    def s_of(w, t):
        u = t - w["t0"]
        if u <= 0:
            return 0.0
        if u >= w["D"]:
            return w["S"]
        a, d, v = w["acc"], w["dec"], w["v"]
        if u < a:
            return 0.5 * v * u * u / a
        if u < w["D"] - d:
            return 0.5 * v * a + v * (u - a)
        r = w["D"] - u
        return w["S"] - 0.5 * v * r * r / d

    def root(self, t):
        pos, psi = self.start.copy(), self.psi0
        for w in self.walks:
            if t >= w["t0"]:
                s = self.s_of(w, t)
                pos = w["A"] + (w["B"] - w["A"]).normalized() * s
                psi = w["psi"]
        for (t0, t1, a, b) in self.turns:
            if t >= t0:
                psi = a + wrap(b - a) * ss((t - t0) / (t1 - t0))
        return pos, psi

    def foot(self, t, side):
        """-> (pos V3 armature space of ankle, yaw, pitch, moving flag)"""
        sg = 1 if side == "L" else -1
        rest = self.rest[side]
        pos, psi = self.root(t)
        # walking?
        for w in self.walks:
            if w["t0"] <= t <= w["t1"] + 0.01:
                s = self.s_of(w, t)
                L, sw = w["L"], 0.42
                phi = s / (2 * L) + (0.0 if side == "L" else -0.5)
                n = math.floor(phi); fr = phi - n
                c = -0.58 * L
                clamp = lambda x: min(max(x, 0.0), w["S"])
                a0, a1 = clamp(2 * L * n + c), clamp(2 * L * (n + 1) + c)
                if fr < sw:
                    g = ss(fr / sw)
                    sf = a0 + (a1 - a0) * g
                    mv = min(1.0, (a1 - a0) / L)
                    lift = 0.065 * math.sin(math.pi * fr / sw) * mv
                    pitch = 18 * math.sin(math.pi * fr / sw) * (1 - 2 * fr / sw) * mv
                else:
                    sf, lift, pitch = a1, 0.0, 0.0
                d = (w["B"] - w["A"]).normalized()
                base = w["A"] + d * sf
                p = base + rz(w["psi"], (rest.x, rest.y, 0)) + V((0, 0, rest.z + lift))
                return p, w["psi"], pitch, sf - s
        # turning in place: each foot pivots to the new heading in turn, with a small lift
        fpsi = None
        for (t0, t1, a, b) in self.turns:
            D = t1 - t0
            lo, hi = (t0, t0 + 0.62 * D) if side == "L" else (t0 + 0.38 * D, t1)
            if t >= t0:
                u = ss((t - lo) / (hi - lo))
                fpsi = a + wrap(b - a) * u
                lift = 0.035 * math.sin(math.pi * min(max((t - lo) / (hi - lo), 0), 1)) * min(1, abs(wrap(b - a)) / 25)
        if fpsi is None:
            fpsi, lift = self.psi0, 0.0
        p = pos + rz(fpsi, (rest.x, rest.y, 0)) + V((0, 0, rest.z + lift))
        return p, fpsi, 0.0, 0.0


# ------------------------------------------------------------------ look / head aim
def look_angles(head_pos, psi, target):
    d = V(target) - V(head_pos)
    yaw = wrap(heading_to(head_pos, target) - psi)
    pitch = math.degrees(math.atan2(-d.z, max(0.05, math.hypot(d.x, d.y))))
    return max(-70, min(70, yaw)), max(-20, min(17, pitch))


def blended_look(t, plan, lag):
    """plan: [(t_switch, target_fn)] ; smooth over `lag` seconds between targets."""
    cur = plan[0][1](t)
    for ts, fn in plan[1:]:
        if t >= ts:
            u = ss((t - ts) / lag)
            nxt = fn(t)
            cur = tuple(a + (b - a) * u for a, b in zip(cur, nxt))
    return V(cur)


# ------------------------------------------------------------------ scene
def build_scene():
    studio.reset()
    sc = studio.render_settings(W, H, samples=SAMPLES, fps=FPS)
    sc.frame_start, sc.frame_end = 1, NF
    sc.render.use_persistent_data = True
    coll = bpy.context.scene.collection
    setc = bpy.data.collections.new("Set"); coll.children.link(setc)
    SET.build(setc)
    tc = bpy.data.collections.new("Teacher"); coll.children.link(tc)
    ec = bpy.data.collections.new("Engineer"); coll.children.link(ec)
    T = prepare.prepare(supplied.load(TG, tc), EMB, tc)
    ta, _ = RS.build(T, "Teacher", tc)
    E = prepare.prepare(supplied.load(EG, ec), EMB, ec)
    ea, _ = RS.build(E, "Engineer", ec)
    ta.name, ea.name = "Teacher_Rig", "Engineer_Rig"
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); coll.objects.link(cam)
    sc.camera = cam
    cam.data.sensor_width = 36
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = 4.0
    return sc, ta, ea, cam


def head_world(feet, t, h=1.66):
    pos, psi = feet.root(t)
    return V((pos.x, pos.y, h)) + rz(psi, (0, -0.05, 0))


def animate(sc, ta, ea, cam):
    random.seed(7)
    # ---- plans
    TP = (0.0, 0.2)
    tf = Feet(ta, (*TP, 0), 32)
    tf.add_turn(1.15, 2.0, 32, 0)
    tf.add_turn(6.5, 7.35, 0, -36)
    tf.add_turn(10.9, 11.75, -36, 20)
    A, B = (-4.4, 0.6, 0), (-1.3, 0.05, 0)
    ef = Feet(ea, A, heading_to(A, B))
    ef.add_walk(4.3, 7.55, A, B)
    wpsi = heading_to(A, B)
    ef.add_turn(7.55, 8.1, wpsi, 48)
    ef.add_turn(11.45, 12.25, 48, 88)

    demo = lambda t: tuple(SET.DEMO_FOCUS)
    camp = lambda t: tuple(cam_at(t)[0])
    e_head = lambda t: tuple(head_world(ef, t, 1.67))
    t_head = lambda t: tuple(head_world(tf, t, 1.62))
    t_look = [(0, demo), (1.25, camp), (6.3, e_head), (11.2, demo)]
    e_look = [(0, t_head), (11.35, demo), (13.0, t_head), (13.6, demo)]

    def blinks(seed, extra):
        r = random.Random(seed); out, t = [], 0.6 + r.random()
        while t < DUR:
            out.append(t); t += 2.4 + r.random() * 2.2
        return sorted(out + extra)
    t_bl = blinks(3, [1.3, 6.45, 11.0])
    e_bl = blinks(5, [7.6, 11.5])

    events = {"lines": [{"spk": l["spk"], "wav": l["wav"], "t0": l["t0"], "dur": l["dur"]} for l in LN], "steps": []}
    prev_lift = {}

    for fi in range(1, NF + 1):
        t = (fi - 1) / FPS
        sc.frame_set(fi)
        # ---------------- camera
        loc, tgt, lens = cam_at(t)
        cam.location = loc
        cam.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = lens
        cam.data.dof.focus_distance = (V(tgt) - V(loc)).length
        cam.keyframe_insert("location", frame=fi); cam.keyframe_insert("rotation_euler", frame=fi)
        cam.data.keyframe_insert("lens", frame=fi); cam.data.dof.keyframe_insert("focus_distance", frame=fi)

        for who, arm, feet, plan, bl in (("T", ta, tf, t_look, t_bl), ("E", ea, ef, e_look, e_bl)):
            pos, psi = feet.root(t)
            pose = rest_pose()
            if who == "T":
                pose = over(pose, hand("R", "grip"))
            # ---- walk dynamics (engineer)
            relL = relR = 0.0
            bob = sway = 0.0
            for w in feet.walks:
                if w["t0"] <= t <= w["t1"]:
                    _, _, _, relL = feet.foot(t, "L")
                    _, _, _, relR = feet.foot(t, "R")
                    s = feet.s_of(w, t)
                    phi = s / (2 * w["L"])
                    speed = min(1.0, (feet.s_of(w, t + 0.05) - s) / 0.05 / w["v"])
                    bob = -0.022 * speed * (0.5 + 0.5 * math.cos(2 * math.pi * (2 * phi - 0.84)))
                    sway = 0.014 * speed * math.sin(2 * math.pi * phi)
            if relL or relR:
                L = feet.walks[0]["L"]
                for s_, rel in (("L", relL), ("R", relR)):
                    sh = pose["rot"][f"Shoulder.{s_}"]
                    pose["rot"][f"Shoulder.{s_}"] = {"swing": -34 * rel / L, **sh}
                    pose["rot"][f"Elbow.{s_}"]["bend"] = 14 + max(0, -rel / L) * 22
                pose["rot"].setdefault("Hips", {})["turn"] = -6 * (relL - relR) / L
                pose["rot"].setdefault("Chest", {})["turn"] = 5 * (relL - relR) / L
                pose["rot"].setdefault("Spine", {})["nod"] = 3.0
            # ---- breathing / idle
            br = math.sin(2 * math.pi * t / 3.6 + (0 if who == "T" else 1.3))
            pose["rot"].setdefault("Chest", {})["nod"] = pose["rot"].get("Chest", {}).get("nod", 0) - 0.9 * br
            pose["rot"].setdefault("Spine", {})["tilt"] = 0.6 * math.sin(2 * math.pi * t / 5.1)
            # ---- gestures
            env = env_at(who, t)
            if who == "T":
                w_exp = max(window(t, 1.75, 6.05, 0.5, 0.55), 0.7 * window(t, 9.35, 10.95, 0.4, 0.4))
                g = explain_open("L")
                g = merge(g, P(rot={"Elbow.L": {"bend": 9 * env * math.sin(t * 7.0)}, "Wrist.L": {"flex": 10 * env}}))
                pose = mix(pose, merge(g, hand("L", "open")), w_exp)
                # point at the demonstration area
                w_pt = window(t, 11.05, 13.9, 0.6, 0.7)
                if w_pt > 0:
                    sh = V((pos.x, pos.y, 1.35)) + rz(psi, (0.19, 0, 0))
                    d = rz(-psi, SET.DEMO_FOCUS - sh)
                    d.z = (SET.DEMO_FOCUS.z - sh.z)
                    d.normalize()
                    th = math.degrees(math.asin(max(-1, min(1, -d.y))))
                    ph = math.degrees(math.atan2(-d.z, d.x))
                    g = merge(P(rot={"Shoulder.L": {"down": ph, "fwd": th}, "Elbow.L": {"bend": 8},
                                     "Wrist.L": {"twist": -60}, "Spine": {"turn": 4}}), hand("L", "point"))
                    pose = mix(pose, g, w_pt)
                # acknowledgement nod
                nod = 7 * math.sin(math.pi * min(max((t - 9.1) / 0.55, 0), 1))
            else:
                # wave hello with the right (camera-side) hand
                w_wv = window(t, 7.45, 9.45, 0.4, 0.45)
                if w_wv > 0:
                    sw = math.sin((t - 7.45) * 2 * math.pi * 1.6)
                    g = merge(P(rot={"Shoulder.R": {"down": 8, "fwdx": 20}, "Elbow.R": {"raise": 100 + 14 * sw},
                                     "Wrist.R": {"twist": 0.0, "flex": 8 * sw}}), hand("R", "wave"))
                    pose = mix(pose, g, w_wv)
                w_ex = window(t, 12.8, 14.6, 0.35, 0.5)
                if w_ex > 0:
                    pose = mix(pose, merge(explain_open("R", 0.8), hand("R", "open")), w_ex * 0.8)
                nod = 6 * math.sin(math.pi * min(max((t - 13.0) / 0.5, 0), 1))
            # ---- head / eyes
            hp = head_world(feet, t, 1.64)
            tgt_head = blended_look(t, plan, 0.55)
            tgt_eye = blended_look(t, plan, 0.18)
            yaw, pit = look_angles(hp, psi, tgt_head)
            body_yaw = sum(pose["rot"].get(b, {}).get("turn", 0) for b in ("Hips", "Spine", "Chest"))
            yaw -= body_yaw
            pose["rot"].setdefault("Neck", {}); pose["rot"].setdefault("Head", {})
            pose["rot"]["Chest"]["turn"] = pose["rot"]["Chest"].get("turn", 0) + 0.15 * yaw
            pose["rot"]["Neck"]["turn"] = 0.35 * yaw
            pose["rot"]["Head"]["turn"] = 0.5 * yaw + pose["rot"]["Head"].get("turn", 0)
            pose["rot"]["Neck"]["nod"] = 0.4 * pit
            pose["rot"]["Head"]["nod"] = 0.6 * pit + nod + (2.5 * env * math.sin(t * 9) if env else 0)
            # ---- expression
            if who == "T":
                expr = kf(t, [(0, 0.0), (1.2, 0.0), (1.8, 1.0)])
                face = mix(EXPR["curious"], EXPR["smile"], expr)
                if 2.2 < t < 6.0:
                    face = mix(face, EXPR["explaining"], 0.6)
                face = mix(face, EXPR["happy"], window(t, 7.2, 9.6, 0.4, 0.4))
                face = mix(face, EXPR["explaining"], window(t, 11.0, 13.4, 0.4, 0.5) * 0.7)
                face = mix(face, EXPR["smile"], window(t, 13.5, 15.5, 0.4, 0.1))
            else:
                face = EXPR["smile"]
                face = mix(face, EXPR["happy"], window(t, 7.4, 9.6, 0.3, 0.4))
                face = mix(face, EXPR["curious"], window(t, 11.4, 12.9, 0.4, 0.3) * 0.8)
                face = mix(face, EXPR["happy"], window(t, 12.9, 15.5, 0.3, 0.1) * 0.7)
            for b, ax in face["rot"].items():
                d = pose["rot"].setdefault(b, {})
                for a, v in ax.items():
                    d[a] = d.get(a, 0) + v
            pose["loc"].update(face["loc"])
            pose["face"] = dict(face["face"])
            l, f = speaking(who, t)
            if l:
                vp = viseme_pose(l["vis"], f, l["env"])
                for k, v in vp["face"].items():
                    pose["face"][k] = pose["face"].get(k, 0) * (0.5 if k in ("smile",) else 0.3) + v
                pose["face"]["smile"] = pose["face"].get("smile", 0) * 0.6
                pose["rot"]["Jaw"] = vp["rot"]["Jaw"]
            # ---- root
            pose["rot"]["Root"] = {"turn": psi}
            pose["loc"]["Root"] = (pos.x, pos.y, 0)
            pose["loc"]["Hips"] = (sway, 0, bob)
            for b in ("Brow.L", "Brow.R", "Cheek.L", "Cheek.R"):
                pose["loc"].setdefault(b, (0, 0, 0))
            K.set_pose(arm, {b: list(a.items()) for b, a in pose["rot"].items()}, frame=fi, loc=pose["loc"])
            for k in ("mouth_open", "mouth_wide", "mouth_round", "smile", "frown", "closed"):
                pose["face"].setdefault(k, 0.0)
            K.set_face(arm, {k: max(0.0, min(1.4, v)) for k, v in pose["face"].items()}, frame=fi)
            # blink (eye scale), keyed every frame
            bk = 1.0
            for tb in bl:
                x = (t - tb) / 0.16
                if 0 <= x <= 1:
                    bk = min(bk, 0.12 + 0.88 * abs(2 * x - 1) ** 1.4)
            for s_ in "LR":
                pb = arm.pose.bones[f"Eye.{s_}"]
                sc0 = pose["scale"].get(f"Eye.{s_}", (1, 1, 1))
                pb.scale = (sc0[0], sc0[1], sc0[2] * bk)
                pb.keyframe_insert("scale", frame=fi)
            # ---- controls: feet + look target
            for s_ in "LR":
                p, yw, pitch, _ = feet.foot(t, s_)
                K.place_ctrl(arm, f"IK.Foot.{s_}", p, yaw=yw, pitch=pitch, frame=fi)
                key = (who, s_)
                lifted = p.z - feet.rest[s_].z > 0.004
                if prev_lift.get(key) and not lifted:
                    events["steps"].append({"who": who, "t": round(t, 3), "foot": s_,
                                            "walk": any(w["t0"] <= t <= w["t1"] + 0.05 for w in feet.walks)})
                prev_lift[key] = lifted
            K.place_ctrl(arm, "Look.Target", tgt_eye, frame=fi)
    # smooth interpolation for everything keyed per frame
    for ob in (ta, ea, cam):
        ad = ob.animation_data
        if ad and ad.action:
            for fc in getattr(ad.action, "fcurves", []):
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"
    json.dump(events, open(f"{OUT}/events.json", "w"), indent=1)
    return events


if __name__ == "__main__":
    sc, ta, ea, cam = build_scene()
    ev = animate(sc, ta, ea, cam)
    print("steps", [(s["who"], s["t"]) for s in ev["steps"]])
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/lesson.blend")
    if MODE == "stills":
        for t in [float(x) for x in os.environ.get("STILLS", "0.3,2.6,5.4,6.6,8.4,10.0,12.0,14.8").split(",")]:
            sc.frame_set(int(t * FPS) + 1)
            sc.render.filepath = f"{OUT}/still_{t:04.1f}.png"
            bpy.ops.render.render(write_still=True)
    elif MODE in ("anim", "preview"):
        if MODE == "preview":
            sc.cycles.samples = 3; sc.cycles.use_denoising = True
            sc.render.resolution_percentage = 100
        if MODE == "anim":
            sc.cycles.adaptive_threshold = 0.04
            sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2
            sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
        sc.render.use_overwrite = False; sc.render.use_placeholder = True   # resumable
        os.makedirs(f"{OUT}/frames", exist_ok=True)
        sc.render.filepath = f"{OUT}/frames/f_"
        sc.render.image_settings.file_format = "PNG"
        bpy.ops.render.render(animation=True)
