"""Frame compositor: plates + characters + motion graphics -> 1080x1920 @30fps.

Usage: python3 comp.py WORK PLATES RIG GEO OUT.mp4 [--workers 4] [--only SHOT] [--still t1,t2,...]
"""
import json, math, os, subprocess, sys, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chars

WORK, PLATES, RIG, GEO, OUTF = sys.argv[1:6]
OPTS = sys.argv[6:]
W, H, FPS = 1080, 1920, 30
TL = json.load(open(f"{WORK}/timeline.json"))
SHOTS = TL["shots"]
DUR = TL["duration"]
chars.init(RIG)

FD = "/usr/share/fonts/opentype/inter"
@lru_cache(maxsize=None)
def F(size, w="SemiBold", disp=False):
    return ImageFont.truetype(f"{FD}/{'InterDisplay' if disp else 'Inter'}-{w}.otf", size)

GOLD = (242, 177, 52); NAVY = (9, 22, 38); WHITE = (255, 255, 255); OIL = (120, 62, 16)
GAS = (255, 214, 70); TEAL = (64, 200, 190); RED = (214, 52, 40); GREY = (150, 156, 166)


# ------------------------------------------------------------------ utils
def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def eout(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def fade(t, a, b, d=0.35):
    """1 inside [a,b] with soft edges."""
    return ease((t - a) / d) * (1 - ease((t - (b - d)) / d))


def rr(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def over(base, top, alpha=1.0):
    if alpha <= 0:
        return
    if alpha < 1:
        top = top.copy()
        top.putalpha(top.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(top)


def text(d, xy, s, f, fill=WHITE, anchor="la", shadow=True):
    if shadow:
        d.text((xy[0] + 2, xy[1] + 3), s, font=f, fill=(0, 0, 0, 120), anchor=anchor)
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def glow(img, radius=18, strength=1.0):
    g = img.filter(ImageFilter.GaussianBlur(radius))
    if strength != 1:
        g.putalpha(g.getchannel("A").point(lambda v: min(255, int(v * strength))))
    out = layer(); out.alpha_composite(g); out.alpha_composite(img)
    return out


def vignette():
    return _vig()


@lru_cache(maxsize=1)
def _vig():
    y, x = np.mgrid[0:H, 0:W]
    r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.7)) ** 2)
    a = (np.clip(r - 0.55, 0, 1) * 200).astype(np.uint8)
    v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a
    return Image.fromarray(v, "RGBA")


# ------------------------------------------------------------------ plates
@lru_cache(maxsize=48)
def plate_img(shot, f):
    f = min(max(int(f), 1), nframes(shot))
    p = f"{PLATES}/{shot}/{f:04d}.png"
    im = Image.open(p).convert("RGB")
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    return im


@lru_cache(maxsize=None)
def nframes(shot):
    return len([f for f in os.listdir(f"{PLATES}/{shot}") if f.endswith(".png")])


@lru_cache(maxsize=None)
def proj(shot):
    try:
        return json.load(open(f"{PLATES}/{shot}/proj.json"))
    except Exception:
        return {}


def plate(shot, pos):
    """pos: fractional frame number (1-based). Blends neighbours for smooth 30 fps."""
    n = nframes(shot)
    pos = min(max(pos, 1), n)
    a = int(math.floor(pos)); b = min(a + 1, n); w = pos - a
    A = plate_img(shot, a)
    if w < 0.02 or a == b:
        return A.convert("RGBA")
    return Image.blend(A, plate_img(shot, b), w).convert("RGBA")


def pf(shot, frac):
    return 1 + min(max(frac, 0), 1) * (nframes(shot) - 1)


def P(shot, pos, name):
    d = proj(shot)
    n = nframes(shot)
    k = str(int(round(min(max(pos, 1), n))))
    if k not in d:
        k = next(iter(d))
    x, y, _ = d[k][name]
    return x * W, (1 - y) * H


def zoom(im, s, cx=0.5, cy=0.5):
    if abs(s - 1) < 1e-3:
        return im
    w, h = int(W / s), int(H / s)
    x0 = int((W - w) * cx); y0 = int((H - h) * cy)
    return im.crop((x0, y0, x0 + w, y0 + h)).resize((W, H), Image.BICUBIC)


@lru_cache(maxsize=16)
def blurred(shot, f, r=14, dark=0.45):
    im = plate_img(shot, f).filter(ImageFilter.GaussianBlur(r)).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (*NAVY, int(255 * dark)))
    im.alpha_composite(ov)
    return im


# ------------------------------------------------------------------ dialogue state
def speech(shot, t):
    """Return {spk: openness} for whoever is speaking at global time t, and current caption."""
    out, cap = {}, None
    for ln in shot["lines"]:
        if ln["start"] - 0.05 <= t <= ln["start"] + ln["dur"] + 0.05:
            i = int((t - ln["start"]) * FPS)
            env = ln["env"]
            op = env[min(max(i, 0), len(env) - 1)]
            out[ln["spk"]] = op
            cap = ln
        if ln["start"] - 0.2 <= t <= ln["start"] + ln["dur"] + 0.35:
            cap = ln
    return out, cap


def put_char(c, kind, x, yfoot, h, t, sp, pose="front", alpha=1.0, seed=0, flip=False):
    key = "E" if kind == "eng" else "T"
    op = sp.get(key, 0.0)
    chars.place(c, kind, x, yfoot, h, t, op=op, speaking=key in sp, pose=pose, seed=seed, alpha=alpha, flip=flip,
                shadow=yfoot < H + 10)


def caption(c, ln, t):
    if not ln:
        return
    a = fade(t, ln["start"] - 0.2, ln["start"] + ln["dur"] + 0.35, 0.2)
    if a <= 0:
        return
    f = F(40, "SemiBold")
    words = ln["text"].split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if f.getlength(trial) > 880 and cur:
            lines.append(cur); cur = wd
        else:
            cur = trial
    lines.append(cur)
    lh = 54
    bh = lh * len(lines) + 40
    y1 = 1790; y0 = y1 - bh
    L = layer(); d = ImageDraw.Draw(L)
    bw = max(f.getlength(s) for s in lines) + 70
    x0 = (W - bw) / 2
    rr(d, (x0, y0, x0 + bw, y1), 26, fill=(8, 16, 28, 200))
    acc = GOLD if ln["spk"] == "T" else (90, 170, 255)
    rr(d, (x0, y0, x0 + 8, y1), 4, fill=(*acc, 255))
    for i, s in enumerate(lines):
        d.text((W / 2 + 4, y0 + 20 + i * lh), s, font=f, fill=WHITE, anchor="ma")
    over(c, L, a)


def chip(c, s, t, t0=0.0, x=60, y=120, col=GOLD):
    a = ease((t - t0) / 0.5)
    if a <= 0:
        return
    L = layer(); d = ImageDraw.Draw(L)
    f = F(30, "Bold")
    w = f.getlength(s) + 56
    xo = x - 40 * (1 - a)
    rr(d, (xo, y, xo + w, y + 58), 29, fill=(8, 16, 28, 190))
    d.ellipse((xo + 20, y + 23, xo + 32, y + 35), fill=(*col, 255))
    d.text((xo + 42, y + 29), s, font=f, fill=WHITE, anchor="lm")
    over(c, L, a)


def label(c, xy, s, t, t0, side=1, col=WHITE, sub=None, length=150):
    """Leader-line label pointing at xy."""
    a = ease((t - t0) / 0.45)
    if a <= 0:
        return
    L = layer(); d = ImageDraw.Draw(L)
    x, y = xy
    ex = x + side * length * a
    d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(*col, 255), outline=(0, 0, 0, 120), width=2)
    d.line((x, y, ex, y), fill=(*col, 230), width=4)
    f = F(36, "Bold")
    tw = f.getlength(s)
    tx = ex + side * 14
    bx0 = tx if side > 0 else tx - tw - 28
    bh = 56 + (38 if sub else 0)
    rr(d, (bx0 - 4, y - 30, bx0 + tw + 28 + (max(0, F(26, "Medium").getlength(sub) - tw) if sub else 0), y - 30 + bh),
       14, fill=(8, 16, 28, 200))
    d.text((bx0 + 12, y - 2), s, font=f, fill=(*col, 255), anchor="lm")
    if sub:
        d.text((bx0 + 12, y + 34), sub, font=F(26, "Medium"), fill=(220, 225, 232, 255), anchor="lm")
    over(c, L, a)


def big_number(c, val, unit, t, t0, y=330, col=GOLD, size=230, sub=None, fmt="{:,.0f}", dur=1.6):
    a = ease((t - t0) / 0.4)
    if a <= 0:
        return
    v = val * eout((t - t0) / dur)
    s = fmt.format(v)
    L = layer(); d = ImageDraw.Draw(L)
    text(d, (W / 2, y), s, F(size, "ExtraBold", True), fill=(*col, 255), anchor="mm")
    if unit:
        text(d, (W / 2, y + size * 0.62), unit, F(48, "Bold"), anchor="mm")
    if sub:
        text(d, (W / 2, y + size * 0.62 + 62), sub, F(34, "Medium"), fill=(225, 230, 238, 255), anchor="mm")
    over(c, glow(L, 22, 0.8), a)


# ------------------------------------------------------------------ map
@lru_cache(maxsize=1)
def region():
    return json.load(open(f"{GEO}/region.json"))


PLACES = {"Harweel": (54.64, 18.03), "Marmul": (55.18, 18.13), "Salalah": (54.09, 17.02), "Raysut": (54.00, 16.95)}


def mapper(lon0, lon1, lat0, lat1, box):
    x0, y0, x1, y1 = box
    k = math.cos(math.radians((lat0 + lat1) / 2))
    sx = (x1 - x0) / ((lon1 - lon0) * k); sy = (y1 - y0) / (lat1 - lat0)
    s = min(sx, sy)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    clon, clat = (lon0 + lon1) / 2, (lat0 + lat1) / 2
    return lambda lon, lat: (cx + (lon - clon) * k * s, cy - (lat - clat) * s)


@lru_cache(maxsize=4)
def map_base(kind):
    """Pre-drawn map background (RGBA)."""
    L = Image.new("RGBA", (W, H), (*NAVY, 255))
    d = ImageDraw.Draw(L)
    for gx in range(0, W, 60):
        d.line((gx, 0, gx, H), fill=(255, 255, 255, 10))
    for gy in range(0, H, 60):
        d.line((0, gy, W, gy), fill=(255, 255, 255, 10))
    if kind == "oman":
        m = mapper(51.5, 60.2, 16.3, 26.6, (80, 470, 1000, 1060))
    else:
        m = mapper(52.9, 56.4, 16.4, 19.2, (40, 330, 1040, 1420))
    for name, g in region().items():
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            pts = [m(*p) for p in poly[0]]
            if len(pts) < 3:
                continue
            if name == "Oman":
                d.polygon(pts, fill=(196, 160, 110, 255), outline=(240, 214, 170, 255))
            else:
                d.polygon(pts, fill=(52, 62, 76, 255), outline=(80, 92, 108, 255))
    return L, m


def draw_route(d, pts, prog, col, width=8, dash=False):
    # polyline partial draw
    seg = [(math.dist(pts[i], pts[i + 1])) for i in range(len(pts) - 1)]
    tot = sum(seg); goal = tot * prog
    acc = 0; out = [pts[0]]
    for i, s in enumerate(seg):
        if acc + s <= goal:
            out.append(pts[i + 1]); acc += s
        else:
            r = (goal - acc) / s if s else 0
            out.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * r, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * r))
            break
    if dash:
        for i in range(len(out) - 1):
            a, b = out[i], out[i + 1]
            n = int(math.dist(a, b) // 22) + 1
            for k in range(n):
                if k % 2 == 0:
                    t0, t1 = k / n, min(1, (k + 1) / n)
                    d.line((a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0,
                            a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1), fill=col, width=width)
    else:
        d.line(out, fill=col, width=width, joint="curve")
    return out[-1]


def pin(d, xy, name, col=RED, side=1, r=14, f=None):
    x, y = xy
    d.ellipse((x - r - 6, y - r - 6, x + r + 6, y + r + 6), fill=(*col, 70))
    d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, 255), outline=WHITE, width=4)
    f = f or F(34, "Bold")
    tx = x + side * (r + 16)
    d.text((tx + 2, y + 2), name, font=f, fill=(0, 0, 0, 160), anchor="lm" if side > 0 else "rm")
    d.text((tx, y), name, font=f, fill=WHITE, anchor="lm" if side > 0 else "rm")


# ------------------------------------------------------------------ 2D scenes
def scene_pores(c, t):
    """Normal rock vs tight rock: droplets flowing through pore throats."""
    L = layer(); d = ImageDraw.Draw(L)
    for k, (title, x0, tight) in enumerate((("NORMAL ROCK", 60, False), ("TIGHT ROCK", 560, True))):
        y0, w, h = 400, 460, 660
        rr(d, (x0, y0, x0 + w, y0 + h), 26, fill=(30, 26, 22, 235), outline=(255, 255, 255, 60), width=2)
        text(d, (x0 + w / 2, y0 - 46), title, F(38, "Bold"), fill=(*(GOLD if tight else TEAL), 255), anchor="mm")
        rnd = random.Random(11 + k)
        gr = 44 if not tight else 50
        step = 100 if not tight else 104
        grains = []
        for gy in range(int(y0 + 60), int(y0 + h - 30), step):
            for gx in range(int(x0 + 50), int(x0 + w - 20), step):
                ox = (step / 2 if ((gy - y0) // step) % 2 else 0)
                cx, cy = gx + ox + rnd.uniform(-6, 6), gy + rnd.uniform(-6, 6)
                if cx > x0 + w - 30:
                    continue
                grains.append((cx, cy))
                rg = gr + rnd.uniform(-4, 4)
                d.ellipse((cx - rg, cy - rg, cx + rg, cy + rg), fill=(196, 160, 112, 255), outline=(120, 92, 60, 255), width=3)
                d.ellipse((cx - rg * 0.6, cy - rg * 0.7, cx - rg * 0.1, cy - rg * 0.3), fill=(220, 190, 150, 255))
        # droplets travel left->right through channels between grain rows
        speed = 140 if not tight else 18
        for i in range(18):
            lane = y0 + 110 + (i % 7) * step
            ph = (i * 97) % w
            px = x0 + 20 + ((ph + t * speed * (0.8 + 0.4 * ((i * 37) % 10) / 10)) % (w - 40))
            wob = math.sin(px * 0.06 + i) * (12 if not tight else 4)
            rd = 16 if not tight else 13
            d.ellipse((px - rd, lane + wob - rd, px + rd, lane + wob + rd), fill=(*OIL, 255), outline=(40, 18, 4, 255), width=3)
            d.ellipse((px - rd * 0.5, lane + wob - rd * 0.6, px, lane + wob - rd * 0.1), fill=(200, 140, 70, 200))
        # flow arrow
        ax = x0 + w / 2
        col = TEAL if not tight else RED
        d.line((ax - 110, y0 + h + 60, ax + 90, y0 + h + 60), fill=(*col, 255), width=10)
        d.polygon([(ax + 90, y0 + h + 40), (ax + 130, y0 + h + 60), (ax + 90, y0 + h + 80)], fill=(*col, 255))
        if tight:
            # a stop marker pulses on the tight side
            pa = 0.6 + 0.4 * math.sin(t * 5)
            d.line((ax - 30, y0 + h + 30, ax + 30, y0 + h + 90), fill=(*RED, int(255 * pa)), width=8)
        text(d, (ax, y0 + h + 118), "Oil flows easily" if not tight else "Oil barely moves", F(32, "SemiBold"),
             anchor="mm")
    return L


def gauge(c, t, t0, val=14000):
    L = layer(); d = ImageDraw.Draw(L)
    cx, cy, R = W / 2, 700, 320
    d.ellipse((cx - R - 30, cy - R - 30, cx + R + 30, cy + R + 30), fill=(14, 22, 34, 240), outline=(200, 205, 215, 255),
              width=10)
    a0, a1 = 135, 405
    for i in range(0, 17):
        ang = math.radians(a0 + (a1 - a0) * i / 16)
        r1 = R - (40 if i % 2 == 0 else 22)
        col = (255, 255, 255, 255) if i < 13 else (*RED, 255)
        d.line((cx + R * math.cos(ang), cy + R * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)),
               fill=col, width=6 if i % 2 == 0 else 3)
        if i % 4 == 0:
            v = int(16000 * i / 16)
            text(d, (cx + (R - 95) * math.cos(ang), cy + (R - 95) * math.sin(ang)), f"{v // 1000}k", F(34, "Bold"),
                 anchor="mm", shadow=False)
    d.arc((cx - R + 8, cy - R + 8, cx + R - 8, cy + R - 8), a0 + (a1 - a0) * 12 / 16, a1, fill=(*RED, 200), width=16)
    p = eout((t - t0) / 2.2)
    shake = math.sin(t * 40) * 0.6 * p
    v = val * p
    ang = math.radians(a0 + (a1 - a0) * v / 16000 + shake)
    d.line((cx, cy, cx + (R - 50) * math.cos(ang), cy + (R - 50) * math.sin(ang)), fill=(*RED, 255), width=12)
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill=(220, 220, 225, 255))
    text(d, (cx, cy + R + 120), f"{v:,.0f}", F(130, "ExtraBold", True), fill=(*GOLD, 255), anchor="mm")
    text(d, (cx, cy + R + 205), "psi", F(46, "Bold"), anchor="mm")
    return L


def bars(c, t, t0, show30):
    L = layer(); d = ImageDraw.Draw(L)
    x0, y0, x1, y1 = 120, 420, 960, 1260
    rr(d, (x0 - 40, y0 - 120, x1 + 40, y1 + 170), 30, fill=(10, 18, 30, 220), outline=(255, 255, 255, 40), width=2)
    text(d, (W / 2, y0 - 60), "SHARE OF THE OIL RECOVERED", F(38, "Bold"), anchor="mm")
    base = y1
    for pct in (10, 20, 30, 40):
        yy = base - (y1 - y0) * pct / 40
        d.line((x0, yy, x1, yy), fill=(255, 255, 255, 30), width=2)
        text(d, (x0 - 10, yy), f"{pct}%", F(26, "Medium"), fill=(200, 205, 215, 255), anchor="rm", shadow=False)
    items = [("Without a solution", 10, GREY, t0)]
    if show30:
        items.append(("With gas injection", 30, GOLD, t0 + 1.2))
    bw = 230
    for i, (nm, pct, col, ts) in enumerate(items):
        cx = x0 + (x1 - x0) * (0.3 if i == 0 else 0.7)
        p = eout((t - ts) / 1.3)
        top = base - (y1 - y0) * pct / 40 * p
        if p > 0:
            rr(d, (cx - bw / 2, top, cx + bw / 2, base), 14, fill=(*col, 255))
            lab = f"{pct * p:.0f}%" if pct == 10 else f"{pct * p:.0f}%+"
            text(d, (cx, top - 48), lab if pct == 10 else lab, F(64, "ExtraBold", True), fill=(*col, 255), anchor="mm")
        text(d, (cx, base + 46), nm, F(32, "SemiBold"), anchor="mm")
    if show30:
        a = ease((t - t0 - 2.4) / 0.6)
        if a > 0:
            text(d, (W / 2, y0 - 12), "Expected recovery  ·  Oil & Gas Journal estimate, 2007", F(26, "Medium"),
                 fill=(200, 205, 215, int(255 * a)), anchor="mm")
    else:
        # ten barrels, one recovered
        for k in range(10):
            bx = x0 + 30 + k * 82
            by = y1 + 95
            fill = (*GOLD, 255) if k == 0 else (90, 96, 106, 255)
            a = ease((t - t0 - 0.2 - k * 0.06) / 0.3)
            if a > 0:
                rr(d, (bx, by - 30, bx + 56, by + 40), 10, fill=fill)
                d.line((bx, by - 8, bx + 56, by - 8), fill=(0, 0, 0, 90), width=3)
                d.line((bx, by + 18, bx + 56, by + 18), fill=(0, 0, 0, 90), width=3)
    return L


def timeline_bar(c, t, active, a=1.0):
    years = ["1997", "2004", "2014", "2015", "2019", "2024"]
    L = layer(); d = ImageDraw.Draw(L)
    y = 230
    x0, x1 = 90, 990
    rr(d, (50, y - 70, 1030, y + 80), 30, fill=(8, 16, 28, 180))
    d.line((x0, y, x1, y), fill=(255, 255, 255, 90), width=4)
    for i, yr in enumerate(years):
        x = x0 + (x1 - x0) * i / (len(years) - 1)
        on = yr in active
        last = yr == active[-1] if active else False
        r = 16 if last else 11
        col = GOLD if on else (130, 136, 146)
        if last:
            pr = 0.5 + 0.5 * math.sin(t * 4)
            d.ellipse((x - r - 12 * pr - 6, y - r - 12 * pr - 6, x + r + 12 * pr + 6, y + r + 12 * pr + 6),
                      fill=(*GOLD, 60))
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*col, 255))
        d.text((x, y + 44), yr, font=F(30 if last else 26, "Bold" if on else "Medium"),
               fill=(*((255, 255, 255) if on else (170, 176, 186)), 255), anchor="mm")
    over(c, L, a)


def card(c, t, t0, title, sub, y=420, big=None, col=GOLD):
    a = ease((t - t0) / 0.5)
    if a <= 0:
        return
    L = layer(); d = ImageDraw.Draw(L)
    f1 = F(46, "Bold"); f2 = F(32, "Medium")
    lines = wrap(sub, f2, 820) if sub else []
    hh = 120 + (190 if big else 0) + 46 * len(lines)
    yy = y + 30 * (1 - a)
    rr(d, (80, yy, 1000, yy + hh), 30, fill=(8, 16, 28, 215), outline=(*col, 160), width=3)
    cy = yy + 40
    if big:
        text(d, (W / 2, cy + 85), big, F(170, "ExtraBold", True), fill=(*col, 255), anchor="mm")
        cy += 190
    text(d, (W / 2, cy + 20), title, f1, anchor="mm")
    for i, s in enumerate(lines):
        text(d, (W / 2, cy + 80 + i * 46), s, f2, fill=(215, 222, 232, 255), anchor="mm")
    over(c, L, a)


def wrap(s, f, wmax):
    out, cur = [], ""
    for wd in s.split():
        tr = (cur + " " + wd).strip()
        if f.getlength(tr) > wmax and cur:
            out.append(cur); cur = wd
        else:
            cur = tr
    if cur:
        out.append(cur)
    return out


# ------------------------------------------------------------------ shot renderers
def line_t(shot, i):
    ls = shot["lines"]
    return ls[min(i, len(ls) - 1)]["start"] if ls else shot["start"]


def render_shot(shot, t):
    """t: global time. Returns RGBA canvas."""
    vis = shot["vis"]; T0, T1 = shot["start"], shot["end"]
    lt = t - T0; D = T1 - T0; u = lt / D
    sp, cap = speech(shot, t)
    c = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    show_cap = True

    if vis == "aerial":
        c = plate("aerial", pf("aerial", u * 0.55))
        L = layer(); d = ImageDraw.Draw(L)
        a = fade(lt, 0.6, D + 1, 0.8)
        text(d, (W / 2, 250), "SOUTHERN OMAN", F(54, "Bold"), anchor="mm")
        d.line((W / 2 - 120, 300, W / 2 + 120, 300), fill=(*GOLD, 255), width=4)
        over(c, L, a)
    elif vis == "dive":
        c = plate("aerial", pf("aerial", 0.55 + u / 0.4 * 0.45)) if u < 0.4 else plate("dive", pf("dive", (u - 0.4) / 0.6))
        # speed blur & flash as we hit the ground
        if u > 0.82:
            k = (u - 0.82) / 0.18
            c = c.filter(ImageFilter.GaussianBlur(10 * k))
            over(c, Image.new("RGBA", (W, H), (255, 236, 200, 255)), 0.85 * k)
        L = layer(); d = ImageDraw.Draw(L)
        a = fade(lt, 0.2, D * 0.8, 0.4)
        text(d, (W / 2, 250), "3 – 5 km", F(96, "ExtraBold", True), fill=(*GOLD, 255), anchor="mm")
        text(d, (W / 2, 335), "BENEATH THE SAND", F(40, "Bold"), anchor="mm")
        over(c, L, a)
    elif vis == "reveal":
        pos = pf("reveal", min(1, u * 1.05))
        c = plate("reveal", pos)
        if lt < 0.5:
            over(c, Image.new("RGBA", (W, H), (255, 236, 200, 255)), 0.85 * (1 - lt / 0.5))
        label(c, P("reveal", pos, "lbl_oil1"), "OIL", lt, 1.6, side=-1, col=GOLD, length=120)
        label(c, P("reveal", pos, "lbl_salt"), "SALT", lt, 2.2, side=-1, length=120)
        # title
        L = layer(); d = ImageDraw.Draw(L)
        a = ease((lt - 3.2) / 0.8)
        if a > 0:
            text(d, (W / 2, 250), "HARWEEL", F(150, "Black", True), fill=(255, 255, 255, 255), anchor="mm")
            text(d, (W / 2, 360), "THE OIL TRAPPED BENEATH THE SALT", F(40, "Bold"), fill=(*GOLD, 255), anchor="mm")
            over(c, glow(L, 26, 0.6), a)
    elif vis in ("meet_teacher", "meet_arrive", "meet_talk"):
        if vis == "meet_teacher":
            c = zoom(plate("meet", 1), 1.0 + 0.04 * u, 0.5, 0.55)
            put_char(c, "tea", 360, 2250, 1650, t, sp, seed=1)
            chip(c, "HARWEEL FIELD  ·  DISCOVERED 1997", lt, 0.5)
            if lt > 2.0:
                big_number(c, 1997, "", lt, 4.8, y=480, size=170, fmt="{:.0f}", dur=0.01)
        elif vis == "meet_arrive":
            pos = pf("meet", min(1, lt / 2.4))
            c = plate("meet", pos)
            put_char(c, "tea", 300, 2250, 1650, t, sp, pose="side", flip=True, seed=1)
            # engineer steps out of the truck at the end of the shot
            if lt > 2.3:
                k = ease((lt - 2.3) / 0.6)
                dx, dy = P("meet", 40, "truck_door")
                x = dx + (790 - dx) * k
                put_char(c, "eng", x, 1960 + 300 * k, 650 + 1000 * k, t, sp, alpha=k, seed=2)
        else:
            s = 1.0 + 0.05 * u
            c = zoom(plate("meet", 40), s, 0.5, 0.55)
            put_char(c, "tea", 280, 2250, 1650, t, sp, pose="front" if "T" in sp or lt < 0.3 else "front", seed=1)
            put_char(c, "eng", 790, 2260, 1650, t, sp, seed=2)
    elif vis in ("geo_block", "geo_time"):
        if vis == "geo_block":
            pos = pf("geo", u * 0.375)
        else:
            pos = pf("geo", 0.375 + u * 0.625)
        c = plate("geo", pos)
        g = lambda n: P("geo", pos, n)
        if vis == "geo_block":
            label(c, g("lbl_sand"), "Desert sand", lt, 0.3, side=-1, length=90)
            label(c, g("lbl_rock"), "Rock layers", lt, 0.7, side=-1, length=90)
            label(c, g("lbl_salt"), "Salt", lt, 1.2, side=-1, length=90)
            label(c, g("lbl_oil1"), "Oil-bearing rock", lt, 1.6, side=-1, col=GOLD, length=90, sub="3 – 5 km deep")
            label(c, g("lbl_oil2"), "Oil-bearing rock", lt, 2.0, side=-1, col=GOLD, length=90)
            # depth ruler
            a = 0
            if a > 0:
                L = layer(); d = ImageDraw.Draw(L)
                (x3, y3), (x5, y5) = g("depth_3km"), g("depth_5km")
                (xt, yt) = g("depth_top")
                d.line((xt - 40, yt, x5 - 40, y5), fill=(255, 255, 255, 150), width=3)
                for (xx, yy, s) in ((x3, y3, "3 km"), (x5, y5, "5 km")):
                    d.line((xx - 60, yy, xx - 20, yy), fill=(*GOLD, 255), width=6)
                    text(d, (xx - 72, yy), s, F(40, "ExtraBold"), fill=(*GOLD, 255), anchor="rm")
                over(c, L, a)
            put_char(c, "eng", 210, 2300, 1300, t, sp, seed=2)
            chip(c, "THE GEOLOGY", lt, 0.2)
        else:
            label(c, g("lbl_src"), "Source rock", lt, 0.4, side=-1, col=(255, 140, 90), sub="~540 million years old",
                  length=80)
            label(c, g("lbl_oil1"), "Oil", lt, 1.0, side=-1, col=GOLD, length=80)
            # timeline counter at the top
            L = layer(); d = ImageDraw.Draw(L)
            p = eout((lt - 0.2) / 3.2)
            rr(d, (70, 150, 1010, 470), 30, fill=(8, 16, 28, 200))
            text(d, (W / 2, 270), f"{540 * p:.0f}", F(170, "ExtraBold", True), fill=(*GOLD, 255), anchor="mm")
            text(d, (W / 2, 385), "MILLION YEARS AGO", F(44, "Bold"), anchor="mm")
            d.line((130, 440, 950, 440), fill=(255, 255, 255, 70), width=6)
            d.line((950 - 820 * p, 440, 950, 440), fill=(*GOLD, 255), width=6)
            d.ellipse((950 - 820 * p - 12, 428, 950 - 820 * p + 12, 452), fill=(*GOLD, 255))
            text(d, (950, 405), "Today", F(24, "Medium"), anchor="rm", shadow=False)
            over(c, L, ease(lt / 0.4))
            ln2 = shot["lines"][1]["start"] - T0 if len(shot["lines"]) > 1 else 99
            card(c, lt, ln2, "Some of the oldest", "commercial oil in the world", y=520)
            put_char(c, "tea", 250, 2280, 1400, t, sp, pose="side", flip=True, seed=1)
    elif vis == "cluster":
        L, m = map_base("oman")
        c = L.copy()
        d = ImageDraw.Draw(c)
        hx, hy = m(*PLACES["Harweel"])
        pin(d, (hx, hy), "Harweel", side=1)
        text(d, (W / 2, 170), "THE HARWEEL CLUSTER", F(52, "ExtraBold"), anchor="mm")
        # schematic cluster tiles
        names = ["Harweel", "Zalzala", "Sakhiya", "Dafiq"]
        L2 = layer(); d2 = ImageDraw.Draw(L2)
        bx0, by0 = 140, 1150
        rr(d2, (bx0 - 30, by0 - 80, bx0 + 830, by0 + 360), 26, fill=(8, 16, 28, 230), outline=(255, 255, 255, 50), width=2)
        text(d2, (bx0 + 400, by0 - 40), "Fields of the cluster (schematic)", F(28, "Medium"), fill=(200, 205, 215, 255),
             anchor="mm")
        t2004 = (shot["lines"][1]["start"] - T0) if len(shot["lines"]) > 1 else 99
        for i, nm in enumerate(names):
            a = ease((lt - 0.4 - i * 0.7) / 0.4) if i else 1
            if a <= 0:
                continue
            x = bx0 + (i % 2) * 410; y = by0 + (i // 2) * 150
            hi = nm == "Zalzala" and lt > t2004
            rr(d2, (x, y, x + 370, y + 120), 18, fill=(*(RED if hi else (30, 40, 56)), int(255 * a)),
               outline=(255, 255, 255, int(120 * a)), width=3)
            text(d2, (x + 185, y + 60), nm, F(46, "Bold"), anchor="mm")
        c.alpha_composite(L2)
        if lt > t2004:
            big_number(c, 2004, "FIRST OIL  ·  ZALZALA", lt, t2004 + 0.2, y=330, size=150, fmt="{:.0f}", dur=0.01)
        put_char(c, "eng", 900, 2330, 1100, t, sp, seed=2)
    elif vis == "pores":
        c = blurred("geo", 160).copy()
        c.alpha_composite(scene_pores(c, lt))
        chip(c, "CHALLENGE 1  ·  TIGHT ROCK", lt, (shot["lines"][1]["start"] - T0) if len(shot["lines"]) > 1 else 0,
             col=RED)
        L = layer(); d = ImageDraw.Draw(L)
        text(d, (W / 2, 250), "WHY IS IT HARD?", F(64, "ExtraBold"), anchor="mm")
        over(c, L, fade(lt, 0.2, 4.0))
        if "T" in sp or lt < (shot["lines"][1]["start"] - T0):
            put_char(c, "tea", 230, 2420, 1150, t, sp, seed=1)
        else:
            put_char(c, "eng", 880, 2420, 1150, t, sp, seed=2)
    elif vis == "pressure":
        c = blurred("geo", 160).copy()
        c.alpha_composite(gauge(c, lt, 0.4))
        chip(c, "CHALLENGE 2  ·  HIGH PRESSURE", lt, 0.0, col=RED)
        put_char(c, "eng", 880, 2420, 1150, t, sp, seed=2)
    elif vis == "h2s":
        c = zoom(plate("h2s", 1), 1.0 + 0.06 * u).filter(ImageFilter.GaussianBlur(3)).convert("RGBA")
        # drifting sour gas wisps
        L = layer(); d = ImageDraw.Draw(L)
        for i in range(14):
            x = (i * 173 + lt * 40 * (1 + i % 3)) % (W + 200) - 100
            y = 1200 - ((lt * 60 + i * 97) % 800)
            r = 60 + (i % 4) * 25
            d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 210, 80, 60))
        c.alpha_composite(L.filter(ImageFilter.GaussianBlur(30)))
        card(c, lt, 0.8, "Hydrogen sulphide", "Sour gas comes up with the oil", y=420, big="H₂S", col=RED)
        chip(c, "CHALLENGE 3  ·  SOUR GAS", lt, 0.0, col=RED)
        put_char(c, "eng", 880, 2420, 1150, t, sp, seed=2)
    elif vis in ("bar10", "bar30"):
        c = blurred("inject", 1, 16, 0.55).copy()
        c.alpha_composite(bars(c, lt, 0.4 if vis == "bar10" else 0.3, vis == "bar30"))
        if vis == "bar30":
            chip(c, "FIRST TESTED AT ZALZALA", lt, 0.4, col=TEAL)
            put_char(c, "eng", 880, 2450, 1100, t, sp, seed=2)
        else:
            chip(c, "WITHOUT A SOLUTION", lt, 0.2, col=RED)
            if "T" in sp or lt < (shot["lines"][1]["start"] - T0):
                put_char(c, "tea", 220, 2450, 1100, t, sp, seed=1)
            else:
                put_char(c, "eng", 880, 2450, 1100, t, sp, seed=2)
    elif vis in ("inject_a", "inject_b"):
        c = scene_inject(shot, t, lt, D, sp, vis)
    elif vis == "drive":
        c = plate("drive", pf("drive", u))
        timeline_bar(c, lt, ["1997", "2004", "2014"] + (["2015"] if lt > D * 0.55 else []), ease(lt / 0.5))
        card(c, lt, 0.6, "Full gas injection at Zalzala", None, y=380, big="2014", col=GOLD)
        if lt > D * 0.55:
            L = layer(); d = ImageDraw.Draw(L)
            rr(d, (240, 860, 840, 960), 24, fill=(8, 16, 28, 210), outline=(*TEAL, 200), width=3)
            text(d, (W / 2, 910), "2015  ·  Full capacity reached", F(38, "Bold"), anchor="mm")
            over(c, L, ease((lt - D * 0.55) / 0.5))
    elif vis == "rhip":
        c = plate("rhip", pf("rhip", u))
        timeline_bar(c, lt, ["1997", "2004", "2014", "2015", "2019"])
        card(c, lt, 0.5, "Rabab Harweel Integrated Project",
             "Production started. The largest project in the company's history at the time.", y=380, big="2019")
    elif vis in ("map_gas", "map_176"):
        c = scene_map(shot, t, lt, D, sp, vis)
    elif vis == "counter54":
        c = blurred("finale", 1, 20, 0.62).copy()
        tc = 1.4
        big_number(c, 54, "MILLION EXTRA BARRELS", lt, tc, y=560, size=320, fmt="{:.0f}", dur=2.4,
                   sub="From gas injection at Zalzala alone, by 2024")
        # barrel stack
        L = layer(); d = ImageDraw.Draw(L)
        n = int(54 * eout((lt - tc) / 2.4))
        for k in range(n):
            x = 120 + (k % 18) * 47; y = 1100 - (k // 18) * 62
            rr(d, (x, y, x + 38, y + 52), 8, fill=(*GOLD, 255))
            d.line((x, y + 16, x + 38, y + 16), fill=(0, 0, 0, 80), width=3)
            d.line((x, y + 36, x + 38, y + 36), fill=(0, 0, 0, 80), width=3)
        text(d, (W / 2, 1195), "each icon = 1 million barrels", F(26, "Medium"), fill=(210, 215, 225, 255), anchor="mm")
        over(c, L, ease((lt - tc) / 0.3))
        chip(c, "THE RESULT", lt, 0.2, col=TEAL)
        put_char(c, "tea", 220, 2420, 1150, t, sp, seed=1)
    elif vis == "finale":
        pos = pf("finale", u)
        c = plate("finale", pos)
        ca = 1 - ease((u - 0.72) / 0.12)
        if ca > 0:
            put_char(c, "tea", 300, 2250 + 400 * (1 - ca), 1600, t, sp, pose="front", seed=1, alpha=ca)
            put_char(c, "eng", 790, 2260 + 400 * (1 - ca), 1600, t, sp, seed=2, alpha=ca)
        L = layer(); d = ImageDraw.Draw(L)
        a = fade(lt, D * 0.78, D + 2, 0.6)
        text(d, (W / 2, 300), "FROM SALT", F(84, "ExtraBold", True), anchor="mm")
        text(d, (W / 2, 400), "TO SALALAH", F(84, "ExtraBold", True), fill=(*GOLD, 255), anchor="mm")
        over(c, glow(L, 20, 0.6), a)
    elif vis == "logo":
        c = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        emb = chars.img("pdo_emblem.png"); wm = chars.img("pdo_wordmark.png")
        s = 0.9 + 0.1 * eout(lt / 1.2)
        ew = int(330 * s); e2 = emb.resize((ew, int(emb.height * ew / emb.width)), Image.LANCZOS)
        a = ease(lt / 0.8)
        L = layer(); L.alpha_composite(e2, ((W - e2.width) // 2, 760 - e2.height // 2))
        over(c, L, a)
        ww = 760; w2 = wm.resize((ww, int(wm.height * ww / wm.width)), Image.LANCZOS)
        L = layer(); L.alpha_composite(w2, ((W - ww) // 2, 1000))
        # wipe reveal
        k = eout((lt - 0.7) / 1.0)
        if k > 0:
            m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, int(W * k), H), fill=255)
            L.putalpha(ImageChops.multiply(L.getchannel("A"), m))
            c.alpha_composite(L)
        L = layer(); d = ImageDraw.Draw(L)
        d.line((W / 2 - 60, 1150, W / 2 + 60, 1150), fill=(*RED, 255), width=5)
        d.text((W / 2, 1210), "HARWEEL FIELD  ·  SOUTHERN OMAN", font=F(30, "SemiBold"), fill=(70, 78, 90, 255),
               anchor="mm")
        over(c, L, ease((lt - 1.6) / 0.6))
        show_cap = False
        fo = ease((lt - (D - 1.0)) / 1.0)
        if fo > 0:
            over(c, Image.new("RGBA", (W, H), (0, 0, 0, 255)), fo)
        return c

    c.alpha_composite(vignette())
    if show_cap:
        caption(c, cap, t)
    return c


def scene_inject(shot, t, lt, D, sp, vis):
    base = plate("inject", 1)
    full = vis == "inject_b"
    s = 1.0 + (0.05 * lt / D if not full else 0.05 + 0.04 * lt / D)
    g = lambda n: P("inject", 1, n)
    L = layer(); d = ImageDraw.Draw(L)
    it, ib = g("inj_top"), g("inj_bot"); pt, pb = g("prod_top"), g("prod_bot")
    rl, rr_ = g("res_l"), g("res_r")
    th = abs(g("res_th")[1] - g("res_c")[1]) * 0.8
    # gas down the injection well
    t_go = lt if not full else lt + 10
    for i in range(26):
        ph = (i / 26 + t_go * 0.35) % 1
        x = it[0] + (ib[0] - it[0]) * ph; y = it[1] + (ib[1] - it[1]) * ph
        r = 9
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*GAS, 230))
    # gas front spreading along the reservoir
    front = min(1, max(0, (t_go - 1.5) / 6.0)) * 0.85
    def rpt(f, off):
        x = ib[0] + (pb[0] - ib[0]) * f; y = ib[1] + (pb[1] - ib[1]) * f
        return x, y + off
    if front > 0:
        poly = [rpt(0, -th), rpt(front, -th), rpt(front, th), rpt(0, th)]
        d.polygon(poly, fill=(*GAS, 90))
        rnd = random.Random(4)
        for i in range(60):
            f = rnd.random() * front; off = rnd.uniform(-th, th) * 0.9
            j = math.sin(t * 3 + i) * 4
            x, y = rpt(f, off + j)
            d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(*GAS, 220))
    # oil droplets pushed towards the producer, then up the production well
    rnd = random.Random(9)
    oil_go = max(0, t_go - 2.5)
    for i in range(46):
        st = rnd.random(); off = rnd.uniform(-th, th) * 0.85; sp_ = 0.06 + rnd.random() * 0.04
        f = st + oil_go * sp_
        if f < 1:
            f = max(f, front + 0.02) if st < front else f
            if f >= 1:
                continue
            x, y = rpt(f, off)
            col = OIL if f > front else (190, 110, 30)
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(*col, 255), outline=(40, 18, 4, 255), width=2)
        else:
            q = (f - 1) * 2.2
            if q < 1 and full:
                x = pb[0] + (pt[0] - pb[0]) * q; y = pb[1] + (pt[1] - pb[1]) * q
                d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(*OIL, 255), outline=(255, 210, 150, 255), width=2)
    # arrows
    def arrow(a, b, col):
        d.line((a, b), fill=(*col, 255), width=8)
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        d.polygon([b, (b[0] - 26 * math.cos(ang - 0.45), b[1] - 26 * math.sin(ang - 0.45)),
                   (b[0] - 26 * math.cos(ang + 0.45), b[1] - 26 * math.sin(ang + 0.45))], fill=(*col, 255))
    if full:
        mid = rpt(0.5, -th - 40)
        arrow((mid[0] - 120, mid[1]), (mid[0] + 120, mid[1]), GOLD)
        arrow((pt[0] + 40, pb[1] - 60), (pt[0] + 40, pt[1] + 120), (255, 170, 80))
    else:
        arrow((it[0] - 50, it[1] + 120), (it[0] - 50, it[1] + 420), GAS)
    c = base.copy()
    c.alpha_composite(glow(L, 8, 0.7))
    c = zoom(c, s, 0.5, 0.5)
    sc = lambda p: ((p[0] - W / 2) * s + W / 2, (p[1] - H / 2) * s + H / 2)
    q = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
    label(c, sc(q(it, ib, 0.22)), "INJECTION WELL", lt, 0.3 if not full else -1, side=1, col=GAS, length=50)
    label(c, sc(q(pt, pb, 0.55)), "PRODUCTION WELL", lt, 1.0 if not full else -1, side=-1, col=(255, 190, 120),
          length=50)
    if not full:
        a = ease((lt - 2.5) / 0.5)
        card(c, lt, 2.4, "Sour gas + gas from Rabab", "pumped back into the reservoir", y=1260, col=GAS)
    else:
        card(c, lt, 0.4, "Gas dissolves in the oil", "and helps it move to the production wells", y=1260, col=GOLD)
    chip(c, "THE SOLUTION  ·  GAS INJECTION", lt, 0.0, col=GAS)
    if full and "T" in sp:
        put_char(c, "tea", 200, 2450, 1000, t, sp, seed=1)
    else:
        put_char(c, "eng", 900, 2450, 1000, t, sp, seed=2)
    c.alpha_composite(vignette())
    return c


def scene_map(shot, t, lt, D, sp, vis):
    L, m = map_base("dhofar")
    c = L.copy(); d = ImageDraw.Draw(c)
    H_ = m(*PLACES["Harweel"]); Mm = m(*PLACES["Marmul"]); S = m(*PLACES["Salalah"]); R = m(*PLACES["Raysut"])
    text(d, (W / 2, 170), "WHERE THE GAS GOES" if vis == "map_gas" else "A NEW GAS LINE", F(52, "ExtraBold"), anchor="mm")
    text(d, (W / 2, 232), "Locations and routes approximate", F(26, "Medium"), fill=(170, 178, 190, 255), anchor="mm")
    old = [H_, ((H_[0] + R[0]) / 2 + 30, (H_[1] + R[1]) / 2 - 40), (R[0] + 12, R[1] - 6)]
    if vis == "map_gas":
        k = (shot["lines"][1]["start"] - shot["start"]) if len(shot["lines"]) > 1 else 0
        p1 = eout((lt - k) / 1.8); p2 = eout((lt - k - 1.2) / 1.8)
        if p1 > 0:
            draw_route(d, [H_, ((H_[0] + S[0]) / 2 + 20, (H_[1] + S[1]) / 2 - 30), S], p1, (*GAS, 255), 10)
        if p2 > 0:
            draw_route(d, [H_, Mm], p2, (*(255, 140, 60), 255), 10)
        pin(d, H_, "Harweel", RED, side=1)
        pin(d, S, "Salalah", (70, 140, 220), side=1)
        pin(d, Mm, "Marmul", (120, 120, 130), side=1)
        # legend
        if p1 > 0:
            rr(d, (90, 1150, 990, 1310), 24, fill=(8, 16, 28, 230))
            d.line((130, 1200, 210, 1200), fill=(*GAS, 255), width=10)
            d.text((230, 1200), "Sweet gas  →  Salalah gas line", font=F(34, "SemiBold"), fill=WHITE, anchor="lm")
            if p2 > 0:
                d.line((130, 1265, 210, 1265), fill=(255, 140, 60, 255), width=10)
                d.text((230, 1265), "Condensate  →  main oil line via Marmul", font=F(34, "SemiBold"), fill=WHITE,
                       anchor="lm")
        if "T" in sp or lt < k:
            put_char(c, "tea", 200, 2500, 1000, t, sp, seed=1)
        else:
            put_char(c, "eng", 900, 2500, 1000, t, sp, seed=2)
    else:
        draw_route(d, old, 1, (*GAS, 200), 10)
        p = eout((lt - 1.0) / 2.5)
        new = [(x + 14, y + 10) for x, y in old]
        if p > 0:
            end = draw_route(d, new, p, (*RED, 255), 10, dash=True)
            d.ellipse((end[0] - 12, end[1] - 12, end[0] + 12, end[1] + 12), fill=(*RED, 255))
        pin(d, H_, "Harweel", RED, side=1)
        pin(d, R, "Raysut", (70, 140, 220), side=1)
        if p > 0.3:
            midp = new[1]
            rr(d, (midp[0] - 260, midp[1] - 40, midp[0] - 40, midp[1] + 40), 20, fill=(*RED, 255))
            d.text((midp[0] - 150, midp[1]), f"{176 * min(1, p * 1.2):.0f} km", font=F(44, "ExtraBold"), fill=WHITE,
                   anchor="mm")
        rr(d, (90, 1150, 990, 1310), 24, fill=(8, 16, 28, 230))
        d.line((130, 1200, 210, 1200), fill=(*GAS, 255), width=10)
        d.text((230, 1200), "Existing gas line", font=F(34, "SemiBold"), fill=WHITE, anchor="lm")
        for k in range(4):
            d.line((130 + k * 22, 1265, 141 + k * 22, 1265), fill=(*RED, 255), width=10)
        d.text((230, 1265), "New line  ·  Saih project, opened Aug 2024", font=F(34, "SemiBold"), fill=WHITE,
               anchor="lm")
        put_char(c, "eng", 900, 2500, 1000, t, sp, seed=2)
    c.alpha_composite(vignette())
    cap = speech(shot, t)[1]
    caption(c, cap, t)
    return c


# ------------------------------------------------------------------ main
XF = 0.4  # cross-dissolve length


def frame(i):
    t = i / FPS
    k = next((j for j, s in enumerate(SHOTS) if s["start"] <= t < s["end"]), len(SHOTS) - 1)
    sh = SHOTS[k]
    img = render_shot(sh, t)
    if k > 0 and t - sh["start"] < XF and sh["vis"] not in ("reveal",):
        prev = SHOTS[k - 1]
        pimg = render_shot(prev, min(t, prev["end"] - 1e-3) if False else prev["end"] - 1e-3)
        img = Image.blend(pimg.convert("RGB"), img.convert("RGB"), ease((t - sh["start"]) / XF)).convert("RGBA")
    # fade in from black at the very start
    if t < 0.8:
        img = Image.blend(Image.new("RGB", (W, H)), img.convert("RGB"), ease(t / 0.8)).convert("RGBA")
    return img.convert("RGB")


def worker(args):
    a, b, path = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "16",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(frame(i).tobytes())
        if i % 150 == 0:
            print("comp", i, flush=True)
    p.stdin.close(); p.wait()
    return path


if __name__ == "__main__":
    if "--still" in OPTS:
        ts = [float(x) for x in OPTS[OPTS.index("--still") + 1].split(",")]
        for tt in ts:
            frame(int(tt * FPS)).save(f"{OUTF}_{tt:06.2f}.jpg", quality=90)
        sys.exit()
    from multiprocessing import Pool
    N = int(math.ceil(DUR * FPS))
    nw = int(OPTS[OPTS.index("--workers") + 1]) if "--workers" in OPTS else 4
    cuts = [N * k // nw for k in range(nw + 1)]
    segs = [(cuts[k], cuts[k + 1], f"{OUTF}.seg{k}.mp4") for k in range(nw)]
    with Pool(nw) as pool:
        paths = pool.map(worker, segs)
    with open(f"{OUTF}.list", "w") as f:
        for p in paths:
            f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{OUTF}.list", "-c", "copy",
                    OUTF], check=True)
    print("video", OUTF)
