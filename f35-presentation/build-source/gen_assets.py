"""Neon template assets for THE DISTANCE (example's design language).
Writes PNG/JPG into assets/ and assets/shards.json."""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import Delaunay

A = 'assets/'
os.makedirs(A, exist_ok=True)
rng = np.random.default_rng(7)
random.seed(7)
W, H = 1920, 1080
PPI = W / 13.333  # px per inch for full-slide images

def hx(c):
    c = c.lstrip('#'); return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], float)

# chapter palettes: (glow A, glow B)
PAL = {   # PDO template palette only (theme1.xml accents + neutrals)
    'hub':      ('00B477', '089AA2'),
    'smile':    ('00B477', '59BDC2'),
    'duel':     ('797979', '3F3F3F'),
    'bomber':   ('089AA2', '59BDC2'),
    'radar':    ('00B477', '089AA2'),
    'ghost':    ('089AA2', '59BDC2'),
    'gamer':    ('00B477', '089AA2'),
    'question': ('797979', '3F3F3F'),
}
BASE0, BASE1 = hx('1B2325'), hx('0A0E0F')   # graphite, from template dk1 3F3F3F darkened


def radial(cx, cy, r, w=W, h=H):
    y, x = np.mgrid[0:h, 0:w]
    d = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / r
    return np.clip(1 - d, 0, 1) ** 2


def background(key, glows, texture=None):
    a, b = PAL[key]
    y, x = np.mgrid[0:H, 0:W]
    t = np.clip((x / W) * 0.55 + (y / H) * 0.45, 0, 1)[..., None]
    img = BASE0 * (1 - t) + BASE1 * t
    if key == 'question':
        img = img * 0.35
    for (gx, gy, gr, col, k) in glows:
        c = hx(a if col == 'a' else b)
        img = img + radial(gx * W, gy * H, gr * W)[..., None] * c * k * 1.85
    # faint dot grid (example's subtle texture)
    dots = np.zeros((H, W))
    dots[::36, ::36] = 1
    dots = np.array(Image.fromarray((dots * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))) / 255
    img = img + dots[..., None] * 18 * (0.25 if key == 'question' else 1)
    im = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    if texture:
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        tc = tuple(int(v) for v in hx(b if key != 'duel' else a))
        if texture == 'grid':
            for gx in range(0, W, 48): d.line([(gx, 0), (gx, H)], fill=tc + (18 if gx % 240 else 40,), width=1)
            for gy in range(0, H, 48): d.line([(0, gy), (W, gy)], fill=tc + (18 if gy % 240 else 40,), width=1)
        if texture == 'rings':
            for r in range(120, 1400, 120): d.ellipse([W * 0.72 - r, H * 0.55 - r, W * 0.72 + r, H * 0.55 + r], outline=tc + (22,), width=2)
            for ang in range(0, 360, 30):
                d.line([(W * 0.72, H * 0.55), (W * 0.72 + 1500 * math.cos(math.radians(ang)), H * 0.55 + 1500 * math.sin(math.radians(ang)))], fill=tc + (12,), width=1)
        if texture == 'facets':
            pts = np.vstack([rng.uniform(0, W, 70), rng.uniform(0, H, 70)]).T
            pts = np.vstack([pts, [[0, 0], [W, 0], [0, H], [W, H]]])
            for tri in Delaunay(pts).simplices:
                p = [tuple(pts[i]) for i in tri]; d.polygon(p, outline=tc + (16,))
        if texture == 'hex':
            s = 40
            for row in range(0, int(H / (s * 1.5)) + 2):
                for col in range(0, int(W / (s * 1.732)) + 2):
                    cx = col * s * 1.732 + (row % 2) * s * 0.866; cy = row * s * 1.5
                    d.polygon([(cx + s * math.cos(math.radians(60 * k + 30)), cy + s * math.sin(math.radians(60 * k + 30))) for k in range(6)], outline=tc + (14,))
        if texture == 'archive':
            noise = (rng.normal(0, 1, (H // 2, W // 2)) * 10 + 128).clip(0, 255).astype(np.uint8)
            n = Image.fromarray(noise).resize((W, H)).convert('L')
            im = Image.blend(im, Image.merge('RGB', [n, n, n]), 0.04)
            for gy in range(0, H, 6): d.line([(0, gy), (W, gy)], fill=tc + (5,), width=1)
        im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB')
    return im


BGS = {
    'hub': ([(0.75, 0.45, 0.42, 'b', 0.22), (0.15, 0.95, 0.35, 'a', 0.10)], None),
    'smile': ([(0.78, 0.5, 0.40, 'a', 0.16), (0.1, 0.1, 0.3, 'b', 0.06)], None),
    'duel': ([(0.7, 0.4, 0.45, 'a', 0.13), (0.1, 0.9, 0.3, 'b', 0.08)], 'archive'),
    'bomber': ([(0.65, 0.45, 0.5, 'a', 0.20), (0.95, 0.1, 0.3, 'b', 0.08)], 'grid'),
    'radar': ([(0.72, 0.55, 0.42, 'a', 0.14), (0.1, 0.2, 0.3, 'b', 0.06)], 'rings'),
    'ghost': ([(0.7, 0.5, 0.45, 'b', 0.20), (0.2, 0.15, 0.3, 'a', 0.08)], 'facets'),
    'gamer': ([(0.7, 0.45, 0.45, 'a', 0.15), (0.2, 0.85, 0.35, 'b', 0.12)], 'hex'),
    'question': ([(0.5, 0.45, 0.5, 'a', 0.05)], None),
}
for k, (g, tex) in BGS.items():
    background(k, g, tex).save(A + f'bg_{k}.jpg', quality=88)
print('backgrounds ok')


# ---------- organic gradient blob (hero frame) ----------
def blob_mask(w, h, seed, lobes=((2, 0.10), (3, 0.07), (5, 0.03))):
    r = np.random.default_rng(seed)
    y, x = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, h / 2
    ang = np.arctan2(y - cy, x - cx)
    rad = np.sqrt(((x - cx) / (w / 2)) ** 2 + ((y - cy) / (h / 2)) ** 2)
    edge = 0.86 + sum(a * np.sin(n * ang + r.uniform(0, 6.28)) for n, a in lobes)
    m = np.clip((edge - rad) * 120, 0, 1)
    return m


def gradient_rgba(w, h, c_top, c_bot, mask, angle=0.0):
    y, x = np.mgrid[0:h, 0:w]
    t = (y / h * math.cos(angle) + x / w * math.sin(angle))
    t = (t - t.min()) / (t.max() - t.min())
    col = hx(c_top) * (1 - t[..., None]) + hx(c_bot) * t[..., None]
    # soft inner highlight
    hl = radial(w * 0.35, h * 0.3, w * 0.6, w, h)[..., None] * 18
    col = np.clip(col + hl, 0, 255)
    rgba = np.dstack([col, mask * 255]).astype(np.uint8)
    return Image.fromarray(rgba, 'RGBA')


def leaf_mask(w, h, seed=0):
    # the PDO template's panel: straight slanted top and bottom, one bowed side (cf. template title slide)
    S = 3; W2, H2 = w * S, h * S
    im = Image.new('L', (W2, H2), 0); d = ImageDraw.Draw(im)
    def bez(p0, p1, p2, p3, n=60):
        return [tuple((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t**2*np.array(p2)+t**3*np.array(p3)) for t in np.linspace(0, 1, n)]
    P = lambda x, y: (x * W2, y * H2)
    pts = bez(P(.16, .05), P(.02, .30), P(.02, .70), P(.12, .95))          # bowed left side
    pts += [P(.97, .86), P(.99, .14)]                                       # slanted bottom / straight right / slanted top
    d.polygon(pts, fill=255)
    im = im.filter(ImageFilter.GaussianBlur(S * 2)).resize((w, h), Image.LANCZOS)
    return np.array(im) / 255.0

def blob(name, c1, c2, w=1400, h=1400, seed=3, angle=0.3, glow=True):
    m = leaf_mask(w, h, seed)
    im = gradient_rgba(w, h, c1, c2, m, angle)
    if glow:
        g = Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40))
        gl = Image.new('RGBA', (w, h), tuple(int(v) for v in hx(c1)) + (0,)); gl.putalpha(g.point(lambda v: int(v * 0.25)))
        out = Image.new('RGBA', (w, h)); out.alpha_composite(gl); out.alpha_composite(im); im = out
    im.save(A + name)

blob('blob_hub.png', '00B477', '089AA2', seed=3)
blob('blob_smile.png', '00B477', '089AA2', seed=11)
blob('blob_ghost.png', '089AA2', '1B4F55', seed=5)
blob('blob_gamer.png', '00B477', '089AA2', seed=8)
blob('blob_duel.png', '00B477', '089AA2', seed=21)
blob('blob_question.png', '3F3F3F', '1A1F20', seed=4, glow=False)
print('blobs ok')

# ---------- corner swoosh (top-left), one per palette ----------
for k in PAL:
    if k == 'question': continue
    a, b = PAL[k]
    w, h = 1300, 700
    m = leaf_mask(w, h)
    im = gradient_rgba(w, h, b, a, m, angle=1.2)
    im.putalpha(Image.fromarray((m * 200).astype(np.uint8)))
    im.save(A + f'swoosh_{k}.png')
print('swoosh ok')

# ---------- glowing neon ring tunnel (cold open) ----------
def neon_ring():
    S = 1600; c = S / 2
    base = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    lay = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(46):  # light streaks
        ang = random.uniform(0, 2 * math.pi); r0 = random.uniform(560, 650); r1 = r0 + random.uniform(80, 240)
        col = random.choice([(89, 189, 194), (8, 154, 162), (172, 235, 200)])
        d.line([(c + r0 * math.cos(ang), c + r0 * math.sin(ang)), (c + r1 * math.cos(ang), c + r1 * math.sin(ang))], fill=col + (200,), width=random.choice([3, 4, 6]))
    for r, wd, col in [(540, 18, (8, 154, 162)), (500, 7, (118, 223, 165)), (585, 5, (0, 180, 119)), (430, 3, (89, 189, 194))]:
        d.ellipse([c - r, c - r, c + r, c + r], outline=col + (255,), width=wd)
    for rad, k in [(20, 1.0), (4, 1.0)]:
        g = lay.filter(ImageFilter.GaussianBlur(rad)); base.alpha_composite(g)
    base.alpha_composite(lay)
    core = Image.new('RGBA', (S, S), (0, 0, 0, 0)); dc = ImageDraw.Draw(core)
    dc.ellipse([c - 520, c - 520, c + 520, c + 520], outline=(242, 242, 242, 255), width=4)
    base.alpha_composite(core.filter(ImageFilter.GaussianBlur(2)))
    base.save(A + 'fx_ring.png')
neon_ring()

# radar sweep wedge (angular gradient tail), centred square
def sweep(name, col):
    S = 1200; c = S / 2
    y, x = np.mgrid[0:S, 0:S]
    ang = (np.degrees(np.arctan2(y - c, x - c)) + 360) % 360  # 0 = east, clockwise (image coords)
    tail = 70.0
    a = np.where(ang <= tail, (1 - ang / tail), 0) ** 1.6  # bright at 0deg, fading behind
    rr = np.sqrt((x - c) ** 2 + (y - c) ** 2)
    a = a * (rr < c - 2)
    rgba = np.dstack([np.full((S, S), v) for v in hx(col)] + [a * 150]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    d = ImageDraw.Draw(im); d.line([(c, c), (S - 2, c)], fill=tuple(int(v) for v in hx(col)) + (255,), width=4)
    im.save(A + name)
sweep('fx_sweep_cyan.png', '59BDC2')
sweep('fx_sweep_green.png', '00B477')
print('ring/sweep ok')

# ---------- title plate + shards ----------
def font(size, weight='Black'):
    for p in [f'/usr/share/fonts/opentype/inter/Inter-{weight}.otf', '/usr/share/fonts/opentype/inter/Inter-Bold.otf']:
        if os.path.exists(p): return ImageFont.truetype(p, size)

PW, PH = 2400, 640  # 6.0 x 1.6 in at 400 ppi
plate = Image.new('RGBA', (PW, PH), (0, 0, 0, 0))
m = Image.new('L', (PW, PH), 0); ImageDraw.Draw(m).rounded_rectangle([30, 30, PW - 30, PH - 30], 60, fill=255)
y, x = np.mgrid[0:PH, 0:PW]
metal = (np.array([30, 38, 40]) * (1 - y[..., None] / PH) + np.array([12, 16, 17]) * (y[..., None] / PH))
metal += (np.sin(x / 9.0) * 2 + rng.normal(0, 2.5, (PH, PW)))[..., None]
pl = Image.fromarray(np.dstack([np.clip(metal, 0, 255), np.array(m)]).astype(np.uint8), 'RGBA')
# gradient border cyan->magenta with glow
bord = Image.new('L', (PW, PH), 0); ImageDraw.Draw(bord).rounded_rectangle([34, 34, PW - 34, PH - 34], 58, outline=255, width=9)
gcol = np.dstack([np.full((PH, PW), 0.0)] * 3)
t = x / PW
gcol = hx('00B477') * (1 - t[..., None]) + hx('089AA2') * t[..., None]
def colored(mask, blur=0, k=1.0):
    mm = mask.filter(ImageFilter.GaussianBlur(blur)) if blur else mask
    return Image.fromarray(np.dstack([gcol, np.array(mm) * k]).clip(0, 255).astype(np.uint8), 'RGBA')
plate.alpha_composite(colored(bord, 18, 0.8))
plate.alpha_composite(pl)
plate.alpha_composite(colored(bord, 6, 1.2))
plate.alpha_composite(colored(bord))
txt = Image.new('L', (PW, PH), 0); dt = ImageDraw.Draw(txt)
f = font(250)
label = 'THE DISTANCE'
bb = dt.textbbox((0, 0), label, font=f)
# letter spacing
sp = 18; widths = [dt.textbbox((0, 0), ch, font=f)[2] for ch in label]
tw = sum(widths) + sp * (len(label) - 1)
xx = (PW - tw) / 2; yy = (PH - (bb[3] - bb[1])) / 2 - bb[1]
for ch, wv in zip(label, widths):
    dt.text((xx, yy), ch, font=f, fill=255); xx += wv + sp
glow = Image.new('RGBA', (PW, PH), (118, 223, 165, 0)); glow.putalpha(txt.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.45)))
plate.alpha_composite(glow)
white = Image.new('RGBA', (PW, PH), (255, 255, 255, 0)); white.putalpha(txt)
plate.alpha_composite(white)
plate.save(A + 'title_plate.png')

# shatter into triangles
pts = [[0, 0], [PW, 0], [0, PH], [PW, PH]]
for i in range(1, 8): pts += [[PW * i / 8 + rng.uniform(-60, 60), 0], [PW * i / 8 + rng.uniform(-60, 60), PH]]
for i in range(1, 3): pts += [[0, PH * i / 3], [PW, PH * i / 3]]
for _ in range(16): pts.append([rng.uniform(150, PW - 150), rng.uniform(90, PH - 90)])
pts = np.array(pts)
tri = Delaunay(pts)
os.makedirs(A + 'shards', exist_ok=True)
SH = []
PLATE_IN = (6.0, 1.6)
for i, s in enumerate(tri.simplices):
    poly = [tuple(pts[j]) for j in s]
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(math.ceil(max(xs))), int(math.ceil(max(ys)))
    if x1 - x0 < 4 or y1 - y0 < 4: continue
    mk = Image.new('L', (PW, PH), 0); ImageDraw.Draw(mk).polygon(poly, fill=255)
    piece = plate.copy(); a = np.minimum(np.array(piece.split()[3]), np.array(mk))
    piece.putalpha(Image.fromarray(a))
    piece = piece.crop((x0, y0, x1, y1))
    if np.array(piece.split()[3]).max() == 0: continue
    fn = f'shards/s{i:02d}.png'; piece.save(A + fn)
    cxp, cyp = (x0 + x1) / 2 / PW - 0.5, (y0 + y1) / 2 / PH - 0.5
    SH.append({'file': fn, 'x': x0 / PW * PLATE_IN[0], 'y': y0 / PH * PLATE_IN[1], 'w': (x1 - x0) / PW * PLATE_IN[0], 'h': (y1 - y0) / PH * PLATE_IN[1],
               'dx': cxp * rng.uniform(4, 9) + rng.uniform(-0.6, 0.6), 'dy': cyp * rng.uniform(5, 10) + rng.uniform(-1.4, 1.4), 'rot': float(rng.uniform(-160, 160))})
json.dump(SH, open(A + 'shards.json', 'w'), indent=0)
print('shards', len(SH))

# ---------- isometric platform (gradient top, blue side, glowing rim) ----------
def platform(name, top1, top2, side='2A3CFF'):
    w, h = 1600, 1000; ry = 330; rx = 760; th = 70; cx = w / 2; cy = 420
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    # glow under
    g = Image.new('L', (w, h), 0); ImageDraw.Draw(g).ellipse([cx - rx, cy - ry + th, cx + rx, cy + ry + th], fill=200)
    gl = Image.new('RGBA', (w, h), tuple(int(v) for v in hx(side)) + (0,)); gl.putalpha(g.filter(ImageFilter.GaussianBlur(50)).point(lambda v: int(v * 0.5)))
    im.alpha_composite(gl)
    sd = Image.new('L', (w, h), 0); ds = ImageDraw.Draw(sd)
    ds.ellipse([cx - rx, cy - ry + th, cx + rx, cy + ry + th], fill=255); ds.rectangle([cx - rx, cy, cx + rx, cy + th], fill=255)
    side_im = Image.new('RGBA', (w, h), tuple(int(v) for v in hx(side)) + (255,)); side_im.putalpha(sd)
    im.alpha_composite(side_im)
    tm = Image.new('L', (w, h), 0); ImageDraw.Draw(tm).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=255)
    top = gradient_rgba(w, h, top1, top2, np.array(tm) / 255, angle=0.9)
    im.alpha_composite(top)
    inner = Image.new('L', (w, h), 0); ImageDraw.Draw(inner).ellipse([cx - rx * 0.72, cy - ry * 0.72, cx + rx * 0.72, cy + ry * 0.72], fill=255)
    ii = Image.new('RGBA', (w, h), (14, 22, 24, 0)); ii.putalpha(inner.point(lambda v: int(v * 0.62)))
    im.alpha_composite(ii)
    rim = Image.new('L', (w, h), 0); ImageDraw.Draw(rim).ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=255, width=6)
    ri = Image.new('RGBA', (w, h), (255, 255, 255, 0)); ri.putalpha(rim.filter(ImageFilter.GaussianBlur(3)))
    im.alpha_composite(ri)
    im.save(A + name)
platform('platform_smile.png', '00B477', '089AA2', side='06666B')
platform('platform_ghost.png', '3F4A4C', '1F2729', side='089AA2')
print('platform ok')

# ---------- PDO header tab: the template's own curved freeform (layout 7, 'Freeform 41'), light grey F2F2F2 ----------
def header_tab():
    TW, TH = 5.45, 1.5; S = 300
    w, h = int(TW * S), int(TH * S); SS = 3
    im = Image.new('L', (w * SS, h * SS), 0); d = ImageDraw.Draw(im)
    PW_, PH_ = 2252972, 1051418
    def P(x, y): return ((1 - x / PW_) * w * SS, y / PH_ * h * SS)   # flipH, as in the template
    def bez(p0, p1, p2, p3, n=50):
        return [tuple((1-t)**3*np.array(p0)+3*(1-t)**2*t*np.array(p1)+3*(1-t)*t**2*np.array(p2)+t**3*np.array(p3)) for t in np.linspace(0, 1, n)]
    pts = [P(2239585, 63)]
    pts += bez(P(2239585, 63), P(2255954, 128563), P(2265587, 323358), P(2217801, 552530))
    pts += bez(P(2217801, 552530), P(2171904, 772510), P(2090309, 941618), P(2026405, 1051419))
    pts += [P(0, 816140), P(0, 0), P(2239522, 0)]
    d.polygon(pts, fill=255)
    m = im.resize((w, h), Image.LANCZOS)
    out = Image.new('RGBA', (w, h), (242, 242, 242, 0)); out.putalpha(m)
    sh = Image.new('RGBA', (w, h), (0, 0, 0, 0)); shm = m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.35))
    sh.putalpha(shm)
    fin = Image.new('RGBA', (w, h), (0, 0, 0, 0)); fin.alpha_composite(sh, (6, 8)); fin.alpha_composite(out)
    fin.save(A + 'tab.png')
header_tab()
print('tab ok')
