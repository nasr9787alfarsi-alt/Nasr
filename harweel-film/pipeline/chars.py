"""Cut-out character puppets with amplitude-driven lip-sync, blinks, breathing and sway."""
import json, math
from functools import lru_cache
from PIL import Image

RIG = None
_cache = {}


def init(rigdir):
    global RIG
    RIG = rigdir
    _cache["rig"] = json.load(open(f"{rigdir}/rig.json"))


@lru_cache(maxsize=None)
def img(name):
    return Image.open(f"{RIG}/{name}").convert("RGBA")


@lru_cache(maxsize=256)
def scaled(name, sc_q):
    im = img(name)
    sc = sc_q / 1000
    return im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)


ENG_SEQ = {0: ["BMP"], 1: ["L", "R", "U"], 2: ["CDG", "CH", "TH"], 3: ["AEI", "TH", "CDG"], 4: ["O", "AEI"]}


def level(op):
    return 0 if op < 0.12 else 1 if op < 0.32 else 2 if op < 0.55 else 3 if op < 0.78 else 4


def build(kind, t, op, speaking, pose="front", mood="smile", seed=0):
    """Return full-res RGBA puppet frame (unscaled) and its foot anchor."""
    rig = _cache["rig"]
    blink = ((t * 1000 + seed * 977) % 4100) < 120
    if kind == "eng":
        r = rig["eng"]
        body = img(r["body"]).copy()
        if speaking:
            lv = level(op)
            opts = ENG_SEQ[lv]
            m = opts[int(t * 7 + seed) % len(opts)]
        else:
            m = "SMILE" if mood == "smile" else "HAPPY"
        mi = img(r["mouths"][m])
        mx, my = r["mouth"]
        body.alpha_composite(mi, (int(mx - mi.width / 2), int(my - mi.height / 2)))
        return body
    r = rig[f"tea_{pose}"]
    body = img(r["body"]).copy()
    if speaking:
        lv = level(op)
        hi = [0, 1, 2, 3, 4][lv]
    else:
        hi = 5 if blink else 0
    hd = img(r["heads"][hi])
    sc = r["head_w"] / (hd.width - 8)
    if abs(sc - 1) > 0.02:
        hd = hd.resize((int(hd.width * sc), int(hd.height * sc)), Image.LANCZOS)
    hx, hy = r["head_anchor"]
    # head bob while talking
    bob = int(3 * math.sin(t * 9 + seed)) if speaking else 0
    body.alpha_composite(hd, (int(hx - hd.width / 2), int(hy - 4 * sc + bob)))
    return body


def place(canvas, kind, x, y_foot, height, t, op=0.0, speaking=False, pose="front", mood="smile",
          seed=0, flip=False, alpha=1.0, shadow=True):
    """Composite a puppet with feet at (x, y_foot) and given pixel height."""
    fr = build(kind, t, op, speaking, pose, mood, seed)
    breath = 1 + 0.006 * math.sin(t * 2.1 + seed)
    sway = 0.5 * math.sin(t * 0.9 + seed * 1.7) + (0.6 * math.sin(t * 5.3) * op if speaking else 0)
    sc = height / fr.height
    fr = fr.resize((max(1, int(fr.width * sc)), max(1, int(fr.height * sc * breath))), Image.LANCZOS)
    if flip:
        fr = fr.transpose(Image.FLIP_LEFT_RIGHT)
    fr = fr.rotate(sway, resample=Image.BICUBIC, expand=True, center=(fr.width / 2, fr.height))
    if alpha < 1:
        a = fr.getchannel("A").point(lambda v: int(v * alpha))
        fr.putalpha(a)
    if shadow:
        sh = Image.new("RGBA", (int(fr.width * 0.9), int(height * 0.05)), (0, 0, 0, 0))
        from PIL import ImageDraw, ImageFilter
        ImageDraw.Draw(sh).ellipse((0, 0, sh.width - 1, sh.height - 1), fill=(20, 12, 5, int(110 * alpha)))
        sh = sh.filter(ImageFilter.GaussianBlur(max(2, height * 0.012)))
        canvas.alpha_composite(sh, (int(x - sh.width / 2), int(y_foot - sh.height / 2)))
    canvas.alpha_composite(fr, (int(x - fr.width / 2), int(y_foot - fr.height)))
