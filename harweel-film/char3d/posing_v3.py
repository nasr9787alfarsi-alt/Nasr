"""Pose library for the V3 rigs (built in a relaxed A-pose with naturally curled fingers).

Values are degrees on the named axes stored on the armature (rig_v3.named_axes), locations in metres.
Face values drive the facial shape keys through the `Face` bone's custom properties.
"""
from posing import P, merge, over, scale_pose, blend, ease

FINGERS = ("Index", "Middle", "Ring", "Pinky")


def _curl(side, name, c1, c2, c3, spread=0.0):
    r = {f"{name}.01.{side}": {"curl": c1}, f"{name}.02.{side}": {"curl": c2}, f"{name}.03.{side}": {"curl": c3}}
    if spread:
        r[f"{name}.01.{side}"]["spread"] = spread
    return r


def hand(side, pose):
    rot = {}
    f = lambda n, *a: rot.update(_curl(side, n, *a))
    if pose == "relaxed":
        for n in FINGERS + ("Thumb",):
            f(n, 0, 0, 0)
    elif pose == "open":
        for n, sp in zip(FINGERS, (4, 0, -4, -9)):
            f(n, -14, -20, -12, sp)
        f("Thumb", -12, -10, -8, 10)
    elif pose == "point":
        f("Index", -14, -20, -12, 2)
        for n in ("Middle", "Ring", "Pinky"):
            f(n, 72, 88, 52)
        f("Thumb", 18, 30, 20, -8)
    elif pose == "fist":
        for n in FINGERS:
            f(n, 74, 92, 56)
        f("Thumb", 22, 38, 28, -12)
    elif pose == "thumbs_up":
        for n in FINGERS:
            f(n, 74, 92, 56)
        f("Thumb", -20, 20, 12, 60)          # thumb straight out along the radial side (up when the forearm is forward)
    elif pose == "ok":
        f("Index", 50, 50, 35, 0)
        f("Middle", -6, -8, -4, -2); f("Ring", 0, -4, -2, -6); f("Pinky", 6, 2, 2, -12)
        f("Thumb", 5, 10, 6, -32)
    elif pose == "grip":
        for n in FINGERS:
            f(n, 36, 44, 28)
        f("Thumb", 8, 16, 10, -6)
    elif pose == "wave":
        for n, sp in zip(FINGERS, (6, 0, -6, -12)):
            f(n, -14, -22, -14, sp)
        f("Thumb", -16, -12, -10, 14)
    else:
        raise KeyError(pose)
    return P(rot=rot)


def rest_pose():
    """Relaxed standing pose from the A-pose: arms hang beside the body with soft elbows."""
    r = {}
    for s in "LR":
        r[f"Shoulder.{s}"] = {"down": 24.0, "fwdx": 4.0}
        r[f"Elbow.{s}"] = {"bend": 12.0}
        r[f"Wrist.{s}"] = {"flex": 4.0}
    return P(rot=r)


# --------------------------------------------------------------- gestures

def explain(side):
    return P(rot={f"Shoulder.{side}": {"down": 14.0, "fwdx": 30.0}, f"Elbow.{side}": {"bend": 70.0, "twist": 50.0},
                  f"Wrist.{side}": {"flex": -10.0}})


def point_fwd(side):
    return P(rot={f"Shoulder.{side}": {"down": -6.0, "fwdx": 62.0}, f"Elbow.{side}": {"bend": 14.0, "twist": 70.0},
                  f"Wrist.{side}": {"flex": -6.0}})


def wave_arm(side):
    return P(rot={f"Shoulder.{side}": {"down": -40.0, "fwdx": 12.0}, f"Elbow.{side}": {"bend": 100.0, "twist": 80.0}})


def hand_up(side):
    """Forearm raised in front of the chest, palm toward the camera (hand close-ups and gesture sheet)."""
    return P(rot={f"Shoulder.{side}": {"down": 18.0, "fwdx": 36.0}, f"Elbow.{side}": {"bend": 105.0, "twist": -86.0},
                  f"Wrist.{side}": {"flex": -4.0}})


def forearm_fwd(side):
    """Forearm held forward, palm facing the body's midline (thumbs-up presentation)."""
    return P(rot={f"Shoulder.{side}": {"down": 18.0, "fwdx": 14.0}, f"Elbow.{side}": {"bend": 88.0}, f"Wrist.{side}": {"flex": 6.0}})


def chin_touch(side):
    return P(rot={f"Shoulder.{side}": {"down": 30.0, "fwdx": 40.0}, f"Elbow.{side}": {"bend": 138.0, "twist": 60.0},
                  f"Wrist.{side}": {"flex": 20.0}})


def book_hold():
    return P(rot={"Shoulder.R": {"down": 22.0, "fwdx": 18.0}, "Elbow.R": {"bend": 62.0, "twist": 70.0}, "Wrist.R": {"flex": -8.0}})


# --------------------------------------------------------------- face

def lids(up=0.0, low=0.0):
    """Eyelid rotation in degrees: positive closes."""
    return P(rot={f"Lid_up.{s}": {"close": up} for s in "LR"} | {f"Lid_low.{s}": {"close": low} for s in "LR"})


def brows(l=0.0, r=0.0, tilt_l=0.0, tilt_r=0.0):
    return P(loc={"Brow.L": (0, 0, l), "Brow.R": (0, 0, r)},
             rot={"Brow.L": {"tilt": tilt_l}, "Brow.R": {"tilt": tilt_r}})


def jaw(deg, side=0.0):
    return P(rot={"Jaw": {"open": deg, "side": side}})


BLINK = {"Teacher": (36.0, 13.0), "Engineer": (34.0, 13.0)}

EXPR = {
    "neutral": P(),
    "smile": merge(P(face={"smile": 0.85}), brows(0.002, 0.002), lids(4, 6)),
    "wide_smile": merge(P(face={"smile": 1.0, "wide": 0.45, "upper_up": 0.35}), jaw(13), brows(0.004, 0.004), lids(6, 10)),
    "surprise": merge(P(face={"round": 0.45, "brow_inner_up": 0.5}), jaw(16), brows(0.0075, 0.0075), lids(-9, -4)),
    "confusion": merge(P(face={"frown": 0.25, "brow_down": 0.25, "press": 0.2}), jaw(2, 5), brows(0.007, -0.002, 3, -2), lids(2, 2)),
    "concern": merge(P(face={"brow_inner_up": 1.0, "frown": 0.55}), brows(0.001, 0.001), lids(5, 0)),
    "thinking": merge(P(face={"press": 0.45, "frown": 0.15, "brow_down": 0.2}), jaw(0, -4), brows(0.006, -0.001, 2, 0), lids(10, 4)),
    "talking": merge(P(face={"smile": 0.35, "wide": 0.2}), jaw(9), brows(0.003, 0.003)),
}

# English visemes -> face props + jaw degrees
VISEME = {
    "REST": (P(), 0.0),
    "AA": (P(face={"wide": 0.2}), 15.0),
    "EH": (P(face={"wide": 0.45, "upper_up": 0.2}), 9.0),
    "EE": (P(face={"wide": 0.8, "upper_up": 0.35, "smile": 0.2}), 5.0),
    "OH": (P(face={"round": 0.7}), 12.0),
    "OO": (P(face={"round": 1.15}), 5.0),
    "MBP": (P(face={"press": 1.0}), 0.0),
    "FV": (P(face={"fv": 1.0, "upper_up": 0.2}), 3.0),
    "TH": (P(face={"wide": 0.2}), 6.0),
    "L": (P(face={"wide": 0.15}), 9.0),
    "CH": (P(face={"round": 0.55, "upper_up": 0.3}), 4.0),
    "R": (P(face={"round": 0.5}), 6.0),
}


def viseme(name, w=1.0):
    p, j = VISEME[name]
    return scale_pose(merge(p, jaw(j)), w)
