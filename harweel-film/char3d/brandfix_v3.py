"""Brand-accurate decals: the supplied image is shown at its own colours (emission, strength 1) with a light
share of lit shading so the patch still sits on the surface. Usage: decalfix.py BLEND [MIX]"""
import sys, bpy
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
mix_lit = float(sys.argv[2]) if len(sys.argv) > 2 else 0.15
for nm in ("Engineer_ChestEmblem_Mat", "Engineer_HelmetEmblem_Mat", "Engineer_OmanFlag_Mat"):
    m = bpy.data.materials.get(nm)
    if m is None:
        continue
    nt = m.node_tree
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    b = nt.nodes["Principled BSDF"]
    tex = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    for n in [n for n in nt.nodes if n.name.startswith("brand_")]:
        nt.nodes.remove(n)
    b.inputs["Specular IOR Level"].default_value = 0.1
    b.inputs["Roughness"].default_value = 0.85
    em = nt.nodes.new("ShaderNodeEmission"); em.name = "brand_em"
    nt.links.new(tex.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "brand_mix"
    mx.inputs[0].default_value = mix_lit
    nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
    # keep the alpha cut-out (if any) by mixing with transparency driven by alpha
    if tex.outputs["Alpha"].is_linked or b.inputs["Alpha"].is_linked:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.name = "brand_tr"
        ma = nt.nodes.new("ShaderNodeMixShader"); ma.name = "brand_alpha"
        nt.links.new(tex.outputs["Alpha"], ma.inputs[0]); nt.links.new(tr.outputs[0], ma.inputs[1]); nt.links.new(mx.outputs[0], ma.inputs[2])
        nt.links.new(ma.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(mx.outputs[0], out.inputs["Surface"])
    print("brand material", nm, "lit share", mix_lit)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[1], compress=True)
