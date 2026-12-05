"""V2 rig additions: engineer turnaround views (3/4, side, back) and teacher back view.

Inputs (V2 rig dir): turn_x4.png / turn_x4_cut.png (engineer turnaround from the user's sheet),
tback_x4_cut.png (teacher back view). Reuses the v1 recolour + official-emblem patch.
Usage: PDO_LOGO_SRC=official_logo.jpg python3 rig_v2.py V2RIG V1RIG_OUT
"""
import json, os, sys
import numpy as np
from PIL import Image
sys.argv, _args = sys.argv[:1] + ["/nonexistent"], sys.argv
# import helpers from rig.py without running its v1 build
src = open(os.path.join(os.path.dirname(__file__), "rig.py")).read().split("emblem_patch(512).save")[0]
src = src.replace('R = sys.argv[1]\nO = f"{R}/out"\nos.makedirs(O, exist_ok=True)', "")
exec(compile(src, "rig_helpers", "exec"))
R2, O = _args[1], _args[2]

BB = {"front": (25, 108, 347, 1184), "q": (464, 36, 757, 1196), "side": (876, 45, 1061, 1184),
      "back3": (1179, 109, 1437, 1184), "back": (1553, 114, 1878, 1184)}
cut = Image.open(f"{R2}/turn_x4_cut.png").convert("RGBA")
srcim = np.asarray(Image.open(f"{R2}/turn_x4.png").convert("RGB"))


def to_blue(im):
    a = np.asarray(im).astype(np.float32) / 255
    rgb, al = a[..., :3], a[..., 3]
    h, s, v = rgb_to_hsv(rgb)
    orange = (h > 6) & (h < 42) & (s > 0.5) & (v > 0.25)
    w = np.clip((s - 0.45) / 0.15, 0, 1) * orange
    nrgb = hsv_to_rgb(np.full_like(h, 216.0), np.clip(s * 0.95, 0, 1), v * 0.62)
    rgb2 = rgb * (1 - w[..., None]) + nrgb * w[..., None]
    return Image.fromarray((np.dstack([rgb2, al]) * 255).clip(0, 255).astype(np.uint8), "RGBA")


out = {}
for name in ["q", "side", "back"]:
    x0, y0, x1, y1 = BB[name]
    p = cut.crop((x0 - 8, 0, x1 + 8, y1 + 8))
    a = np.asarray(p).copy()
    # white helmet on light background: restore rows of the helmet from source, fill between edges
    sub = srcim[0:y1 + 8, x0 - 8:x1 + 8]
    hy = y0 + 150
    a[:hy, :, :3] = sub[:hy]
    for y in range(hy):
        xs = np.where(a[y, :, 3] > 60)[0]
        if len(xs) > 1:
            a[y, xs[0]:xs[-1] + 1, 3] = 255
    p = solidify(Image.fromarray(a, "RGBA"))
    if name == "back":
        # the sheet's white helmet is invisible against its white backdrop in the back view:
        # paint the same white helmet (dome + brim) over the hair, matching the other views
        from PIL import ImageDraw, ImageFilter
        cx, ox_ = 1715 - (x0 - 8), 0
        hl = Image.new("RGBA", (p.width * 4, p.height * 4 // 6), (0, 0, 0, 0))
        dd = ImageDraw.Draw(hl)
        S = 4
        dd.ellipse(((cx - 66) * S, 30 * S, (cx + 66) * S, 190 * S), fill=(236, 238, 242, 255), outline=(150, 150, 160, 255), width=3 * S)
        dd.rectangle(((cx - 80) * S, 112 * S, (cx + 80) * S, 200 * S), fill=(0, 0, 0, 0))
        dd.rounded_rectangle(((cx - 74) * S, 104 * S, (cx + 74) * S, 122 * S), radius=8 * S, fill=(226, 228, 233, 255), outline=(150, 150, 160, 255), width=3 * S)
        dd.line(((cx) * S, 36 * S, (cx) * S, 104 * S), fill=(205, 207, 214, 255), width=7 * S)
        dd.ellipse(((cx - 40) * S, 44 * S, (cx - 10) * S, 70 * S), fill=(252, 252, 255, 255))
        hl = hl.resize((p.width, hl.height // S), Image.LANCZOS)
        p.alpha_composite(hl, (0, 0))
    p = to_blue(p)
    W, H = p.size
    mouth = None
    if name == "q":
        # left chest pocket (viewer's right) as on the real uniform; emblem cut from the official file
        d = 56
        p.alpha_composite(emblem_patch(d), (int(650 - (x0 - 8) - d / 2), int(392 - d / 2)))
        mouth = [592 - (x0 - 8), 193]
    p, bb = autocrop(p)
    ox, oy = max(bb[0] - 6, 0), max(bb[1] - 6, 0)
    if mouth:
        mouth = [mouth[0] - ox, mouth[1] - oy]
    p.save(f"{O}/eng_{name}.png")
    out[f"eng_{name}"] = {"body": f"eng_{name}.png", "size": p.size, "mouth": mouth}

t = solidify(Image.open(f"{R2}/tback_x4_cut.png").convert("RGBA"))
t, _ = autocrop(t)
t.save(f"{O}/tea_back.png")
out["tea_back"] = {"body": "tea_back.png", "size": t.size}

rj = json.load(open(f"{O}/rig.json"))
rj.update(out)
json.dump(rj, open(f"{O}/rig.json", "w"), indent=1)
print(json.dumps(out, indent=1))
