import sys, json, math; sys.path.insert(0,'.')
import bpy
from mathutils import Vector, Quaternion
from split import build
A=json.loads(sys.argv[-1])
g=build(); sc=bpy.context.scene
meshes=[o for o in sc.objects if o.type=='MESH']
pts=[o.matrix_world@Vector(c) for o in meshes for c in o.bound_box]
mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
ctr=(mn+mx)/2
# tint toward stealth grey
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt=m.node_tree; b=nt.nodes.get('Principled BSDF')
    if not b: continue
    inp=b.inputs['Base Color']
    mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; mix.blend_type='MULTIPLY'; mix.inputs['Factor'].default_value=1.0
    mix.inputs[7].default_value=(0.5,0.53,0.56,1)
    if inp.is_linked: nt.links.new(inp.links[0].from_socket, mix.inputs[6])
    else: mix.inputs[6].default_value=inp.default_value
    nt.links.new(mix.outputs[2], inp)
    if 'glass' not in m.name: b.inputs['Roughness'].default_value=0.42
def area(name,loc,energy,size,color):
    l=bpy.data.lights.new(name,'AREA'); l.energy=energy; l.size=size; l.color=color
    o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc
    o.rotation_euler=(ctr-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area('key',(ctr.x-12,ctr.y-14,ctr.z+18),6500,12,(1,1,1))
area('cyan',(ctr.x+18,ctr.y-8,ctr.z+4),A.get('cyan',9000),10,(0.25,0.85,1.0))
area('mag',(ctr.x-6,ctr.y+18,ctr.z+6),A.get('mag',12000),10,(1.0,0.2,0.75))
area('top',(ctr.x,ctr.y,ctr.z+20),2000,16,(0.8,0.8,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.6,0.6,0.9,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.18
cam=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cam); sc.collection.objects.link(co); sc.camera=co
az,el=math.radians(A['az']),math.radians(A['el']); D=A.get('dist',44)
co.location=ctr+Vector((D*math.cos(el)*math.cos(az),D*math.cos(el)*math.sin(az),D*math.sin(el)))
q=(ctr-co.location).to_track_quat('-Z','Y')
if A.get('tilt'): q=q@Quaternion((0,0,1),math.radians(A['tilt']))
co.rotation_mode='QUATERNION'; co.rotation_quaternion=q
if A.get('ortho'): cam.type='ORTHO'; cam.ortho_scale=A['ortho']
else: cam.lens=A.get('lens',80)
sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=A.get('samples',40); sc.cycles.use_denoising=True
sc.render.film_transparent=True; sc.render.resolution_x=A['w']; sc.render.resolution_y=A['h']
sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
for part in A['parts']:
    for k,objs in g.items():
        for o in objs: o.hide_render=(part!='all' and k!=part)
    sc.render.filepath=f"{A['out']}_{part}.png"
    bpy.ops.render.render(write_still=True); print('DONE',part)
