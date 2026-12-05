"""Build character cut-out rigs from the user's character sheets.

Inputs (scratch RIG dir): e_x4_cut.png, t_x4_cut.png, t_heads_x4_cut.png, ev_x4.png,
logo_emblem_x4.png, logo_text_x4.png
Outputs: RIG/out/*.png + rig.json
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

R = sys.argv[1]
O = f"{R}/out"
os.makedirs(O, exist_ok=True)


def rgb_to_hsv(a):
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    d = mx - mn + 1e-6
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    s = np.where(mx > 0, d / (mx + 1e-6), 0)
    return h, s, mx


def hsv_to_rgb(h, s, v):
    c = v * s
    x = c * (1 - np.abs((h / 60) % 2 - 1))
    m = v - c
    z = np.zeros_like(h)
    k = (h // 60).astype(int) % 6
    r = np.choose(k, [c, x, z, z, x, c]); g = np.choose(k, [x, c, c, x, z, z]); b = np.choose(k, [z, z, x, c, c, x])
    return np.stack([r + m, g + m, b + m], -1)


def solidify(im):
    """Fill alpha holes (white helmet on white bg) and drop stray specks."""
    from scipy import ndimage as nd
    a = np.asarray(im).copy()
    m = a[..., 3] > 60
    lab, n = nd.label(m)
    if n > 1:
        sizes = nd.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, 1 + np.where(sizes > sizes.max() * 0.02)[0])
    filled = nd.binary_fill_holes(nd.binary_closing(m, iterations=4))
    al = a[..., 3].astype(np.float32)
    al = np.where(filled & ~nd.binary_erosion(filled, iterations=2), al, np.where(filled, 255, 0))
    a[..., 3] = al.clip(0, 255).astype(np.uint8)
    return Image.fromarray(a, "RGBA")


def autocrop(im, pad=6):
    bb = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
    return im.crop((max(bb[0] - pad, 0), max(bb[1] - pad, 0), bb[2] + pad, bb[3] + pad)), bb


# ---------------- logo pieces (white background -> alpha) ----------------
def white_to_alpha(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32) / 255
    wht = a.min(-1)
    alpha = np.clip((1 - wht) / 0.25, 0, 1)
    # un-premultiply against white
    col = np.where(alpha[..., None] > 0.01, (a - (1 - alpha[..., None])) / np.maximum(alpha[..., None], 0.01), 0)
    out = np.dstack([np.clip(col, 0, 1), alpha])
    return Image.fromarray((out * 255).astype(np.uint8), "RGBA")


# PDO circular emblem for the coverall / vehicle: cut directly from the official logo file
# (no redrawing, no AI upscaling; original green and red), on a white round patch as on real uniforms.
OFFICIAL = os.environ.get("PDO_LOGO_SRC", "")
_off = Image.open(OFFICIAL).convert("RGB")
emb_src = _off.crop((205, 22, 266, 75))          # emblem only, with its own white margin


def emblem_patch(diam):
    inner = int(diam * 0.80)
    e_ = emb_src.resize((inner, round(emb_src.height * inner / emb_src.width)), Image.LANCZOS)
    p = Image.new("RGBA", (diam, diam), (0, 0, 0, 0))
    m = Image.new("L", (diam * 4, diam * 4), 0)
    ImageDraw.Draw(m).ellipse((0, 0, diam * 4 - 1, diam * 4 - 1), fill=255)
    disk = Image.new("RGBA", (diam, diam), (255, 255, 255, 255))
    disk.putalpha(m.resize((diam, diam), Image.LANCZOS))
    p.alpha_composite(disk)
    p.paste(e_, ((diam - e_.width) // 2, (diam - e_.height) // 2))
    p.putalpha(disk.getchannel("A"))
    return p


emblem_patch(512).save(f"{O}/pdo_badge.png")

# ---------------- ENGINEER: orange -> PDO blue ----------------
e = solidify(Image.open(f"{R}/e_x4_cut.png").convert("RGBA"))
# helmet: white on white background -> fill each row between outer edges (dome is convex)
_a = np.asarray(e).copy()
_src = np.asarray(Image.open(f"{R}/e_x4.png").convert("RGB"))
_a[:262, :, :3] = _src[:262]
for y in range(0, 262):
    xs = np.where(_a[y, :, 3] > 60)[0]
    if len(xs) > 1:
        _a[y, xs[0]:xs[-1] + 1, 3] = 255
e = Image.fromarray(_a, "RGBA")
a = np.asarray(e).astype(np.float32) / 255
rgb, al = a[..., :3], a[..., 3]
h, s, v = rgb_to_hsv(rgb)
# remove light-blue panel remnants (low-sat bluish, very light)
panel = (h > 190) & (h < 230) & (s < 0.2) & (v > 0.82)
panel[:300] = False
# (panel removal disabled: rembg already excludes the panel; it speckled stripes)
orange = (h > 6) & (h < 42) & (s > 0.5) & (v > 0.25)
# soft weight by saturation to keep anti-aliased edges clean
w = np.clip((s - 0.45) / 0.15, 0, 1) * orange
nh = np.full_like(h, 216.0)
nrgb = hsv_to_rgb(nh, np.clip(s * 0.95, 0, 1), v * 0.62)
rgb2 = rgb * (1 - w[..., None]) + nrgb * w[..., None]
e = Image.fromarray((np.dstack([rgb2, al]) * 255).clip(0, 255).astype(np.uint8), "RGBA")
e = e.filter(ImageFilter.SMOOTH_MORE) if False else e
W, H = e.size

# PDO emblem on the LEFT chest pocket (viewer's right), matching the real uniform
bd = emblem_patch(128)
e.alpha_composite(bd, (int(W * 0.600 - 64), int(H * 0.305 - 64)))
# Oman flag patch on the left upper sleeve (as in the reference photo)
fl = Image.new("RGBA", (78, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(fl)
d.rectangle((0, 0, 77, 17), fill=(255, 255, 255, 255)); d.rectangle((0, 17, 77, 34), fill=(219, 22, 31, 255))
d.rectangle((0, 34, 77, 51), fill=(0, 140, 60, 255)); d.rectangle((0, 0, 24, 51), fill=(219, 22, 31, 255))
fl = fl.rotate(-14, expand=True, resample=Image.BICUBIC)
e.alpha_composite(fl, (int(W * 0.19), int(H * 0.232)))
e, ebb = autocrop(e)
# clear the sheet's light-blue backdrop panel visible through the arm/torso gap
_a = np.asarray(e).copy()
_h, _s, _v = rgb_to_hsv(_a[..., :3].astype(np.float32) / 255)
_g = np.zeros(_h.shape, bool); _g[800:990, 150:310] = True
_a[..., 3] = np.where(_g & (_s < 0.25) & (_v > 0.75) & (_h > 180) & (_h < 240), 0, _a[..., 3])
e = Image.fromarray(_a, "RGBA")
e.save(f"{O}/eng_body.png")
eox, eoy = max(ebb[0] - 6, 0), max(ebb[1] - 6, 0)

# mouth patches from the viseme chart
ev = Image.open(f"{R}/ev_x4.png").convert("RGB")
VIS = {"BMP": (785, 254), "L": (785, 655), "R": (1362, 655), "CDG": (493, 255), "CH": (493, 656),
       "AEI": (1072, 257), "TH": (1650, 657), "U": (205, 657), "O": (200, 262),
       "SMILE": (1362, 1020), "HAPPY": (493, 1021)}
SC = 1.38
pw, ph = 50, 20
mask = Image.new("L", (pw * 2, ph * 2 + 16), 0)
ImageDraw.Draw(mask).ellipse((10, 6, pw * 2 - 10, ph * 2 + 8), fill=255)
mask = mask.filter(ImageFilter.GaussianBlur(5))
for k, (cx, cy) in VIS.items():
    p = ev.crop((cx - pw, cy - ph - 4, cx + pw, cy + ph + 12)).convert("RGBA")
    p.putalpha(mask)
    p = p.resize((int(p.width * SC), int(p.height * SC)), Image.LANCZOS)
    p.save(f"{O}/eng_m_{k}.png")
# mouth centre in body coords (from the upscaled sheet: mouth at ~(585,437))
eng_mouth = (585 - eox, 437 - eoy + int(4 * SC))

# ---------------- TEACHER ----------------
t = Image.open(f"{R}/t_x4_cut.png").convert("RGBA")
th = Image.open(f"{R}/t_heads_x4_cut.png").convert("RGBA")
HB = [(64, 44, 251, 293), (288, 43, 476, 312), (512, 43, 700, 304), (736, 44, 923, 296), (959, 43, 1148, 318),
      (1184, 44, 1372, 306), (1408, 44, 1595, 293), (1632, 41, 1820, 291), (1857, 41, 2044, 292),
      (60, 340, 255, 603), (284, 340, 480, 625), (508, 340, 703, 623), (732, 340, 927, 618), (956, 340, 1151, 617),
      (1180, 340, 1374, 620), (1404, 340, 1599, 605), (1628, 340, 1824, 603), (1852, 340, 2046, 603)]
rigs = {}
for name, (x0, x1), headbox, idx in [("front", (530, 1034), (686, 6, 872, 252), [0, 6, 4, 5, 1, 8]),
                                     ("side", (40, 540), (242, 6, 434, 258), [9, 13, 12, 14, 10, 17])]:
    body = t.crop((x0, 0, x1, t.height))
    body = solidify(body)
    body, bb = autocrop(body)
    ox, oy = x0 + max(bb[0] - 6, 0), max(bb[1] - 6, 0)
    heads = []
    for j, i in enumerate(idx):
        hb = HB[i]
        hd = th.crop((hb[0] - 4, hb[1] - 4, hb[2] + 4, hb[3] + 4))
        hd.save(f"{O}/tea_{name}_h{j}.png")
        heads.append(f"tea_{name}_h{j}.png")
    # anchor: top-centre of head in body coords; ref width for scaling
    hx = (headbox[0] + headbox[2]) / 2 - ox
    hy = headbox[1] - oy
    hw = headbox[2] - headbox[0]
    body.save(f"{O}/tea_{name}_body.png")
    rigs[f"tea_{name}"] = {"body": f"tea_{name}_body.png", "heads": heads, "head_anchor": [hx, hy],
                           "head_w": hw, "size": body.size}

rigs["eng"] = {"body": "eng_body.png", "mouth": list(eng_mouth), "size": e.size,
               "mouths": {k: f"eng_m_{k}.png" for k in VIS}}
json.dump(rigs, open(f"{O}/rig.json", "w"), indent=1)
print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != 'mouths'} for k, v in rigs.items()}, indent=1))
