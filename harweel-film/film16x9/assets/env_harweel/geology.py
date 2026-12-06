"""Revision 3 section-cut geology: a sculpted 3D cut face for the Scene 01 -> underground transition.

ILLUSTRATIVE AND NOT TO SCALE. Generic near-surface desert layers (wind-blown sand, a gravelly calcrete crust,
cross-bedded sandstone, mudstone, nodular limestone, sandstone, shale) are used only to make the cutaway read as real
rock. They are not the Harweel stratigraphy: the source gives only "oil trapped in rock between salt layers, 3-5 km
deep", which is shown later (Scene 03, Asset A). No reservoir, oil, salt, wells or depths are shown here.

The face is one structured mesh: every layer is its own block of rows, so bed contacts are exact and crisp. Relief
(displacement towards the viewer, -Y) is continuous across contacts (no see-through gaps) and combines:
  differential erosion (hard beds stand proud, soft beds are recessed), multi-scale roughness, bed partings,
  fractures and joints (grooves), limestone nodules, pebbles in the gravel crust.
Per-vertex attributes drive the shading: crack, nodule, pebble, pebble_id, parting, layer_u, relief.
"""
import math
import numpy as np
import bpy

# name, depth top, depth bottom (m below the surface), light colour, dark colour, hardness (protrusion, m), rows, kind
LAYERS = [
    ("L01_SurfaceSand", 0.0, 1.4, (0.80, 0.56, 0.34), (0.60, 0.39, 0.22), -0.04, 16, "sand"),
    ("L02_GravelCrust", 1.4, 3.3, (0.84, 0.76, 0.62), (0.62, 0.53, 0.40), 0.16, 22, "gravel"),
    ("L03_Sandstone", 3.3, 9.5, (0.80, 0.50, 0.28), (0.58, 0.31, 0.17), 0.06, 64, "sandstone"),
    ("L04_Mudstone", 9.5, 14.8, (0.52, 0.38, 0.31), (0.36, 0.25, 0.20), -0.16, 36, "mud"),
    ("L05_Limestone", 14.8, 25.5, (0.82, 0.79, 0.70), (0.62, 0.58, 0.50), 0.2, 96, "lime"),
    ("L06_Sandstone", 25.5, 37.0, (0.72, 0.42, 0.25), (0.50, 0.27, 0.15), 0.07, 52, "sandstone"),
    ("L07_Shale", 37.0, 49.0, (0.37, 0.36, 0.38), (0.22, 0.21, 0.24), -0.12, 36, "shale"),
    ("L08_Deeper", 49.0, 600.0, (0.29, 0.26, 0.28), (0.15, 0.14, 0.16), 0.0, 34, "deep"),
]
LIP = 0.02          # the lip (ground edge) stands 2 cm proud of the cut plane
DET = (-330.0, -50.0)   # x range with full sculpted detail (the transition is framed around x = -187)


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
    out, amp, tot = np.zeros_like(x, dtype=np.float64), 1.0, 0.0
    for o in range(octaves):
        out += amp * (vnoise(x * aniso, z, scale * 2 ** o, seed + 17 * o) * 2 - 1)
        tot += amp; amp *= gain
    return out / tot


# ------------------------------------------------------------------------------------------------ geometry
def columns():
    return np.unique(np.concatenate([
        np.arange(-6000, -900, 60.0), np.arange(-900, DET[0], 4.0),
        np.arange(DET[0], -232, 0.25), np.arange(-232, -145, 0.1), np.arange(-145, DET[1], 0.25),
        np.arange(DET[1], 900, 4.0), np.arange(900, 6001, 60.0)]))


def boundaries(wx, top):
    """Depth of each contact below the local surface: gently undulating, thickening and thinning along the section."""
    out = [top.copy()]
    for k, L in enumerate(LAYERS):
        d = L[2]
        if d >= 600:
            out.append(top - 600.0)
            continue
        a = 0.22 + 0.05 * d
        wav = a * np.sin(wx / (61 + 13 * k) + k * 1.7) + 0.4 * a * np.sin(wx / (19 + 3 * k) + 2.1 * k)
        wav += 0.18 * a * fbm(wx, np.full_like(wx, d), 0.08, 3, 400 + k)
        out.append(top - d + wav)
    for k in range(1, len(out)):  # keep every bed at least 0.5 m thick
        out[k] = np.minimum(out[k], out[k - 1] - 0.5)
    return out


def build(C_GEO, YW, top_fn, mats, rng):
    """Build the sculpted face on the plane y = YW. top_fn(x) gives the ground height along the section.
    mats: dict kind-index -> material (one per layer, in LAYERS order)."""
    wx = columns()
    nc = len(wx)
    top = top_fn(wx)
    B = boundaries(wx, top)
    det = (wx > DET[0]) & (wx < DET[1])
    detw = np.clip(np.minimum(wx - DET[0], DET[1] - wx) / 12.0, 0, 1)  # relief fades out at the ends of the detail range

    V_all, F_all, M_all, attrs = [], [], [], {k: [] for k in ("crack", "nodule", "pebble", "pebble_id", "parting", "layer_u", "relief")}
    voff = 0
    hard = [L[5] for L in LAYERS]
    for k, (name, d0, d1, chi, clo, h, nrow, kind) in enumerate(LAYERS):
        zt, zb = B[k], B[k + 1]
        if kind == "deep":  # fine rows in the first ~12 m, then geometric spacing to the bottom
            fr = np.concatenate([np.linspace(0, 1, 25)[:-1] * (12.0 / (zt - zb).mean()), np.geomspace(12.0, (zt - zb).mean(), 11) / (zt - zb).mean()])
            us = 1 - np.clip(fr, 0, 1)
        else:
            us = np.linspace(1, 0, nrow + 1)  # u = 1 at the top of the bed, 0 at the bottom
        U = np.repeat(us[:, None], nc, 1)
        X = np.repeat(wx[None, :], len(us), 0)
        Z = zb[None, :] + (zt - zb)[None, :] * U
        T = (zt - zb)[None, :] * np.ones_like(U)
        # --- differential erosion with continuous contacts
        h_up = LIP if k == 0 else hard[k - 1]
        h_dn = hard[k + 1] if k + 1 < len(hard) else hard[k]
        dt, db = (1 - U) * T, U * T
        wt = np.clip(1 - dt / 0.35, 0, 1) ** 2
        wb = np.clip(1 - db / 0.35, 0, 1) ** 2
        soft = h < 0
        interior = h * (np.sin(np.pi * U) ** 0.35 if soft else 1.0)
        base = interior * (1 - wt - wb).clip(0, 1) + wt * (h + h_up) / 2 + wb * (h + h_dn) / 2
        # --- roughness: amplitude depends on the rock; shared (continuous) value at the contacts
        amp_k = {"sand": 0.025, "gravel": 0.045, "sandstone": 0.04, "mud": 0.03, "lime": 0.05, "shale": 0.03, "deep": 0.035}[kind]
        rough = fbm(X, Z, 0.9, 5, 11) * amp_k + fbm(X, Z, 4.0, 3, 23) * amp_k * 0.35
        if kind in ("mud", "shale"):  # fissile: horizontal flaky ridges
            rough += 0.02 * fbm(X, Z, 3.0, 3, 31, aniso=0.15)
        if kind == "sandstone":  # weathered set boundaries (horizontal partings every ~0.8 m)
            pp = (Z + 0.25 * fbm(X, Z, 0.15, 2, 37)) / 0.8
            part = np.exp(-((pp - np.round(pp)) / 0.05) ** 2) * (U > 0.04) * (U < 0.96)
        elif kind == "lime":  # thin beds every ~0.5 m
            pp = (Z + 0.12 * fbm(X, Z, 0.2, 2, 41)) / 0.52
            part = np.exp(-((pp - np.round(pp)) / 0.045) ** 2) * (U > 0.03) * (U < 0.97)
        else:
            part = np.zeros_like(U)
        relief = base + rough - 0.05 * part
        crack = np.zeros_like(U); nod = np.zeros_like(U); peb = np.zeros_like(U); pid = np.zeros_like(U)
        # --- detail features (only inside the sculpted range)
        ci = np.nonzero(det)[0]
        x_lo, x_hi = wx[ci[0]], wx[ci[-1]]
        if kind == "gravel":
            npb = int((x_hi - x_lo) * 1.9 * 14)
            px = rng.uniform(x_lo, x_hi, npb); pu = rng.uniform(0.08, 0.92, npb)
            pr = rng.uniform(0.035, 0.11, npb) * np.where(rng.random(npb) < 0.08, 1.8, 1.0)
            for x, u, r in zip(px, pu, pr):
                j0, j1 = np.searchsorted(wx, x - r * 1.6), np.searchsorted(wx, x + r * 1.6)
                if j1 <= j0:
                    continue
                zc = zb[j0:j1] + (zt - zb)[j0:j1] * u
                dx = (X[:, j0:j1] - x) / r; dz = (Z[:, j0:j1] - zc[None, :]) / (r * 0.75)
                q = np.clip(1 - dx * dx - dz * dz, 0, 1)
                bump = np.sqrt(q) * r * 0.55
                relief[:, j0:j1] = np.maximum(relief[:, j0:j1], relief[:, j0:j1] * (1 - (q > 0)) + (bump + base[:, j0:j1] + 0.01) * (q > 0))
                m = q > 0
                peb[:, j0:j1] = np.maximum(peb[:, j0:j1], q ** 0.3)
                pid[:, j0:j1] = np.where(m, rng.random(), pid[:, j0:j1])
        if kind == "lime":
            nn = int((x_hi - x_lo) * 0.9)
            nx_ = rng.uniform(x_lo, x_hi, nn); nu = rng.uniform(0.06, 0.94, nn)
            rx = rng.uniform(0.25, 0.7, nn); rz = rx * rng.uniform(0.3, 0.5, nn); ht = rng.uniform(0.04, 0.11, nn)
            for x, u, a, c, hh in zip(nx_, nu, rx, rz, ht):
                j0, j1 = np.searchsorted(wx, x - a), np.searchsorted(wx, x + a)
                if j1 <= j0:
                    continue
                zc = zb[j0:j1] + (zt - zb)[j0:j1] * u
                q = np.clip(1 - ((X[:, j0:j1] - x) / a) ** 2 - ((Z[:, j0:j1] - zc[None, :]) / c) ** 2, 0, 1)
                relief[:, j0:j1] += hh * q ** 0.6
                nod[:, j0:j1] = np.maximum(nod[:, j0:j1], q ** 0.4)
        # --- fractures and joints: grooves along near-vertical lines (continuous across contacts: they use x, z only)
        relief_cr = np.zeros_like(U)
        relief += relief_cr
        V = np.stack([X, np.full_like(X, YW) - relief * detw[None, :], Z], -1).reshape(-1, 3)
        nr = len(us)
        idx = np.arange(nr * nc).reshape(nr, nc) + voff
        F = np.stack([idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()], 1)
        V_all.append(V); F_all.append(F); M_all.append(np.full(len(F), k))
        for key, arr in (("crack", crack), ("nodule", nod), ("pebble", peb), ("pebble_id", pid), ("parting", part), ("layer_u", U), ("relief", relief)):
            attrs[key].append(arr.ravel())
        voff += nr * nc
    V = np.concatenate(V_all); F = np.concatenate(F_all); Mi = np.concatenate(M_all)
    A = {k: np.concatenate(v) for k, v in attrs.items()}
    # --- fractures: carve grooves through the whole face (after assembly, so they cross contacts seamlessly)
    _fractures(V, A, B, wx, rng, detw)
    me = bpy.data.meshes.new("GEO_Section_CutFace")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", (np.arange(len(F)) * 4).astype(np.int32))
    me.update()
    me.polygons.foreach_set("material_index", Mi.astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for k, arr in A.items():
        at = me.attributes.new(k, "FLOAT", "POINT"); at.data.foreach_set("value", arr.astype(np.float32))
    for m in mats:
        me.materials.append(m)
    me.validate(clean_customdata=False)
    ob = bpy.data.objects.new("GEO_Section_CutFace", me)
    C_GEO.objects.link(ob)
    return ob, B, wx


def _fractures(V, A, B, wx, rng, detw):
    """Near-vertical fractures (some through several beds) and regular joints in the limestone; carved as grooves."""
    x, y, z = V[:, 0], V[:, 1], V[:, 2]
    det = (x > DET[0] + 2) & (x < DET[1] - 2)
    lines = []
    lo, hi = DET[0] + 4, DET[1] - 4
    for _ in range(int((hi - lo) / 9)):  # long tectonic fractures through sandstone-limestone
        x0 = rng.uniform(lo, hi); z0 = rng.uniform(-6, -16); z1 = z0 - rng.uniform(8, 22)
        lines.append((x0, z0, x0 + rng.uniform(-1.5, 1.5), z1, rng.uniform(0.05, 0.1), rng.uniform(0.03, 0.05)))
    bz_t, bz_b = np.mean(B[4]), np.mean(B[5])  # limestone: regular joints every ~2 m, offset per bed
    for xj in np.arange(lo, hi, 2.1):
        for zz in np.arange(bz_t, bz_b, -2.6):
            if rng.random() < 0.75:
                xs = xj + rng.uniform(-0.6, 0.6)
                lines.append((xs, zz - rng.uniform(0, 0.4), xs + rng.uniform(-0.15, 0.15), zz - rng.uniform(1.4, 2.6), rng.uniform(0.04, 0.07), rng.uniform(0.02, 0.035)))
    for _ in range(int((hi - lo) / 3)):  # short cracks anywhere below the gravel crust
        x0 = rng.uniform(lo, hi); z0 = rng.uniform(-3.5, -45); L = rng.uniform(0.6, 2.5)
        lines.append((x0, z0, x0 + rng.uniform(-0.4, 0.4), z0 - L, rng.uniform(0.02, 0.05), rng.uniform(0.015, 0.03)))
    for (x0, z0, x1, z1, depth, width) in lines:
        m = det & (z < max(z0, z1) + width * 3) & (z > min(z0, z1) - width * 3) & (x > min(x0, x1) - 0.4) & (x < max(x0, x1) + 0.4)
        if not m.any():
            continue
        px, pz = x[m], z[m]
        dx, dz = x1 - x0, z1 - z0; L2 = dx * dx + dz * dz
        t = np.clip(((px - x0) * dx + (pz - z0) * dz) / L2, 0, 1)
        wig = 0.04 * np.sin(pz * 7.0 + x0) + 0.02 * np.sin(pz * 19.0 + z0)  # irregular trace
        d = np.hypot(px - (x0 + t * dx) - wig, pz - (z0 + t * dz))
        taper = np.clip(np.minimum(t, 1 - t) * 6, 0, 1) ** 0.5
        g = np.exp(-(d / width) ** 2) * taper
        V[m, 1] += g * depth          # groove: pushes the surface back (+Y, away from the viewer)
        A["crack"][m] = np.maximum(A["crack"][m], g)


# ------------------------------------------------------------------------------------------------ materials
def mat_rock(E, name, kind, c_hi, c_lo):
    """Per-layer rock shading driven by the mesh attributes; depth fade to navy; the travelling light band
    (scene props sweep_z / sweep_amt) and a progressive reveal: beds above the band are lit, beds below wait."""
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord"); co = tc.outputs["Object"]
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(co, sep.inputs[0])

    def attr(nm):
        a = N.new("ShaderNodeAttribute"); a.attribute_type = "GEOMETRY"; a.attribute_name = nm
        return a.outputs["Fac"]

    def mrange(sock, a, b, c=0.0, d=1.0, smooth=False):
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = a; mr.inputs["From Max"].default_value = b
        mr.inputs["To Min"].default_value = c; mr.inputs["To Max"].default_value = d
        if smooth:
            mr.interpolation_type = "SMOOTHSTEP"
        L.new(sock, mr.inputs["Value"]); return mr.outputs[0]

    def math_(op, a, b=None, clamp=False):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def mixc(fac, a, b, blend="MIX"):
        n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = blend
        for sock, v in (("Factor", fac), ("A", a), ("B", b)):
            if isinstance(v, (int, float)):
                n.inputs[sock].default_value = v
            elif isinstance(v, tuple):
                n.inputs[sock].default_value = v + (1,) if len(v) == 3 else v
            else:
                L.new(v, n.inputs[sock])
        return n.outputs["Result"]

    u = attr("layer_u")
    # base: vertical gradient within the bed (darker towards the base) + mottling
    mott = E.noise(N, L, co, 0.6, 5, 0.6)
    g = math_("MULTIPLY_ADD", u, 0.55, mott.outputs["Fac"])
    g = mrange(g, 0.35, 1.25)
    col = mixc(g, tuple(c_lo), tuple(c_hi))
    bump_h = None
    if kind == "sandstone":
        # cross-bedding: sets ~0.8 m thick, laminae inclined 12-28 degrees, direction alternating between sets
        warp = E.noise(N, L, co, 0.25, 2)
        zw = math_("MULTIPLY_ADD", warp.outputs["Fac"], 0.5, sep.outputs["Z"])
        sid = math_("FLOOR", math_("DIVIDE", zw, 0.8))
        wn = N.new("ShaderNodeTexWhiteNoise"); wn.noise_dimensions = "1D"; L.new(sid, wn.inputs["W"])
        ang = mrange(wn.outputs["Value"], 0, 1, -0.5, 0.5)
        lam = math_("MULTIPLY_ADD", sep.outputs["X"], ang, sep.outputs["Z"])  # z + x*tan(angle)
        lw = N.new("ShaderNodeTexWave"); lw.wave_type = "BANDS"; lw.bands_direction = "Z"; lw.inputs["Scale"].default_value = 1.0
        lw.inputs["Distortion"].default_value = 0.6; lw.inputs["Detail"].default_value = 2
        cv = N.new("ShaderNodeCombineXYZ"); L.new(lam, cv.inputs["Z"]); L.new(sep.outputs["X"], cv.inputs["X"])
        mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1, 1, 7.5); L.new(cv.outputs[0], mp.inputs[0])
        L.new(mp.outputs[0], lw.inputs["Vector"])
        lb = mrange(lw.outputs["Fac"], 0.2, 0.9, 0.82, 1.1)
        col = mixc(1.0, col, lb, "MULTIPLY")
        bump_h = lw.outputs["Fac"]
        # set boundaries: thin darker scour lines
        fr = math_("FRACT", math_("DIVIDE", zw, 0.8))
        sl = mrange(fr, 0.0, 0.035, 0.75, 1.0)
        col = mixc(1.0, col, sl, "MULTIPLY")
    elif kind == "lime":
        nod = attr("nodule")
        col = mixc(math_("MULTIPLY", nod, 0.8), col, (0.90, 0.87, 0.78))
        sty = N.new("ShaderNodeTexWave"); sty.wave_type = "BANDS"; sty.bands_direction = "Z"; sty.inputs["Scale"].default_value = 0.9
        sty.inputs["Distortion"].default_value = 9.0; sty.inputs["Detail"].default_value = 4; sty.inputs["Detail Scale"].default_value = 3
        L.new(co, sty.inputs["Vector"])
        sl = mrange(sty.outputs["Fac"], 0.0, 0.06, 0.55, 1.0)  # thin wavy stylolites
        col = mixc(1.0, col, sl, "MULTIPLY")
        bump_h = nod
    elif kind in ("mud", "shale", "deep"):
        lw = N.new("ShaderNodeTexWave"); lw.wave_type = "BANDS"; lw.bands_direction = "Z"; lw.inputs["Scale"].default_value = 6.0
        lw.inputs["Distortion"].default_value = 1.2; lw.inputs["Detail"].default_value = 3; L.new(co, lw.inputs["Vector"])
        col = mixc(1.0, col, mrange(lw.outputs["Fac"], 0.2, 0.9, 0.86, 1.06), "MULTIPLY")
        bump_h = lw.outputs["Fac"]
    elif kind == "gravel":
        pb, pid = attr("pebble"), attr("pebble_id")
        pc = E.ramp(N, L, pid, [(0.0, (0.34, 0.30, 0.27)), (0.25, (0.55, 0.36, 0.24)), (0.5, (0.72, 0.68, 0.62)),
                                (0.75, (0.45, 0.42, 0.40)), (1.0, (0.62, 0.48, 0.36))])
        col = mixc(mrange(pb, 0.05, 0.3), col, pc.outputs[0])
        vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 26; L.new(co, vo.inputs["Vector"])
        grit = E.ramp(N, L, vo.outputs["Distance"], [(0.0, (0.7, 0.66, 0.6)), (0.25, (1, 1, 1))])
        col = mixc(0.5, col, grit.outputs[0], "MULTIPLY")
        bump_h = pb
    else:  # loose sand: faint lamination
        lw = N.new("ShaderNodeTexWave"); lw.wave_type = "BANDS"; lw.bands_direction = "Z"; lw.inputs["Scale"].default_value = 4.0
        lw.inputs["Distortion"].default_value = 2.0; L.new(co, lw.inputs["Vector"])
        col = mixc(1.0, col, mrange(lw.outputs["Fac"], 0.2, 0.9, 0.92, 1.04), "MULTIPLY")
    # fractures / partings darken; proud surfaces catch a little dust
    crk = attr("crack")
    col = mixc(1.0, col, mrange(crk, 0.05, 0.7, 1.0, 0.25), "MULTIPLY")
    col = mixc(1.0, col, mrange(attr("parting"), 0.1, 0.9, 1.0, 0.7), "MULTIPLY")
    col = mixc(mrange(attr("relief"), 0.05, 0.3, 0.0, 0.18), col, (0.85, 0.70, 0.52))
    # contact line at the base of each bed
    col = mixc(1.0, col, mrange(u, 0.0, 0.012, 0.55, 1.0), "MULTIPLY")
    # crevice occlusion
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.samples = 6; ao.only_local = True; ao.inputs["Distance"].default_value = 0.35
    col = mixc(1.0, col, mrange(ao.outputs["AO"], 0.2, 1.0, 0.45, 1.0), "MULTIPLY")
    # depth: fades to deep navy (the unknown below)
    dk = mrange(sep.outputs["Z"], -6, -46, 0.0, 0.9, smooth=True)
    col = mixc(dk, col, (0.012, 0.018, 0.04))
    # progressive reveal: beds above the travelling band are fully lit, beds below wait in shade
    sz = N.new("ShaderNodeAttribute"); sz.attribute_type = "VIEW_LAYER"; sz.attribute_name = "sweep_z"
    sa = N.new("ShaderNodeAttribute"); sa.attribute_type = "VIEW_LAYER"; sa.attribute_name = "sweep_amt"
    dz = math_("SUBTRACT", sep.outputs["Z"], sz.outputs["Fac"])
    rev = mrange(dz, -0.6, 0.6, 0.0, 1.0, smooth=True)
    rev_on = math_("MULTIPLY", rev, mrange(sa.outputs["Fac"], 0.0, 0.4), clamp=True)
    shade = math_("MULTIPLY_ADD", math_("SUBTRACT", 1.0, mrange(sa.outputs["Fac"], 0.0, 0.4)), 0.0, 0.0)
    lvl = math_("ADD", math_("MULTIPLY", rev_on, 0.45), 0.55)
    lvl = math_("ADD", lvl, math_("MULTIPLY", math_("SUBTRACT", 1.0, mrange(sa.outputs["Fac"], 0.0, 0.4)), 0.45))
    col_lit = mixc(1.0, col, N.new("ShaderNodeCombineColor").outputs[0], "MULTIPLY")
    cc = col_lit.node.inputs["B"].links[0].from_node
    for i in range(3):
        L.new(lvl, cc.inputs[i])
    b = E.principled(N, None, 0.9, 0.0, 0.35)
    L.new(col_lit, b.inputs["Base Color"])
    # bump: fine grain + kind-specific structure
    gr = N.new("ShaderNodeTexVoronoi"); gr.inputs["Scale"].default_value = 60.0 if kind != "gravel" else 30.0; L.new(co, gr.inputs["Vector"])
    nrm = E.bump(N, L, gr.outputs["Distance"], 0.18, 0.004)
    nrm = E.bump(N, L, mott.outputs["Fac"], 0.25, 0.05, normal=nrm)
    if bump_h is not None:
        nrm = E.bump(N, L, bump_h, 0.35, 0.01, normal=nrm)
    L.new(nrm, b.inputs["Normal"])
    # emission: the travelling line (narrow, warm) + a soft afterglow on beds it has passed + glowing contacts
    band = math_("EXPONENT", math_("MULTIPLY", math_("POWER", math_("DIVIDE", dz, 0.45), 2.0), -1.0))
    after = math_("MULTIPLY", rev, 0.06)
    contact = math_("MULTIPLY", mrange(u, 0.0, 0.02, 1.0, 0.0), math_("MULTIPLY", rev, 0.6))
    e_amt = math_("MULTIPLY", math_("ADD", math_("ADD", math_("MULTIPLY", band, 2.2), after), contact), sa.outputs["Fac"])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.72, 0.42, 1)
    L.new(e_amt, em.inputs["Strength"])
    tint = mixc(0.5, col, (1.0, 0.75, 0.45))
    L.new(tint, em.inputs["Color"])
    ad = N.new("ShaderNodeAddShader"); L.new(b.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    # invisible (no shading, no shadow) until the world is cut open
    ac = N.new("ShaderNodeAttribute"); ac.attribute_type = "VIEW_LAYER"; ac.attribute_name = "cut_on"
    hid = N.new("ShaderNodeBsdfTransparent")
    sh = N.new("ShaderNodeMixShader"); L.new(ac.outputs["Fac"], sh.inputs[0]); L.new(hid.outputs[0], sh.inputs[1]); L.new(ad.outputs[0], sh.inputs[2])
    return E.finish(m, sh.outputs[0], cut=False)
