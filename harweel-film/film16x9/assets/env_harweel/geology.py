"""Revision 3 section-cut geology: a sculpted 3D cut face for the Scene 01 -> underground transition.

ILLUSTRATIVE AND NOT TO SCALE. Generic near-surface desert layers (wind-blown sand, a gravelly calcrete crust,
cross-bedded sandstone, mudstone, nodular limestone, sandstone, shale) are used only to make the cutaway read as real
rock. They are not the Harweel stratigraphy: the source gives only "oil trapped in rock between salt layers, 3-5 km
deep", which is shown later (Scene 03, Asset A). No reservoir, oil, salt, wells or depths are shown here.

The face is one mesh. Every layer is its own block of rows, so bed contacts are exact and crisp. The upper beds (seen in
close-up straight after the cut) use finer columns; a coarser bed joins the finer bed above it through shared contact
vertices (n-gons along the contact), so there are no cracks. Relief (displacement towards the viewer, -Y) is continuous
across contacts and combines: differential erosion (hard beds stand proud, soft beds are recessed), multi-scale
roughness, weathered bed partings, near-vertical fractures and joints (grooves), limestone nodules, pebbles in the gravel.
Per-vertex attributes drive the shading: crack, nodule, pebble, pebble_id, parting, bed_p, layer_u, relief.
"""
import numpy as np
import bpy

# name, depth top, depth bottom (m below the surface), light colour, dark colour, hardness (protrusion, m), row step, kind, level
LAYERS = [
    ("L01_SurfaceSand", 0.0, 0.8, (0.80, 0.57, 0.36), (0.66, 0.44, 0.26), -0.07, 0.02, "sand", 0),
    ("L02_GravelCrust", 0.8, 2.4, (0.82, 0.74, 0.60), (0.62, 0.53, 0.41), 0.24, 0.02, "gravel", 0),
    ("L03_Sandstone", 2.4, 8.5, (0.84, 0.54, 0.31), (0.62, 0.34, 0.18), 0.12, 0.03, "sandstone", 0),
    ("L04_Mudstone", 8.5, 12.5, (0.45, 0.28, 0.23), (0.31, 0.19, 0.16), -0.42, 0.05, "mud", 1),
    ("L05_Limestone", 12.5, 21.0, (0.84, 0.81, 0.72), (0.66, 0.62, 0.54), 0.36, 0.05, "lime", 1),
    ("L06_Sandstone", 21.0, 30.0, (0.74, 0.44, 0.27), (0.53, 0.29, 0.17), 0.12, 0.1, "sandstone", 2),
    ("L07_Shale", 30.0, 40.0, (0.39, 0.38, 0.40), (0.24, 0.23, 0.26), -0.34, 0.12, "shale", 2),
    ("L08_Deeper", 40.0, 600.0, (0.30, 0.27, 0.29), (0.16, 0.15, 0.17), 0.0, 0.0, "deep", 2),
]
LIP = 0.02               # the lip (ground edge) stands 2 cm proud of the cut plane
DET = (-330.0, -50.0)    # x range with sculpted relief (the transition is framed around x = -187)
CORE = (-196.0, -176.0)  # 2 cm columns in the upper beds (the camera passes 1-3 m from the face here)
NEAR = (-212.0, -164.0)  # 5 cm columns
MID = (-236.0, -142.0)   # 10 cm columns
ROUGH = {"sand": 0.02, "gravel": 0.04, "sandstone": 0.035, "mud": 0.03, "lime": 0.045, "shale": 0.03, "deep": 0.03}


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
    """Height of each contact (top of L01, then the base of every layer): beds thicken and thin gently along the section."""
    out = [top.copy()]
    for k, L in enumerate(LAYERS):
        d = L[2]
        if d >= 600:
            out.append(top - 600.0)
            continue
        a = 0.2 + 0.05 * d
        wav = a * np.sin(x / (61 + 13 * k) + k * 1.7) + 0.55 * a * np.sin(x / (17 + 3 * k) + 2.1 * k)
        wav += 0.5 * a * fbm(x, np.full_like(x, d), 0.06, 3, 400 + k)
        out.append(top - d + wav)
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
def _blocks(X, bed_p, period, sp, seed, spacing, amp, width, keep=1.0, lean=0.0):
    """Joint-bounded blocks inside each bed (bed index = floor(bed_p)): every block stands a little proud or recessed,
    the joints between them are grooves. Joints are irregularly spaced, staggered from bed to bed, not all beds are
    broken at the same place, and all the joints of one bed lean slightly the same way."""
    n = np.floor(bed_p).astype(np.int64)
    off = np.zeros_like(X); g = np.zeros_like(X)
    for b in np.unique(n):
        m = n == b
        r = np.random.default_rng([seed, int(b) + 100000])
        J = DET[0] - r.uniform(0, spacing[1]) + np.cumsum(r.uniform(spacing[0], spacing[1], int((DET[1] - DET[0]) / spacing[0]) + 4))
        J = J[r.random(len(J)) < keep]
        if len(J) < 2:
            continue
        xs = X[m] + r.uniform(-lean, lean) * (bed_p[m] - b - 0.5) * period
        i = np.searchsorted(J, xs)
        i0, i1 = np.clip(i - 1, 0, len(J) - 1), np.clip(i, 0, len(J) - 1)
        d = np.minimum(np.abs(xs - J[i0]), np.abs(xs - J[i1]))
        off[m] = (_hash(np.full_like(i, b), i, seed) * 2 - 1) * amp
        w = np.maximum(width, 0.8 * sp[m])
        g[m] = np.exp(-(d / w) ** 2) * (width >= 0.3 * sp[m])
    return off, g


def _layer_fields(k, X, Z, U, T, detw, rng):
    name, d0, d1, chi, clo, h, step, kind, lev = LAYERS[k]
    hard = [L[5] for L in LAYERS]
    h_up = LIP if k == 0 else hard[k - 1]
    h_dn = hard[k + 1] if k + 1 < len(hard) else h
    a_up = ROUGH[kind] if k == 0 else ROUGH[LAYERS[k - 1][7]]
    a_dn = ROUGH[LAYERS[k + 1][7]] if k + 1 < len(LAYERS) else ROUGH[kind]
    wx = X[0]
    sp = np.repeat(np.gradient(wx)[None, :], len(X), 0)  # local column spacing (grooves never thinner than the mesh)
    dt, db = (1 - U) * T, U * T
    wt = np.clip(1 - dt / 0.3, 0, 1) ** 2
    wb = np.clip(1 - db / 0.3, 0, 1) ** 2
    wi = np.clip(1 - wt - wb, 0, 1)
    # differential erosion: soft beds are scooped out (deepest mid-bed), hard beds stand proud as ledges
    interior = h * (np.sin(np.pi * U) ** 0.4 if h < 0 else 1.0)
    base = interior * wi + wt * (h + h_up) / 2 + wb * (h + h_dn) / 2
    amp = ROUGH[kind] * wi + wt * (ROUGH[kind] + a_up) / 2 + wb * (ROUGH[kind] + a_dn) / 2
    rough = (fbm(X, Z, 0.9, 5, 11) + 0.45 * fbm(X, Z, 5.0, 3, 23)) * amp
    # the cut is not a perfect plane: broad undulation, growing below the top 1.5 m (the lip stays on the section line)
    depth_ = -Z + Z[0][None, :]
    rough += 0.22 * fbm(X, Z, 0.045, 3, 71) * np.clip(depth_ / 1.5, 0, 1)
    if kind in ("mud", "shale"):  # fissile: flaky bed-parallel ridges
        rough += 0.03 * fbm(X, Z, 2.5, 3, 31, aniso=0.1) * wi
    part = np.zeros_like(U); bed_p = np.zeros_like(U)
    crack = np.zeros_like(U); nod = np.zeros_like(U); peb = np.zeros_like(U); pid = np.zeros_like(U)
    blk = np.zeros_like(U)
    if kind == "sandstone":  # cross-bedded sets of uneven thickness (wedges that thin out) separated by partings
        zz = Z + 0.5 * fbm(X, Z, 0.07, 3, 37) + 0.12 * np.sin(X * 0.17)
        bed_p = (zz + 0.3 * np.sin(zz * 2.1 + 0.7)) / 0.95
        blk, g = _blocks(X, bed_p, 0.95, sp, 5 + k, (4.0, 13.0), 0.03, 0.018, keep=0.35, lean=0.25)
    elif kind == "lime":  # wavy thin beds ~0.55 m, a few joints
        zz = Z + 0.22 * fbm(X, Z, 0.12, 3, 41)
        bed_p = (zz + 0.12 * np.sin(zz * 3.3)) / 0.55
        blk, g = _blocks(X, bed_p, 0.55, sp, 9, (2.0, 6.0), 0.05, 0.022, keep=0.6, lean=0.3)
    elif kind in ("mud", "shale"):  # blocky (hackly) breakage along thin beds: small irregular blocks, fine joints
        zz = Z + 0.1 * fbm(X, Z, 0.15, 3, 43)
        per = 0.42 if kind == "mud" else 0.3
        bed_p = zz / per
        blk, g = _blocks(X, bed_p, per, sp, 13 + k, (0.7, 2.4), 0.05 if kind == "mud" else 0.035, 0.016, keep=0.75, lean=0.2)
        crack = np.maximum(crack, 0.55 * g * wi)
    if kind in ("sandstone", "lime"):
        pw = np.maximum(0.045, 1.3 * step) / (0.95 if kind == "sandstone" else 0.55)
        part = 0.6 * np.exp(-((bed_p - np.round(bed_p)) / pw) ** 2) * wi * np.clip(0.5 + 1.5 * fbm(X, np.round(bed_p), 0.08, 2, 53), 0.15, 1)
        crack = np.maximum(crack, g * wi)
    relief = base + rough + blk * wi - 0.05 * part - 0.06 * crack
    if kind in ("gravel", "sandstone", "lime"):  # spalls: shallow scoops where pieces of the face have broken away
        sp_ = fbm(X, Z, 0.55, 3, 61 + k)
        relief -= 0.05 * np.clip((sp_ - 0.28) / 0.12, 0, 1) * wi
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

    if kind == "lime":
        # nodular horizons: nodules cluster along a few bed-parallel levels
        horizons = rng.uniform(0.06, 0.94, 10)
        nn = int((x_hi - x_lo) * (d1 - d0) * 1.5)
        nx_ = rng.uniform(x_lo, x_hi, nn)
        nu = np.clip(rng.choice(horizons, nn) + rng.normal(0, 0.01, nn), 0.04, 0.96)
        rx = rng.uniform(0.1, 0.45, nn); rz = rx * rng.uniform(0.35, 0.6, nn); ht = rng.uniform(0.035, 0.1, nn)
        for x, u, a, c, hh in zip(nx_, nu, rx, rz, ht):
            s_ = stamp(x, u, a, c)
            if s_ is None:
                continue
            j0, j1, q = s_
            relief[:, j0:j1] += hh * q ** 0.5
            nod[:, j0:j1] = np.maximum(nod[:, j0:j1], q ** 0.35)
    relief *= detw[None, :]
    pebbles = []
    if kind in ("gravel", "sand"):
        # real pebble instances half-embedded in the face (crisp at any distance); densest around the dive point
        dens = 60.0 if kind == "gravel" else 3.0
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


def _fractures(V, A, rng):
    """Near-vertical fractures (some cut several beds), regular joints in the limestone and short cracks: carved as
    grooves (pushed back, +Y) and recorded in the 'crack' attribute. They use x and z only, so they cross contacts."""
    x, z = V[:, 0], V[:, 2]
    lines = []
    lo, hi = DET[0] + 4, DET[1] - 4
    for _ in range(int((hi - lo) / 7)):  # long fractures through sandstone, mudstone and limestone
        x0 = rng.uniform(lo, hi); z0 = rng.uniform(-14, -4); z1 = z0 - rng.uniform(6, 20)
        lines.append((x0, z0, x0 + rng.uniform(-1.5, 1.5), z1, rng.uniform(0.04, 0.08), rng.uniform(0.025, 0.045)))
    for _ in range(int((hi - lo) * 1.2)):  # hairline cracks anywhere below the gravel crust
        x0 = rng.uniform(lo, hi); z0 = rng.uniform(-38, -2.6); L = rng.uniform(0.3, 1.6)
        lines.append((x0, z0, x0 + rng.uniform(-0.5, 0.5), z0 - L, rng.uniform(0.012, 0.03), rng.uniform(0.008, 0.016)))
    order = np.argsort(x)
    xs_sorted = x[order]
    for (x0, z0, x1, z1, depth, width) in lines:
        pad = max(width, 0.2) * 4 + 0.08
        i0, i1 = np.searchsorted(xs_sorted, min(x0, x1) - pad), np.searchsorted(xs_sorted, max(x0, x1) + pad)
        cand = order[i0:i1]
        cand = cand[(z[cand] < max(z0, z1) + pad) & (z[cand] > min(z0, z1) - pad)]
        if not len(cand):
            continue
        px, pz = x[cand], z[cand]
        dx, dz = x1 - x0, z1 - z0; L2 = dx * dx + dz * dz
        t = np.clip(((px - x0) * dx + (pz - z0) * dz) / L2, 0, 1)
        wig = 0.035 * np.sin(pz * 7.0 + x0 * 3) + 0.015 * np.sin(pz * 23.0 + z0)  # irregular trace
        d = np.hypot(px - (x0 + t * dx) - wig, pz - (z0 + t * dz))
        taper = np.clip(np.minimum(t, 1 - t) * 5, 0, 1) ** 0.5
        spc = A["_sp"][cand]
        w = np.maximum(width, 0.8 * spc)  # never thinner than the local mesh can show (it is seen from farther away)
        g = np.exp(-(d / w) ** 2) * taper * A["_detw"][cand] * (width >= 0.3 * spc)  # drop hairlines the mesh cannot carry
        V[cand, 1] += g * depth
        A["crack"][cand] = np.maximum(A["crack"][cand], g)


# ------------------------------------------------------------------------------------------------ build
def build(C_GEO, YW, top_fn, mats, rng):
    """Build the sculpted face on the plane y = YW. top_fn(x) gives the ground height along the section.
    mats: one material per layer, in LAYERS order."""
    cols = level_columns()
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
        Fd = _layer_fields(k, X, Z, U, T, detw, rng)
        r0 = 0 if k == 0 else 1  # the contact row was already built by the layer above (shared vertices)
        nr, nc = len(us) - r0, len(wx)
        rows_V.append(np.stack([X[r0:], YW - Fd["relief"][r0:], Z[r0:]], -1).reshape(-1, 3))
        Ak = {kk: Fd[kk][r0:].ravel() for kk in keys}
        Ak["_detw"] = np.repeat(detw[None, :], nr, 0).ravel()
        Ak["_sp"] = Fd["_sp"][r0:].ravel()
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
    A = {kk: np.concatenate([a[kk] for a in rows_A]) for kk in keys + ("_detw", "_sp")}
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
    pc = E.ramp(N, L, a.outputs["Fac"], [(0.0, (0.17, 0.16, 0.15)), (0.16, (0.17, 0.16, 0.15)), (0.17, (0.50, 0.24, 0.14)),
                                         (0.33, (0.58, 0.30, 0.18)), (0.34, (0.84, 0.81, 0.75)), (0.52, (0.88, 0.85, 0.80)),
                                         (0.53, (0.52, 0.50, 0.47)), (0.7, (0.60, 0.58, 0.54)), (0.71, (0.74, 0.60, 0.44)), (1.0, (0.66, 0.50, 0.36))])
    pc.color_ramp.interpolation = "CONSTANT"
    co = E.coord(N, L, "Object")
    nz = E.noise(N, L, co, 3.0, 4, 0.6)
    vm = N.new("ShaderNodeMix"); vm.data_type = "RGBA"; vm.blend_type = "MULTIPLY"; vm.inputs["Factor"].default_value = 1.0
    L.new(pc.outputs[0], vm.inputs["A"])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.78; mr.inputs["To Max"].default_value = 1.12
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
    L.new(E.bump(N, L, nz.outputs["Fac"], 0.25, 0.004), b.inputs["Normal"])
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
    mott = E.noise(N, L, co, 0.7, 5, 0.6)
    g = mr(op("MULTIPLY_ADD", u, 0.5, mott.outputs["Fac"]), 0.35, 1.3)
    col = mix(g, tuple(c_lo), tuple(c_hi))
    # per-bed tint (sets / thin beds differ slightly in colour)
    wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; L.new(op("FLOOR", bp), wn.inputs["W"])
    col = mix(1.0, col, scalar_col(mr(wn.outputs["Value"], 0, 1, 0.86, 1.1)), "MULTIPLY")
    bump_h = None
    if kind == "sandstone":
        # cross-bedding: in each set the foresets curve down to meet the set base tangentially and are cut off at the
        # top by the next set; dip direction and foreset length change from set to set
        sid = op("FLOOR", bp); sfr = op("FRACT", bp)
        w2 = N.new("ShaderNodeTexWhiteNoise"); w2.noise_dimensions = "1D"; L.new(op("ADD", sid, 3.7), w2.inputs["W"])
        dirn = op("SIGN", op("SUBTRACT", wn.outputs["Value"], 0.5))  # foreset dip direction
        W = mr(w2.outputs["Value"], 0, 1, 1.8, 4.2)
        wrp = E.noise(N, L, co, 0.8, 2, 0.5)
        lam = op("SUBTRACT", op("MULTIPLY", sep.outputs["X"], dirn), op("MULTIPLY", W, op("SQRT", sfr)))
        lam = op("MULTIPLY_ADD", wrp.outputs["Fac"], 0.15, lam)
        lw = N.new("ShaderNodeTexNoise"); lw.noise_dimensions = "1D"; lw.inputs["Scale"].default_value = 9.0
        lw.inputs["Detail"].default_value = 4.0; lw.inputs["Roughness"].default_value = 0.62
        L.new(op("ADD", lam, op("MULTIPLY", sid, 17.3)), lw.inputs["W"])
        bundle = E.noise(N, L, co, 0.9, 2, 0.5)  # laminae fade in and out in bundles
        lam_c = mr(lw.outputs["Fac"], 0.3, 0.7, 0.8, 1.08)
        fe = E.noise(N, L, co, 0.35, 4, 0.6)  # iron staining
        col = mix(mr(fe.outputs["Fac"], 0.56, 0.7, 0, 0.55), col, (0.55, 0.25, 0.12))
        col = mix(mr(bundle.outputs["Fac"], 0.3, 0.6, 0.45, 1.0), col, scalar_col(lam_c), "MULTIPLY")
        col = mix(1.0, col, scalar_col(mr(sfr, 0.0, 1.0, 0.86, 1.06)), "MULTIPLY")  # each set fines upward
        bump_h = lw.outputs["Fac"]
    elif kind == "lime":
        nod = attr("nodule")
        col = mix(mr(nod, 0.25, 0.7, 0, 0.8), col, (0.91, 0.88, 0.80))
        rim = op("MULTIPLY", mr(nod, 0.02, 0.2), mr(nod, 0.2, 0.42, 1, 0))  # dark seam around each nodule
        col = mix(op("MULTIPLY", rim, 0.55), col, (0.32, 0.29, 0.25))
        sty = N.new("ShaderNodeTexWave"); sty.wave_type = "BANDS"; sty.bands_direction = "Z"; sty.inputs["Scale"].default_value = 0.9
        sty.inputs["Distortion"].default_value = 10.0; sty.inputs["Detail"].default_value = 5; sty.inputs["Detail Scale"].default_value = 3.5
        L.new(co, sty.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(sty.outputs["Fac"], 0.0, 0.03, 0.78, 1.0)), "MULTIPLY")  # faint wavy stylolites
        an = N.new("ShaderNodeMapping"); an.inputs["Scale"].default_value = (0.55, 1.0, 1.7); L.new(co, an.inputs[0])
        wv = E.noise(N, L, co, 1.4, 3, 0.55)
        wvv = N.new("ShaderNodeVectorMath"); wvv.operation = "MULTIPLY_ADD"; wvv.inputs[1].default_value = (0.3, 0.3, 0.3)
        L.new(wv.outputs["Color"], wvv.inputs[0]); L.new(an.outputs[0], wvv.inputs[2])
        sv = N.new("ShaderNodeTexVoronoi"); sv.feature = "DISTANCE_TO_EDGE"; sv.inputs["Scale"].default_value = 2.6
        L.new(wvv.outputs[0], sv.inputs["Vector"])
        sfade = E.noise(N, L, co, 0.5, 2, 0.5)
        seam = op("MULTIPLY", mr(sv.outputs["Distance"], 0.0, 0.07, 1.0, 0.0), mr(sfade.outputs["Fac"], 0.35, 0.6, 0.2, 1.0))  # clay seams
        col = mix(op("MULTIPLY", seam, 0.6), col, (0.42, 0.39, 0.34))
        fos = N.new("ShaderNodeTexVoronoi"); fos.inputs["Scale"].default_value = 14.0; L.new(co, fos.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(fos.outputs["Distance"], 0.0, 0.08, 0.82, 1.0)), "MULTIPLY")  # shell-fragment speckle
        bump_h = op("ADD", nod, op("MULTIPLY", sv.outputs["Distance"], 1.6))
    elif kind in ("mud", "shale", "deep"):
        lw = N.new("ShaderNodeTexWave"); lw.wave_type = "BANDS"; lw.bands_direction = "Z"; lw.inputs["Scale"].default_value = 5.0
        lw.inputs["Distortion"].default_value = 1.4; lw.inputs["Detail"].default_value = 3; L.new(co, lw.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(lw.outputs["Fac"], 0.2, 0.9, 0.9, 1.04)), "MULTIPLY")
        an = N.new("ShaderNodeMapping"); an.inputs["Scale"].default_value = (1.0, 1.0, 1.4); L.new(co, an.inputs[0])
        pv = N.new("ShaderNodeTexVoronoi"); pv.feature = "DISTANCE_TO_EDGE"; pv.inputs["Scale"].default_value = 3.2 if kind == "mud" else 4.5
        L.new(an.outputs[0], pv.inputs["Vector"])
        ped = mr(pv.outputs["Distance"], 0.0, 0.03, 1.0, 0.0)  # blocky weathering cracks
        col = mix(op("MULTIPLY", ped, 0.55), col, (0.16, 0.12, 0.11))
        if kind == "mud":  # pale mottles (bioturbation / soil-like)
            mo = E.noise(N, L, co, 1.1, 4, 0.6)
            col = mix(mr(mo.outputs["Fac"], 0.52, 0.72, 0, 0.45), col, (0.42, 0.43, 0.37))  # green-grey mottles
        bump_h = op("ADD", op("MULTIPLY", lw.outputs["Fac"], 0.4), op("MULTIPLY", pv.outputs["Distance"], 2.0))
    elif kind == "gravel":
        pb, pid = attr("pebble"), attr("pebble_id")
        pc = E.ramp(N, L, pid, [(0.0, (0.20, 0.18, 0.17)), (0.17, (0.20, 0.18, 0.17)), (0.18, (0.55, 0.29, 0.17)),
                                (0.36, (0.55, 0.29, 0.17)), (0.37, (0.86, 0.83, 0.77)), (0.55, (0.86, 0.83, 0.77)),
                                (0.56, (0.47, 0.45, 0.43)), (0.74, (0.47, 0.45, 0.43)), (0.75, (0.72, 0.58, 0.42)), (1.0, (0.66, 0.52, 0.38))])
        pc.color_ramp.interpolation = "CONSTANT"
        pv = E.noise(N, L, co, 18.0, 3, 0.5)
        pcol = mix(1.0, pc.outputs[0], scalar_col(mr(pv.outputs["Fac"], 0.3, 0.7, 0.85, 1.1)), "MULTIPLY")
        col = mix(mr(pb, 0.08, 0.3), col, pcol)
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 45; L.new(co, vo.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(vo.outputs["Distance"], 0.0, 0.3, 0.72, 1.0)), "MULTIPLY")  # grit
        g2 = N.new("ShaderNodeTexVoronoi"); g2.inputs["Scale"].default_value = 70; g2.inputs["Randomness"].default_value = 0.9
        L.new(co, g2.inputs["Vector"])
        gsep = N.new("ShaderNodeSeparateColor"); L.new(g2.outputs["Color"], gsep.inputs[0])
        gsz = mr(gsep.outputs["Green"], 0.0, 1.0, 0.12, 0.34)  # grain size varies cell to cell
        gm = op("MULTIPLY", op("LESS_THAN", g2.outputs["Distance"], gsz), mr(gsep.outputs["Blue"], 0.45, 0.5))  # ~half the cells hold a grain
        gc = E.ramp(N, L, gsep.outputs["Red"], [(0.0, (0.2, 0.18, 0.17)), (0.3, (0.55, 0.3, 0.18)), (0.31, (0.86, 0.82, 0.76)),
                                                (0.65, (0.82, 0.79, 0.72)), (0.66, (0.5, 0.48, 0.45)), (1.0, (0.6, 0.5, 0.38))])
        col = mix(op("MULTIPLY", gm, 0.85), col, gc.outputs[0])  # fine gravel grains
        bump_h = op("ADD", op("MULTIPLY", gm, 0.6), op("MULTIPLY", vo.outputs["Distance"], 0.3))
    else:  # loose sand: faint wind lamination, a few grains
        lw = N.new("ShaderNodeTexWave"); lw.wave_type = "BANDS"; lw.bands_direction = "Z"; lw.inputs["Scale"].default_value = 2.2
        lw.inputs["Distortion"].default_value = 5.0; lw.inputs["Detail"].default_value = 3; lw.inputs["Detail Scale"].default_value = 0.8
        L.new(co, lw.inputs["Vector"])
        col = mix(1.0, col, scalar_col(mr(lw.outputs["Fac"], 0.1, 0.9, 0.93, 1.04)), "MULTIPLY")
        hm = E.noise(N, L, co, 1.5, 2, 0.5)  # occasional darker heavy-mineral laminae
        col = mix(op("MULTIPLY", mr(lw.outputs["Fac"], 0.0, 0.06, 1, 0), mr(hm.outputs["Fac"], 0.55, 0.65)), col, (0.42, 0.30, 0.22))
        pb, pid = attr("pebble"), attr("pebble_id")
        col = mix(mr(pb, 0.08, 0.3, 0, 0.9), col, (0.45, 0.38, 0.32))
        bump_h = pb
    # fractures, partings, contact lines, dust on proud surfaces
    col = mix(1.0, col, scalar_col(mr(attr("crack"), 0.05, 0.75, 1.0, 0.22)), "MULTIPLY")
    pfade = E.noise(N, L, co, 0.12, 2, 0.5)  # partings come and go along the face
    col = mix(mr(pfade.outputs["Fac"], 0.35, 0.6, 0.25, 1.0), col, scalar_col(mr(attr("parting"), 0.15, 0.95, 1.0, 0.74)), "MULTIPLY")
    col = mix(1.0, col, scalar_col(mr(u, 0.0, 0.015, 0.5, 1.0)), "MULTIPLY")
    gn = N.new("ShaderNodeNewGeometry"); ns = N.new("ShaderNodeSeparateXYZ"); L.new(gn.outputs["Normal"], ns.inputs[0])
    dn = E.noise(N, L, co, 1.0, 2, 0.5)
    dust = op("MULTIPLY", mr(ns.outputs["Z"], 0.35, 0.75, smooth=True), mr(dn.outputs["Fac"], 0.35, 0.6, 0.3, 0.75))
    col = mix(dust, col, (0.82, 0.62, 0.42))  # wind-blown sand settled on ledges
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 8; ao.only_local = True; ao.inputs["Distance"].default_value = 0.3
    col = mix(1.0, col, scalar_col(mr(ao.outputs["AO"], 0.2, 1.0, 0.4, 1.0)), "MULTIPLY")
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
    b = E.principled(N, None, 0.88, 0.0, 0.35)
    L.new(col, b.inputs["Base Color"])
    if kind == "gravel":
        L.new(mr(attr("pebble"), 0.1, 0.4, 0.86, 0.5), b.inputs["Roughness"])
    gr = N.new("ShaderNodeTexVoronoi"); gr.inputs["Scale"].default_value = 90.0; L.new(co, gr.inputs["Vector"])
    nrm = E.bump(N, L, gr.outputs["Distance"], 0.2, 0.003)
    nrm = E.bump(N, L, mott.outputs["Fac"], 0.3, 0.04, normal=nrm)
    if bump_h is not None:
        nrm = E.bump(N, L, bump_h, 0.35, 0.01, normal=nrm)
    L.new(nrm, b.inputs["Normal"])
    # emission: the travelling band, the afterglow on passed beds, contact flares as the band crosses
    bn = E.noise(N, L, co, 6.0, 2, 0.5)
    dzb = op("ADD", dz, op("MULTIPLY", op("SUBTRACT", bn.outputs["Fac"], 0.5), 0.12))
    band = op("EXPONENT", op("MULTIPLY", op("POWER", op("DIVIDE", dzb, 0.22), 2.0), -1.0))
    band = op("MULTIPLY", band, mr(attr("relief"), -0.3, 0.3, 0.55, 1.4))  # proud rock catches more of the light
    contact = mr(u, 0.0, 0.03, 1.0, 0.0)
    flare = op("MULTIPLY", contact, op("EXPONENT", op("MULTIPLY", op("POWER", op("DIVIDE", dz, 1.6), 2.0), -1.0)))
    e_amt = op("ADD", op("MULTIPLY", band, 2.4), op("ADD", op("MULTIPLY", rev, 0.08), op("MULTIPLY", flare, 1.3)))
    e_amt = op("ADD", e_amt, op("MULTIPLY", op("MULTIPLY", contact, rev), 0.12))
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
