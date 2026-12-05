"""Assemble a complete V3 character (sculpted head + body + accessories + decals) into a collection."""
import os
import numpy as np
import bpy
import sculpt as S
import heads_v3 as H
import bodies_v3 as B

HEAD_SCALE = {"Teacher": 1.12, "Engineer": 1.14}
TEX = os.environ.get("V3_TEX", "/tmp/claude-0/s/573770385256/scratchpad/v3/tex")


def build_character(kind, coll, res=0.0034, head_res=0.0012):
    J = B.joints(kind)
    hc = bpy.data.collections.new(f"{kind}_Head"); coll.children.link(hc)
    head = H.build_head(kind, hc, helmet=(kind == "Engineer"), res=head_res)
    off = J["head"]; hs = HEAD_SCALE[kind]
    for o in hc.all_objects:
        if o.parent is None:
            o.location = (o.location.x * hs + off[0], o.location.y * hs + off[1], o.location.z * hs + off[2])
            o.scale = (hs, hs, hs)
    # apply the scale so the meshes are in plain world space
    for o in hc.all_objects:
        o.data.transform(o.matrix_basis) if o.type == "MESH" else None
        if o.type == "MESH":
            o.matrix_basis.identity()
    skin = bpy.data.materials[f"{kind[0]}_Skin"]
    bc = bpy.data.collections.new(f"{kind}_Body"); coll.children.link(bc)
    body, M = B.build_body(kind, bc, J, skin, TEX, res=res)
    if kind == "Teacher":
        for s in "LR":
            H.set_vcol(body[f"hand.{s}"], B.nail_vcol(J, B.HAND_SCALE[kind], base=(1, 1, 1), nail=(1.1, 0.98, 0.98)))
    else:
        hfn = lambda P: H.helmet_sdf((P - off) / hs) * hs
        body["helmet_emblem"] = B.decal("Engineer_HelmetEmblem", hfn, off + np.array([0, -0.16, 0.074]) * hs, (0, 0.12, 1), 0.062 * hs, 0.062 * hs,
                                        f"{TEX}/PDO_Emblem_supplied_x7.png", bc, disc=True, lift=0.0008)
    return dict(kind=kind, hs=hs, J=J, head=head, body=body, mats=M, head_coll=hc, body_coll=bc)
