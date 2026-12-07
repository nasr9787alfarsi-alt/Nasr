"""Scene 01 revision 3 transition effects: sand trickling over the cut edge, a dust burst at the cut, and motes
drifting in the section light (revision 3b: veils of sand still pouring at the end, and larger glinting motes, so both
read in the wide final frame).

All three are Geometry Nodes point clouds with analytic motion: every point's position is a closed-form function of
the scene time (release time, outward speed, gravity or drag, slow drift). There is no simulation cache: any frame can be
rendered on its own, in any order, and the point count never changes, so Cycles motion-blurs the grains correctly
(deformation blur between sub-frames). Points that are not yet released have zero radius.
"""
import math
import bpy

FPS = 24.0


class G:
    """Tiny helper for building Geometry Nodes math."""

    def __init__(self, name):
        self.ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
        self.ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        self.ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        self.N, self.L = self.ng.nodes, self.ng.links
        self.gi, self.go = self.N.new("NodeGroupInput"), self.N.new("NodeGroupOutput")
        self.idx = self.N.new("GeometryNodeInputIndex").outputs[0]
        st = self.N.new("GeometryNodeInputSceneTime")
        self.time = self.op("DIVIDE", st.outputs["Frame"], FPS)

    def _set(self, sock, v):
        if isinstance(v, (int, float)):
            sock.default_value = v
        else:
            self.L.new(v, sock)

    def op(self, o, a, b=None, c=None):
        n = self.N.new("ShaderNodeMath"); n.operation = o
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self._set(n.inputs[i], v)
        return n.outputs[0]

    def rnd(self, lo, hi, ident, seed):
        n = self.N.new("FunctionNodeRandomValue"); n.data_type = "FLOAT"
        self._set(n.inputs["Min"], lo); self._set(n.inputs["Max"], hi)
        self._set(n.inputs["ID"], ident); n.inputs["Seed"].default_value = seed
        return n.outputs["Value"]

    def xyz(self, x, y, z):
        n = self.N.new("ShaderNodeCombineXYZ")
        for i, v in enumerate((x, y, z)):
            self._set(n.inputs[i], v)
        return n.outputs[0]

    def points(self, count, pos, radius, mat):
        p = self.N.new("GeometryNodePoints"); p.inputs["Count"].default_value = count
        self.L.new(pos, p.inputs["Position"]); self.L.new(radius, p.inputs["Radius"])
        sm = self.N.new("GeometryNodeSetMaterial"); sm.inputs["Material"].default_value = mat
        self.L.new(p.outputs[0], sm.inputs["Geometry"])
        return sm.outputs[0]

    def out(self, geos):
        j = self.N.new("GeometryNodeJoinGeometry")
        for g in reversed(geos):
            self.L.new(g, j.inputs[0])
        self.L.new(j.outputs[0], self.go.inputs[0])
        return self.ng


def mat_grain(name, color, rough=0.6, sheen=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF") or nt.nodes.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = tuple(color) + (1,)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = sheen
    return m


def sand_trickle(fx, SY, t_cut, x_core=(-197.0, -176.0), x_wide=(-240.0, -140.0), z_top=0.02):
    """Thin streams of sand pour over the lip from the moment of the cut, densest at first, then thinning; single
    grains also crumble from the whole visible lip. Grains fall freely (they pass behind the proud gravel ledge and
    reappear below it, which reads as a small cascade). Single grains are too small to read in the wide shots: there the
    falling sand is carried by sand_ribbons()."""
    g = G("FX_SandTrickle")
    mat = mat_grain("FX_SandGrain", (0.93, 0.74, 0.50), 0.4, 0.5)  # lighter and glossier than the bed behind: grains catch the light
    geos = []
    # (streams, grains per stream, x range, pour duration s, seed, stream half-width m, grain radius range m, front-loading)
    groups = ((16, 1100, *x_core, 2.2, 10, 0.018, (0.0028, 0.0062), 1.7, (0.22, 0.5), mat),
              (14, 600, *x_wide, 2.2, 40, 0.018, (0.0028, 0.0062), 1.7, (0.22, 0.5), mat),
              )
    for gi, (ns, nper, x0, x1, dur, seed, hw, (r0, r1), fl, (v0, v1), gm) in enumerate(groups):
        n = ns * nper
        s = g.op("FLOOR", g.op("DIVIDE", g.idx, nper))            # stream id
        k = g.op("SUBTRACT", g.idx, g.op("MULTIPLY", s, nper))   # grain within the stream
        xs = g.rnd(x0, x1, s, seed)
        delay = g.rnd(0.0, 0.35, s, seed + 1)
        frac = g.op("DIVIDE", g.op("ADD", k, g.rnd(0, 1, g.idx, seed + 2)), nper)
        t0 = g.op("ADD", t_cut + 0.0, g.op("ADD", delay, g.op("MULTIPLY", g.op("POWER", frac, fl), dur)))  # front-loaded pour
        t = g.op("SUBTRACT", g.time, t0)
        tp = g.op("MAXIMUM", t, 0.0)
        vout = g.rnd(v0, v1, g.idx, seed + 3)
        x = g.op("ADD", xs, g.op("ADD", g.rnd(-hw, hw, g.idx, seed + 4), g.op("MULTIPLY", tp, g.rnd(-0.05, 0.05, g.idx, seed + 5))))
        y = g.op("SUBTRACT", SY - 0.012, g.op("MULTIPLY", vout, tp))
        z = g.op("SUBTRACT", z_top, g.op("MULTIPLY", g.op("MULTIPLY", tp, tp), 4.905))
        alive = g.op("GREATER_THAN", t, 0.0)
        r = g.op("MULTIPLY", alive, g.rnd(r0, r1, g.idx, seed + 6))  # stylised: larger than real sand, so streams read
        geos.append(g.points(n, g.xyz(x, y, z), r, gm))
    # single grains crumbling from the lip, all along the visible edge
    n = 5000
    t0 = g.op("ADD", t_cut, g.rnd(0.0, 2.1, g.idx, 70))
    t = g.op("SUBTRACT", g.time, t0); tp = g.op("MAXIMUM", t, 0.0)
    x = g.rnd(x_wide[0], x_wide[1], g.idx, 71)
    y = g.op("SUBTRACT", SY - 0.012, g.op("MULTIPLY", g.rnd(0.05, 0.35, g.idx, 72), tp))
    z = g.op("SUBTRACT", z_top, g.op("MULTIPLY", g.op("MULTIPLY", tp, tp), 4.905))
    r = g.op("MULTIPLY", g.op("GREATER_THAN", t, 0.0), g.rnd(0.0025, 0.0055, g.idx, 73))
    geos.append(g.points(n, g.xyz(x, y, z), r, mat))
    return _object("FX_SandTrickle", g.out(geos), fx, shadow=True)  # each stream throws a thin shadow on the face


def sand_ribbons(fx, SY, t_cut, pours):
    """Revision 3b: falling sand that reads in the wide shots (Frame C, the final frame). Each pour is a thin curved
    ribbon hanging from the lip along the ballistic arc of the grains (outward speed v, so it leans out from the face),
    shaded as streaky sand that scrolls downward, frays at its edges and thins out as it falls. It unrolls from the lip
    after the pour starts (the front falls at g t^2 / 2) and keeps pouring to the end of the scene; it casts a streak of
    shadow on the face. Driven by the scene property fx_time (seconds). pours: [(x, width m, start delay s, v m/s)]."""
    import bmesh
    m = bpy.data.materials.new("FX_SandRibbon"); nt = m.node_tree
    for n in list(nt.nodes):
        if n.bl_idname != "ShaderNodeOutputMaterial":
            nt.nodes.remove(n)
    N, L = nt.nodes, nt.links

    def op(o, a, b=None):
        n = N.new("ShaderNodeMath"); n.operation = o
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                L.new(v, n.inputs[i])
        return n.outputs[0]

    def mr(sock, a, b, c=0.0, d=1.0):
        n = N.new("ShaderNodeMapRange"); n.interpolation_type = "SMOOTHSTEP"
        for k, v in (("From Min", a), ("From Max", b), ("To Min", c), ("To Max", d)):
            n.inputs[k].default_value = v
        L.new(sock, n.inputs["Value"]); return n.outputs[0]
    uv = N.new("ShaderNodeUVMap"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(uv.outputs[0], sp.inputs[0])
    u, depth = sp.outputs["X"], sp.outputs["Y"]                 # u: -0.5..0.5 across, depth: metres below the lip
    at = N.new("ShaderNodeAttribute"); at.attribute_type = "VIEW_LAYER"; at.attribute_name = "fx_time"
    ob_ = N.new("ShaderNodeObjectInfo")
    t0 = N.new("ShaderNodeAttribute"); t0.attribute_type = "OBJECT"; t0.attribute_name = "pour_t0"
    tt = op("MAXIMUM", op("SUBTRACT", at.outputs["Fac"], t0.outputs["Fac"]), 0.0)
    front = op("MULTIPLY", op("MULTIPLY", tt, tt), 4.905)       # how far the first grains have fallen
    arrive = mr(op("SUBTRACT", front, depth), -0.05, 0.4)
    scroll = op("SUBTRACT", depth, op("MULTIPLY", at.outputs["Fac"], 6.0))
    seed = op("MULTIPLY", ob_.outputs["Random"], 100.0)
    vec = N.new("ShaderNodeCombineXYZ"); L.new(op("MULTIPLY", u, 14.0), vec.inputs[0]); L.new(op("MULTIPLY", scroll, 0.55), vec.inputs[1])
    L.new(seed, vec.inputs[2])
    st = N.new("ShaderNodeTexNoise"); st.inputs["Scale"].default_value = 1.0; st.inputs["Detail"].default_value = 3.0
    st.inputs["Roughness"].default_value = 0.6; L.new(vec.outputs[0], st.inputs["Vector"])
    vec2 = N.new("ShaderNodeCombineXYZ"); L.new(op("MULTIPLY", u, 40.0), vec2.inputs[0]); L.new(op("MULTIPLY", scroll, 2.5), vec2.inputs[1])
    L.new(seed, vec2.inputs[2])
    gr = N.new("ShaderNodeTexNoise"); gr.inputs["Scale"].default_value = 1.0; gr.inputs["Detail"].default_value = 2.0
    L.new(vec2.outputs[0], gr.inputs["Vector"])
    dens = op("MULTIPLY", mr(st.outputs["Fac"], 0.3, 0.56), mr(gr.outputs["Fac"], 0.3, 0.6, 0.65, 1.0))   # streaks + grain
    edge = mr(op("ABSOLUTE", u), 0.5, 0.18)                        # frays at both edges
    thin = mr(depth, 0.8, 9.0, 1.0, 0.22)                          # spreads and thins as it falls
    alpha = op("MULTIPLY", op("MULTIPLY", op("MULTIPLY", dens, edge), op("MULTIPLY", thin, arrive)), 1.0)
    b = N.new("ShaderNodeBsdfPrincipled"); b.inputs["Base Color"].default_value = (0.96, 0.66, 0.38, 1)
    b.inputs["Roughness"].default_value = 0.7; b.inputs["Sheen Weight"].default_value = 0.4
    b.inputs["Emission Color"].default_value = (1.0, 0.58, 0.28, 1); b.inputs["Emission Strength"].default_value = 0.35
    tr = N.new("ShaderNodeBsdfTransparent")
    mx = N.new("ShaderNodeMixShader"); L.new(alpha, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(b.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N["Material Output"].inputs[0])
    obs = []
    for i, (x, w, dly, v) in enumerate(pours):
        me = bpy.data.meshes.new(f"FX_SandRibbon_{i}"); bm = bmesh.new()
        rows = []
        for j in range(41):
            dpt = 10.0 * (j / 40.0) ** 1.4
            y = SY - 0.03 - v * math.sqrt(dpt / 4.905)             # the grains' ballistic arc
            hw = 0.5 * w * (1 + 0.12 * dpt)
            rows.append(((x - hw, y, -dpt), (x + hw, y, -dpt), dpt))
        vs = [(bm.verts.new(a), bm.verts.new(c)) for a, c, _ in rows]
        uvl = bm.loops.layers.uv.new("UVMap")
        for j in range(40):
            f = bm.faces.new((vs[j][0], vs[j][1], vs[j + 1][1], vs[j + 1][0]))
            for lp, (uu, dd) in zip(f.loops, ((-0.5, rows[j][2]), (0.5, rows[j][2]), (0.5, rows[j + 1][2]), (-0.5, rows[j + 1][2]))):
                lp[uvl].uv = (uu, dd)
        bm.to_mesh(me); bm.free(); me.materials.append(m)
        o = bpy.data.objects.new(f"FX_SandRibbon_{i}", me); fx.objects.link(o)
        o["pour_t0"] = t_cut + dly
        obs.append(o)
    return obs


def dust(fx, SY, t_cut, x_rng=(-204.0, -168.0)):
    """(1) A soft burst of dust from the upper face at the cut: outward, slowed by drag, rising slightly and spreading.
    (2) Motes drifting slowly in the section light. Both appear with the cut."""
    g = G("FX_Dust")
    mat = mat_grain("FX_DustMote", (0.92, 0.82, 0.66), 0.9, 0.6)
    geos = []
    # (1) burst
    n = 3500
    p0x = g.rnd(x_rng[0], x_rng[1], g.idx, 81); p0z = g.op("SUBTRACT", 0.05, g.op("POWER", g.rnd(0, 1, g.idx, 82), 2.0))
    p0z = g.op("MULTIPLY", p0z, 1.6)
    t = g.op("MAXIMUM", g.op("SUBTRACT", g.time, t_cut + 0.0), 0.0)
    tau = g.rnd(0.35, 1.1, g.idx, 83)
    decay = g.op("SUBTRACT", 1.0, g.op("EXPONENT", g.op("DIVIDE", g.op("MULTIPLY", t, -1.0), tau)))
    reach = g.op("MULTIPLY", tau, g.rnd(0.4, 1.6, g.idx, 84))  # outward speed x drag time
    x = g.op("ADD", p0x, g.op("MULTIPLY", decay, g.op("MULTIPLY", reach, g.rnd(-0.6, 0.6, g.idx, 85))))
    y = g.op("SUBTRACT", SY - 0.03, g.op("MULTIPLY", decay, reach))
    z = g.op("ADD", p0z, g.op("ADD", g.op("MULTIPLY", decay, g.op("MULTIPLY", reach, g.rnd(-0.15, 0.45, g.idx, 86))),
                              g.op("MULTIPLY", t, 0.05)))
    on = g.op("GREATER_THAN", g.time, t_cut - 0.001)
    r = g.op("MULTIPLY", on, g.rnd(0.0005, 0.0016, g.idx, 87))
    geos.append(g.points(n, g.xyz(x, y, z), r, mat))
    # (2) drifting motes
    n = 2600
    t = g.time
    ph = [g.rnd(0, 6.283, g.idx, 90 + i) for i in range(3)]
    x = g.op("ADD", g.rnd(x_rng[0] - 6, x_rng[1] + 6, g.idx, 94), g.op("MULTIPLY", g.op("SINE", g.op("ADD", g.op("MULTIPLY", t, 0.6), ph[0])), 0.08))
    out_ = g.op("MULTIPLY", g.op("POWER", g.rnd(0, 1, g.idx, 95), 1.5), 7.5)  # denser close to the face
    y = g.op("ADD", g.op("SUBTRACT", SY - 0.25, out_), g.op("MULTIPLY", g.op("SINE", g.op("ADD", g.op("MULTIPLY", t, 0.45), ph[1])), 0.05))
    z = g.op("ADD", g.rnd(-10.0, 1.2, g.idx, 96), g.op("ADD", g.op("MULTIPLY", t, 0.025),
                                                      g.op("MULTIPLY", g.op("SINE", g.op("ADD", g.op("MULTIPLY", t, 0.8), ph[2])), 0.05)))
    r = g.op("MULTIPLY", on, g.rnd(0.0006, 0.0019, g.idx, 97))
    geos.append(g.points(n, g.xyz(x, y, z), r, mat))
    # (3) revision 3b: larger motes that catch the light, drifting through the whole opening (they read in the wide
    # final frame as specks of light in front of the layers)
    mg = mat_grain("FX_DustGlint", (1.0, 0.78, 0.52), 0.6, 0.8)
    b_ = mg.node_tree.nodes["Principled BSDF"]
    b_.inputs["Emission Color"].default_value = (1.0, 0.62, 0.30, 1); b_.inputs["Emission Strength"].default_value = 1.4
    n = 2600
    ph = [g.rnd(0, 6.283, g.idx, 120 + i) for i in range(3)]
    x = g.op("ADD", g.rnd(-238.0, -150.0, g.idx, 124), g.op("ADD", g.op("MULTIPLY", t, 0.12),
                                                         g.op("MULTIPLY", g.op("SINE", g.op("ADD", g.op("MULTIPLY", t, 0.5), ph[0])), 0.12)))
    out_ = g.op("MULTIPLY", g.op("POWER", g.rnd(0, 1, g.idx, 125), 1.6), 13.0)
    y = g.op("ADD", g.op("SUBTRACT", SY - 0.4, out_), g.op("MULTIPLY", g.op("SINE", g.op("ADD", g.op("MULTIPLY", t, 0.4), ph[1])), 0.08))
    z = g.op("ADD", g.op("SUBTRACT", 3.0, g.op("MULTIPLY", g.op("POWER", g.rnd(0, 1, g.idx, 126), 1.6), 9.0)), g.op("ADD", g.op("MULTIPLY", t, 0.04),
                                                     g.op("MULTIPLY", g.op("SINE", g.op("ADD", g.op("MULTIPLY", t, 0.7), ph[2])), 0.08)))
    grow = g.op("MINIMUM", 1.0, g.op("MAXIMUM", 0.0, g.op("DIVIDE", g.op("SUBTRACT", g.time, t_cut + 0.3), 0.8)))  # they gather after the cut
    r = g.op("MULTIPLY", grow, g.rnd(0.007, 0.02, g.idx, 127))
    geos.append(g.points(n, g.xyz(x, y, z), r, mg))
    return _object("FX_Dust", g.out(geos), fx)


def _object(name, ng, coll, shadow=False):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    md = ob.modifiers.new("FX", "NODES"); md.node_group = ng
    ob.visible_shadow = shadow
    return ob
