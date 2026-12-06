import bpy, sys, math, json
from mathutils import Vector
args=json.loads(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='model/f35b.glb')
sc=bpy.context.scene
meshes=[o for o in sc.objects if o.type=='MESH']
# bounds
pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
ctr=(mn+mx)/2; print('BOUNDS',mn,mx)
# root rotate
root=[o for o in sc.objects if o.parent is None][0]
root.rotation_mode='XYZ'
root.rotation_euler.z+=math.radians(args.get('yaw',0))
root.rotation_euler.x+=math.radians(args.get('roll',0))
bpy.context.view_layer.update()
# darken toward real F-35 'stealth grey' by multiplying base colour
if args.get('tint'):
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
        if not b: continue
        inp=b.inputs['Base Color']
        mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs['Factor'].default_value=1.0
        mix.inputs[7].default_value=args['tint']
        if inp.is_linked:
            src=inp.links[0].from_socket; nt.links.new(src, mix.inputs[6])
        else:
            mix.inputs[6].default_value=inp.default_value
        nt.links.new(mix.outputs[2], inp)
        if 'glass' not in m.name: b.inputs['Roughness'].default_value=args.get('rough',0.45)
# part visibility
if args.get('only'):
    for o in meshes:
        if o.name not in args['only']: o.hide_render=True
# material tweaks: optional clay
if args.get('clay'):
    m=bpy.data.materials.new('clay'); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=args['clay']; b.inputs['Roughness'].default_value=0.55
    for o in meshes:
        o.data.materials.clear(); o.data.materials.append(m)
# shadow catcher
if args.get('shadow',True):
    bpy.ops.mesh.primitive_plane_add(size=200, location=(ctr.x,ctr.y,mn.z-args.get('alt',0.0)))
    pl=bpy.context.active_object; pl.is_shadow_catcher=True
# lights
def area(name,loc,energy,size,color=(1,1,1)):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc
    d=ctr-Vector(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
area('key',(ctr.x-12,ctr.y-14,ctr.z+18),args.get('key',9000),12)
area('fill',(ctr.x+16,ctr.y-6,ctr.z+6),args.get('fill',2500),14,(0.85,0.92,1.0))
area('rim',(ctr.x+4,ctr.y+18,ctr.z+10),args.get('rim',5000),8,(1.0,0.9,0.8))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.9,0.92,0.93,1); w.node_tree.nodes['Background'].inputs[1].default_value=args.get('world',0.35)
# camera
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
az,el,dist=map(math.radians,[args['az'],args['el'],0]); D=args['dist']
co.location=ctr+Vector((D*math.cos(el)*math.cos(az), D*math.cos(el)*math.sin(az), D*math.sin(el)))
from mathutils import Quaternion
q=(ctr-co.location).to_track_quat('-Z','Y')
if args.get('tilt'): q=q @ Quaternion((0,0,1), math.radians(args['tilt']))
co.rotation_mode='QUATERNION'; co.rotation_quaternion=q
if args.get('shift_y'): cam.shift_y=args['shift_y']
if args.get('ortho'): cam.type='ORTHO'; cam.ortho_scale=args['ortho']
else: cam.lens=args.get('lens',85)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=args.get('samples',48); sc.cycles.use_denoising=True
sc.render.film_transparent=True; sc.render.resolution_x=args.get('w',1600); sc.render.resolution_y=args.get('h',900)
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.filepath=args['out']
bpy.ops.render.render(write_still=True)
print('DONE',args['out'])
