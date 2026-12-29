"""Convert a downloaded asset for world.py. usage: ASSETS=dir GLTF_SAMPLES=dir python3 prep_assets.py car|jacaranda_tree|tree_small_02"""
import bpy,sys,os
W=os.environ["ASSETS"]+"/"; a=sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.environ["GLTF_SAMPLES"]+"/Models/CarConcept/glTF/CarConcept.gltf" if a=="car" else f"{W}as/{a}/{a}.gltf")
if a=="car":
    for o in bpy.data.objects:
        if o.name[:5]=="Wheel" and len(o.name)<=11: print(o.name,o.parent and o.parent.name,o.rotation_quaternion[:],o.location[:])
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type=="TEX_IMAGE" and n.image: print(m.name,n.image.name,n.image.size[:],[(l.to_node.type,l.to_socket.name) for l in n.outputs[0].links])
else:
    for o in list(bpy.data.objects):
        if o.type=="MESH":
            M=o.matrix_world.copy(); o.parent=None; o.data.transform(M); o.matrix_world.identity()
        else: bpy.data.objects.remove(o)
bpy.ops.file.pack_all(); os.makedirs(W+"bl",exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f"{W}bl/{a}.blend",compress=False)
