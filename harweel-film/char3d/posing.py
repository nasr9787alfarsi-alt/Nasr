"""Pose library for the supplied-character rigs: hands, gestures, expressions, visemes, blending."""
import math, copy

SIDE = {"L": 1, "R": -1}


def P(rot=None, loc=None, scale=None, face=None):
    return {"rot": rot or {}, "loc": loc or {}, "scale": scale or {}, "face": face or {}}


def merge(*ps):
    out = P()
    for p in ps:
        for b, ax in p["rot"].items():
            d = out["rot"].setdefault(b, {})
            for a, v in ax.items():
                d[a] = d.get(a, 0.0) + v
        for b, v in p["loc"].items():
            o = out["loc"].get(b, (0, 0, 0))
            out["loc"][b] = tuple(x + y for x, y in zip(o, v))
        for b, v in p["scale"].items():
            o = out["scale"].get(b, (1, 1, 1))
            out["scale"][b] = tuple(x * y for x, y in zip(o, v))
        for k, v in p["face"].items():
            out["face"][k] = out["face"].get(k, 0.0) + v
    return out


def over(base, *ps):
    """Like merge, but bones/props present in later poses REPLACE the base entries (gestures over rest pose)."""
    out = merge(base)
    for p in ps:
        for k in ("rot", "loc", "scale", "face"):
            for b, v in p[k].items():
                out[k][b] = copy.deepcopy(v)
    return out


def scale_pose(p, w):
    q = P()
    for b, ax in p["rot"].items():
        q["rot"][b] = {a: v * w for a, v in ax.items()}
    for b, v in p["loc"].items():
        q["loc"][b] = tuple(x * w for x in v)
    for b, v in p["scale"].items():
        q["scale"][b] = tuple(1 + (x - 1) * w for x in v)
    for k, v in p["face"].items():
        q["face"][k] = v * w
    return q


def blend(a, b, t):
    return merge(scale_pose(a, 1 - t), scale_pose(b, t))


def ease(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def ease_out_back(t, s=1.4):
    t = max(0.0, min(1.0, t)) - 1
    return 1 + t * t * ((s + 1) * t + s)


# ---------------- hands (finger curl degrees per segment)
HANDS = {
    "relaxed": {"Index": (14, 18), "Middle": (18, 22), "Ring": (22, 24), "Pinky": (26, 26), "Thumb": (8, 10)},
    "open": {"Index": (2, 2), "Middle": (2, 2), "Ring": (2, 2), "Pinky": (4, 4), "Thumb": (0, 0)},
    "point": {"Index": (0, 0), "Middle": (85, 95), "Ring": (88, 95), "Pinky": (90, 95), "Thumb": (25, 30)},
    "fist": {"Index": (85, 95), "Middle": (88, 95), "Ring": (88, 95), "Pinky": (90, 95), "Thumb": (30, 40)},
    "thumbs": {"Index": (85, 95), "Middle": (88, 95), "Ring": (88, 95), "Pinky": (90, 95), "Thumb": (-35, -10)},
    "grip": {"Index": (55, 60), "Middle": (58, 62), "Ring": (60, 62), "Pinky": (60, 62), "Thumb": (20, 25)},
    "wave": {"Index": (0, 0), "Middle": (0, 0), "Ring": (2, 2), "Pinky": (4, 4), "Thumb": (-5, 0)},
}
SPREAD = {"open": {"Index": 6, "Middle": 0, "Ring": -5, "Pinky": -10}, "wave": {"Index": 8, "Middle": 0, "Ring": -6, "Pinky": -12}}


def hand(side, name, w=1.0):
    r = {}
    for f, (a, b) in HANDS[name].items():
        r[f"{f}.01.{side}"] = {"curl": a * w}
        r[f"{f}.02.{side}"] = {"curl": b * w}
    for f, v in SPREAD.get(name, {}).items():
        r[f"{f}.01.{side}"]["spread"] = v * w * SIDE[side]
    return P(rot=r)


# ---------------- body
def arms_down(side, amount=72.0, twist=35.0):
    g = SIDE[side]
    return P(rot={f"Shoulder.{side}": {"down": amount, "fwdx": 4},
                  f"Elbow.{side}": {"bend": 12},
                  f"Wrist.{side}": {"twist": -g * twist}})


def rest_pose():
    return merge(arms_down("L"), arms_down("R"), hand("L", "relaxed"), hand("R", "relaxed"))


def explain_open(side, lift=1.0):
    """Hand raised in front, palm up/open: 'explaining' gesture."""
    g = SIDE[side]
    return P(rot={f"Shoulder.{side}": {"down": 48 * lift, "fwdx": 42 * lift},
                  f"Elbow.{side}": {"bend": 78 * lift},
                  f"Wrist.{side}": {"twist": -g * 85 * lift, "flex": -10 * lift}})


def raise_finger(side, lift=1.0):
    g = SIDE[side]
    return P(rot={f"Shoulder.{side}": {"down": 40 * lift, "fwdx": 30 * lift},
                  f"Elbow.{side}": {"bend": 115 * lift},
                  f"Wrist.{side}": {"twist": -g * 60 * lift}})


def point_side(side, lift=1.0, fwd=25.0):
    """Arm extended to the character's own side/front, index pointing."""
    g = SIDE[side]
    return P(rot={f"Shoulder.{side}": {"down": -12 * lift, "fwdx": fwd * lift},
                  f"Elbow.{side}": {"bend": 8 * lift},
                  f"Wrist.{side}": {"twist": -g * 60 * lift}})


def wave(side, phase, lift=1.0):
    """Raised forearm, open palm toward the viewer, side-to-side wave driven by phase."""
    sw = math.sin(phase)
    return P(rot={f"Shoulder.{side}": {"down": 8 + 10 * (1 - lift) * 6, "fwdx": 20 * lift},
                  f"Elbow.{side}": {"raise": 100 * lift + sw * 14 * lift},
                  f"Wrist.{side}": {"twist": 0.0, "flex": sw * 8 * lift}})


def book_hold(side="R"):
    g = SIDE[side]
    return P(rot={f"Shoulder.{side}": {"down": 70, "fwdx": 18},
                  f"Elbow.{side}": {"bend": 70},
                  f"Wrist.{side}": {"twist": -g * 20, "flex": 10}})


# ---------------- face
EXPR = {
    "neutral": P(face={"smile": 0.15}),
    "smile": P(face={"smile": 0.85}, loc={"Cheek.L": (0, 0, 0.006), "Cheek.R": (0, 0, 0.006),
                                         "Brow.L": (0, 0, 0.003), "Brow.R": (0, 0, 0.003)}),
    "happy": P(face={"smile": 1.0, "mouth_open": 0.15}, loc={"Cheek.L": (0, 0, 0.008), "Cheek.R": (0, 0, 0.008),
                                                         "Brow.L": (0, 0, 0.005), "Brow.R": (0, 0, 0.005)}),
    "surprised": P(face={"mouth_round": 0.6, "mouth_open": 0.5}, loc={"Brow.L": (0, 0, 0.014), "Brow.R": (0, 0, 0.014)},
                   scale={"Eye.L": (1.1, 1.1, 1.15), "Eye.R": (1.1, 1.1, 1.15)}),
    "curious": P(face={"smile": 0.25}, loc={"Brow.L": (0, 0, 0.011), "Brow.R": (0, 0, 0.002)}, rot={"Head": {"tilt": 5}}),
    "thinking": P(face={"frown": 0.25, "closed": 0.4}, loc={"Brow.L": (0, 0, -0.003), "Brow.R": (0, 0, 0.006)},
                  rot={"Brow.L": {"tilt": -8}}),
    "serious": P(face={"closed": 0.5}, loc={"Brow.L": (0, 0, -0.004), "Brow.R": (0, 0, -0.004)},
                 rot={"Brow.L": {"tilt": -10}, "Brow.R": {"tilt": -10}}),
    "explaining": P(face={"smile": 0.45}, loc={"Brow.L": (0, 0, 0.005), "Brow.R": (0, 0, 0.005)}),
    "listening": P(face={"smile": 0.35}, loc={"Brow.L": (0, 0, 0.003), "Brow.R": (0, 0, 0.003)}, rot={"Head": {"tilt": -4}}),
    "concerned": P(face={"frown": 0.6}, rot={"Brow.L": {"tilt": 12}, "Brow.R": {"tilt": 12}}),
}

# visemes -> mouth controls (+ jaw degrees)
VISEME = {
    "REST": ({"closed": 0.6}, 0), "BMP": ({"closed": 1.0}, 0), "AEI": ({"mouth_open": 0.75, "mouth_wide": 0.45}, 7),
    "O": ({"mouth_open": 0.65, "mouth_round": 0.9}, 6), "U": ({"mouth_open": 0.25, "mouth_round": 1.1}, 3),
    "CDG": ({"mouth_open": 0.35, "mouth_wide": 0.35}, 3), "CH": ({"mouth_open": 0.3, "mouth_round": 0.5}, 3),
    "TH": ({"mouth_open": 0.2, "mouth_wide": 0.2}, 2), "L": ({"mouth_open": 0.45}, 4), "R": ({"mouth_open": 0.3, "mouth_round": 0.45}, 3),
}


def viseme_pose(vis_list, f, env=None, gain=1.0):
    """Smoothed viseme pose at frame index f (coarticulation over +-2 frames)."""
    acc = {}
    jaw = 0.0
    wts = {-2: 0.12, -1: 0.22, 0: 0.32, 1: 0.22, 2: 0.12}
    for d, w in wts.items():
        i = min(max(f + d, 0), len(vis_list) - 1)
        v = vis_list[i] if vis_list else "REST"
        props, j = VISEME.get(v, VISEME["REST"])
        e = 1.0
        if env is not None and v not in ("REST", "BMP"):
            e = 0.55 + 0.6 * env[min(max(f + d, 0), len(env) - 1)]
        for k, x in props.items():
            acc[k] = acc.get(k, 0.0) + w * x * (e if k != "closed" else 1.0) * gain
        jaw += w * j * e * gain
    return P(face=acc, rot={"Jaw": {"open": jaw}})
