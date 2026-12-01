import numpy as np
from PIL import Image, ImageFilter, ImageEnhance, ImageOps
R = "/tmp/claude-0/-home-user-Nasr/b44a7831-0154-5642-aaa2-07a17bac4ff8/scratchpad/"
OUT = R + "build/img/"
W, H = 2560, 1440
BASE = np.array([6, 26, 23], float)
yy, xx = np.mgrid[0:H, 0:W].astype(float)
pat = Image.open(R + "tpl/u/ppt/media/image7.png").convert("RGBA").resize((W, int(W * 2481 / 3509)))
pat = pat.crop((0, 0, W, H))
pa = np.array(pat, float)[..., 3:4] / 255.0          # line alpha
def glow(cx, cy, r, color, k):
    d = np.sqrt((xx - cx * W) ** 2 + (yy - cy * H) ** 2) / (r * W)
    return np.exp(-d ** 2)[..., None] * np.array(color, float)[None, None] * k
def make_bg(name, glows, pattern_center=(0.7, 0.6), pattern_k=0.45):
    img = np.ones((H, W, 3)) * BASE
    for g in glows: img += glow(*g)
    pm = np.exp(-(((xx - pattern_center[0] * W) / (0.55 * W)) ** 2 + ((yy - pattern_center[1] * H) / (0.75 * H)) ** 2))[..., None]
    img = img * (1 - pa * pm * pattern_k) + np.array([0, 180, 119.])[None, None] * pa * pm * pattern_k * 0.55
    v = 1 - 0.38 * (((xx / W - 0.5) * 1.6) ** 2 + ((yy / H - 0.5) * 1.6) ** 2)
    img = img * np.clip(v, 0.55, 1)[..., None]
    img += np.random.default_rng(1).normal(0, 1.2, img.shape)   # film grain, kills banding
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(OUT + name, quality=92)
make_bg("bg_right.jpg", [(0.86, 0.78, 0.55, (8, 154, 162), 0.30), (0.05, 0.05, 0.5, (0, 180, 119), 0.10)], (0.75, 0.6))
make_bg("bg_center.jpg", [(0.5, 0.48, 0.42, (0, 180, 119), 0.22), (0.5, 1.0, 0.6, (8, 154, 162), 0.18)], (0.5, 0.5), 0.35)
make_bg("bg_left.jpg", [(0.12, 0.8, 0.55, (0, 180, 119), 0.24), (0.95, 0.1, 0.45, (8, 154, 162), 0.12)], (0.25, 0.6))
make_bg("bg_plain.jpg", [(0.5, 0.5, 0.7, (8, 154, 162), 0.06)], (0.5, 0.5), 0.0)

def duotone(src, name, focus_x=0.5, shade_left=True, crop_box=None):
    im = Image.open(R + "assets/" + src).convert("RGB")
    if crop_box: im = im.crop(crop_box)
    tw, th = 1920, 1080
    s = max(tw / im.width, th / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    left = int((im.width - tw) * focus_x); im = im.crop((left, 0, left + tw, th))
    g = np.array(ImageOps.grayscale(im), float) / 255.0
    g = np.clip((g - 0.08) / 0.9, 0, 1) ** 1.15
    dark, mid, light = np.array([4, 22, 19.]), np.array([8, 120, 110.]), np.array([200, 245, 225.])
    out = np.where(g[..., None] < 0.55, dark + (mid - dark) * (g[..., None] / 0.55), mid + (light - mid) * ((g[..., None] - 0.55) / 0.45))
    if shade_left:
        x = np.linspace(0, 1, tw)[None, :, None]
        m = np.clip((x - 0.12) / 0.55, 0, 1) ** 1.3
        if shade_left == "right": m = m[:, ::-1]
        out = out * (0.22 + 0.78 * m) + BASE * (1 - m) * 0.6
    y = np.linspace(0, 1, th)[:, None, None]
    out = out * (1 - 0.45 * np.clip((y - 0.72) / 0.28, 0, 1))  # bottom fade for timeline
    xx_ = np.linspace(0, 1, tw)[None, :, None]
    top = np.clip(1 - y / 0.34, 0, 1) ** 1.2 * np.clip(1 - xx_ / 0.75, 0, 1) ** 0.6
    out = out * (1 - 0.78 * top) + BASE * 0.78 * top
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT + name, quality=92)
duotone("ship.jpg", "ship_duo.jpg", 0.0, "right")
duotone("seal.jpg", "seal_duo.jpg", 0.5, crop_box=(0, 120, 1920, 1300))

def fit(src, name, aspect, fx=0.5, fy=0.5, enh=None):
    im = Image.open(R + "assets/" + src).convert("RGB")
    if im.width / im.height > aspect:
        nw = int(im.height * aspect); l = int((im.width - nw) * fx); im = im.crop((l, 0, l + nw, im.height))
    else:
        nh = int(im.width / aspect); t = int((im.height - nh) * fy); im = im.crop((0, t, im.width, t + nh))
    if enh: im = enh(im)
    im.save(OUT + name, quality=90)
fit("wang.jpg", "wang_fit.jpg", 5.0 / 4.8, 0.5, 0.05)
fit("f3.jpg", "f3_fit.jpg", 6.05 / 4.55, 0.38, 0.5)
fit("card.png", "card_fit.jpg", 1.62, 0.5, 0.55)
print("ok")
