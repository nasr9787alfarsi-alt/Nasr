"""Scene 01 revision 3 transition effects: sand trickling over the cut edge, a dust burst at the cut, and motes
drifting in the section light.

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
    reappear below it, which reads as a small cascade)."""
    g = G("FX_SandTrickle")
    mat = mat_grain("FX_SandGrain", (0.93, 0.74, 0.50), 0.4, 0.5)  # lighter and glossier than the bed behind: grains catch the light
    geos = []
    for gi, (ns, nper, x0, x1, dur, seed) in enumerate(((16, 1100, *x_core, 2.2, 10), (14, 600, *x_wide, 2.2, 40))):
        n = ns * nper
        s = g.op("FLOOR", g.op("DIVIDE", g.idx, nper))            # stream id
        k = g.op("SUBTRACT", g.idx, g.op("MULTIPLY", s, nper))   # grain within the stream
        xs = g.rnd(x0, x1, s, seed)
        delay = g.rnd(0.0, 0.35, s, seed + 1)
        frac = g.op("DIVIDE", g.op("ADD", k, g.rnd(0, 1, g.idx, seed + 2)), nper)
        t0 = g.op("ADD", t_cut + 0.0, g.op("ADD", delay, g.op("MULTIPLY", g.op("POWER", frac, 1.7), dur)))  # front-loaded pour
        t = g.op("SUBTRACT", g.time, t0)
        tp = g.op("MAXIMUM", t, 0.0)
        vout = g.rnd(0.22, 0.5, g.idx, seed + 3)
        x = g.op("ADD", xs, g.op("ADD", g.rnd(-0.018, 0.018, g.idx, seed + 4), g.op("MULTIPLY", tp, g.rnd(-0.05, 0.05, g.idx, seed + 5))))
        y = g.op("SUBTRACT", SY - 0.012, g.op("MULTIPLY", vout, tp))
        z = g.op("SUBTRACT", z_top, g.op("MULTIPLY", g.op("MULTIPLY", tp, tp), 4.905))
        alive = g.op("GREATER_THAN", t, 0.0)
        r = g.op("MULTIPLY", alive, g.rnd(0.0028, 0.0062, g.idx, seed + 6))  # stylised: a little larger than real sand, so streams read
        geos.append(g.points(n, g.xyz(x, y, z), r, mat))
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
    return _object("FX_Dust", g.out(geos), fx)


def _object(name, ng, coll, shadow=False):
    me = bpy.data.meshes.new(name)
    ob = bpy.data.objects.new(name, me); coll.objects.link(ob)
    md = ob.modifiers.new("FX", "NODES"); md.node_group = ng
    ob.visible_shadow = shadow
    return ob
