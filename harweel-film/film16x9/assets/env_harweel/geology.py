"""Revision 3b section-cut geology: a sculpted 3D cut face for the Scene 01 -> underground transition.

ILLUSTRATIVE AND NOT TO SCALE. Generic near-surface desert layers (wind-blown sand, a gravelly calcrete crust,
cross-bedded sandstone, mudstone, nodular limestone, sandstone, shale) are used only to make the cutaway read as rock.
They are not the Harweel stratigraphy: the source gives only "oil trapped in rock between salt layers, 3-5 km deep",
which is shown later (Scene 03, Asset A). No reservoir, oil, salt, wells or depths are shown here, and no structural
claim is made: the beds stay near-horizontal.

Natural forms, not courses of masonry (revision 3b):
- contacts: the older beds share a gentle undulation, and each bed thickens and thins on its own (lenses); the sandstone
  base is erosive, scouring channel-shaped lenses into the mudstone; the calcrete crust has an irregular, pocketed base;
- relief (displacement towards the viewer, -Y): hard beds weather into rounded ledges whose protrusion comes and goes
  along the face; soft beds recess in smooth hollows; broad spall scoops and a long, gentle undulation break the plane;
  all of it grows in below the lip, so the glowing cut edge stays on the section line;
- internal bedding follows each bed's base (it sags with the channel fills) and fades in and out laterally;
- fractures wander, splay, open and taper; they live in the brittle beds (crust, sandstones, limestone) and stop at the
  soft mudstone and shale, as joints commonly do.
The face is one mesh. Every layer is its own block of rows, so bed contacts are exact; a coarser bed joins the finer bed
above it through shared contact vertices (n-gons along the contact), so there are no cracks. Per-vertex attributes drive
the shading: crack, nodule, pebble, pebble_id, parting, bed_p, layer_u, relief.
"""
import numpy as np
import bpy

# name, depth top, depth bottom (m below the surface), light colour, dark colour, hardness (protrusion, m), row step, kind, level
LAYERS = [
    ("L01_SurfaceSand", 0.0, 0.8, (0.93, 0.64, 0.38), (0.80, 0.50, 0.28), -0.06, 0.02, "sand", 0),
    ("L02_GravelCrust", 0.8, 2.4, (0.90, 0.68, 0.45), (0.74, 0.50, 0.32), 0.22, 0.02, "gravel", 0),
    ("L03_Sandstone", 2.4, 8.5, (0.95, 0.58, 0.29), (0.74, 0.38, 0.18), 0.18, 0.03, "sandstone", 0),
    ("L04_Mudstone", 8.5, 12.5, (0.62, 0.29, 0.22), (0.44, 0.19, 0.16), -0.42, 0.05, "mud", 1),
    ("L05_Limestone", 12.5, 21.0, (0.90, 0.87, 0.78), (0.66, 0.66, 0.64), 0.36, 0.05, "lime", 1),
    ("L06_Sandstone", 21.0, 30.0, (0.86, 0.50, 0.31), (0.60, 0.32, 0.21), 0.16, 0.1, "sandstone", 2),
    ("L07_Shale", 30.0, 40.0, (0.42, 0.36, 0.48), (0.25, 0.22, 0.31), -0.32, 0.12, "shale", 2),
    ("L08_Deeper", 40.0, 600.0, (0.22, 0.21, 0.34), (0.11, 0.11, 0.20), 0.0, 0.0, "deep", 2),
]
BRITTLE = ("gravel", "sandstone", "lime")
LIP = 0.02               # the lip (ground edge) stands 2 cm proud of the cut plane
DET = (-330.0, -50.0)    # x range with sculpted relief (the transition is framed around x = -187)
CORE = (-196.0, -176.0)  # 2 cm columns in the upper beds (the camera passes 1-3 m from the face here)
NEAR = (-212.0, -164.0)  # 5 cm columns
MID = (-236.0, -142.0)   # 10 cm columns
ROUGH = {"sand": 0.02, "gravel": 0.035, "sandstone": 0.03, "mud": 0.025, "lime": 0.035, "shale": 0.025, "deep": 0.025}
# erosive channel scours at the base of the upper sandstone: (centre x, half-width, depth) - illustrative shapes only
CHANNELS = [(-171.0, 17.0, 2.4), (-204.0, 8.0, 1.2), (-131.0, 12.0, 1.8), (-246.0, 14.0, 1.6), (-292.0, 10.0, 1.3),
            (-96.0, 15.0, 2.0), (-63.0, 9.0, 1.1)]


# ------------------------------------------------------------------------------------------------ numpy noise
def _hash(i, j, seed):
    h = (i * 73856093) ^ (j * 19349663) ^ (seed * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 0xFFFF).astype(np.float64) / 65535.0


def vnoise(x, z, scale, seed):
    xs, zs = x * scale, z * scale
    xi, zi = np.floor(xs).astype(np.int64), np.floor(zs).astype(np.int64)
    fx, fz = xs - xi, zs - zi
    ux, uz = fx * fx * (3 - 2 * fx), fz * fz * (3 - 2 * fz)
    a, b = _hash(xi, zi, seed), _hash(xi + 1, zi, seed)
    c, d = _hash(xi, zi + 1, seed), _hash(xi + 1, zi + 1, seed)
    return (a * (1 - ux) + b * ux) * (1 - uz) + (c * (1 - ux) + d * ux) * uz


def fbm(x, z, scale, octaves, seed, gain=0.5, aniso=1.0):
    out, amp, tot = np.zeros(np.broadcast(x, z).shape), 1.0, 0.0
    for o in range(octaves):
        out += amp * (vnoise(x * aniso, z, scale * 2 ** o, seed + 17 * o) * 2 - 1)
        tot += amp; amp *= gain
    return out / tot


# ------------------------------------------------------------------------------------------------ columns and contacts
def _mm(a, b, step):
    return np.arange(int(round(a * 1000)), int(round(b * 1000)) + 1, int(round(step * 1000)), dtype=np.int64)


def level_columns():
    """Nested column sets (integer millimetres, so every coarse column is exactly a fine column)."""
    l2 = np.unique(np.concatenate([_mm(-6000, -900, 60), _mm(-900, DET[0], 4), _mm(DET[0], DET[1], 0.25),
                                   _mm(DET[1], 900, 4), _mm(900, 6000, 60)]))
    l1 = np.union1d(l2, _mm(*MID, 0.1))
    l0 = np.union1d(np.union1d(l1, _mm(*NEAR, 0.05)), _mm(*CORE, 0.02))
    return [l0 / 1000.0, l1 / 1000.0, l2 / 1000.0]


def contacts(x, top):
    """Height of each contact (top of L01, then the base of every layer). See the module notes: shared gentle
    undulation, beds that thicken and thin, channel scours at the sandstone base, a pocketed calcrete base."""
    ref = float(np.median(top))
    reg = 0.7 * np.sin(x / 88.0 + 0.6) + 0.35 * np.sin(x / 37.0 + 2.0) + 0.004 * (x + 187.0)
    out = [top.copy()]
    for k, L in enumerate(LAYERS):
        d = L[2]
        if d >= 600:
            out.append(top - 600.0)
            continue
        if k == 0:    # loose sand: thicker in drifts
            z = top - d + 0.3 * fbm(x, np.full_like(x, 1.0), 0.09, 3, 401)
        elif k == 1:  # calcrete crust: irregular, pocketed base
            z = top - d + 0.45 * fbm(x, np.full_like(x, 2.0), 0.16, 3, 402) + 0.22 * fbm(x, np.full_like(x, 3.0), 0.7, 2, 403)
        else:         # older beds: shared undulation + each contact's own thickening and thinning
            a = 0.35 + 0.035 * d
            z = ref - d + reg + a * fbm(x, np.full_like(x, d), 0.022, 3, 400 + k) + 0.25 * a * np.sin(x / (23 + 5 * k) + k)
            if k == 2:  # erosive base of the sandstone: channel scours into the mudstone
                for xc, hw, dep in CHANNELS:
                    q = np.clip(1 - ((x - xc) / hw) ** 2, 0, 1)
                    z = z - dep * q ** 0.8 * (1 + 0.12 * np.sin(x * 0.9 + xc))
        out.append(z)
    for k in range(1, len(out)):  # keep every bed at least 0.5 m thick
        out[k] = np.minimum(out[k], out[k - 1] - 0.5)
    return out


def _row_params(k, thick):
    """Row positions u (1 at the top of the bed, 0 at its base)."""
    name, d0, d1, *_rest = LAYERS[k]
    step, kind = LAYERS[k][6], LAYERS[k][7]
    if kind == "deep":  # 12 cm rows in the first 3 m (seen below the shale), then widening to the bottom
        t = np.concatenate([np.arange(0, 3.0, 0.12), np.geomspace(3.0, thick, 14)])
        return 1 - np.clip(t / thick, 0, 1)
    n = max(4, int(round((d1 - d0) / step)))
    return np.linspace(1, 0, n + 1)


# ------------------------------------------------------------------------------------------------ fields per layer
def _prot(k, x):
    """Protrusion of bed k (m, + towards the viewer): its hardness, varying along the face (ledges come and go)."""
    h = LAYERS[k][5]
    if k == 0:
        return np.full_like(x, h)
    m = 0.5 + np.clip(0.5 + 0.9 * fbm(x, np.full_like(x, 9.0 * k), 0.04, 3, 500 + k), 0, 1)  # 0.5 .. 1.5
    return h * m


def _scoops(rng):
    """Broad spall scoops where pieces of the face have broken away: (x, z, rx, rz, depth)."""
    n = int((DET[1] - DET[0]) * 0.45)
    xs = rng.uniform(DET[0] + 6, DET[1] - 6, n); zs = rng.uniform(-36.0, -2.0, n)
    rx = rng.uniform(1.2, 4.5, n); rz = rx * rng.uniform(0.45, 0.9, n); dp = rng.uniform(0.12, 0.4, n)
    return list(zip(xs, zs, rx, rz, dp))


def _layer_fields(k, X, Z, U, T, detw, rng, top, scoops):
    name, d0, d1, chi, clo, h, step, kind, lev = LAYERS[k]
    wx = X[0]
    sp = np.repeat(np.gradient(wx)[None, :], len(X), 0)  # local column spacing (grooves never thinner than the mesh)
    dt, db = (1 - U) * T, U * T
    # -- bed profile: rounded hard ledges, smooth soft hollows; the contact value is shared by both beds
    P = _prot(k, wx)[None, :]
    c_top = (LIP if k == 0 else (_prot(k - 1, wx) + _prot(k, wx)) / 2)
    c_bot = ((_prot(k, wx) + _prot(k + 1, wx)) / 2) if k + 1 < len(LAYERS) else _prot(k, wx)
    c_top = np.broadcast_to(c_top, wx.shape)[None, :]; c_bot = np.broadcast_to(c_bot, wx.shape)[None, :]
    lin = c_bot + (c_top - c_bot) * U
    if h >= 0:  # quarter-round corners of radius r0 at both contacts, flat-fronted between
        r0 = np.minimum(0.5, 0.45 * T)
        S = np.sqrt(np.clip(1 - (1 - np.clip(np.minimum(dt, db) / r0, 0, 1)) ** 2, 0, 1))
    else:
        S = np.sin(np.pi * U) ** 0.8
    base = lin + (P - lin) * S
    # -- roughness (smooth, stylised), blended across contacts so there is no step
    wt = np.clip(1 - dt / 0.3, 0, 1) ** 2
    wb = np.clip(1 - db / 0.3, 0, 1) ** 2
    wi = np.clip(1 - wt - wb, 0, 1)
    a_up = ROUGH[kind] if k == 0 else ROUGH[LAYERS[k - 1][7]]
    a_dn = ROUGH[LAYERS[k + 1][7]] if k + 1 < len(LAYERS) else ROUGH[kind]
    amp = ROUGH[kind] * wi + wt * (ROUGH[kind] + a_up) / 2 + wb * (ROUGH[kind] + a_dn) / 2
    rough = (fbm(X, Z, 0.45, 3, 11) + 0.35 * fbm(X, Z, 1.8, 2, 23)) * amp
    # -- the face is not a plane: long gentle undulation and spall scoops, growing in below the lip (depth from the surface)
    dep = top[None, :] - Z
    grow = np.clip((dep - 0.4) / 1.6, 0, 1)
    big = 0.5 * fbm(X, Z, 0.028, 3, 71) + 0.15 * fbm(X, Z, 0.11, 2, 72)
    for xc, zc, rx, rz, dp in scoops:
        j0, j1 = np.searchsorted(wx, xc - rx), np.searchsorted(wx, xc + rx)
        if j1 <= j0:
            continue
        q = np.clip(1 - ((X[:, j0:j1] - xc) / rx) ** 2 - ((Z[:, j0:j1] - zc) / rz) ** 2, 0, 1)
        big[:, j0:j1] -= dp * q ** 1.5
    big *= grow
    if kind in ("mud", "shale"):  # fissile: soft bed-parallel ridges
        rough += 0.02 * fbm(X, Z, 2.0, 2, 31, aniso=0.1) * wi
    # -- internal bedding follows the bed's base (it sags with the channel fills) and fades in and out
    s_ = db
    part = np.zeros_like(U); bed_p = np.zeros_like(U)
    crack = np.zeros_like(U); nod = np.zeros_like(U); peb = np.zeros_like(U); pid = np.zeros_like(U)
    if kind == "sandstone":
        per = 0.95
        bed_p = (s_ + 0.35 * fbm(X, Z, 0.06, 2, 37) + 0.1 * np.sin(X * 0.13)) / per
    elif kind == "lime":
        per = 0.6
        bed_p = (s_ + 0.15 * fbm(X, Z, 0.1, 3, 41) + 0.06 * np.sin(s_ * 3.3)) / per
    elif kind in ("mud", "shale", "deep"):
        per = 0.3
        bed_p = (s_ + 0.06 * fbm(X, Z, 0.15, 2, 43)) / per
    if kind in ("sandstone", "lime"):
        pw = np.maximum(0.05, 1.4 * step) / per
        fade = np.clip(0.4 + 1.6 * fbm(X, np.round(bed_p), 0.05, 2, 53), 0, 1)
        part = 0.6 * np.exp(-((bed_p - np.round(bed_p)) / pw) ** 2) * wi * fade
    relief = base + rough + big - 0.04 * part
    on = np.nonzero((wx > DET[0]) & (wx < DET[1]))[0]
    x_lo, x_hi = wx[on[0]], wx[on[-1]]
    zb, zt = Z[-1], Z[0]

    def stamp(x, u, rx, rz):
        j0, j1 = np.searchsorted(wx, x - rx), np.searchsorted(wx, x + rx)
        if j1 <= j0:
            return None
        zc = zb[j0:j1] + (zt - zb)[j0:j1] * u
        q = np.clip(1 - ((X[:, j0:j1] - x) / rx) ** 2 - ((Z[:, j0:j1] - zc[None, :]) / rz) ** 2, 0, 1)
        return j0, j1, q

    if kind == "gravel":
        # calcrete: a lumpy, nodular crust (rounded lumps of all sizes), not a smooth slab
        nn = int((x_hi - x_lo) * (d1 - d0) * 2.2)
        lx = rng.uniform(x_lo, x_hi, nn); lu = rng.uniform(0.05, 0.95, nn)
        lr = rng.uniform(0.1, 0.38, nn); lz = lr * rng.uniform(0.5, 0.9, nn); lh = rng.uniform(0.025, 0.07, nn)
        for x, u, a, c, hh in zip(lx, lu, lr, lz, lh):
            s2 = stamp(x, u, a, c)
            if s2 is None:
                continue
            j0, j1, q = s2
            relief[:, j0:j1] += hh * q ** 0.6 * wi[:, j0:j1]
            nod[:, j0:j1] = np.maximum(nod[:, j0:j1], q ** 0.5)
    if kind == "lime":
        # nodular horizons: rounded nodules cluster along a few bed-parallel levels
        horizons = rng.uniform(0.06, 0.94, 10)
        nn = int((x_hi - x_lo) * (d1 - d0) * 1.3)
        nx_ = rng.uniform(x_lo, x_hi, nn)
        nu = np.clip(rng.choice(horizons, nn) + rng.normal(0, 0.012, nn), 0.04, 0.96)
        rx = rng.uniform(0.12, 0.5, nn); rz = rx * rng.uniform(0.4, 0.65, nn); ht = rng.uniform(0.03, 0.08, nn)
        for x, u, a, c, hh in zip(nx_, nu, rx, rz, ht):
            s2 = stamp(x, u, a, c)
            if s2 is None:
                continue
            j0, j1, q = s2
            relief[:, j0:j1] += hh * q ** 0.6
            nod[:, j0:j1] = np.maximum(nod[:, j0:j1], q ** 0.35)
    relief *= detw[None, :]
    pebbles = []
    if kind in ("gravel", "sand"):
        # real pebble instances half-embedded in the face (crisp at any distance); densest around the dive point
        dens = 26.0 if kind == "gravel" else 3.0
        for (a, b, f) in ((x_lo + 12, x_hi - 12, 0.3), (NEAR[0], NEAR[1], 0.7)):
            npb = int((b - a) * (d1 - d0) * dens * f)
            px = rng.uniform(a, b, npb); pu = rng.uniform(0.06, 0.94, npb)
            pr = rng.uniform(0.018, 0.055, npb) * np.where(rng.random(npb) < 0.12, rng.uniform(1.6, 2.6, npb), 1.0)
            j = np.clip(np.searchsorted(wx, px), 0, len(wx) - 1)
            i = np.clip(np.round((1 - pu) * (len(U) - 1)).astype(int), 0, len(U) - 1)
            pz = zb[j] + (zt - zb)[j] * pu
            for x, z, r, rel in zip(px, pz, pr, relief[i, j]):
                e = rng.uniform(0.55, 0.9)
                pebbles.append((x, rel, z, r, r * rng.uniform(0.75, 1.0), r * e, rng.uniform(0, 6.283), rng.uniform(-0.35, 0.35),
                                rng.uniform(-0.25, 0.4), rng.random(), int(rng.integers(0, 6))))
    return dict(relief=relief, crack=crack, nodule=nod, pebble=peb, pebble_id=pid, parting=part, bed_p=bed_p, layer_u=U,
                _sp=sp, _pebbles=pebbles)


def _trace(rng, x0, z0, ang, length):
    """A wandering fracture trace: short steps whose direction drifts around `ang` (radians from vertical)."""
    pts = [(x0, z0)]; a = ang; tot = 0.0
    while tot < length:
        st = rng.uniform(0.2, 0.6)
        a = float(np.clip(a + rng.normal(0, 0.14), ang - 0.4, ang + 0.4))
        pts.append((pts[-1][0] + st * np.sin(a), pts[-1][1] - st * np.cos(a))); tot += st
    return pts


def _fractures(V, A, rng):
    """Natural fractures, carved as grooves (pushed back, +Y) and recorded in 'crack': main fractures that wander,
    splay and open towards their middle (mostly near-vertical, some oblique), plus short cracks. They are carved in the
    brittle beds only, so they stop at the soft mudstone and shale. They use x and z only, so they cross contacts."""
    x, z = V[:, 0], V[:, 2]
    brittle = np.isin(A["_layer"], [k for k, L in enumerate(LAYERS) if L[7] in BRITTLE]).astype(np.float64)
    soft_f = 0.15 + 0.85 * brittle  # a faint continuation only, in the soft beds
    lines = []
    lo, hi = DET[0] + 6, DET[1] - 6
    for _ in range(int((hi - lo) / 6.0)):
        x0 = rng.uniform(lo, hi); z0 = rng.uniform(-24.0, -2.6)
        ang = rng.normal(0, 0.08) if rng.random() < 0.7 else float(rng.choice([-1, 1])) * rng.uniform(0.3, 0.55)
        L = rng.uniform(2.0, 9.0); w = rng.uniform(0.025, 0.05); d = rng.uniform(0.05, 0.1)
        pts = _trace(rng, x0, z0, ang, L)
        lines.append((pts, w, d))
        for _ in range(int(rng.integers(0, 3))):  # splays
            i = int(rng.integers(1, len(pts) - 1)) if len(pts) > 2 else 0
            lines.append((_trace(rng, pts[i][0], pts[i][1], ang + float(rng.choice([-1, 1])) * rng.uniform(0.3, 0.6),
                                 L * rng.uniform(0.2, 0.5)), w * 0.6, d * 0.7))
    for _ in range(int((hi - lo) * 0.45)):  # short cracks
        x0 = rng.uniform(lo, hi); z0 = rng.uniform(-30.0, -2.6)
        lines.append((_trace(rng, x0, z0, rng.normal(0, 0.35), rng.uniform(0.4, 1.4)), rng.uniform(0.012, 0.02), rng.uniform(0.012, 0.025)))
    order = np.argsort(x)
    xs_sorted = x[order]
    G = np.zeros(len(V)); GD = np.zeros(len(V))
    for pts, w0, d0 in lines:
        P = np.array(pts)
        seg_len = np.hypot(np.diff(P[:, 0]), np.diff(P[:, 1]))
        cum = np.concatenate([[0], np.cumsum(seg_len)]); tot = cum[-1]
        for s in range(len(P) - 1):
            (xa, za), (xb, zb_) = P[s], P[s + 1]
            pad = 0.25
            i0, i1 = np.searchsorted(xs_sorted, min(xa, xb) - pad), np.searchsorted(xs_sorted, max(xa, xb) + pad)
            cand = order[i0:i1]
            cand = cand[(z[cand] < max(za, zb_) + pad) & (z[cand] > min(za, zb_) - pad)]
            if not len(cand):
                continue
            px, pz = x[cand], z[cand]
            dx, dz = xb - xa, zb_ - za; L2 = dx * dx + dz * dz
            t = np.clip(((px - xa) * dx + (pz - za) * dz) / L2, 0, 1)
            d = np.hypot(px - (xa + t * dx), pz - (za + t * dz))
            tt = (cum[s] + t * seg_len[s]) / tot              # position along the whole trace
            open_ = 0.3 + 0.7 * np.sin(np.pi * tt) ** 0.6     # opens towards the middle, tapers at both tips
            spc = A["_sp"][cand]
            w = np.maximum(w0 * open_, 0.8 * spc)
            g = np.exp(-(d / w) ** 2) * A["_detw"][cand] * (w0 >= 0.3 * spc) * soft_f[cand]
            G[cand] = np.maximum(G[cand], g)
            GD[cand] = np.maximum(GD[cand], g * d0 * open_)
    V[:, 1] += GD
    A["crack"] = np.maximum(A["crack"], G)


# ------------------------------------------------------------------------------------------------ build
def build(C_GEO, YW, top_fn, mats, rng):
    """Build the sculpted face on the plane y = YW. top_fn(x) gives the ground height along the section.
    mats: one material per layer, in LAYERS order."""
    cols = level_columns()
    scoops = _scoops(np.random.default_rng(1303))
    rows_V, rows_A, blocks = [], [], []
    keys = ("relief", "crack", "nodule", "pebble", "pebble_id", "parting", "bed_p", "layer_u")
    prev = None  # (vertex indices, columns) of the last row built
    peb_all = []
    voff = 0
    for k, L in enumerate(LAYERS):
        wx = cols[L[8]]
        top = top_fn(wx)
        C = contacts(wx, top)
        zt, zb = C[k], C[k + 1]
        us = _row_params(k, float(np.mean(zt - zb)))
        U = np.repeat(us[:, None], len(wx), 1)
        X = np.repeat(wx[None, :], len(us), 0)
        Z = zb[None, :] + (zt - zb)[None, :] * U
        T = np.repeat((zt - zb)[None, :], len(us), 0)
        detw = np.clip(np.minimum(wx - DET[0], DET[1] - wx) / 12.0, 0, 1)
        Fd = _layer_fields(k, X, Z, U, T, detw, rng, top, scoops)
        r0 = 0 if k == 0 else 1  # the contact row was already built by the layer above (shared vertices)
        nr, nc = len(us) - r0, len(wx)
        rows_V.append(np.stack([X[r0:], YW - Fd["relief"][r0:], Z[r0:]], -1).reshape(-1, 3))
        Ak = {kk: Fd[kk][r0:].ravel() for kk in keys}
        Ak["_detw"] = np.repeat(detw[None, :], nr, 0).ravel()
        Ak["_sp"] = Fd["_sp"][r0:].ravel()
        Ak["_layer"] = np.full(nr * nc, k)
        rows_A.append(Ak)
        idx = (np.arange(nr * nc) + voff).reshape(nr, nc)
        voff += nr * nc
        if prev is not None:  # join the shared contact row to this layer's first row
            pidx, pcols = prev
            if len(pcols) == nc:
                blocks.append((np.stack([pidx[:-1], idx[0, :-1], idx[0, 1:], pidx[1:]], 1), k))
            else:  # the bed above has finer columns: one n-gon per coarse interval, no T-junctions
                at = np.searchsorted(pcols, wx)
                assert np.allclose(pcols[at], wx), "column sets are not nested"
                ng = [np.concatenate([[pidx[at[j]], idx[0, j], idx[0, j + 1]], pidx[at[j] + 1:at[j + 1] + 1][::-1]])
                      for j in range(nc - 1)]
                blocks.append((ng, k))
        blocks.append((np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1), k))
        prev = (idx[-1], wx)
        peb_all.extend(Fd["_pebbles"])
    V = np.concatenate(rows_V)
    A = {kk: np.concatenate([a[kk] for a in rows_A]) for kk in keys + ("_detw", "_sp", "_layer")}
    _fractures(V, A, rng)
    A["relief"] = YW - V[:, 1]
    sizes, loops, fmat = [], [], []
    for fb, k in blocks:
        if isinstance(fb, np.ndarray):
            sizes.append(np.full(len(fb), 4)); loops.append(fb.ravel())
        else:
            sizes.append(np.array([len(f) for f in fb])); loops.append(np.concatenate(fb))
        fmat.append(np.full(len(sizes[-1]), k))
    sizes, loops, fmat = np.concatenate(sizes), np.concatenate(loops), np.concatenate(fmat)
    me = bpy.data.meshes.new("GEO_Section_CutFace")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(loops)); me.loops.foreach_set("vertex_index", loops.astype(np.int32))
    me.polygons.add(len(sizes)); me.polygons.foreach_set("loop_start", (np.cumsum(sizes) - sizes).astype(np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("material_index", fmat.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(sizes), bool))
    # stored on a fine fixed grid (well below anything visible): repeating bit patterns keep the .blend small
    quant = {"relief": 2048, "bed_p": 512, "layer_u": 4096}
    for kk in keys:
        q = quant.get(kk, 1024)
        at = me.attributes.new(kk, "FLOAT", "POINT"); at.data.foreach_set("value", (np.round(A[kk] * q) / q).astype(np.float32))
    for m in mats:
        me.materials.append(m)
    bad = me.validate(verbose=False, clean_customdata=False)
    print("GEO face: verts", len(V), "faces", len(sizes), "ngons", int((sizes > 4).sum()), "validate changed" if bad else "valid")
    ob = bpy.data.objects.new("GEO_Section_CutFace", me)
    C_GEO.objects.link(ob)
    pebble_instances(C_GEO, YW, peb_all, mat_pebble(E_ref[0]))
    return ob


E_ref = [None]


def pebble_meshes(n=6, seed=77):
    """A few rounded, irregular clast shapes (unit size)."""
    import bmesh
    r = np.random.default_rng(seed)
    out = []
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        me = bpy.data.meshes.new(f"GEO_Clast_{k}"); bm.to_mesh(me); bm.free()
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
        nrm = co / np.linalg.norm(co, axis=1, keepdims=True)
        d = 1 + 0.12 * np.sin(nrm @ r.normal(0, 3, 3)) + 0.08 * np.sin(nrm @ r.normal(0, 6, 3))
        for _ in range(int(r.integers(1, 3))):  # one or two worn flat facets (broken / abraded clasts)
            n0 = r.normal(0, 1, 3); n0 /= np.linalg.norm(n0)
            dp = nrm @ n0
            d = np.minimum(d, np.where(dp > 0.05, r.uniform(0.7, 0.88) / np.maximum(dp, 0.05), 9.0))
        me.vertices.foreach_set("co", (nrm * d[:, None]).ravel())
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.update()
        out.append(me)
    return out


def pebble_instances(C_GEO, YW, pebbles, mat):
    """One point per clast; a Geometry Nodes modifier instances the clast shapes on them (cheap in Cycles)."""
    if not pebbles:
        return None
    P = np.array(pebbles, dtype=np.float64)
    meshes = pebble_meshes()
    cc = bpy.data.collections.new("GEO_Clasts_Src")
    for k, me in enumerate(meshes):
        me.materials.append(mat)
        o = bpy.data.objects.new(me.name, me); o.location = (0, 0, -2000 - 10 * k); cc.objects.link(o)
    # centre: face surface minus a share of the depth radius (most of each clast sits proud of the face)
    pos = np.stack([P[:, 0], YW - P[:, 1] + P[:, 8] * P[:, 4], P[:, 2]], 1)
    me = bpy.data.meshes.new("GEO_Section_Pebbles")
    me.vertices.add(len(P)); me.vertices.foreach_set("co", pos.astype(np.float32).ravel())
    for nm, val, typ in (("prot", np.stack([P[:, 7], P[:, 6] * 0.0 + P[:, 7] * 0.5, P[:, 6]], 1), "FLOAT_VECTOR"),
                         ("pscl", P[:, 3:6], "FLOAT_VECTOR"), ("pid", P[:, 9], "FLOAT"), ("pidx", P[:, 10].astype(np.int32), "INT")):
        at = me.attributes.new(nm, typ, "POINT")
        if typ == "FLOAT_VECTOR":
            at.data.foreach_set("vector", val.astype(np.float32).ravel())
        else:
            at.data.foreach_set("value", val)
    ob = bpy.data.objects.new("GEO_Section_Pebbles", me); C_GEO.objects.link(ob)
    ng = bpy.data.node_groups.new("GEO_ClastInstancer", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N, L = ng.nodes, ng.links
    gi, go = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    ci = N.new("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value = cc
    ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    ci.transform_space = "ORIGINAL"
    iop = N.new("GeometryNodeInstanceOnPoints"); iop.inputs["Pick Instance"].default_value = True

    def named(nm, dt):
        n = N.new("GeometryNodeInputNamedAttribute"); n.data_type = dt; n.inputs["Name"].default_value = nm
        return n.outputs["Attribute"]
    L.new(gi.outputs[0], iop.inputs["Points"]); L.new(ci.outputs[0], iop.inputs["Instance"])
    L.new(named("pidx", "INT"), iop.inputs["Instance Index"])
    L.new(named("prot", "FLOAT_VECTOR"), iop.inputs["Rotation"])
    L.new(named("pscl", "FLOAT_VECTOR"), iop.inputs["Scale"])
    L.new(iop.outputs[0], go.inputs[0])
    md = ob.modifiers.new("Clasts", "NODES"); md.node_group = ng
    print("GEO clasts:", len(P))
    return ob


def mat_pebble(E):
    """Clasts: chert, jasper, quartz, limestone, sandstone; per-clast colour from the instancer attribute 'pid'."""
    m, N, L = E.new_mat("Rock_Clasts")
    a = N.new("ShaderNodeAttribute"); a.attribute_type = "INSTANCER"; a.attribute_name = "pid"
    pc = E.ramp(N, L, a.outputs["Fac"], [(0.0, (0.30, 0.24, 0.26)), (0.16, (0.30, 0.24, 0.26)), (0.17, (0.66, 0.26, 0.13)),
                                         (0.33, (0.74, 0.34, 0.17)), (0.34, (0.86, 0.74, 0.58)), (0.52, (0.90, 0.80, 0.64)),
                                         (0.53, (0.62, 0.62, 0.64)), (0.7, (0.70, 0.70, 0.70)), (0.71, (0.86, 0.66, 0.44)), (1.0, (0.78, 0.56, 0.36))])
    pc.color_ramp.interpolation = "CONSTANT"
    co = E.coord(N, L, "Object")
    nz = E.noise(N, L, co, 2.0, 2, 0.5)
    vm = N.new("ShaderNodeMix"); vm.data_type = "RGBA"; vm.blend_type = "MULTIPLY"; vm.inputs["Factor"].default_value = 1.0
    L.new(pc.outputs[0], vm.inputs["A"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.9; mr.inputs["To Max"].default_value = 1.06
    L.new(nz.outputs["Fac"], mr.inputs["Value"])
    cc = N.new("ShaderNodeCombineColor")
    for i in range(3):
        L.new(mr.outputs[0], cc.inputs[i])
    L.new(cc.outputs[0], vm.inputs["B"])
    # sand dust caught on the upper side of each clast
    gn = N.new("ShaderNodeNewGeometry"); ns = N.new("ShaderNodeSeparateXYZ"); L.new(gn.outputs["Normal"], ns.inputs[0])
    du = N.new("ShaderNodeMapRange"); du.inputs["From Min"].default_value = 0.35; du.inputs["From Max"].default_value = 0.9
    du.inputs["To Max"].default_value = 0.55; L.new(ns.outputs["Z"], du.inputs["Value"])
    dm = N.new("ShaderNodeMix"); dm.data_type = "RGBA"; L.new(du.outputs[0], dm.inputs["Factor"]); L.new(vm.outputs["Result"], dm.inputs["A"])
    dm.inputs["B"].default_value = (0.80, 0.62, 0.43, 1)
    b = E.principled(N, None, 0.5, 0.0, 0.5)
    L.new(dm.outputs["Result"], b.inputs["Base Color"])
    rr = N.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = 0.38; rr.inputs["To Max"].default_value = 0.75
    L.new(a.outputs["Fac"], rr.inputs["Value"]); L.new(rr.outputs[0], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.2
    L.new(E.bump(N, L, nz.outputs["Fac"], 0.08, 0.004), b.inputs["Normal"])
    # the travelling band also passes over the clasts
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(gn.outputs["Position"], sep.inputs[0])
    sz = N.new("ShaderNodeAttribute"); sz.attribute_type = "VIEW_LAYER"; sz.attribute_name = "sweep_z"
    sa = N.new("ShaderNodeAttribute"); sa.attribute_type = "VIEW_LAYER"; sa.attribute_name = "sweep_amt"
    d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; L.new(sep.outputs["Z"], d.inputs[0]); L.new(sz.outputs["Fac"], d.inputs[1])
    # like the rock: clasts the band has not reached yet are dimmer (same 0.32 navy mix)
    pa = N.new("ShaderNodeMapRange"); pa.interpolation_type = "SMOOTHSTEP"; pa.inputs["From Min"].default_value = -0.8
    pa.inputs["From Max"].default_value = 0.8; pa.inputs["To Min"].default_value = 0.32; pa.inputs["To Max"].default_value = 0.0
    L.new(d.outputs[0], pa.inputs["Value"])
    pdm = N.new("ShaderNodeMix"); pdm.data_type = "RGBA"; L.new(pa.outputs[0], pdm.inputs["Factor"])
    L.new(dm.outputs["Result"], pdm.inputs["A"]); pdm.inputs["B"].default_value = (0.012, 0.018, 0.04, 1)
    L.new(pdm.outputs["Result"], b.inputs["Base Color"])
    d2 = N.new("ShaderNodeMath"); d2.operation = "DIVIDE"; d2.inputs[1].default_value = 0.22; L.new(d.outputs[0], d2.inputs[0])
    d3 = N.new("ShaderNodeMath"); d3.operation = "MULTIPLY"; L.new(d2.outputs[0], d3.inputs[0]); L.new(d2.outputs[0], d3.inputs[1])
    d4 = N.new("ShaderNodeMath"); d4.operation = "MULTIPLY"; d4.inputs[1].default_value = -1.0; L.new(d3.outputs[0], d4.inputs[0])
    d5 = N.new("ShaderNodeMath"); d5.operation = "EXPONENT"; L.new(d4.outputs[0], d5.inputs[0])
    d6 = N.new("ShaderNodeMath"); d6.operation = "MULTIPLY"; L.new(d5.outputs[0], d6.inputs[0]); L.new(sa.outputs["Fac"], d6.inputs[1])
    d7 = N.new("ShaderNodeMath"); d7.operation = "MULTIPLY"; d7.inputs[1].default_value = 2.4; L.new(d6.outputs[0], d7.inputs[0])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.72, 0.42, 1); L.new(d7.outputs[0], em.inputs["Strength"])
    ad = N.new("ShaderNodeAddShader"); L.new(b.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    ac = N.new("ShaderNodeAttribute"); ac.attribute_type = "VIEW_LAYER"; ac.attribute_name = "cut_on"
    hid = N.new("ShaderNodeBsdfTransparent")
    sh = N.new("ShaderNodeMixShader"); L.new(ac.outputs["Fac"], sh.inputs[0]); L.new(hid.outputs[0], sh.inputs[1]); L.new(ad.outputs[0], sh.inputs[2])
    return E.finish(m, sh.outputs[0], cut=False)


# ------------------------------------------------------------------------------------------------ material
def mat_rock(E, name, kind, c_hi, c_lo):
    """Rock shading from the mesh attributes. Depth fades to deep navy (the unknown below). Driven by the scene
    properties sweep_z / sweep_amt: a narrow warm band of light travels down the face; each bed it has passed wakes up
    (the navy fade lifts, a soft glow stays) and every contact flares briefly as the band crosses it."""
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord"); co = tc.outputs["Object"]
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(co, sep.inputs[0])

    def attr(nm, t="GEOMETRY"):
        a = N.new("ShaderNodeAttribute"); a.attribute_type = t; a.attribute_name = nm
        return a.outputs["Fac"]

    def mr(sock, a, b, c=0.0, d=1.0, smooth=False):
        n = N.new("ShaderNodeMapRange"); n.inputs["From Min"].default_value = a; n.inputs["From Max"].default_value = b
        n.inputs["To Min"].default_value = c; n.inputs["To Max"].default_value = d
        if smooth:
            n.interpolation_type = "SMOOTHSTEP"
        L.new(sock, n.inputs["Value"]); return n.outputs[0]

    def op(o, a, b=None, c=None, clamp=False):
        n = N.new("ShaderNodeMath"); n.operation = o; n.use_clamp = clamp
        for i, v in enumerate((a, b, c)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def mix(fac, a, b, blend="MIX"):
        n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend
        for s, v in (("Factor", fac), ("A", a), ("B", b)):
            if isinstance(v, (int, float)):
                n.inputs[s].default_value = v
            elif isinstance(v, tuple):
                n.inputs[s].default_value = tuple(v) + (1,) if len(v) == 3 else v
            else:
                L.new(v, n.inputs[s])
        return n.outputs["Result"]

    def scalar_col(s):  # grey colour from a scalar
        c = N.new("ShaderNodeCombineColor")
        for i in range(3):
            L.new(s, c.inputs[i])
        return c.outputs[0]

    u = attr("layer_u"); bp = attr("bed_p")
    mott = E.noise(N, L, co, 0.25, 2, 0.45)
    g = mr(op("MULTIPLY_ADD", u, 0.55, mott.outputs["Fac"]), 0.35, 1.3)
    col = mix(g, tuple(c_lo), tuple(c_hi))
    # per-bed tint (sets / thin beds differ slightly in colour)
    wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; L.new(op("FLOOR", bp), wn.inputs["W"])
    col = mix(1.0, col, scalar_col(mr(wn.outputs["Value"], 0, 1, 0.9, 1.06)), "MULTIPLY")
    bump_h = None
    if kind == "sandstone":
        # cross-bedding: in each set the foresets curve down to meet the set base tangentially and are cut off at the
        # top by the next set; dip direction and foreset length change from set to set. Soft, painterly laminae.
        sid = op("FLOOR", bp); sfr = op("FRACT", bp)
        w2 = N.new("ShaderNodeTexWhiteNoise"); w2.noise_dimensions = "1D"; L.new(op("ADD", sid, 3.7), w2.inputs["W"])
        dirn = op("SIGN", op("SUBTRACT", wn.outputs["Value"], 0.5))  # foreset dip direction
        W = mr(w2.outputs["Value"], 0, 1, 1.8, 4.2)
        wrp = E.noise(N, L, co, 0.6, 2, 0.5)
        lam = op("SUBTRACT", op("MULTIPLY", sep.outputs["X"], dirn), op("MULTIPLY", W, op("SQRT", sfr)))
        lam = op("MULTIPLY_ADD", wrp.outputs["Fac"], 0.15, lam)
        lw = N.new("ShaderNodeTexNoise"); lw.noise_dimensions = "1D"; lw.inputs["Scale"].default_value = 6.0
        lw.inputs["Detail"].default_value = 2.0; lw.inputs["Roughness"].default_value = 0.5
        L.new(op("ADD", lam, op("MULTIPLY", sid, 17.3)), lw.inputs["W"])
        bundle = E.noise(N, L, co, 0.6, 2, 0.5)  # laminae fade in and out in bundles
        lam_c = mr(lw.outputs["Fac"], 0.3, 0.7, 0.86, 1.06)
        fe = E.noise(N, L, co, 0.22, 2, 0.5)  # broad iron staining
        col = mix(mr(fe.outputs["Fac"], 0.55, 0.72, 0, 0.4), col, (0.72, 0.30, 0.13))
        col = mix(mr(bundle.outputs["Fac"], 0.3, 0.6, 0.4, 1.0), col, scalar_col(lam_c), "MULTIPLY")
        col = mix(1.0, col, scalar_col(mr(sfr, 0.0, 1.0, 0.9, 1.05)), "MULTIPLY")  # each set fines upward
        bump_h = op("MULTIPLY", lw.outputs["Fac"], 0.5)
    elif kind == "lime":
        nod = attr("nodule")
        col = mix(mr(nod, 0.25, 0.7, 0, 0.85), col, (0.96, 0.93, 0.85))
        rim = op("MULTIPLY", mr(nod, 0.02, 0.2), mr(nod, 0.2, 0.42, 1, 0))  # soft seam around each nodule
        col = mix(op("MULTIPLY", rim, 0.4), col, (0.46, 0.40, 0.42))
        sty = N.new("ShaderNodeTexWave"); sty.wave_type = "BANDS"; sty.bands_direction = "Z"; sty.inputs["Scale"].default_value = 0.6
        sty.inputs["Distortion"].default_value = 6.0; sty.inputs["Detail"].default_value = 2; sty.inputs["Detail Scale"].default_value = 2.0
        L.new(co, sty.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(sty.outputs["Fac"], 0.0, 0.05, 0.86, 1.0)), "MULTIPLY")  # faint wavy stylolites
        cool = E.noise(N, L, co, 0.3, 2, 0.5)  # blue-grey and cream patches
        col = mix(mr(cool.outputs["Fac"], 0.5, 0.7, 0, 0.35), col, (0.60, 0.64, 0.70))
        bump_h = nod
    elif kind in ("mud", "shale", "deep"):
        lw = N.new("ShaderNodeTexWave"); lw.wave_type = "BANDS"; lw.bands_direction = "Z"; lw.inputs["Scale"].default_value = 3.0
        lw.inputs["Distortion"].default_value = 1.2; lw.inputs["Detail"].default_value = 2; L.new(co, lw.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(lw.outputs["Fac"], 0.2, 0.9, 0.9, 1.05)), "MULTIPLY")  # soft lamination bands
        if kind == "mud":  # pale green-grey mottles (soil-like)
            mo = E.noise(N, L, co, 0.6, 2, 0.5)
            col = mix(mr(mo.outputs["Fac"], 0.55, 0.72, 0, 0.4), col, (0.50, 0.50, 0.42))
        bump_h = op("MULTIPLY", lw.outputs["Fac"], 0.3)
    elif kind == "gravel":
        pb, pid = attr("pebble"), attr("pebble_id")
        g2 = N.new("ShaderNodeTexVoronoi"); g2.inputs["Scale"].default_value = 26; g2.inputs["Randomness"].default_value = 0.9
        L.new(co, g2.inputs["Vector"])
        gsep = N.new("ShaderNodeSeparateColor"); L.new(g2.outputs["Color"], gsep.inputs[0])
        gsz = mr(gsep.outputs["Green"], 0.0, 1.0, 0.1, 0.26)  # grain size varies cell to cell
        gm = op("MULTIPLY", op("LESS_THAN", g2.outputs["Distance"], gsz), mr(gsep.outputs["Blue"], 0.5, 0.55))  # some cells hold a grain
        gc = E.ramp(N, L, gsep.outputs["Red"], [(0.0, (0.58, 0.36, 0.26)), (0.3, (0.76, 0.42, 0.22)), (0.31, (0.90, 0.78, 0.60)),
                                                (0.65, (0.86, 0.72, 0.54)), (0.66, (0.70, 0.58, 0.48)), (1.0, (0.84, 0.62, 0.40))])
        col = mix(op("MULTIPLY", gm, 0.4), col, gc.outputs[0])  # small gravel grains in the crust
        col = mix(mr(attr("nodule"), 0.3, 0.8, 0, 0.4), col, (0.94, 0.80, 0.60))  # calcrete lumps, paler
        bump_h = op("MULTIPLY", gm, 0.5)
    else:  # loose sand: faint wind lamination
        lw = N.new("ShaderNodeTexWave"); lw.wave_type = "BANDS"; lw.bands_direction = "Z"; lw.inputs["Scale"].default_value = 2.2
        lw.inputs["Distortion"].default_value = 5.0; lw.inputs["Detail"].default_value = 2; lw.inputs["Detail Scale"].default_value = 0.8
        L.new(co, lw.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(lw.outputs["Fac"], 0.1, 0.9, 0.94, 1.04)), "MULTIPLY")
    # fractures (plum-dark interiors), partings, soft contact lines, dust on ledges, soft tinted cavities
    col = mix(mr(attr("crack"), 0.05, 0.75, 0.0, 0.8), col, (0.20, 0.12, 0.16))
    pfade = E.noise(N, L, co, 0.12, 2, 0.5)  # partings come and go along the face
    col = mix(mr(pfade.outputs["Fac"], 0.35, 0.6, 0.25, 1.0), col, scalar_col(mr(attr("parting"), 0.15, 0.95, 1.0, 0.8)), "MULTIPLY")
    col = mix(1.0, col, scalar_col(mr(u, 0.0, 0.012, 0.82, 1.0)), "MULTIPLY")
    gn = N.new("ShaderNodeNewGeometry"); ns = N.new("ShaderNodeSeparateXYZ"); L.new(gn.outputs["Normal"], ns.inputs[0])
    dn = E.noise(N, L, co, 0.6, 2, 0.5)
    dust = op("MULTIPLY", mr(ns.outputs["Z"], 0.35, 0.75, smooth=True), mr(dn.outputs["Fac"], 0.35, 0.6, 0.35, 0.8))
    col = mix(dust, col, (0.94, 0.72, 0.48))  # wind-blown sand settled on ledges
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.4
    col = mix(mr(ao.outputs["AO"], 0.25, 1.0, 0.55, 0.0), col, (0.30, 0.18, 0.26))
    # sweep state
    sz, sa = attr("sweep_z", "VIEW_LAYER"), attr("sweep_amt", "VIEW_LAYER")
    dz = op("SUBTRACT", sep.outputs["Z"], sz)
    on = mr(sa, 0.0, 0.5)                              # 0 before the sweep starts, 1 once it runs
    passed = mr(dz, -0.8, 0.8, 0.0, 1.0, smooth=True)  # 1 above the band (sweep_z stays 0 until the sweep starts)
    rev = op("MULTIPLY", passed, on)                    # 1 on beds the band has passed
    # depth: fades to deep navy; beds the band has not reached yet stay dimmer, and wake up as it passes
    dk = mr(sep.outputs["Z"], -5, -40, 0.0, 0.92, smooth=True)
    dk = op("MULTIPLY", dk, op("MULTIPLY_ADD", rev, -0.5, 1.0))
    dk = op("MULTIPLY_ADD", op("SUBTRACT", 1.0, passed), 0.32, dk, clamp=True)
    col = mix(dk, col, (0.012, 0.018, 0.04))
    b = E.principled(N, None, 0.8, 0.0, 0.35)
    b.inputs["Sheen Weight"].default_value = 0.3; b.inputs["Sheen Roughness"].default_value = 0.45
    L.new(col, b.inputs["Base Color"])
    if bump_h is not None:
        L.new(E.bump(N, L, bump_h, 0.2, 0.01), b.inputs["Normal"])
    # emission: the travelling band, the afterglow on passed beds, contact flares as the band crosses
    bn = E.noise(N, L, co, 6.0, 2, 0.5)
    dzb = op("ADD", dz, op("MULTIPLY", op("SUBTRACT", bn.outputs["Fac"], 0.5), 0.12))
    band = op("EXPONENT", op("MULTIPLY", op("POWER", op("DIVIDE", dzb, 0.22), 2.0), -1.0))
    band = op("MULTIPLY", band, mr(attr("relief"), -0.3, 0.3, 0.55, 1.4))  # proud rock catches more of the light
    contact = mr(u, 0.0, 0.03, 1.0, 0.0)
    flare = op("MULTIPLY", contact, op("EXPONENT", op("MULTIPLY", op("POWER", op("DIVIDE", dz, 1.6), 2.0), -1.0)))
    e_amt = op("ADD", op("MULTIPLY", band, 2.4), op("ADD", op("MULTIPLY", rev, 0.08), op("MULTIPLY", flare, 1.3)))
    e_amt = op("ADD", e_amt, op("MULTIPLY", op("MULTIPLY", contact, rev), 0.12))
    # revision 3b ending: once the band has passed, every bed contact holds a soft warm line of light (seam_glow 0..1)
    sg = attr("seam_glow", "VIEW_LAYER")
    e_amt = op("ADD", e_amt, op("MULTIPLY", op("MULTIPLY", op("MULTIPLY", contact, rev), sg), 0.75))
    e_amt = op("ADD", e_amt, op("MULTIPLY", op("MULTIPLY", rev, sg), 0.05))
    e_amt = op("MULTIPLY", e_amt, sa)
    em = N.new("ShaderNodeEmission")
    L.new(mix(0.55, col, (1.0, 0.72, 0.42)), em.inputs["Color"]); L.new(e_amt, em.inputs["Strength"])
    ad = N.new("ShaderNodeAddShader"); L.new(b.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    # invisible (no shading, no shadow) until the world is cut open
    hid = N.new("ShaderNodeBsdfTransparent")
    sh = N.new("ShaderNodeMixShader"); L.new(attr("cut_on", "VIEW_LAYER"), sh.inputs[0])
    L.new(hid.outputs[0], sh.inputs[1]); L.new(ad.outputs[0], sh.inputs[2])
    return E.finish(m, sh.outputs[0], cut=False)


def materials(E):
    E_ref[0] = E
    return [mat_rock(E, "Rock_" + L[0], L[7], L[3], L[4]) for L in LAYERS]
