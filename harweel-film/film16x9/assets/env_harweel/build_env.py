"""ASSET C: Harweel desert oilfield environment (terrain, sky, plant, roads, fence, hero valve manifold, section-cut wall).

Illustrative reconstruction guided by the 4 aerial photos of the Rabab Harweel Integrated Project shown in the source video:
flat orange-beige gravel plain; white steel process modules with air-cooler decks over the pipe racks; silver/white pipe
racks; pale grey/blue-grey clad equipment houses; beige admin buildings; slender flare stack; grey asphalt roads; fences.
It is NOT the actual plant layout.

Usage: python3 build_env.py OUT.blend
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector
import envlib as E
from envlib import MB
import detail as D
import manifold as MF

OUT = os.path.abspath(sys.argv[1])
ASSET_DIR = os.path.dirname(OUT)
rng = np.random.default_rng(1997)
RD = np.random.default_rng(2031)  # revision 3 secondary detail: separate stream, so the main plant layout is unchanged

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
for c in list(bpy.data.collections):
    bpy.data.collections.remove(c)
sc = bpy.context.scene


def coll(name, parent=None):
    c = bpy.data.collections.new(name)
    (parent or sc.collection).children.link(c)
    return c


C_TERR = coll("TERRAIN")
C_FAC = coll("FACILITY")
C_LIGHT = coll("LIGHTING_ENV")
c_proc, c_racks, c_bld, c_tank, c_flare, c_roads, c_man = (coll(n, C_FAC) for n in (
    "FAC_ProcessModules", "FAC_PipeRacks_AirCoolers", "FAC_Buildings", "FAC_Tanks_Columns", "FAC_Flare", "FAC_Roads_Fence_Lighting", "FAC_HeroManifold"))

# ================================================================================================ materials
M = {}
M["steel"] = E.mat_paint("Steel_PaintedWhite", (0.74, 0.75, 0.76), 0.5)
M["galv"] = E.mat_paint("Steel_Galvanised", (0.55, 0.57, 0.58), 0.42, metal=0.85, grime=0.15)
M["yellow"] = E.mat_paint("Steel_SafetyYellow", (0.82, 0.55, 0.04), 0.5)
M["alu"] = E.mat_paint("Pipe_AluminiumCladding", (0.80, 0.81, 0.83), 0.28, metal=1.0, grime=0.12, bump_s=0.02)
M["pipeg"] = E.mat_paint("Pipe_PaintGrey", (0.70, 0.69, 0.66), 0.42, var=0.14, nscale=2.5, bump_s=0.12, coat=0.15, ao=True, wear=0.7, dirt_h=1.2)
M["pipew"] = E.mat_paint("Pipe_PaintWhite", (0.80, 0.80, 0.79), 0.4)
M["pipey"] = E.mat_paint("Pipe_PaintYellowGas", (0.80, 0.62, 0.12), 0.45)
M["vessel"] = E.mat_paint("Vessel_White", (0.83, 0.83, 0.82), 0.35)
M["roof"] = E.mat_paint("Roof_MetalGrey", (0.58, 0.60, 0.62), 0.4, metal=0.6)
M["beige"] = E.mat_paint("Wall_Beige", (0.80, 0.66, 0.45), 0.85, grime=0.2)
M["beige2"] = E.mat_paint("Wall_BeigeTrim", (0.86, 0.72, 0.28), 0.8)
M["concrete"] = E.mat_paint("Concrete", (0.62, 0.60, 0.56), 0.9, grime=0.4)
M["dark"] = E.mat_paint("Steel_DarkGrey", (0.22, 0.23, 0.24), 0.45, metal=0.3, grime=0.3)
M["valve"] = E.mat_paint("Valve_Body_BlueGrey", (0.13, 0.21, 0.32), 0.36, metal=0.1, grime=0.3, coat=0.35, ao=True, wear=1.0, dirt_h=1.2)
M["wheel"] = E.mat_paint("Valve_Handwheel_Red", (0.62, 0.05, 0.03), 0.38, grime=0.15, coat=0.45, ao=True, wear=0.8, dirt_h=1.2)
M["bolt"] = E.mat_paint("Bolts_Zinc", (0.42, 0.43, 0.44), 0.32, metal=1.0, grime=0.2, bump_s=0, ao=True, dirt=0.15, streak=0.0)
M["cont_b"] = E.mat_paint("Container_Blue", (0.18, 0.30, 0.45), 0.6)
M["cont_w"] = E.mat_paint("Container_White", (0.78, 0.78, 0.76), 0.6)
M["shrub"] = E.mat_paint("Shrub_DesertGreen", (0.26, 0.27, 0.16), 0.9, var=0.2, grime=0.0, nscale=3.0, bump_s=0.3)
M["rock"] = E.mat_paint("Rock_Desert", (0.42, 0.31, 0.22), 0.85, var=0.25, grime=0.5, nscale=2.0, bump_s=0.4)


def mat_cladding(name, base, scale=4.0):
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; L.new(sep.outputs["X"], add.inputs[0]); L.new(sep.outputs["Y"], add.inputs[1])
    w = N.new("ShaderNodeTexWave"); w.wave_type = "BANDS"; w.inputs["Scale"].default_value = scale
    comb = N.new("ShaderNodeCombineXYZ"); L.new(add.outputs[0], comb.inputs["X"]); L.new(comb.outputs[0], w.inputs["Vector"])
    n = E.noise(N, L, tc.outputs["Object"], 0.5, 5)
    r = E.ramp(N, L, n.outputs["Fac"], [(0.3, Vector(base) * 0.85), (0.7, Vector(base))])
    b = E.principled(N, None, 0.45, 0.5)
    L.new(r.outputs[0], b.inputs["Base Color"])
    L.new(E.bump(N, L, w.outputs["Fac"], 0.25, 0.02), b.inputs["Normal"])
    return E.finish(m, b.outputs[0])


M["clad"] = mat_cladding("Cladding_LightGrey", (0.70, 0.73, 0.76))
M["clad_b"] = mat_cladding("Cladding_PaleBlue", (0.58, 0.68, 0.78))
M["clad_c"] = mat_cladding("Container_Corrugated_Beige", (0.70, 0.62, 0.48), 6)


def mat_glass(name):
    """Window glass with warm interior light (the plant is staffed around the clock; lights still on at sunrise)."""
    m, N, L = E.new_mat(name)
    b = E.principled(N, (0.04, 0.06, 0.08), 0.08, 0.0, 0.7)
    tc = N.new("ShaderNodeTexCoord")
    n = E.noise(N, L, tc.outputs["Object"], 0.35, 2)
    st = E.ramp(N, L, n.outputs["Fac"], [(0.42, (0.0, 0.0, 0.0)), (0.5, (1.6, 1.6, 1.6)), (0.62, (2.6, 2.6, 2.6))])
    em = N.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.72, 0.42, 1)
    sp = N.new("ShaderNodeSeparateColor"); L.new(st.outputs[0], sp.inputs[0]); L.new(sp.outputs[0], em.inputs["Strength"])
    ad = N.new("ShaderNodeAddShader"); L.new(b.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    return E.finish(m, ad.outputs[0])


M["glass"] = mat_glass("Window_Glass")
M["lamp"] = E.mat_emit("Lamp_SodiumWarm", (1.0, 0.70, 0.40), 30.0)
M["avlight"] = E.mat_emit("Lamp_AviationRed", (1.0, 0.06, 0.03), 60.0)
M["roofred"] = E.mat_paint("Roof_RedBrown", (0.42, 0.12, 0.07), 0.55)
M["sock_o"] = E.mat_paint("Windsock_Orange", (0.95, 0.30, 0.04), 0.7, grime=0.05)
M["sock_w"] = E.mat_paint("Windsock_White", (0.85, 0.84, 0.80), 0.7, grime=0.05)
M["wrap"] = E.mat_paint("Pipe_SoilWrap_Black", (0.035, 0.035, 0.04), 0.55, grime=0.4, bump_s=0.15)


def mat_fans(name):
    """Air-cooler deck seen from above: grid of fan rings with dark fan wells (procedural, cells of 4 m)."""
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.25, 0.25, 0.0); mp.inputs["Location"].default_value = (0.5, 0.5, 0)
    L.new(tc.outputs["Object"], mp.inputs[0])
    fr = N.new("ShaderNodeVectorMath"); fr.operation = "FRACTION"; L.new(mp.outputs[0], fr.inputs[0])
    sub = N.new("ShaderNodeVectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (0.5, 0.5, 0); L.new(fr.outputs[0], sub.inputs[0])
    ln = N.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; L.new(sub.outputs[0], ln.inputs[0])
    r = E.ramp(N, L, ln.outputs["Value"], [(0.0, (0.35, 0.36, 0.37)), (0.07, (0.35, 0.36, 0.37)), (0.075, (0.07, 0.075, 0.08)),
                                           (0.40, (0.09, 0.095, 0.10)), (0.405, (0.62, 0.63, 0.64)), (0.46, (0.62, 0.63, 0.64)), (0.465, (0.48, 0.5, 0.5))])
    b = E.principled(N, None, 0.45, 0.7)
    L.new(r.outputs[0], b.inputs["Base Color"])
    return E.finish(m, b.outputs[0])


M["fans"] = mat_fans("AirCooler_FanDeck")


def mat_grating(name):
    """Galvanised bar grating: bearing bars every 33 mm, cross bars every 100 mm (world XY). The pattern fades to its
    average tone beyond ~14 m from the camera, so it never shimmers in wide shots."""
    m, N, L = E.new_mat(name)
    gp = N.new("ShaderNodeNewGeometry")
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(gp.outputs["Position"], sp.inputs[0])

    def bars(sock, pitch, duty):
        dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = pitch; L.new(sock, dv.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(dv.outputs[0], fr.inputs[0])
        lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = duty; L.new(fr.outputs[0], lt.inputs[0])
        return lt.outputs[0]
    mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"
    L.new(bars(sp.outputs["X"], 0.033, 0.16), mx.inputs[0]); L.new(bars(sp.outputs["Y"], 0.1, 0.06), mx.inputs[1])
    cam = N.new("ShaderNodeCameraData")
    fd = N.new("ShaderNodeMapRange"); fd.inputs["From Min"].default_value = 6.0; fd.inputs["From Max"].default_value = 14.0
    fd.inputs["To Min"].default_value = 1.0; fd.inputs["To Max"].default_value = 0.0; L.new(cam.outputs["View Distance"], fd.inputs["Value"])
    pat = N.new("ShaderNodeMix"); pat.data_type = "FLOAT"; L.new(fd.outputs[0], pat.inputs["Factor"])
    pat.inputs["A"].default_value = 0.3; L.new(mx.outputs[0], pat.inputs["B"])
    col = E.ramp(N, L, pat.outputs["Result"], [(0.0, (0.05, 0.05, 0.05)), (1.0, (0.56, 0.58, 0.59))])
    n = E.noise(N, L, gp.outputs["Position"], 2.0, 3)
    dust = N.new("ShaderNodeMix"); dust.data_type = "RGBA"; dust.blend_type = "MULTIPLY"; dust.inputs["Factor"].default_value = 0.35
    L.new(col.outputs[0], dust.inputs["A"]); L.new(n.outputs["Color"], dust.inputs["B"])
    b = E.principled(N, None, 0.45, 0.8)
    L.new(dust.outputs["Result"], b.inputs["Base Color"])
    L.new(E.bump(N, L, mx.outputs[0], 0.4, 0.004), b.inputs["Normal"])
    return E.finish(m, b.outputs[0])


def mat_track(name):
    """Tyre track on sand: tinted transparency (darkens whatever sand is beneath, so it always matches), chevron tread,
    soft broken edges. No shadow, no haze of its own; cut away with the world in the transition."""
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sp.inputs[0])
    cv = N.new("ShaderNodeMath"); cv.operation = "SUBTRACT"; cv.inputs[1].default_value = 0.5; L.new(sp.outputs["Y"], cv.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(cv.outputs[0], ab.inputs[0])
    ch = N.new("ShaderNodeMath"); ch.operation = "MULTIPLY_ADD"; ch.inputs[1].default_value = 0.035; L.new(ab.outputs[0], ch.inputs[0]); L.new(sp.outputs["X"], ch.inputs[2])
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 0.085; L.new(ch.outputs[0], dv.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(dv.outputs[0], fr.inputs[0])
    tr = N.new("ShaderNodeMapRange"); tr.inputs["From Min"].default_value = 0.35; tr.inputs["From Max"].default_value = 0.5
    tr.inputs["To Min"].default_value = 0.74; tr.inputs["To Max"].default_value = 0.88; L.new(fr.outputs[0], tr.inputs["Value"])
    n = E.noise(N, L, tc.outputs["Object"], 1.6, 4)
    ed = N.new("ShaderNodeMath"); ed.operation = "MULTIPLY_ADD"; ed.inputs[1].default_value = 0.22; L.new(n.outputs["Fac"], ed.inputs[0]); L.new(ab.outputs[0], ed.inputs[2])
    em = N.new("ShaderNodeMapRange"); em.inputs["From Min"].default_value = 0.5; em.inputs["From Max"].default_value = 0.6
    em.inputs["To Min"].default_value = 1.0; em.inputs["To Max"].default_value = 0.0; L.new(ed.outputs[0], em.inputs["Value"])
    nf = N.new("ShaderNodeMapRange"); nf.inputs["From Min"].default_value = 0.3; nf.inputs["From Max"].default_value = 0.6
    nf.inputs["To Min"].default_value = 0.4; nf.inputs["To Max"].default_value = 1.0; L.new(n.outputs["Fac"], nf.inputs["Value"])
    k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; L.new(em.outputs[0], k.inputs[0]); L.new(nf.outputs[0], k.inputs[1])
    tint = N.new("ShaderNodeMix"); tint.data_type = "RGBA"; L.new(k.outputs[0], tint.inputs["Factor"]); tint.inputs["A"].default_value = (1, 1, 1, 1)
    tcol = N.new("ShaderNodeCombineColor"); L.new(tr.outputs[0], tcol.inputs[0]); L.new(tr.outputs[0], tcol.inputs[2])
    tg = N.new("ShaderNodeMath"); tg.operation = "MULTIPLY"; tg.inputs[1].default_value = 0.97; L.new(tr.outputs[0], tg.inputs[0]); L.new(tg.outputs[0], tcol.inputs[1])
    L.new(tcol.outputs[0], tint.inputs["B"])
    tb = N.new("ShaderNodeBsdfTransparent"); L.new(tint.outputs["Result"], tb.inputs["Color"])
    out = N.get("Material Output") or N.new("ShaderNodeOutputMaterial")
    cg = N.new("ShaderNodeGroup"); cg.node_tree = E.cut_group()
    L.new(tb.outputs[0], cg.inputs[0]); L.new(cg.outputs[0], out.inputs["Surface"])
    return m


M["grating"] = mat_grating("Grating_Galvanised")
M["cable"] = E.mat_paint("Cable_BlackRubber", (0.03, 0.03, 0.032), 0.55, grime=0.5, dirt=0.4, streak=0.0, bump_s=0.0)
M["jbox"] = E.mat_paint("JunctionBox_Stainless", (0.62, 0.63, 0.64), 0.3, metal=0.9, grime=0.2, bump_s=0.0)
M["jbox_door"] = E.mat_paint("JunctionBox_Door", (0.70, 0.71, 0.72), 0.22, metal=0.9, grime=0.15, bump_s=0.0)
M["fireproof"] = E.mat_paint("Fireproofing_Concrete", (0.66, 0.64, 0.60), 0.9, var=0.12, grime=0.35, nscale=1.5, bump_s=0.15)
M["track"] = mat_track("Ground_TyreTrack")
M["marker"] = E.mat_paint("Marker_Post_Yellow", (0.85, 0.62, 0.05), 0.5, grime=0.3)


def mat_sand(name):
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    co = tc.outputs["Object"]
    macro = E.noise(N, L, co, 0.0016, 4, 0.6)
    mid = E.noise(N, L, co, 0.035, 6, 0.6)
    gr = N.new("ShaderNodeTexVoronoi"); gr.inputs["Scale"].default_value = 22.0; L.new(co, gr.inputs["Vector"])
    # ripples
    wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 0.9; wv.inputs["Distortion"].default_value = 6
    wv.inputs["Detail"].default_value = 3; L.new(co, wv.inputs["Vector"])
    # plant pad mask (compacted, lighter gravel inside the fenced area)
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(co, sep.inputs[0])

    def edge(axis, half, soft):
        ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sep.outputs[axis], ab.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = half; mr.inputs["From Max"].default_value = half + soft
        mr.inputs["To Min"].default_value = 1; mr.inputs["To Max"].default_value = 0
        L.new(ab.outputs[0], mr.inputs["Value"])
        return mr.outputs[0]
    mx = N.new("ShaderNodeMath"); mx.operation = "MULTIPLY"
    L.new(edge("X", 285, 25), mx.inputs[0]); L.new(edge("Y", 185, 25), mx.inputs[1])
    c1 = E.ramp(N, L, macro.outputs["Fac"], [(0.3, (0.40, 0.25, 0.15)), (0.48, (0.60, 0.40, 0.24)), (0.7, (0.74, 0.54, 0.34))])
    c2 = E.ramp(N, L, mid.outputs["Fac"], [(0.35, (0.72, 0.72, 0.72)), (0.65, (1.08, 1.05, 1.0))])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    L.new(c1.outputs[0], mul.inputs["A"]); L.new(c2.outputs[0], mul.inputs["B"])
    # gravel specks: random pebble colours where voronoi distance small
    pm = E.ramp(N, L, gr.outputs["Distance"], [(0.0, (1, 1, 1)), (0.18, (1, 1, 1)), (0.26, (0, 0, 0))])
    pc = E.ramp(N, L, gr.outputs["Color"], [(0.0, (0.30, 0.20, 0.13)), (0.5, (0.55, 0.40, 0.28)), (1.0, (0.70, 0.62, 0.52))])
    sp = N.new("ShaderNodeMath"); sp.operation = "MULTIPLY"; sp.inputs[1].default_value = 0.55
    s1 = N.new("ShaderNodeSeparateColor"); L.new(pm.outputs[0], s1.inputs[0]); L.new(s1.outputs[0], sp.inputs[0])
    mg = N.new("ShaderNodeMix"); mg.data_type = "RGBA"; L.new(sp.outputs[0], mg.inputs["Factor"])
    L.new(mul.outputs["Result"], mg.inputs["A"]); L.new(pc.outputs[0], mg.inputs["B"])
    pad = N.new("ShaderNodeMix"); pad.data_type = "RGBA"; L.new(mx.outputs[0], pad.inputs["Factor"])
    L.new(mg.outputs["Result"], pad.inputs["A"]); pad.inputs["B"].default_value = (0.70, 0.56, 0.40, 1)
    pad2 = N.new("ShaderNodeMix"); pad2.data_type = "RGBA"; pad2.blend_type = "MULTIPLY"
    L.new(mx.outputs[0], pad2.inputs["Factor"]); L.new(pad.outputs["Result"], pad2.inputs["A"]); L.new(c2.outputs[0], pad2.inputs["B"])
    b = E.principled(N, None, 0.93, 0.0, 0.35)
    L.new(pad2.outputs["Result"], b.inputs["Base Color"])
    # bump: ripples (fade on pad) + gravel
    rip = N.new("ShaderNodeMath"); rip.operation = "MULTIPLY"; L.new(wv.outputs["Fac"], rip.inputs[0])
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1; L.new(mx.outputs[0], inv.inputs[1])
    L.new(inv.outputs[0], rip.inputs[1])
    nb = E.bump(N, L, rip.outputs[0], 0.25, 0.03)
    gb = E.bump(N, L, gr.outputs["Distance"], 0.12, 0.01, normal=nb)
    L.new(gb, b.inputs["Normal"])
    return E.finish(m, b.outputs[0])


M["sand"] = mat_sand("Ground_DesertGravel")


def mat_asphalt(name):
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sep.inputs[0])
    n = E.noise(N, L, tc.outputs["Object"], 0.9, 8)
    base = E.ramp(N, L, n.outputs["Fac"], [(0.3, (0.12, 0.12, 0.125)), (0.7, (0.20, 0.20, 0.20))])
    # V (across) masks
    def band(lo, hi):
        a = N.new("ShaderNodeMath"); a.operation = "GREATER_THAN"; a.inputs[1].default_value = lo; L.new(sep.outputs["Y"], a.inputs[0])
        b = N.new("ShaderNodeMath"); b.operation = "LESS_THAN"; b.inputs[1].default_value = hi; L.new(sep.outputs["Y"], b.inputs[0])
        mm = N.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; L.new(a.outputs[0], mm.inputs[0]); L.new(b.outputs[0], mm.inputs[1])
        return mm.outputs[0]
    # dashed centre line: fract(U/12) < 0.5
    dv = N.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 12; L.new(sep.outputs["X"], dv.inputs[0])
    fr = N.new("ShaderNodeMath"); fr.operation = "FRACT"; L.new(dv.outputs[0], fr.inputs[0])
    lt = N.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.5; L.new(fr.outputs[0], lt.inputs[0])
    cl = N.new("ShaderNodeMath"); cl.operation = "MULTIPLY"; L.new(band(0.49, 0.51), cl.inputs[0]); L.new(lt.outputs[0], cl.inputs[1])
    e1 = N.new("ShaderNodeMath"); e1.operation = "ADD"; L.new(band(0.06, 0.08), e1.inputs[0]); L.new(band(0.92, 0.94), e1.inputs[1])
    lines = N.new("ShaderNodeMath"); lines.operation = "ADD"; lines.use_clamp = True; L.new(cl.outputs[0], lines.inputs[0]); L.new(e1.outputs[0], lines.inputs[1])
    ln = N.new("ShaderNodeMath"); ln.operation = "MULTIPLY"; ln.inputs[1].default_value = 0.85; L.new(lines.outputs[0], ln.inputs[0])
    mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; L.new(ln.outputs[0], mix.inputs["Factor"])
    L.new(base.outputs[0], mix.inputs["A"]); mix.inputs["B"].default_value = (0.80, 0.80, 0.76, 1)
    # sand drift at the edges
    ed = N.new("ShaderNodeMath"); ed.operation = "SUBTRACT"; ed.inputs[1].default_value = 0.5; L.new(sep.outputs["Y"], ed.inputs[0])
    ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(ed.outputs[0], ab.inputs[0])
    dr = N.new("ShaderNodeMapRange"); dr.inputs["From Min"].default_value = 0.40; dr.inputs["From Max"].default_value = 0.5; L.new(ab.outputs[0], dr.inputs["Value"])
    dn = N.new("ShaderNodeMath"); dn.operation = "MULTIPLY"; L.new(dr.outputs[0], dn.inputs[0]); L.new(n.outputs["Fac"], dn.inputs[1])
    dn2 = N.new("ShaderNodeMath"); dn2.operation = "MULTIPLY"; dn2.inputs[1].default_value = 1.8; dn2.use_clamp = True; L.new(dn.outputs[0], dn2.inputs[0])
    mix2 = N.new("ShaderNodeMix"); mix2.data_type = "RGBA"; L.new(dn2.outputs[0], mix2.inputs["Factor"])
    L.new(mix.outputs["Result"], mix2.inputs["A"]); mix2.inputs["B"].default_value = (0.62, 0.45, 0.30, 1)
    b = E.principled(N, None, 0.8, 0.0, 0.4)
    L.new(mix2.outputs["Result"], b.inputs["Base Color"])
    L.new(E.bump(N, L, n.outputs["Fac"], 0.2, 0.01), b.inputs["Normal"])
    return E.finish(m, b.outputs[0])


M["asphalt"] = mat_asphalt("Road_Asphalt")


def mat_flame(name):
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    n = N.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = 0.9; n.inputs["Detail"].default_value = 5
    L.new(tc.outputs["Object"], n.inputs["Vector"])
    n.inputs["W"].default_value = 0.0
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    hz = N.new("ShaderNodeMapRange"); hz.inputs["From Min"].default_value = 0.0; hz.inputs["From Max"].default_value = 9.0
    hz.inputs["To Min"].default_value = 0.0; hz.inputs["To Max"].default_value = 0.65; L.new(sep.outputs["Z"], hz.inputs["Value"])
    a = N.new("ShaderNodeMath"); a.operation = "SUBTRACT"; L.new(n.outputs["Fac"], a.inputs[0]); L.new(hz.outputs[0], a.inputs[1])
    al = N.new("ShaderNodeMapRange"); al.inputs["From Min"].default_value = 0.02; al.inputs["From Max"].default_value = 0.2; L.new(a.outputs[0], al.inputs["Value"])
    col = E.ramp(N, L, a.outputs[0], [(0.0, (1.0, 0.25, 0.03)), (0.25, (1.0, 0.55, 0.12)), (0.45, (1.0, 0.85, 0.55))])
    em = N.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 18.0; L.new(col.outputs[0], em.inputs["Color"])
    tr = N.new("ShaderNodeBsdfTransparent")
    mix = N.new("ShaderNodeMixShader"); L.new(al.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(em.outputs[0], mix.inputs[2])
    return E.finish(m, mix.outputs[0]), n


M["flame"], FLAME_NOISE = mat_flame("Flare_Flame")


def mat_fence(name):
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
    add = N.new("ShaderNodeMath"); add.operation = "ADD"; L.new(sep.outputs["X"], add.inputs[0]); L.new(sep.outputs["Y"], add.inputs[1])
    cmb = N.new("ShaderNodeCombineXYZ"); L.new(add.outputs[0], cmb.inputs["X"]); L.new(sep.outputs["Z"], cmb.inputs["Y"])
    br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 18; br.inputs["Mortar Size"].default_value = 0.012
    L.new(cmb.outputs[0], br.inputs["Vector"])
    g = E.principled(N, (0.55, 0.56, 0.57), 0.4, 0.9)
    tr = N.new("ShaderNodeBsdfTransparent")
    inv = N.new("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1.0; L.new(br.outputs["Fac"], inv.inputs[1])
    mix = N.new("ShaderNodeMixShader"); L.new(inv.outputs[0], mix.inputs[0]); L.new(tr.outputs[0], mix.inputs[1]); L.new(g.outputs[0], mix.inputs[2])
    return E.finish(m, mix.outputs[0])


M["fence"] = mat_fence("Fence_ChainLink")


def mat_gauge(name):
    """Generic pressure-gauge dial: white face, black ticks, red needle. No text or markings."""
    from PIL import Image, ImageDraw
    S = 512
    im = Image.new("RGB", (S, S), (240, 240, 236)); d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse((4, 4, S - 4, S - 4), outline=(20, 20, 20), width=18)
    for i in range(41):
        t = math.radians(225 - 270 * i / 40)
        r0 = 0.36 * S if i % 5 == 0 else 0.40 * S
        d.line((c + r0 * math.cos(t), c - r0 * math.sin(t), c + 0.44 * S * math.cos(t), c - 0.44 * S * math.sin(t)), fill=(15, 15, 15), width=7 if i % 5 == 0 else 3)
    t = math.radians(225 - 270 * 0.42)
    d.line((c - 0.08 * S * math.cos(t), c + 0.08 * S * math.sin(t), c + 0.36 * S * math.cos(t), c - 0.36 * S * math.sin(t)), fill=(190, 20, 15), width=9)
    d.ellipse((c - 18, c - 18, c + 18, c + 18), fill=(25, 25, 25))
    p = os.path.join(ASSET_DIR, "tex_gauge_dial.png"); im.save(p)
    m, N, L = E.new_mat(name)
    tx = N.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(p); tx.image.pack()
    tc = N.new("ShaderNodeTexCoord"); L.new(tc.outputs["UV"], tx.inputs["Vector"])
    b = E.principled(N, None, 0.08, 0.0, 0.8, coat=1.0)
    L.new(tx.outputs["Color"], b.inputs["Base Color"])
    return E.finish(m, b.outputs[0])


M["gauge"] = mat_gauge("Gauge_Dial")

# ================================================================================================ terrain
CX, CY, A, P, NG = -500.0, -800.0, 45000.0, 2.6, 521
u = np.linspace(-1, 1, NG)
XS = CX + np.sign(u) * A * np.abs(u) ** P
YS = CY + np.sign(u) * A * np.abs(u) ** P
X, Y = np.meshgrid(XS, YS)
W_LOW = E.rand_waves(rng, 8, 1.3, 1600, 180, 0.6)
W_HUM = E.rand_waves(rng, 6, 0.45, 140, 45, 0.8)


def height(x, y):
    h = E.sines(x, y, W_LOW) + E.sines(x, y, W_HUM)
    m = np.clip((np.maximum(np.abs(x) - 300, 0) + np.maximum(np.abs(y) - 210, 0)) / 120.0, 0, 1)  # flat plant pad
    m = m * m * (3 - 2 * m)
    return h * m


Z = height(X, Y)
ground = E.grid_mesh("Terrain_DesertPlain", X, Y, Z, C_TERR, M["sand"])


def ground_z(x, y):
    x, y = np.atleast_1d(x).astype(float), np.atleast_1d(y).astype(float)
    fi = np.interp(x, XS, np.arange(NG)); fj = np.interp(y, YS, np.arange(NG))
    i0 = np.clip(fi.astype(int), 0, NG - 2); j0 = np.clip(fj.astype(int), 0, NG - 2)
    tx, ty = fi - i0, fj - j0
    return (Z[j0, i0] * (1 - tx) * (1 - ty) + Z[j0, i0 + 1] * tx * (1 - ty) + Z[j0 + 1, i0] * (1 - tx) * ty + Z[j0 + 1, i0 + 1] * tx * ty)


# high-resolution dune field in the opening-shot foreground (SW of the plant). The base terrain under it is removed.
DX0, DX1, DY0, DY1, DS = -2500.0, -450.0, -3100.0, -850.0, 5.0
dxs = np.arange(DX0, DX1 + DS, DS); dys = np.arange(DY0, DY1 + DS, DS)
DXg, DYg = np.meshgrid(dxs, dys)
acc_pts = np.array([(-3400, -3900), (-2700, -3150), (-2000, -2380), (-1350, -1580), (-800, -900), (-420, -420)], float)


def dist_to_poly(x, y, pts):
    d = np.full(x.shape, 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]))
    return d


def dunes(x, y):
    ang = math.radians(28)  # crest-normal direction (prevailing wind from the SSW)
    s = (x * math.cos(ang) + y * math.sin(ang)) / 210.0 + 0.35 * np.sin((-x * math.sin(ang) + y * math.cos(ang)) / 260.0) \
        + 0.12 * np.sin((-x * math.sin(ang) + y * math.cos(ang)) / 90.0 + 1.3)
    ph = s - np.floor(s)
    prof = np.where(ph < 0.78, (ph / 0.78) ** 1.6, ((1 - ph) / 0.22) ** 0.8)  # gentle windward, steep lee
    amp = 4.5 + 2.0 * np.sin(x / 700.0 + 0.4) * np.cos(y / 900.0)  # low sand drifts on the gravel plain
    edge = np.minimum.reduce([x - DX0, DX1 - x, y - DY0, DY1 - y]) / 260.0
    em = np.clip(edge, 0, 1); em = em * em * (3 - 2 * em)
    rd = np.clip((dist_to_poly(x, y, acc_pts) - 45.0) / 120.0, 0, 1); rd = rd * rd * (3 - 2 * rd)
    return amp * prof * em * rd


DZ = height(DXg, DYg) + dunes(DXg, DYg) + 0.03
E.grid_mesh("Terrain_DuneField", DXg, DYg, DZ, C_TERR, M["sand"])
# remove base-terrain faces fully inside the dune patch (keeps one cell of overlap at the edges)
import bmesh
bm = bmesh.new(); bm.from_mesh(ground.data)
kill = [f for f in bm.faces if all(DX0 + 60 < v.co.x < DX1 - 60 and DY0 + 60 < v.co.y < DY1 - 60 for v in f.verts)]
bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(ground.data); bm.free()
_ground_z_base = ground_z


def ground_z(x, y):
    x, y = np.atleast_1d(x).astype(float), np.atleast_1d(y).astype(float)
    z = _ground_z_base(x, y)
    inside = (x > DX0) & (x < DX1) & (y > DY0) & (y < DY1)
    if inside.any():
        z = z.copy(); z[inside] = height(x[inside], y[inside]) + dunes(x[inside], y[inside])
    return z


# (no far ridges: the photographs of the plant show a flat gravel plain to a hazy, flat horizon)

# ================================================================================================ roads (UV: U metres along, V 0..1 across)


def catmull(pts, step=6.0):
    pts = [Vector(p) for p in pts]
    pts = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        n = max(2, int((p2 - p1).length / step))
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-2])
    return out


def road(name, pts, width, smooth=True):
    pp = catmull(pts) if smooth else [Vector(p) for p in pts]
    if not smooth:  # densify straight polyline
        d = []
        for a, b in zip(pp[:-1], pp[1:]):
            n = max(1, int((b - a).length / 8))
            d += [a + (b - a) * (k / n) for k in range(n)]
        pp = d + [pp[-1]]
    P = np.array([(p.x, p.y) for p in pp])
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    Nn = np.stack([-T[:, 1], T[:, 0]], 1)
    Lft, Rgt = P + Nn * width / 2, P - Nn * width / 2
    Xr = np.stack([Rgt[:, 0], Lft[:, 0]]); Yr = np.stack([Rgt[:, 1], Lft[:, 1]])
    Zr = ground_z(Xr.ravel(), Yr.ravel()).reshape(Xr.shape) + 0.07
    U = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    Uu = np.stack([U, U]); Vv = np.stack([np.zeros_like(U), np.ones_like(U)])
    return E.grid_mesh(name, Xr, Yr, Zr, c_roads, M["asphalt"], uv=(Uu, Vv))


ACCESS = [(-3400, -3900), (-2700, -3150), (-2000, -2380), (-1350, -1580), (-800, -900), (-420, -420), (-200, -205), (-120, -165), (-120, -150)]
road("Road_Access_SW", ACCESS, 9.0)
road("Road_Inner_South", [(-262, -150), (262, -150)], 8, False)
road("Road_Inner_North", [(-262, 158), (262, 158)], 8, False)
road("Road_Inner_West", [(-262, -154), (-262, 162)], 8, False)
road("Road_Inner_East", [(262, -154), (262, 162)], 8, False)
road("Road_Inner_MidS", [(-262, -60), (262, -60)], 7, False)
road("Road_Inner_MidN", [(-262, 60), (262, 60)], 7, False)
road("Road_To_Flare", [(262, 140), (330, 205)], 6, False)

# ================================================================================================ facility builders


def pipe_rack(mb, x0, x1, y, width=8.0, levels=(6.0, 9.0), axis="x", npipe=8, cooler=None):
    """Two-level pipe rack: portal bents every 6 m with fireproofed legs, longitudinal struts, X-bracing every 4th bay,
    pipes on T-shoes (U-bolts on every other bent), a cable tray tier on top, junction boxes and access ladders.
    cooler=(a,b) adds an air-cooler deck with a handrailed walkway."""
    L = abs(x1 - x0); nb = max(2, int(L / 6) + 1)
    def P(s, t, z):  # s along, t across
        return (s, y + t, z) if axis == "x" else (y + t, s, z)
    lo, hi = min(x0, x1), max(x0, x1)
    ss = [lo + (hi - lo) * i / (nb - 1) for i in range(nb)]
    for i, s in enumerate(ss):
        top = levels[-1] + (5.0 if cooler and cooler[0] <= s <= cooler[1] else 0)
        for t in (-width / 2, width / 2):
            mb.beam(P(s, t, 0), P(s, t, top), 0.38, "steel")
            mb.box(P(s, t, 0.15), (0.9, 0.9, 0.3), "concrete")
            px, py, _ = P(s, t, 0)
            D.fireproofing(mb, px, py, min(4.2, levels[0] - 0.4))
        for z in levels:
            mb.beam(P(s, -width / 2, z), P(s, width / 2, z), 0.32, "steel")
        if i % 4 == 1 and i + 1 < nb:  # longitudinal X-bracing in the column planes
            for t in (-width / 2, width / 2):
                mb.beam(P(s, t, 4.4), P(ss[i + 1], t, levels[0]), 0.16, "steel")
                mb.beam(P(ss[i + 1], t, 4.4), P(s, t, levels[0]), 0.16, "steel")
        if RD.random() < 0.22:  # junction box on a leg, conduit up to the tray tier
            t = width / 2 * (1 if RD.random() < 0.5 else -1)
            px, py, _ = P(s, t, 0)
            face = (0, math.copysign(1, t)) if axis == "x" else (math.copysign(1, t), 0)
            D.junction_box(mb, px + face[0] * 0.25, py + face[1] * 0.25, 1.45, face, conduit_to=levels[-1] + 1.0)
    for t in (-width / 2, width / 2):
        mb.beam(P(lo, t, levels[-1]), P(hi, t, levels[-1]), 0.25, "steel")
    radii = [0.45, 0.32, 0.25, 0.4, 0.18, 0.3, 0.22, 0.15, 0.36, 0.2]
    pm = ["alu", "alu", "pipeg", "alu", "pipew", "alu", "pipey", "pipeg", "alu", "pipew"]
    for li, z in enumerate(levels):
        t = -width / 2 + 0.5
        k = 0
        while k < npipe and t < width / 2 - 0.4:
            r = radii[(k + li * 3) % len(radii)]
            t += r
            zc = z + 0.16 + 0.13 + r  # pipe sits on a 0.13 m T-shoe
            mb.cyl(P(lo, t, zc), P(hi, t, zc), r, pm[(k + li * 2) % len(pm)], seg=14, caps=False)
            for i, s in enumerate(ss):
                D.pipe_shoe(mb, s, y + t, z + 0.16, axis, clamp=(i % 2 == 0 and r < 0.36), pr=r)
            t += r + 0.22; k += 1
    # cable tray tier above the top level, on short posts at every bent
    tz = levels[-1] + 1.15
    tt = width / 2 - 0.55
    if not cooler or cooler[1] - cooler[0] < L * 0.9:
        for s in ss:
            mb.beam(P(s, tt, levels[-1] + 0.16), P(s, tt, tz), 0.1, "steel")
            mb.beam(P(s, tt - 0.35, tz - 0.05), P(s, tt + 0.35, tz - 0.05), 0.08, "steel")
        D.tray_run(mb, P(lo, tt, tz), P(hi, tt, tz), w=0.6, ncab=6)
    # access ladders to the first level at both ends
    for s in (lo + 0.6, hi - 0.6):
        if axis == "x":
            D.caged_ladder(mb, (s, y - width / 2 - 0.25, 0.0), levels[0] + 0.16, (0, -1))
        else:
            D.caged_ladder(mb, (y - width / 2 - 0.25, s, 0.0), levels[0] + 0.16, (-1, 0))
    if cooler:
        a, b = cooler
        zt = levels[-1] + 5.0
        mb.box(P((a + b) / 2, 0, zt), (b - a, width + 2, 0.5) if axis == "x" else (width + 2, b - a, 0.5), "galv")
        nf = int((b - a) / 4)
        for i in range(nf):
            for t in (-width / 4 - 0.5, width / 4 + 0.5):
                c = P(a + 2 + 4 * i, t, zt + 0.25)
                mb.cyl(c, (c[0], c[1], c[2] + 0.9), 1.75, "fans", seg=24, caps=True, smooth=True)
                mb.cyl((c[0], c[1], c[2] + 0.9), (c[0], c[1], c[2] + 1.0), 1.8, "galv", seg=24, caps=False)  # fan ring lip
        # walkways with rails along both long edges of the deck, plus header boxes under the deck
        for t in (-width / 2 - 0.5, width / 2 + 0.5):
            mb.box(P((a + b) / 2, t, zt + 0.3), (b - a, 0.9, 0.05) if axis == "x" else (0.9, b - a, 0.05), "grating")
            D.rail_run(mb, P(a, t + math.copysign(0.45, t), 0)[:2], P(b, t + math.copysign(0.45, t), 0)[:2], zt + 0.3)
        for t in (-width / 4 - 0.5, width / 4 + 0.5):
            mb.box(P((a + b) / 2, t, zt - 0.55), (b - a - 1, 0.7, 0.6) if axis == "x" else (0.7, b - a - 1, 0.6), "steel")
        D.caged_ladder(mb, P(a - 0.4, -width / 2 - 0.4, 0.0), zt + 0.3, (-1, 0) if axis == "x" else (0, -1))


def handrail(mb, x0, y0, x1, y1, z, gap=None):
    D.rail_rect(mb, x0, y0, x1, y1, z, gap)


def stair(mb, x, y, h, dirx=1):
    z, flight, k = 0.0, 3.6, 0
    while z < h - 0.5:
        z1 = min(h, z + flight)
        sx = x if k % 2 == 0 else x + 4.5 * dirx
        ex = x + 4.5 * dirx if k % 2 == 0 else x
        yy = y + (0 if k % 2 == 0 else 1.2)
        for t in (0, 1.0):
            mb.beam((sx, yy + t, z), (ex, yy + t, z1), 0.12, "yellow")  # stringers
            mb.cyl((sx, yy + t + (0.06 if t else -0.06), z + 1.0), (ex, yy + t + (0.06 if t else -0.06), z1 + 1.0), 0.024, "yellow", seg=6, caps=False)
            mb.cyl((sx, yy + t + (0.06 if t else -0.06), z + 0.5), (ex, yy + t + (0.06 if t else -0.06), z1 + 0.5), 0.02, "yellow", seg=6, caps=False)
            for f in (0.0, 0.5, 1.0):
                p = (sx + (ex - sx) * f, yy + t + (0.06 if t else -0.06), z + (z1 - z) * f)
                mb.cyl(p, (p[0], p[1], p[2] + 1.0), 0.024, "yellow", seg=6, caps=False)
        n = int((z1 - z) / 0.25)
        for i in range(1, n):
            f = i / n
            mb.box((sx + (ex - sx) * f, yy + 0.5, z + (z1 - z) * f), (0.28, 1.0, 0.04), "grating")
        mb.box((ex, y + 0.6, z1), (1.4, 2.4, 0.08), "grating")
        D.rail_run(mb, (ex + 0.7 * dirx * (1 if k % 2 == 0 else -1), y - 0.6), (ex + 0.7 * dirx * (1 if k % 2 == 0 else -1), y + 1.8), z1)
        z = z1; k += 1


def pump_set(mb, px, py):
    """Horizontal centrifugal pump on a baseplate: volute casing, coupling guard, motor with cooling fins and fan cowl."""
    mb.box((px, py, 0.2), (2.6, 1.1, 0.4), "concrete")
    mb.box((px, py, 0.45), (2.3, 0.8, 0.1), "steel")
    mb.cyl((px - 0.75, py - 0.22, 0.85), (px - 0.75, py + 0.22, 0.85), 0.36, "valve", seg=20)  # volute
    mb.cyl((px - 0.75, py, 1.2), (px - 0.75, py, 1.7), 0.12, "valve", seg=12)  # discharge
    mb.cyl((px - 0.75, py, 1.7), (px - 0.75, py, 1.78), 0.2, "valve", seg=14)
    mb.cyl((px - 1.35, py, 0.85), (px - 1.12, py, 0.85), 0.14, "valve", seg=12)  # suction
    mb.box((px - 0.15, py, 0.82), (0.6, 0.42, 0.42), "yellow")  # coupling guard
    mb.cyl((px + 0.2, py, 0.85), (px + 1.0, py, 0.85), 0.33, "cont_b", seg=20)  # motor
    for k in range(10):
        a = 2 * math.pi * k / 10
        mb.box((px + 0.6, py + 0.34 * math.cos(a), 0.85 + 0.34 * math.sin(a)), (0.75, 0.03, 0.03), "cont_b")
    mb.cyl((px + 1.0, py, 0.85), (px + 1.2, py, 0.85), 0.3, "cont_b", seg=20)
    mb.box((px + 0.55, py + 0.4, 1.05), (0.25, 0.08, 0.3), "dark")  # terminal box


def module(mb, cx, cy, w, d, h, face):
    """Steel process module (stick-built frame) with grating floors, rails, bracing, vessels, drums, pumps, piping,
    plus revision 3 detail: fireproofed legs, caged ladders, junction boxes, cable riser, small-bore lines, lighting.
    face: +1/-1 = side towards the main pipe rack (pipes leave on that side)."""
    nx, ny = max(2, round(w / 6.5)), max(2, round(d / 6.5))
    xs = [cx - w / 2 + w * i / nx for i in range(nx + 1)]
    ys = [cy - d / 2 + d * j / ny for j in range(ny + 1)]
    levels = [lv for lv in (5.0, 10.0, 15.0, 20.0) if lv <= h - 1]
    for x in xs:
        for y in ys:
            mb.beam((x, y, 0), (x, y, h), 0.36, "steel")
            mb.box((x, y, 0.2), (0.8, 0.8, 0.4), "concrete")
            D.fireproofing(mb, x, y, (levels[0] if levels else h) - 0.35)
    for z in levels + [h]:
        for x in xs:
            mb.beam((x, ys[0], z), (x, ys[-1], z), 0.3, "steel")
        for y in ys:
            mb.beam((xs[0], y, z), (xs[-1], y, z), 0.3, "steel")
    for li, z in enumerate(levels):
        # grating floor with an opening
        for i in range(nx):
            for j in range(ny):
                if (i + j + li) % 4 == 3:
                    continue
                mb.box(((xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2, z + 0.17), (xs[i + 1] - xs[i] - 0.05, ys[j + 1] - ys[j] - 0.05, 0.05), "grating")
        handrail(mb, xs[0], ys[0], xs[-1], ys[-1], z + 0.2, gap=(1, (ys[li % ny] + ys[li % ny + 1]) / 2, 1.2))  # opening at the arriving ladder
        # light fittings under the floor (warm, lit at dawn)
        for k in range(2):
            lx, ly = float(RD.uniform(xs[0] + 1, xs[-1] - 1)), float(RD.uniform(ys[0] + 1, ys[-1] - 1))
            mb.box((lx, ly, z - 0.32), (0.6, 0.18, 0.1), "dark")
            mb.box((lx, ly, z - 0.375), (0.52, 0.12, 0.012), "lamp")
    # X bracing on the two end frames, first level
    zb = levels[0] if levels else h
    for x in (xs[0], xs[-1]):
        for j in range(ny):
            mb.beam((x, ys[j], 0.3), (x, ys[j + 1], zb), 0.2, "steel")
            mb.beam((x, ys[j + 1], 0.3), (x, ys[j], zb), 0.2, "steel")
    # caged ladders between levels on the east frame (alternate bays)
    zl = [0.0] + levels
    for k in range(len(zl) - 1):
        yl = ys[k % ny] + (ys[1] - ys[0]) * 0.5
        D.caged_ladder(mb, (xs[-1] + 0.25, yl, zl[k] + (0.2 if k else 0.0)), zl[k + 1] + 0.2, (1, 0))
    # equipment
    nv = int(rng.integers(1, 4))
    for k in range(nv):
        i, j = int(rng.integers(0, nx)), int(rng.integers(0, ny))
        r = float(rng.uniform(0.8, 1.7)); hh = float(rng.uniform(5, h + 6))
        base_z = 0.0 if rng.random() < 0.7 or not levels else levels[0] + 0.2
        vx, vy = (xs[i] + xs[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2
        mb.vessel_v((vx, vy, base_z), r, hh - base_z, "vessel")
        D.vessel_trim(mb, RD, vx, vy, base_z, r, hh - base_z, ladder=(base_z + 0.6 * r + hh - base_z > h + 1.5))
    if levels and rng.random() < 0.8:
        z = levels[0] + 0.2
        r = float(rng.uniform(0.9, 1.4))
        hx, hy, hL = cx + rng.uniform(-w / 5, w / 5), cy + rng.uniform(-d / 6, d / 6), float(rng.uniform(6, min(12, w - 4)))
        mb.vessel_h((hx, hy, z + r + 0.9), r, hL, "vessel", saddle_mat="steel")
        for k in range(3):
            D.nozzle(mb, (hx - hL / 3 + k * hL / 3, hy, z + r + 0.9 + r * 0.95), (0, 0, 1), float(RD.choice([0.1, 0.14, 0.2])), L=0.3)
    for k in range(int(rng.integers(2, 5))):  # pumps on skids at grade
        px, py = cx + rng.uniform(-w / 2 + 2, w / 2 - 2), cy + rng.uniform(-d / 2 + 2, d / 2 - 2)
        pump_set(mb, px, py)
    # piping: risers + runs towards the rack face
    yf = cy + face * d / 2
    for k in range(int(rng.integers(4, 9))):
        px = cx + rng.uniform(-w / 2 + 1, w / 2 - 1)
        r = float(rng.choice([0.1, 0.15, 0.2, 0.28]))
        z = float(rng.choice(levels + [h - 1.0])) - 0.6 if levels else h - 1
        mt = str(rng.choice(["alu", "alu", "pipeg", "pipew", "pipey"]))
        py0 = cy + rng.uniform(-d / 3, d / 3)
        D.bent_pipe(mb, [(px, py0, 0.6), (px, py0, z), (px, yf + face * 1.5, z), (px, yf + face * 1.5, 6.6)], r, mt, (1, 0, 0), bend=r * 2.5, seg=12)
        mb.cyl((px, py0, 0.6), (px, py0, 0.68), r + 0.07, mt, seg=14)  # flange at the nozzle
    # small-bore instrument lines and junction boxes on the columns
    for k in range(int(RD.integers(4, 8))):
        x, y = xs[int(RD.integers(0, nx + 1))], ys[int(RD.integers(0, ny + 1))]
        sd = (math.copysign(1, x - cx), 0) if RD.random() < 0.5 else (0, math.copysign(1, y - cy))
        D.smallbore_run(mb, RD, x, y, 0.4, (levels[0] if levels else h) - 0.5, sd, str(RD.choice(["bolt", "pipew", "galv"])))
    for k in range(int(RD.integers(2, 5))):
        x, y = xs[int(RD.integers(0, nx + 1))], ys[int(RD.integers(0, ny + 1))]
        fdir = (math.copysign(1, x - cx), 0) if abs(x - cx) > abs(y - cy) else (0, math.copysign(1, y - cy))
        D.junction_box(mb, x + fdir[0] * 0.3, y + fdir[1] * 0.3, 1.5, fdir, conduit_to=(levels[0] if levels else h) - 0.3)
    # vertical cable riser on the rack face, joining a tray under the first floor
    if levels:
        rx = cx + float(RD.uniform(-w / 3, w / 3))
        D.tray_run(mb, (rx, yf - face * 0.45, 0.3), (rx, yf - face * 0.45, levels[0] - 0.4), w=0.45, ncab=4, side=(1, 0, 0))
        D.tray_run(mb, (xs[0] + 0.5, yf - face * 0.45, levels[0] - 0.4), (xs[-1] - 0.5, yf - face * 0.45, levels[0] - 0.4), w=0.45, ncab=4)
    stair(mb, xs[0] + 0.6, ys[0] - 2.6, levels[-1] if levels else h)


def gable(mb, cx, cy, w, d, h, clad="clad", pitch=0.2):
    mb.box((cx, cy, 0.25), (w + 1.2, d + 1.2, 0.5), "concrete")
    mb.box((cx, cy, 0.5 + h / 2), (w, d, h), clad)
    rz = h + 0.5
    ridge = rz + d / 2 * pitch
    for sgn in (-1, 1):
        y0, y1 = cy + sgn * (d / 2 + 0.6), cy
        v = [(cx - w / 2 - 0.4, y0, rz - 0.12), (cx + w / 2 + 0.4, y0, rz - 0.12), (cx + w / 2 + 0.4, y1, ridge), (cx - w / 2 - 0.4, y1, ridge)]
        v += [(a, b, c + 0.18) for a, b, c in v]
        f = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
        mb.add(v, f if sgn < 0 else [t[::-1] for t in f], "roof")
        mb.cyl((cx - w / 2 - 0.4, y0 + sgn * 0.1, rz - 0.2), (cx + w / 2 + 0.4, y0 + sgn * 0.1, rz - 0.2), 0.08, "roof", seg=8)  # gutter
    # gable end triangles
    for sx in (-1, 1):
        x = cx + sx * w / 2
        mb.add([(x, cy - d / 2, rz), (x, cy + d / 2, rz), (x, cy, ridge)], [(0, 1, 2) if sx > 0 else (2, 1, 0)], clad)
    mb.box((cx, cy, ridge + 0.4), (w * 0.8, 1.2, 0.7), "roof")  # ridge vent
    for sx in (-0.3, 0.25):  # roller doors with canopy and a lamp + louvres
        dx = cx + sx * w
        mb.box((dx, cy - d / 2 - 0.06, 0.5 + 2.6), (4.5, 0.12, 5.2), "dark")
        for zz in np.arange(0.9, 5.6, 0.35):
            mb.box((dx, cy - d / 2 - 0.13, zz), (4.4, 0.02, 0.05), "roof")  # door slats
        mb.box((dx, cy - d / 2 - 0.9, 6.0), (5.2, 1.8, 0.12), "roof")
        mb.box((dx, cy - d / 2 - 0.2, 5.9), (0.5, 0.25, 0.12), "dark")
        mb.box((dx, cy - d / 2 - 0.2, 5.83), (0.42, 0.18, 0.02), "lamp")
        mb.box((dx + 3.2, cy - d / 2 - 0.08, 0.5 + 1.05), (0.95, 0.1, 2.1), "dark")  # personnel door
    mb.box((cx, cy + d / 2 + 0.06, 0.5 + h * 0.7), (w * 0.6, 0.12, 1.2), "dark")
    for k in range(int(w / 6)):  # louvres
        mb.box((cx - w * 0.3 + 1 + k * 4.5, cy - d / 2 - 0.08, 0.5 + h * 0.78), (1.6, 0.1, 1.0), "galv")
    for sx in (-1, 1):  # downpipes
        for sy in (-1, 1):
            mb.cyl((cx + sx * (w / 2 - 0.3), cy + sy * (d / 2 + 0.35), 0.5), (cx + sx * (w / 2 - 0.3), cy + sy * (d / 2 + 0.35), rz - 0.2), 0.06, "roof", seg=8)
    D.caged_ladder(mb, (cx + w / 2 + 0.25, cy + d * 0.3, 0.5), rz, (1, 0))  # roof access ladder on the gable end
    for k in range(2):
        mb.box((cx - w / 4 + k * w / 2, cy - d / 2 - 0.7, 0.5 + 0.6), (1.2, 0.9, 1.2), "galv")  # condensing units
        mb.cyl((cx - w / 4 + k * w / 2, cy - d / 2 - 0.7, 0.5 + 1.21), (cx - w / 4 + k * w / 2, cy - d / 2 - 0.7, 0.5 + 1.23), 0.4, "dark", seg=16)


def admin(mb, cx, cy, w, d, h):
    mb.box((cx, cy, 0.2), (w + 2, d + 2, 0.4), "concrete")
    mb.box((cx, cy, 0.4 + h / 2), (w, d, h), "beige")
    mb.box((cx, cy, 0.4 + h + 0.4), (w + 0.3, d + 0.3, 0.8), "beige2")
    for fy in (-1, 1):
        for zz in ([1.4] if h < 6 else [1.4, 4.6]):
            n = int(w / 4)
            for i in range(n):
                wx = cx - w / 2 + 2 + i * (w - 4) / max(1, n - 1)
                mb.box((wx, cy + fy * (d / 2 + 0.03), 0.4 + zz + 0.6), (1.8, 0.08, 1.3), "glass")
                mb.box((wx, cy + fy * (d / 2 + 0.1), 0.4 + zz + 1.32), (2.0, 0.22, 0.08), "beige2")  # sun shade
    mb.box((cx, cy - d / 2 - 1.5, 0.4 + 2.8), (6, 3, 0.25), "roofred")
    for k in range(3):
        mb.box((cx - w / 3 + k * w / 3, cy, 0.4 + h + 1.1), (1.6, 1.2, 0.9), "galv")  # HVAC units


def tank(mb, cx, cy, r, h):
    mb.cyl((cx, cy, 0), (cx, cy, 0.35), r + 0.8, "concrete", seg=40)
    mb.cyl((cx, cy, 0.35), (cx, cy, h), r, "vessel", seg=48, caps=False)
    mb.cyl((cx, cy, h), (cx, cy, h + r * 0.2), r, "vessel", seg=48, r1=0.6)
    for z in np.arange(1.9, h, 1.9):  # shell course seams (welded rings)
        mb.cyl((cx, cy, z), (cx, cy, z + 0.03), r + 0.012, "vessel", seg=48, caps=False)
    mb.torus((cx, cy, h + 1.1), (0, 0, 1), r - 0.2, 0.025, "yellow", seg=48, sseg=6)
    mb.torus((cx, cy, h + 0.6), (0, 0, 1), r - 0.2, 0.02, "yellow", seg=48, sseg=6)
    for k in range(24):
        t = 2 * math.pi * k / 24
        mb.cyl((cx + (r - 0.2) * math.cos(t), cy + (r - 0.2) * math.sin(t), h + 0.05), (cx + (r - 0.2) * math.cos(t), cy + (r - 0.2) * math.sin(t), h + 1.1), 0.02, "yellow", seg=5, caps=False)
    mb.torus((cx, cy, h - 0.3), (0, 0, 1), r + 0.25, 0.05, "pipeg", seg=48, sseg=8)  # fire-water spray ring
    for a in (0.6, 2.4, 4.1):
        nx_, ny_ = math.cos(a), math.sin(a)
        D.nozzle(mb, (cx + r * nx_ * 0.99, cy + r * ny_ * 0.99, 1.1), (nx_, ny_, 0), 0.25, L=0.35, bolts=12)
    mb.cyl((cx + r * 0.4, cy, h + r * 0.12), (cx + r * 0.4, cy, h + r * 0.12 + 0.8), 0.15, "galv", seg=12)  # vent
    a = 0.0
    for k in range(int(h / 0.6)):  # spiral stair: stringer, treads, outer handrail
        t0, t1 = a, a + 0.12
        p0 = (cx + (r + 0.6) * math.cos(t0), cy + (r + 0.6) * math.sin(t0), 0.35 + k * 0.6)
        p1 = (cx + (r + 0.6) * math.cos(t1), cy + (r + 0.6) * math.sin(t1), 0.35 + (k + 1) * 0.6)
        mb.beam(p0, p1, 0.1, "yellow")
        q0 = (cx + (r + 1.15) * math.cos(t0), cy + (r + 1.15) * math.sin(t0), 0.35 + k * 0.6 + 1.0)
        q1 = (cx + (r + 1.15) * math.cos(t1), cy + (r + 1.15) * math.sin(t1), 0.35 + (k + 1) * 0.6 + 1.0)
        mb.cyl(q0, q1, 0.022, "yellow", seg=5, caps=False)
        mb.cyl((q0[0], q0[1], q0[2] - 1.0), q0, 0.02, "yellow", seg=5, caps=False)
        mb.box(((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, p0[2] + 0.3), (0.5, 0.5, 0.04), "grating", rz=(t0 + t1) / 2)
        a = t1


def column(mb, cx, cy, r, h):
    mb.box((cx, cy, 0.5), (r * 2 + 2, r * 2 + 2, 1.0), "concrete")
    mb.vessel_v((cx, cy, 1.0), r, h, "vessel", seg=32)
    zp = list(np.arange(8, h, 7.0))
    for z in zp:  # platforms: grating ring, toe plate, two-rail handrail with posts
        mb.cyl((cx, cy, z), (cx, cy, z + 0.12), r + 1.3, "grating", seg=32)
        mb.cyl((cx, cy, z + 0.12), (cx, cy, z + 0.22), r + 1.3, "yellow", seg=32, caps=False)
        mb.torus((cx, cy, z + 1.2), (0, 0, 1), r + 1.25, 0.03, "yellow", seg=40, sseg=6)
        mb.torus((cx, cy, z + 0.65), (0, 0, 1), r + 1.25, 0.025, "yellow", seg=40, sseg=6)
        for k in range(14):
            t = 2 * math.pi * k / 14
            mb.cyl((cx + (r + 1.25) * math.cos(t), cy + (r + 1.25) * math.sin(t), z + 0.12), (cx + (r + 1.25) * math.cos(t), cy + (r + 1.25) * math.sin(t), z + 1.2), 0.025, "yellow", seg=5, caps=False)
    # caged ladder flights between platforms, alternating sides
    zs = [1.0] + zp
    for k in range(len(zs) - 1):
        a = 0.35 if k % 2 == 0 else -0.35
        lx, ly = cx + (r + 0.3) * math.cos(a), cy + (r + 0.3) * math.sin(a)
        D.caged_ladder(mb, (lx, ly, zs[k] + (0.12 if k else 0.0)), zs[k + 1] + 0.12, (math.cos(a), math.sin(a)))
    mb.cyl((cx - r - 0.5, cy, 1.0), (cx - r - 0.5, cy, h + 1), 0.3, "alu", seg=12)
    for z in np.arange(4.0, h, 6.0):  # pipe guides on the riser
        mb.box((cx - r - 0.25, cy, z), (0.5, 0.12, 0.12), "steel")
    for k, z in enumerate(np.arange(3.5, h - 1, 5.5)):  # nozzles with flanges
        a = 2.4 + 0.9 * (k % 3)
        D.nozzle(mb, (cx + r * 0.98 * math.cos(a), cy + r * 0.98 * math.sin(a), z), (math.cos(a), math.sin(a), 0), 0.16, L=0.4, bolts=8)
    # davit at the top for lifting
    mb.cyl((cx + r * 0.6, cy - r * 0.6, h + r * 0.5 + 1.0), (cx + r * 0.6, cy - r * 0.6, h + r * 0.5 + 3.2), 0.09, "yellow", seg=10)
    mb.cyl((cx + r * 0.6, cy - r * 0.6, h + r * 0.5 + 3.1), (cx + r * 0.6 + 2.0, cy - r * 0.6, h + r * 0.5 + 3.1), 0.07, "yellow", seg=10)
    mb.cyl((cx + r * 0.5, cy, h + r * 0.5 + 1.0), (cx + r * 0.5, cy, h + r * 0.5 + 1.35), 0.14, "avlight", seg=10)


# ------------------------------------------------------------------------------------------------ layout
mb = MB()
ROWX = [-212, -178, -144, -110, 2, 36, 70, 104, 196, 230]
for row_y, face in ((28.0, -1), (-28.0, 1)):
    for x in ROWX:
        h = float(rng.choice([11.0, 16.0, 16.0, 21.0]))
        module(mb, x + rng.uniform(-1.5, 1.5), row_y, 26.0, 22.0, h, face)
for x, y in ((150, -90), (215, -92), (125, 98), (188, 98)):
    module(mb, x, y, 26.0, 20.0, float(rng.choice([11.0, 16.0])), 1 if y < 0 else -1)
mb.build("FAC_ProcessModules", c_proc, M)

mb = MB()
pipe_rack(mb, -248, 248, 0.0, 8.0, (6.0, 9.0), "x", 8, cooler=(-150, -84))
pipe_rack(mb, 40, 110, 0.0, 8.0, (6.0, 9.0), "x", 0, cooler=(40, 110))
pipe_rack(mb, -132, 132, -40.0, 6.0, (5.5, 8.0), "y", 6)
pipe_rack(mb, -132, 132, 150.0, 6.0, (5.5, 8.0), "y", 6)
pipe_rack(mb, -248, -118, -113.0, 5.0, (4.5,), "x", 5)  # southern rack to the export manifold corridor
# stand-alone air-cooler bank (north)
pipe_rack(mb, -40, 44, 95.0, 14.0, (7.0,), "x", 6, cooler=(-40, 44))
mb.build("FAC_PipeRacks_AirCoolers", c_racks, M)

mb = MB()
gable(mb, -200, -92, 32, 18, 9, "clad")
gable(mb, -150, -92, 26, 16, 8, "clad_b")
gable(mb, -170, 100, 42, 22, 13, "clad")
gable(mb, -112, 100, 30, 20, 11, "clad_b")
gable(mb, 90, -92, 22, 14, 7, "clad")
admin(mb, 205, -128, 34, 14, 4.2)
admin(mb, 245, -128, 18, 12, 7.5)
admin(mb, -232, 128, 26, 12, 4.2)
for k in range(9):  # laydown: containers and skids
    x, y = -248 + (k % 3) * 9.0, 72 + (k // 3) * 6.0
    mb.box((x, y, 1.3), (6.1, 2.44, 2.6), "clad_c" if k % 3 else str(rng.choice(["cont_b", "cont_w"])), rz=float(rng.uniform(-0.04, 0.04)))
mb.build("FAC_Buildings", c_bld, M)

mb = MB()
for x in (-95, -70):
    for y in (-100, -78):
        tank(mb, x, y, 7.5, 11.0)
mb.box2((-112, -116, 0), (-53, -114.6, 1.2), "concrete"); mb.box2((-112, -63.4, 0), (-53, -62, 1.2), "concrete")
mb.box2((-112, -116, 0), (-110.6, -62, 1.2), "concrete"); mb.box2((-54.4, -116, 0), (-53, -62, 1.2), "concrete")
for i, (x, y, r, h) in enumerate(((22, -92, 2.0, 38), (34, -88, 1.6, 30), (46, -94, 2.3, 44), (14, 98, 1.8, 32))):
    column(mb, x, y, r, h)
mb.build("FAC_Tanks_Columns", c_tank, M)

# flare stack (guyed) with animated flame
mb = MB()
FX, FY, FH = 335.0, 232.0, 98.0
mb.box((FX, FY, 0.6), (6, 6, 1.2), "concrete")
mb.cyl((FX, FY, 1.2), (FX, FY, FH), 0.75, "steel", seg=16)
for z in (FH * 0.35, FH * 0.7, FH - 2):
    mb.cyl((FX, FY, z), (FX, FY, z + 0.1), 1.8, "galv", seg=16)
    mb.torus((FX, FY, z + 1.1), (0, 0, 1), 1.75, 0.04, "yellow", seg=20, sseg=4)
mb.cyl((FX, FY, FH), (FX, FY, FH + 2.5), 1.0, "dark", seg=16)
for z in (FH * 0.5, FH - 1.0):
    for ang in (0.0, 2.1, 4.2):
        mb.cyl((FX + 0.8 * math.cos(ang), FY + 0.8 * math.sin(ang), z), (FX + 1.05 * math.cos(ang), FY + 1.05 * math.sin(ang), z), 0.22, "avlight", seg=10)
for ang in (0.3, 2.4, 4.5):
    for zf in (0.45, 0.8):
        a = (FX + 55 * math.cos(ang), FY + 55 * math.sin(ang), 0.5)
        mb.cyl(a, (FX, FY, FH * zf), 0.03, "galv", seg=4, caps=False)
        mb.box(a, (1.5, 1.5, 1.0), "concrete")
mb.build("FAC_FlareStack", c_flare, M)
fm = MB()
prof = [(0, 0.9), (1.5, 1.6), (3.5, 2.0), (6, 1.7), (8.5, 1.0), (10.5, 0.2)]
for (z0, r0), (z1, r1) in zip(prof[:-1], prof[1:]):
    fm.cyl((0.4 * z0 ** 1.2 * 0.3, 0, z0), (0.4 * z1 ** 1.2 * 0.3, 0, z1), r0, "flame", seg=16, caps=False, r1=r1)
flame = fm.build("FAC_FlareFlame", c_flare, M)
flame.location = (FX, FY, FH + 2.5)
pl = bpy.data.lights.new("Flare_Light", "POINT"); pl.energy = 4.0e5; pl.color = (1.0, 0.55, 0.2); pl.shadow_soft_size = 3
plo = bpy.data.objects.new("Flare_Light", pl); C_LIGHT.objects.link(plo); plo.location = (FX, FY, FH + 7)
# flame flicker: linear keyframes on the 4D noise W (no python drivers needed)
pref = bpy.context.preferences.edit
pref.keyframe_new_interpolation_type = "LINEAR"
FLAME_NOISE.inputs["W"].default_value = 0.0
FLAME_NOISE.inputs["W"].keyframe_insert("default_value", frame=1)
FLAME_NOISE.inputs["W"].default_value = 12.0
FLAME_NOISE.inputs["W"].keyframe_insert("default_value", frame=1 + 24 * 60)
pref.keyframe_new_interpolation_type = "BEZIER"

# fence, gate, light poles, barriers
mb = MB()
fx0, fx1, fy0, fy1 = -280.0, 280.0, -170.0, 180.0
fpanel = MB()
for (ax, ay), (bx, by) in (((fx0, fy0), (-128, fy0)), ((-112, fy0), (fx1, fy0)), ((fx1, fy0), (fx1, fy1)), ((fx1, fy1), (fx0, fy1)), ((fx0, fy1), (fx0, fy0))):
    a, b = Vector((ax, ay, 0)), Vector((bx, by, 0))
    n = max(1, int((b - a).length / 3.0))
    for k in range(n + 1):
        p = a + (b - a) * (k / n)
        mb.cyl(p, p + Vector((0, 0, 2.6)), 0.045, "galv", seg=6, caps=False)
    for z in (0.05, 2.45, 2.75):
        mb.cyl(a + Vector((0, 0, z)), b + Vector((0, 0, z)), 0.015, "galv", seg=4, caps=False)
    fpanel.add([a + Vector((0, 0, 0.05)), b + Vector((0, 0, 0.05)), b + Vector((0, 0, 2.45)), a + Vector((0, 0, 2.45))], [(0, 1, 2, 3)], "fence")
for x in (-128, -112):  # gate posts + barrier arm
    mb.box((x, fy0, 1.6), (0.6, 0.6, 3.2), "concrete")
mb.box((-120, fy0 - 0.4, 1.1), (15, 0.12, 0.12), "wheel")
mb.box((-136, fy0 - 8, 1.8), (4, 3, 3.6), "beige")  # guard house
mb.box((-136, fy0 - 8, 3.7), (4.6, 3.6, 0.25), "roofred")
for k in range(10):  # concrete barriers at the gate approach
    mb.box((-130 + (k % 2) * 20, fy0 - 14 - (k // 2) * 3.2, 0.42), (0.6, 2.9, 0.84), "concrete")
# light poles along inner roads
for (ax, ay), (bx, by) in (((-262, -146), (262, -146)), ((-262, 64), (262, 64)), ((-258, -150), (-258, 160)), ((258, -150), (258, 160))):
    a, b = Vector((ax, ay, 0)), Vector((bx, by, 0))
    n = int((b - a).length / 40)
    for k in range(n + 1):
        p = a + (b - a) * (k / n)
        mb.cyl(p, p + Vector((0, 0, 11)), 0.12, "galv", seg=8, caps=False)
        mb.cyl(p + Vector((0, 0, 10.8)), p + Vector((1.6, 0, 11.0)), 0.06, "galv", seg=6, caps=False)
        mb.box(p + Vector((1.8, 0, 10.95)), (0.7, 0.35, 0.18), "dark")
        mb.box(p + Vector((1.8, 0, 10.85)), (0.56, 0.26, 0.04), "lamp")
        mb.box(p + Vector((0, 0, 0.3)), (0.7, 0.7, 0.6), "concrete")



def windsock(mb, x, y, h=8.0, L=2.6):
    mb.cyl((x, y, 0), (x, y, h + 0.3), 0.07, "galv", seg=8)
    mb.box((x, y, 0.25), (0.6, 0.6, 0.5), "concrete")
    mb.torus((x + 0.05, y, h), (1, 0, 0), 0.42, 0.025, "galv", seg=20, sseg=4)
    n = 5
    for k in range(n):
        x0, x1 = x + 0.05 + L * k / n, x + 0.05 + L * (k + 1) / n
        r0, r1 = 0.42 - 0.22 * k / n, 0.42 - 0.22 * (k + 1) / n
        sag = lambda t: -0.25 * (t / L) ** 1.5
        mb.cyl((x0, y, h + sag(x0 - x)), (x1, y, h + sag(x1 - x)), r0, "sock_o" if k % 2 == 0 else "sock_w", seg=20, caps=False, r1=r1)


for wx, wy, wh in ((-150, -184, 9.0), (-212, -124.5, 7.0), (150, -112, 10.0), (300, 170, 10.0), (-230, 150, 9.0)):
    windsock(mb, wx, wy, wh)
mb.build("FAC_Fence_Posts_Lights", c_roads, M)
fpanel.build("FAC_Fence_ChainLink", c_roads, M)

# ================================================================================================ hero manifold (close-up asset)
# Export line corridor south of the plant: three flanged lines on sleepers with gate valves and a gauge,
# turning down into the sand at the east end. Generic exterior equipment only (no internals).
mb = MB()
MY = -132.0
PIPES = [(-132.75, 0.14), (-132.0, 0.19), (-131.25, 0.14)]
X0, X1, PZ = -213.0, -187.0, 0.78
for i, x in enumerate(np.arange(X0 + 1, X1, 3.0)):
    MF.support(mb, x, MY, PIPES, PZ, clamp=(i % 2 == 0))
for y, r in PIPES:
    mb.cyl((X0, y, PZ), (X1 - 0.6, y, PZ), r, "pipeg", seg=64, caps=True)
    for xg in (-210.0, -204.0, -198.0, -192.0):  # girth welds between pipe joints
        mb.torus((xg, y, PZ), (1, 0, 0), r + 0.003, 0.006, "pipeg", seg=64, sseg=6)
    for xf in (-207.0, -199.5, -191.5):
        MF.flange_joint(mb, xf, y, PZ, r)
MF.gate_valve(mb, -203.5, PIPES[1][0], PZ, PIPES[1][1], open_frac=0.9)
MF.gate_valve(mb, -196.0, PIPES[0][0], PZ, PIPES[0][1], open_frac=0.75)
MF.gate_valve(mb, -195.0, PIPES[2][0], PZ, PIPES[2][1], open_frac=0.8)
# gauge on the middle line
gx, gy = -193.6, PIPES[1][0]
MF.gauge_assembly(mb, gx, gy, PZ, PIPES[1][1])
# 90-degree elbows turning down into the ground at the east end
for y, r in PIPES:
    Rb = 0.6
    cxe, cze = X1 - 0.6, PZ - Rb
    pts = [(cxe - 0.3, y, PZ)] + [(cxe + Rb * math.sin(t), y, cze + Rb * math.cos(t)) for t in np.linspace(0, math.pi / 2, 13)] + [(cxe + Rb, y, -1.2)]
    mb.sweep(pts, r, "pipeg", up=(0, 1, 0), seg=64)
    mb.torus((cxe - 0.02, y, PZ), (1, 0, 0), r + 0.003, 0.006, "pipeg", seg=64, sseg=6)
    mb.torus((cxe + Rb, y, cze), (0, 0, 1), r + 0.003, 0.006, "pipeg", seg=64, sseg=6)
    mb.cyl((cxe + Rb, y, -0.15), (cxe + Rb, y, 0.42), r + 0.012, "wrap", seg=64, caps=False)  # soil-to-air wrap band
    mb.torus((cxe + Rb, y, 0.42), (0, 0, 1), r + 0.012, 0.004, "wrap", seg=64, sseg=6)
mb.build("FAC_HeroManifold", c_man, M)
# gauge face (UV-mapped disc facing south, -Y)
gm = bpy.data.meshes.new("FAC_HeroManifold_GaugeFace")
segs = 48
vs = [(gx, gy - 0.052, PZ + 0.6)] + [(gx + 0.075 * math.cos(2 * math.pi * k / segs), gy - 0.052, PZ + 0.6 + 0.075 * math.sin(2 * math.pi * k / segs)) for k in range(segs)]
fs = [(0, 1 + (k + 1) % segs, 1 + k) for k in range(segs)]
gm.from_pydata(vs, [], fs)
uvl = gm.uv_layers.new()
for poly in gm.polygons:
    for li in poly.loop_indices:
        v = gm.vertices[gm.loops[li].vertex_index].co
        uvl.data[li].uv = (0.5 + (v.x - gx) / 0.15, 0.5 + (v.z - PZ - 0.6) / 0.15)
gm.materials.append(M["gauge"])
go = bpy.data.objects.new("FAC_HeroManifold_GaugeFace", gm); c_man.objects.link(go)
# local high-resolution ground around the manifold (replaces the coarse terrain there: no seams in close-up), with a
# low sand berm where the three lines enter the ground and fine wind ripples
PX0, PX1, PY0, PY1, PS = -244.0, -156.0, -160.0, -104.0, 0.2
pxs = np.arange(PX0, PX1 + PS / 2, PS); pys = np.arange(PY0, PY1 + PS / 2, PS)
PXg, PYg = np.meshgrid(pxs, pys)


def patch_z(x, y):
    e = np.minimum.reduce([x - PX0, PX1 - x, y - PY0, PY1 - y]) / 6.0
    e = np.clip(e, 0, 1); e = e * e * (3 - 2 * e)
    q = 1 - ((x - (X1 + 0.1)) / 3.2) ** 2 - ((y - MY) / 2.2) ** 2
    berm = 0.12 * np.clip(q, 0, 1) ** 1.4
    rip = 0.012 * (np.sin(x * 2.1 + 0.8 * np.sin(y * 0.7)) + 0.6 * np.sin(x * 0.9 - y * 1.3)) + 0.012
    return 0.004 + e * rip + berm


E.grid_mesh("Terrain_ManifoldPatch", PXg, PYg, patch_z(PXg, PYg), C_TERR, M["sand"])
bm = bmesh.new(); bm.from_mesh(ground.data)
kill = [f for f in bm.faces if all(PX0 < v.co.x < PX1 and PY0 < v.co.y < PY1 for v in f.verts)]
bmesh.ops.delete(bm, geom=kill, context="FACES"); bm.to_mesh(ground.data); bm.free()

# ================================================================================================ shrubs + pebbles (linked duplicates)


def shrub_mesh(name, seed):
    r = np.random.default_rng(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0)
    ob = bpy.context.active_object
    me = ob.data; me.name = name
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    n = co / np.linalg.norm(co, axis=1, keepdims=True)
    d = 1 + 0.35 * np.sin(n @ r.normal(0, 4, 3)) + 0.25 * np.sin(n @ r.normal(0, 9, 3)) + 0.15 * r.normal(0, 1, len(co))
    co = n * d[:, None] * np.array([1.0, 1.0, 0.55]); co[:, 2] = np.maximum(co[:, 2], -0.05) + 0.25
    me.vertices.foreach_set("co", co.ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    bpy.data.objects.remove(ob)
    return me


def rock_mesh(name, seed):
    r = np.random.default_rng(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0)
    ob = bpy.context.active_object; me = ob.data; me.name = name
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    co *= (1 + 0.25 * r.normal(0, 1, (len(co), 1))) * np.array([1.0, 0.8, 0.5])
    me.vertices.foreach_set("co", co.ravel()); bpy.data.objects.remove(ob)
    return me


shrubs = [shrub_mesh(f"Shrub_{i}", 10 + i) for i in range(4)]
rocks = [rock_mesh(f"Pebble_{i}", 50 + i) for i in range(4)]
for me in shrubs:
    me.materials.append(M["shrub"])
for me in rocks:
    me.materials.append(M["rock"])
c_veg = coll("TERRAIN_Scatter", C_TERR)
acc = np.array(ACCESS, float)


def near_road(x, y, w=9):
    best = 1e9
    for a, b in zip(acc[:-1], acc[1:]):
        ab = b - a; t = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / (ab @ ab), 0, 1)
        best = min(best, math.hypot(x - a[0] - t * ab[0], y - a[1] - t * ab[1]))
    return best < w


def scatter(n, cx, cy, sx, sy, meshes, smin, smax, prefix, avoid_plant=True, sink=0.15):
    k = 0
    while k < n:
        x, y = cx + rng.uniform(-sx, sx), cy + rng.uniform(-sy, sy)
        if avoid_plant and abs(x) < 300 and abs(y) < 200:
            continue
        if near_road(x, y):
            continue
        s = float(rng.uniform(smin, smax))
        o = bpy.data.objects.new(f"{prefix}_{k:04d}", meshes[k % len(meshes)])
        o.location = (x, y, float(ground_z(x, y)[0]) - sink * s)
        o.rotation_euler = (0, 0, float(rng.uniform(0, 6.28)))
        o.scale = (s, s * rng.uniform(0.8, 1.2), s * rng.uniform(0.7, 1.1))
        c_veg.objects.link(o); k += 1


scatter(900, -1300, -1500, 1500, 1500, shrubs, 0.35, 1.1, "Shrub_Plain")
scatter(250, -260, -330, 220, 140, shrubs, 0.3, 0.9, "Shrub_NearPlant")
# pebbles + a few shrubs around the hero manifold (close-up foreground)
k = 0
while k < 260:
    x, y = -200 + rng.uniform(-16, 16), MY + rng.uniform(-6, 5)
    if abs(y - MY) < 1.4 and X0 < x < X1 + 1.2:
        continue
    s = float(rng.uniform(0.02, 0.09)) * (2.5 if rng.random() < 0.08 else 1)
    o = bpy.data.objects.new(f"Pebble_{k:04d}", rocks[k % 4]); o.location = (x, y, -0.3 * s)
    o.rotation_euler = tuple(rng.uniform(0, 6.28, 3)); o.scale = (s, s, s); c_veg.objects.link(o); k += 1
for i, (x, y, s) in enumerate(((-209, -136.2, 0.5), (-190.5, -135.8, 0.42), (-198, -128.3, 0.38), (-214, -128.8, 0.55))):
    o = bpy.data.objects.new(f"Shrub_Manifold_{i}", shrubs[i]); o.location = (x, y, -0.05); o.scale = (s, s, s * 0.8); c_veg.objects.link(o)

# ================================================================================================ sky + sun
SUN_AZ, SUN_EL = math.radians(15.0), math.radians(8.0)  # azimuth from +X (east) towards +Y (north): east-north-east, as at a summer sunrise in southern Oman
w = sc.world
w.name = "World_HarweelMorning"
nt = w.node_tree
for n in list(nt.nodes):
    if n.bl_idname not in ("ShaderNodeOutputWorld",):
        nt.nodes.remove(n)
sky = nt.nodes.new("ShaderNodeTexSky"); sky.name = "Sky"
sky.sky_type = "SINGLE_SCATTERING"
sky.sun_disc = False
sky.sun_elevation = SUN_EL
sky.sun_rotation = math.atan2(math.cos(SUN_AZ), math.sin(SUN_AZ))
sky.air_density = 1.0; sky.aerosol_density = 1.0; sky.altitude = 300
bg = nt.nodes.new("ShaderNodeBackground"); bg.name = "SkyBackground"; bg.inputs["Strength"].default_value = 0.18
# blend a warm haze band into the sky near the horizon (same colour/strength as the terrain AerialHaze -> seamless horizon)
tcw = nt.nodes.new("ShaderNodeTexCoord")
sepw = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tcw.outputs["Generated"], sepw.inputs[0])
hb = nt.nodes.new("ShaderNodeMapRange"); hb.name = "HorizonBand"
hb.inputs["From Min"].default_value = -0.02; hb.inputs["From Max"].default_value = 0.11; hb.inputs["To Min"].default_value = 1.0; hb.inputs["To Max"].default_value = 0.0
hb.interpolation_type = "SMOOTHSTEP"; nt.links.new(sepw.outputs["Z"], hb.inputs["Value"])
hmix = nt.nodes.new("ShaderNodeMix"); hmix.data_type = "RGBA"; hmix.name = "HorizonMix"
# stylised high clouds (altocumulus/cirrus streaks), lit warm on the sun side: planar projection of the view direction
def wn(t, **kw):
    n = nt.nodes.new(t)
    for k_, v_ in kw.items():
        setattr(n, k_, v_)
    return n
dirn = tcw.outputs["Generated"]
sepd = wn("ShaderNodeSeparateXYZ"); nt.links.new(dirn, sepd.inputs[0])
zc = wn("ShaderNodeMath", operation="MAXIMUM"); zc.inputs[1].default_value = 0.025; nt.links.new(sepd.outputs["Z"], zc.inputs[0])
zh = wn("ShaderNodeMath", operation="ADD"); zh.inputs[1].default_value = 0.06; nt.links.new(zc.outputs[0], zh.inputs[0])
px = wn("ShaderNodeMath", operation="DIVIDE"); nt.links.new(sepd.outputs["X"], px.inputs[0]); nt.links.new(zh.outputs[0], px.inputs[1])
py = wn("ShaderNodeMath", operation="DIVIDE"); nt.links.new(sepd.outputs["Y"], py.inputs[0]); nt.links.new(zh.outputs[0], py.inputs[1])
cpl = wn("ShaderNodeCombineXYZ"); nt.links.new(px.outputs[0], cpl.inputs["X"]); nt.links.new(py.outputs[0], cpl.inputs["Y"])
mp = wn("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(35)); mp.inputs["Scale"].default_value = (0.35, 1.4, 1.0)
nt.links.new(cpl.outputs[0], mp.inputs[0])
cn = wn("ShaderNodeTexNoise"); cn.inputs["Scale"].default_value = 0.55; cn.inputs["Detail"].default_value = 9; cn.inputs["Roughness"].default_value = 0.62
cn.inputs["Distortion"].default_value = 0.4; nt.links.new(mp.outputs[0], cn.inputs["Vector"])
cd_ = wn("ShaderNodeMapRange"); cd_.inputs["From Min"].default_value = 0.52; cd_.inputs["From Max"].default_value = 0.72; cd_.interpolation_type = "SMOOTHSTEP"
nt.links.new(cn.outputs["Fac"], cd_.inputs["Value"])
hf = wn("ShaderNodeMapRange"); hf.inputs["From Min"].default_value = 0.03; hf.inputs["From Max"].default_value = 0.16; hf.interpolation_type = "SMOOTHSTEP"
nt.links.new(sepd.outputs["Z"], hf.inputs["Value"])
cdm = wn("ShaderNodeMath", operation="MULTIPLY"); nt.links.new(cd_.outputs[0], cdm.inputs[0]); nt.links.new(hf.outputs[0], cdm.inputs[1])
cdm2 = wn("ShaderNodeMath", operation="MULTIPLY"); cdm2.inputs[1].default_value = 0.85; nt.links.new(cdm.outputs[0], cdm2.inputs[0])
sunv = (math.cos(SUN_EL) * math.cos(SUN_AZ), math.cos(SUN_EL) * math.sin(SUN_AZ), math.sin(SUN_EL))
dt = wn("ShaderNodeVectorMath", operation="DOT_PRODUCT"); dt.inputs[1].default_value = sunv; nt.links.new(dirn, dt.inputs[0])
lit = wn("ShaderNodeMapRange"); lit.inputs["From Min"].default_value = -0.6; lit.inputs["From Max"].default_value = 1.0; nt.links.new(dt.outputs["Value"], lit.inputs["Value"])
ctint = E.ramp(nt.nodes, nt.links, lit.outputs[0], [(0.0, (0.95, 0.86, 0.95)), (0.55, (1.35, 1.05, 0.90)), (1.0, (2.3, 1.45, 0.95))])
cmul = wn("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); cmul.inputs["Factor"].default_value = 1.0
# cloud brightness follows the sky brightness at the horizon-ish level: use the sky value itself, lifted
lift = wn("ShaderNodeMix", data_type="RGBA", blend_type="ADD"); lift.inputs["Factor"].default_value = 1.0; lift.inputs["B"].default_value = (1.2, 1.1, 1.0, 1)
nt.links.new(sky.outputs[0], lift.inputs["A"])
nt.links.new(lift.outputs["Result"], cmul.inputs["A"]); nt.links.new(ctint.outputs[0], cmul.inputs["B"])
cmix = wn("ShaderNodeMix", data_type="RGBA"); nt.links.new(cdm2.outputs[0], cmix.inputs["Factor"])
nt.links.new(sky.outputs[0], cmix.inputs["A"]); nt.links.new(cmul.outputs["Result"], cmix.inputs["B"])
sg0 = wn("ShaderNodeMath", operation="MAXIMUM"); sg0.inputs[1].default_value = 0.0; nt.links.new(dt.outputs["Value"], sg0.inputs[0])
sg1 = wn("ShaderNodeMath", operation="POWER"); sg1.inputs[1].default_value = 6.0; nt.links.new(sg0.outputs[0], sg1.inputs[0])
sg2 = wn("ShaderNodeMath", operation="POWER"); sg2.inputs[1].default_value = 60.0; nt.links.new(sg0.outputs[0], sg2.inputs[0])
sg3 = wn("ShaderNodeMath", operation="MULTIPLY_ADD"); sg3.inputs[1].default_value = 4.0; nt.links.new(sg2.outputs[0], sg3.inputs[0]); nt.links.new(sg1.outputs[0], sg3.inputs[2])
sgc = wn("ShaderNodeMix", data_type="RGBA", blend_type="ADD"); nt.links.new(sg3.outputs[0], sgc.inputs["Factor"])
sgc.inputs["B"].default_value = (3.2, 1.55, 0.55, 1); nt.links.new(cmix.outputs["Result"], sgc.inputs["A"])
nt.links.new(hb.outputs[0], hmix.inputs["Factor"]); nt.links.new(sgc.outputs["Result"], hmix.inputs["A"])
hc = E.HAZE["color"]; k = E.HAZE["strength"] / 0.13 * 1.7
hmix.inputs["B"].default_value = (hc[0] * k, hc[1] * k, hc[2] * k, 1)
nt.links.new(hmix.outputs["Result"], bg.inputs[0]); nt.links.new(bg.outputs[0], nt.nodes["World Output"].inputs[0])
sd = bpy.data.lights.new("Sun", "SUN"); sd.energy = 8.5; sd.color = (1.0, 0.64, 0.38); sd.angle = math.radians(0.7)
so = bpy.data.objects.new("Sun", sd); C_LIGHT.objects.link(so)
to_sun = Vector((math.cos(SUN_EL) * math.cos(SUN_AZ), math.cos(SUN_EL) * math.sin(SUN_AZ), math.sin(SUN_EL)))
so.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()
sc["sun_dir"] = list(to_sun)

for nm in ("FAC_Buildings", "FAC_Tanks_Columns", "FAC_HeroManifold", "FAC_FlareStack"):
    ob = bpy.data.objects[nm]
    bv = ob.modifiers.new("Bevel", "BEVEL"); bv.width = 0.03 if nm == "FAC_HeroManifold" else 0.08; bv.segments = 2
    bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(40); bv.harden_normals = False

# ================================================================================================ section-cut strata wall
# Stands on the plane y = SECTION_Y. It is only seen when Scene 01 slices the world open (scene property cut_on = 1);
# otherwise it is buried under the ground. GENERIC near-surface layers for the transition only: not the real Harweel
# stratigraphy (the source gives only "rock between salt layers at 3-5 km"; that is built later as Asset A).
C_GEO = coll("GEO_SectionTeaser")
YW = E.SECTION_Y + 0.012


def mat_strata(name, c_hi, c_lo, bed_scale, grain, joints=False):
    m, N, L = E.new_mat(name)
    tc = N.new("ShaderNodeTexCoord"); co = tc.outputs["Object"]
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(co, sep.inputs[0])
    # bedding: bands along Z, gently warped
    warp = E.noise(N, L, co, 0.05, 3)
    wz = N.new("ShaderNodeMath"); wz.operation = "MULTIPLY_ADD"; wz.inputs[1].default_value = 1.2
    L.new(warp.outputs["Fac"], wz.inputs[0]); L.new(sep.outputs["Z"], wz.inputs[2])
    cb = N.new("ShaderNodeCombineXYZ"); L.new(wz.outputs[0], cb.inputs["Z"]); L.new(sep.outputs["X"], cb.inputs["X"])
    wv = N.new("ShaderNodeTexWave"); wv.bands_direction = "Z"; wv.inputs["Scale"].default_value = bed_scale
    wv.inputs["Distortion"].default_value = 1.5; wv.inputs["Detail"].default_value = 2; L.new(cb.outputs[0], wv.inputs["Vector"])
    n = E.noise(N, L, co, grain, 6, 0.65)
    f = N.new("ShaderNodeMath"); f.operation = "MULTIPLY_ADD"; f.inputs[1].default_value = 0.45
    L.new(wv.outputs["Fac"], f.inputs[0]); L.new(n.outputs["Fac"], f.inputs[2])
    tex = E.ramp(N, L, f.outputs[0], [(0.2, (0.86, 0.86, 0.86)), (0.9, (1.08, 1.08, 1.08))])
    uvs = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], uvs.inputs[0])
    grad = E.ramp(N, L, uvs.outputs["Y"], [(0.0, (0.0, 0.0, 0.0)), (0.035, (0.0, 0.0, 0.0)), (0.06, (0.35, 0.35, 0.35)), (0.85, (0.85, 0.85, 0.85)),
                                           (0.955, (1.0, 1.0, 1.0)), (0.975, (1.25, 1.25, 1.25)), (1.0, (1.1, 1.1, 1.1))])
    gs = N.new("ShaderNodeSeparateColor"); L.new(grad.outputs[0], gs.inputs[0])
    lay = N.new("ShaderNodeMix"); lay.data_type = "RGBA"; lay.clamp_factor = False; L.new(gs.outputs[0], lay.inputs["Factor"])
    lay.inputs["A"].default_value = tuple(c_lo) + (1,); lay.inputs["B"].default_value = tuple(c_hi) + (1,)
    col = N.new("ShaderNodeMix"); col.data_type = "RGBA"; col.blend_type = "MULTIPLY"; col.inputs["Factor"].default_value = 1.0
    L.new(lay.outputs["Result"], col.inputs["A"]); L.new(tex.outputs[0], col.inputs["B"])
    # depth darkening: the deeper, the darker (light fades into the earth)
    dk = N.new("ShaderNodeMapRange"); dk.inputs["From Min"].default_value = -6; dk.inputs["From Max"].default_value = -46
    dk.inputs["To Min"].default_value = 0.0; dk.inputs["To Max"].default_value = 0.92; dk.interpolation_type = "SMOOTHSTEP"
    L.new(sep.outputs["Z"], dk.inputs["Value"])
    mul = N.new("ShaderNodeMix"); mul.data_type = "RGBA"; L.new(dk.outputs[0], mul.inputs["Factor"])
    L.new(col.outputs["Result"], mul.inputs["A"]); mul.inputs["B"].default_value = (0.012, 0.018, 0.04, 1)  # deep navy: the unknown below
    b = E.principled(N, None, 0.92, 0.0, 0.3)
    L.new(mul.outputs["Result"], b.inputs["Base Color"])
    vor = N.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = grain * 18; L.new(co, vor.inputs["Vector"])
    bh = N.new("ShaderNodeMath"); bh.operation = "ADD"; L.new(wv.outputs["Fac"], bh.inputs[0]); L.new(vor.outputs["Distance"], bh.inputs[1])
    nrm = E.bump(N, L, bh.outputs[0], 0.12, 0.05)
    if joints:
        br = N.new("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 0.22; br.inputs["Mortar Size"].default_value = 0.03
        br.offset = 0.5; br.squash = 1.0
        bc = N.new("ShaderNodeCombineXYZ"); L.new(sep.outputs["X"], bc.inputs["X"]); L.new(sep.outputs["Z"], bc.inputs["Y"]); L.new(bc.outputs[0], br.inputs["Vector"])
        nrm = E.bump(N, L, br.outputs["Fac"], 0.5, 0.08, normal=nrm)
    L.new(nrm, b.inputs["Normal"])
    # light sweep (scene property 'sweep_z' = depth of the band, 'sweep_amt' = brightness): reveals layers one by one
    az = N.new("ShaderNodeAttribute"); az.attribute_type = "VIEW_LAYER"; az.attribute_name = "sweep_z"
    aa = N.new("ShaderNodeAttribute"); aa.attribute_type = "VIEW_LAYER"; aa.attribute_name = "sweep_amt"
    d = N.new("ShaderNodeMath"); d.operation = "SUBTRACT"; L.new(sep.outputs["Z"], d.inputs[0]); L.new(az.outputs["Fac"], d.inputs[1])
    g = N.new("ShaderNodeMath"); g.operation = "DIVIDE"; g.inputs[1].default_value = 3.5; L.new(d.outputs[0], g.inputs[0])
    g2 = N.new("ShaderNodeMath"); g2.operation = "MULTIPLY"; L.new(g.outputs[0], g2.inputs[0]); L.new(g.outputs[0], g2.inputs[1])
    g3 = N.new("ShaderNodeMath"); g3.operation = "MULTIPLY"; g3.inputs[1].default_value = -1; L.new(g2.outputs[0], g3.inputs[0])
    g4 = N.new("ShaderNodeMath"); g4.operation = "EXPONENT"; L.new(g3.outputs[0], g4.inputs[0])
    g5 = N.new("ShaderNodeMath"); g5.operation = "MULTIPLY"; L.new(g4.outputs[0], g5.inputs[0]); L.new(aa.outputs["Fac"], g5.inputs[1])
    em = N.new("ShaderNodeEmission"); L.new(col.outputs["Result"], em.inputs["Color"]); L.new(g5.outputs[0], em.inputs["Strength"])
    ad = N.new("ShaderNodeAddShader"); L.new(b.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1])
    # fully invisible (no shading, no shadow) until the world is cut open: no seam where the wall meets the ground
    ac = N.new("ShaderNodeAttribute"); ac.attribute_type = "VIEW_LAYER"; ac.attribute_name = "cut_on"
    hid = N.new("ShaderNodeBsdfTransparent")
    sh = N.new("ShaderNodeMixShader"); L.new(ac.outputs["Fac"], sh.inputs[0]); L.new(hid.outputs[0], sh.inputs[1]); L.new(ad.outputs[0], sh.inputs[2])
    return E.finish(m, sh.outputs[0], cut=False)


STRATA = [  # name, depth range (m, positive down, near-surface only), light colour, dark colour, bedding, grain, joints
    ("L01_SurfaceSand", 0.0, 1.4, (0.86, 0.58, 0.34), (0.62, 0.38, 0.20), 0.16, 0.9, False),
    ("L02_GravelCrust", 1.4, 3.3, (0.86, 0.76, 0.58), (0.58, 0.47, 0.33), 0.12, 1.6, False),
    ("L03_Sandstone", 3.3, 9.5, (0.82, 0.44, 0.22), (0.50, 0.22, 0.11), 0.07, 0.6, False),
    ("L04_Mudstone", 9.5, 14.8, (0.56, 0.47, 0.43), (0.30, 0.24, 0.22), 0.22, 0.8, False),
    ("L05_Limestone", 14.8, 25.5, (0.84, 0.80, 0.70), (0.52, 0.50, 0.44), 0.05, 0.5, True),
    ("L06_Sandstone", 25.5, 37.0, (0.72, 0.40, 0.22), (0.40, 0.19, 0.10), 0.07, 0.6, False),
    ("L07_Shale", 37.0, 49.0, (0.38, 0.36, 0.40), (0.18, 0.17, 0.21), 0.28, 0.9, False),
    ("L08_Deeper", 49.0, 600.0, (0.30, 0.27, 0.30), (0.14, 0.13, 0.16), 0.08, 0.4, False),
]
wx = np.unique(np.concatenate([np.arange(-6000, -400, 40.0), np.arange(-400, 60, 0.5), np.arange(60, 6001, 40.0)]))
top = ground_z(wx, np.full_like(wx, YW))
inp = (wx > PX0) & (wx < PX1)
top[inp] = np.maximum(top[inp], patch_z(wx[inp], np.full(inp.sum(), YW))) + 0.01
pr = np.random.default_rng(54)
for k, (nm, d0, d1, chi, clo, bed, grain, jt) in enumerate(STRATA):
    def boundary(d, kk):
        if d == 0.0:
            return top
        a = 0.25 + 0.06 * d
        return top - d + a * np.sin(wx / (55 + 13 * kk) + kk * 1.7) + 0.35 * a * np.sin(wx / (17 + 3 * kk) + kk)
    zt, zb = boundary(d0, k), boundary(d1, k + 1)
    Xg = np.stack([wx, wx]); Yg = np.full_like(Xg, YW); Zg = np.stack([zb, zt])
    mat = mat_strata("Strata_" + nm, chi, clo, bed, grain, jt)
    Uu = np.stack([wx, wx]); Vv = np.stack([np.zeros_like(wx), np.ones_like(wx)])
    ob = E.grid_mesh("GEO_Section_" + nm, Xg, Yg, Zg, C_GEO, mat, uv=(Uu, Vv))
    ob.data.polygons.foreach_set("use_smooth", np.zeros(len(ob.data.polygons), bool))

bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
tot = sum(len(o.data.vertices) for o in bpy.data.objects if o.type == "MESH" and o.data.users == 1)
print("ENV SAVED", OUT, os.path.getsize(OUT) // 1024, "KB; unique-mesh verts", tot, "objects", len(bpy.data.objects))
