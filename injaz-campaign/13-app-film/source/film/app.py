"""Storyboard frames for the app film: one night city standing on a phone. usage: CODE= ASSETS= SHOT=n python3 app.py OUT.png WIDTH SPP"""
import os,sys
CODE=os.environ["CODE"]; OUT,WD,SP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); SHOT=int(os.environ["SHOT"]); SH="0"
exec(open(CODE+"/world.py").read()); exec(open(CODE+"/real.py").read())
HERE=os.path.dirname(os.path.abspath(__file__)); g=np.random.default_rng(12); rad=math.radians; STREET=SHOT in(1,2,3,9); TOP=SHOT in(4,5,11)
W=bpy.data.worlds.new("w"); S.world=W; bg=next(x for x in W.node_tree.nodes if x.type=="BACKGROUND"); bg.inputs[0].default_value=(.012,.035,.085,1); bg.inputs[1].default_value=.55 if STREET else .7
CUF=mat("cuframe",(.85,.42,.24),1,.22); CUE=mat("cuglow",(1,.4,.15),0,.4,em=3.,emc=(1,.36,.10)); GRE=mat("grglow",(.2,1,.1),0,.4,em=3.,emc=(.16,1,.07)); GLS=mat("msgglass",(.006,.018,.040),.1,.30,coat=.25)
def M(loc,yaw=0,pit=0,rol=0): return Matrix.Translation(loc)@Matrix.Rotation(rad(yaw),4,"Z")@Matrix.Rotation(rad(pit),4,"X")@Matrix.Rotation(rad(rol),4,"Y")
def slab(w,h,rc,y0,y1,m,bev,T,n="slab"):
    q=np.concatenate([np.linspace(a,a+math.pi/2,20) for a in(0,math.pi/2,math.pi,1.5*math.pi)]); X=np.repeat([1,-1,-1,1],20)*(w/2-rc)+rc*np.cos(q); Z=np.repeat([1,1,-1,-1],20)*(h/2-rc)+rc*np.sin(q); k=len(q)
    me=bpy.data.meshes.new(n); me.from_pydata([(a,y0,b) for a,b in zip(X,Z)]+[(a,y1,b) for a,b in zip(X,Z)],[],[list(range(k)),list(range(2*k-1,k-1,-1))]+[[(i+1)%k,i,k+i,k+(i+1)%k] for i in range(k)]); me.materials.append(m); o=link(bpy.data.objects.new(n,me)); o.matrix_world=T
    if bev: u=o.modifiers.new("b","BEVEL"); u.width=bev; u.segments=4; u.limit_method="ANGLE"; o.data.shade_smooth(); o.modifiers.new("w","WEIGHTED_NORMAL")
    return o
def pic(f,w,h,y,T,st=2.2,n="pic"): # printed light: only the drawing glows
    m=bpy.data.materials.new(f); m.use_nodes=True; N=m.node_tree.nodes; K=m.node_tree.links.new; N.clear(); i=N.new("ShaderNodeTexImage"); i.image=bpy.data.images.load(f"{HERE}/{f}"); e=N.new("ShaderNodeEmission"); e.inputs[1].default_value=st; t=N.new("ShaderNodeBsdfTransparent"); x=N.new("ShaderNodeMixShader"); o=N.new("ShaderNodeOutputMaterial"); K(i.outputs[0],e.inputs[0]); K(i.outputs[1],x.inputs[0]); K(t.outputs[0],x.inputs[1]); K(e.outputs[0],x.inputs[2]); K(x.outputs[0],o.inputs[0])
    me=bpy.data.meshes.new(n); me.from_pydata([(-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[k],"uv",v) for k,v in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(m); q=link(bpy.data.objects.new(n,me)); q.matrix_world=T; return q
def msg(k,w,T,green=False,st=2.2): # a question: heavy dark glass in a copper edge, lit from its own rim
    h=w*320/1100; slab(w+.05*w/3,h+.05*w/3,h*.27,.02*w,.045*w,GRE if green else CUE,0,T); slab(w+.035*w,h+.035*w,h*.29,.006*w,.03*w,CUF,.006*w,T); slab(w,h,h*.27,0,.02*w,GLS,.004*w,T); pic(f"t/{k}.png",w,h,-.004*w,T,st)
    p=T@Vector((0,-.3*w,-.1*w)); l=area(p,T@Vector((0,-.6*w,-w)),w*.8,(9 if green else 10)*w*w,(.25,1,.12) if green else (1,.42,.16),w*.2); l.visible_glossy=False
# ---- city
def windows(n,lit,st): # lit windows by floor and bay, no textures
    m=mat(n,(.010,.020,.040),.35,.18,coat=.5); N=m.node_tree.nodes; K=m.node_tree.links.new; ge=N.new("ShaderNodeNewGeometry"); a=N.new("ShaderNodeSeparateXYZ"); K(ge.outputs["Position"],a.inputs[0]); b=N.new("ShaderNodeSeparateXYZ"); K(ge.outputs["True Normal"],b.inputs[0])
    def mt(op,x,y=None):
        q=N.new("ShaderNodeMath"); q.operation=op
        for i,v in enumerate((x,y)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: K(v,q.inputs[i])
        return q.outputs[0]
    sx=mt("ROUND",mt("ABSOLUTE",b.outputs[0])); h=mt("ADD",mt("MULTIPLY",a.outputs[1],sx),mt("MULTIPLY",a.outputs[0],mt("SUBTRACT",1,sx))); u=mt("DIVIDE",h,.72); v=mt("DIVIDE",a.outputs[2],1.25); fu,fv=mt("FRACT",u),mt("FRACT",v)
    c=N.new("ShaderNodeCombineXYZ"); K(mt("FLOOR",mt("DIVIDE",u,1.0)),c.inputs[0]); K(mt("FLOOR",v),c.inputs[1]); K(mt("FLOOR",mt("DIVIDE",mt("ADD",a.outputs[0],a.outputs[1]),17.)),c.inputs[2]); w=N.new("ShaderNodeTexWhiteNoise"); K(c.outputs[0],w.inputs[0])
    ins=mt("MULTIPLY",mt("MULTIPLY",mt("GREATER_THAN",fu,.08),mt("LESS_THAN",fu,.92)),mt("MULTIPLY",mt("GREATER_THAN",fv,.30),mt("LESS_THAN",fv,.86))); on=mt("GREATER_THAN",w.outputs[0],1-lit); wall=mt("LESS_THAN",mt("ABSOLUTE",b.outputs[2]),.5); ss=N.new("ShaderNodeSeparateColor"); K(w.outputs[1],ss.inputs[0]); s=mt("MULTIPLY",mt("MULTIPLY",ins,on),mt("MULTIPLY",wall,mt("ADD",.25*st,mt("MULTIPLY",ss.outputs[0],st))))
    r=N.new("ShaderNodeValToRGB"); K(ss.outputs[1],r.inputs[0]); r.color_ramp.interpolation="CONSTANT"; r.color_ramp.elements[0].color=(1,.55,.24,1); r.color_ramp.elements[1].position=.72; r.color_ramp.elements[1].color=(.45,.72,1,1); K(r.outputs[0],P(m).inputs["Emission Color"]); K(s,P(m).inputs["Emission Strength"]); return m
WIN=windows("win",.20 if STREET or not TOP else .26,.62 if STREET else (1.5 if TOP else .5)); EDG=mat("roof",(.05,.09,.15),.6,.35); RIM=mat("roofline",(0,0,0),0,.5,em=1.1,emc=(.10,.42,1)); RIMG=mat("rooflineg",(0,0,0),0,.5,em=1.5,emc=(.15,1,.07))
XB=[(-22,-15),(-14,-7.5),(7.5,14),(15,22)]; YB=[(-12,-7),(-6,-1),(4.5,9),(10,15),(16.5,22),(23,28.5),(35,40),(41,47)]
if STREET: XB+=[(-32,-24),(24,32)]; YB+=[(50,57),(59,66),(68,78),(82,92),(-22,-15)]
L1=[];R1=[];B_=[]
for xi,(x0,x1) in enumerate(XB):
    for yi,(y0,y1) in enumerate(YB):
        if x0>0 and y0<0 and x0<16: continue # the station plaza
        h=float(g.uniform(9,25) if abs(x0)>14 or y0>30 else g.uniform(7,17)); h*=(.72 if TOP else 1.15); cx,cy=(x0+x1)/2,(y0+y1)/2; w,d=x1-x0-.6,y1-y0-.6; B_.append(((cx,cy,h/2),(w,d,h))); R1.append(((cx,cy,h+.1),(w+.2,d+.2,.2)))
        for a in((cx,cy-d/2-.1,h+.12,w+.3,.10),(cx,cy+d/2+.1,h+.12,w+.3,.10)): L1.append(((a[0],a[1],a[2]),(a[3],a[4],.14)))
        for a in((cx-w/2-.1,cy),(cx+w/2+.1,cy)): L1.append(((a[0],a[1],h+.12),(.10,d+.3,.14)))
if SHOT!=10: boxes(B_,WIN,0,"city"); boxes(R1,EDG,0,"roofs"); boxes(L1,RIM,0,"rims")
# ground: the phone screen. Wet road in the street shots
RD=mat("road",(.010,.013,.020),0,.20,var=.13,bs=9,Specular_IOR_Level=.6); BLK=mat("blocks",(.012,.030,.060),.1,.42); LN=mat("lane",(.6,.7,.8),0,.4,em=.5,emc=(.7,.85,1)); KB=mat("kerb",(0,0,0),0,.5,em=1.0,emc=(.10,.42,1))
if SHOT!=10:
    if STREET: boxes([((0,30,-.55),(90,150,1))],RD)
    else: # map-like ground
        slab(47,64,3.,0,.4,mat("mapbase",(.010,.028,.058),.1,.16,coat=.6),0,Matrix.Translation((0,17.5,-.05))@Matrix.Rotation(rad(-90),4,"X")) if TOP else boxes([((0,17,-.55),(80,90,1))],mat("mapbase",(.008,.022,.048),.1,.18))
    ys=[(-13,-.2),(3.5,29.5),(34,48)]+([(49,80)] if STREET else [])
    bl=[((sx*15,(a+b)/2,0),(17,b-a,.18 if STREET else .3)) for sx in(-1,1) for a,b in ys]; boxes(bl,BLK,.03,"blocks")
    boxes([((sx*6.45,(a+b)/2,.10 if STREET else .17),(.10,b-a,.05)) for sx in(-1,1) for a,b in ys],KB,0,"kerbs")
    boxes([((0,y,-.04 if STREET else .03),(.16,2.0,.02)) for y in np.arange(-12,80 if STREET else 48,4.)],LN,0,"lanes")
if STREET: # street lights and light on the wet road
    PO=mat("pole",(.03,.035,.045),.7,.35); LH=mat("lamp",(1,.8,.6),0,.4,em=22,emc=(1,.60,.30))
    for y in np.arange(-4,76,9.): 
        for sx in(-1,1): boxes([((sx*6.9,y,3.),(.11,.11,6.)),((sx*6.1,y,6.),(1.7,.10,.09))],PO,.01,"poles"); boxes([((sx*5.5,y,5.94),(.75,.09,.03))],LH,0,"lamps")
        if y<50: area((0,y,8.5),(0,y,0),5,190,(.55,.72,1))
# ---- cars: front looks to -Y
def thecar(x,y,yaw=0,z=0,lights=14.):
    r=car(0,lights=lights); r.rotation_euler=(0,0,rad(yaw)); r.location=(x,y,r.location.z+z); return r
def copycar(r,T,dark=False):
    bpy.context.view_layer.update(); inv=r.matrix_world.inverted()
    for o in list(S.objects):
        t=o
        while t.parent: t=t.parent
        if t==r and o.type=="MESH" and not o.hide_render:
            q=bpy.data.objects.new("carb",o.data); link(q)
            for k in range(len(o.material_slots)):
                if o.material_slots[k].link=="OBJECT": q.material_slots[k].link="OBJECT"; q.material_slots[k].material=o.material_slots[k].material
            if dark:
                for k in range(len(q.material_slots)):
                    if q.material_slots[k].material and q.material_slots[k].material.name.startswith("Paint 1"): q.material_slots[k].link="OBJECT"; q.material_slots[k].material=mat("paintnavy",(.015,.04,.11),.85,.25,coat=1)
            q.matrix_world=T@inv@o.matrix_world
def group(fn,loc,rot=0,s=1):
    a=set(bpy.data.objects); fn(); e=link(bpy.data.objects.new("grp",None))
    for o in set(bpy.data.objects)-a-{e}:
        if not o.parent: o.parent=e
    e.location=loc; e.rotation_euler=(0,0,rot); e.scale=(s,s,s); return e
def station(x,y,free,s=1.5):
    group(lambda:(platform(False,GREEN if free else CUE,.040),coil(-.040+CR+.002,a0=math.pi)),(x,y,.16),math.pi/2,s)
    e=GRE if free else CUE; o=lathe([(2.05*s,0),(2.13*s,0)],e,160,name="statering"); o.location=(x,y,.20)
def route(p,r=.16,z=.35,m=None):
    c=[]; p=[np.array(q,float) for q in p]
    for a,b in zip(p[:-1],p[1:]): c.append(np.linspace(a,b,60,endpoint=False))
    q=np.concatenate(c+[p[-1][None]]); k=np.ones(25)/25; q=np.stack([np.convolve(np.pad(q[:,i],12,"edge"),k,"valid") for i in(0,1)],1); q=np.c_[q,np.full(len(q),z)]; t,a,b=frame(q); mesh("route",*sweep(q,a,b,r,12),m or GRE,True)
def pin(x,y,m,s=1.,z=.3):
    o=lathe([(1e-3,0),(.10*s,.9*s),(.62*s,2.2*s),(.85*s,2.9*s),(.72*s,3.55*s),(.35*s,3.95*s),(1e-3,4.05*s)],m,48,name="pin"); o.location=(x,y,z); o=lathe([(1.2*s,0),(1.35*s,0)],m,64,name="pr"); o.location=(x,y,z+.02)
def rain(cx,cy,n=900,ext=(7,9,6)):
    p=g.uniform(-1,1,(n,3))*np.array(ext)/1+np.array((cx,cy,ext[2]*.75)); p=p[p[:,2]>.1]; boxes([(tuple(q),(.010,.010,float(g.uniform(.05,.12)))) for q in p],mat("rain",(.7,.85,1),0,.05,em=1.1,emc=(.65,.82,1)),0,"rain")
CY=20.; SX_,SY_=11.5,-6.
if SHOT in(1,2,3):
    thecar(0,CY,0); paint_finish(); area((-4.5,CY-5,3.2),(0,CY,.6),2.6,260,(.8,.9,1),.8); area((4.5,CY-3,3.4),(0,CY,.6),2.4,200,(1,.80,.60),.7); area((0,CY+1,5.5),(0,CY,.6),3.4,240,(.6,.8,1),1.2)
    if SHOT==1: msg("q1",4.7,M((.1,CY-1.0,3.2),-7,-4,2)); rain(0,CY-5,500); camera((-1.5,CY-10.6,.62),(.02,CY-1,2.0),26)
    if SHOT==2:
        msg("q1",3.0,M((-1.15,CY-2.6,4.75),8,0,-3)); msg("q2",2.7,M((1.35,CY-3.4,3.55),-12,0,3)); msg("q3",3.6,M((.75,CY-.5,6.35),-6,0,-2)); msg("q4",2.6,M((-1.2,CY-4.6,2.45),10,0,2)); rain(0,CY-6,500); camera((-.5,CY-14.6,1.05),(0,CY-1,3.0),23)
    if SHOT==3:
        msg("q1",3.0,M((-1.55,CY-4.2,4.7),-20,-12,-4)); msg("q2",2.6,M((1.5,CY-6.6,3.55),-34,-8,5)); msg("q3",3.2,M((1.1,CY+2.2,5.7),-28,-10,-3)); msg("q4",2.4,M((.2,CY-7.6,1.75),-20,-14,4)); rain(1,CY-5,1700,(6,8,6)); camera((5.4,CY-15.6,5.0),(-.15,CY-2.4,2.75),24.5,roll=rad(-7))
if TOP:
    PT_=Matrix.Translation((0,0,-.55))@Matrix.Rotation(rad(-90),4,"X"); PHF=mat("phoneframe",(.85,.42,.24),.9,.3,em=.22,emc=(1,.42,.2)); slab(55,113,9.4,-.35,5.5,PHF,1.0,PT_@Matrix.Translation((0,.45,0)),"phone"); boxes([((27.7,14,-3.2),(.7,12,1.6)),((-27.7,20,-3.2),(.7,7,1.6)),((-27.7,10,-3.2),(.7,7,1.6))],PHF,.3,"btn"); slab(52.6,110.6,8.4,-.5,.3,mat("phoneglass",(.003,.006,.012),0,.05,coat=1),0,PT_)
    UI=Matrix.Translation((0,-34.5,-.2))@Matrix.Rotation(rad(-90),4,"X"); pic("t/ui.png" if SHOT!=4 else "t/ui0.png",48,48*600/1100,-.53,UI,1.15)
    thecar(0,CY,0); r=bpy.data.objects[[o.name for o in S.objects if o.type=="EMPTY" and o.name.startswith("car")][0]] if [o for o in S.objects if o.type=="EMPTY" and o.name.startswith("car")] else None; paint_finish()
    station(9.8,-8.2,True,1.15); station(9.8+5.6,-8.2,False,1.15)
    area((-30,-10,55),(0,10,0),30,30000,(.55,.75,1)); area((38,40,45),(0,10,0),20,26000,(1,.62,.35)); q=area((0,-70,30),(0,-20,0),20,9000,(.7,.85,1))
    for o in S.objects:
        if o.type=="LIGHT": o.visible_glossy=False
    if SHOT in(4,11):
        if SHOT==4: msg("q1",19,M((-12,20,30),5,-40,-4),st=2.6); msg("q2",18,M((12,4,24),-7,-40,4),st=2.6); msg("q3",19,M((11,33,34),-5,-40,-3),st=2.6); msg("q4",18,M((-11,-8,21),6,-40,3),st=2.6)
        else: route([(0,17),(0,2),(4,1.6),(9.8,1.6),(9.8,-5)],.42,.5); pin(9.8,-8.2,GRE,1.4,2.2); [pin(a,b,CUE,1.2) for a,b in((-14.2,31.8),(15,31.8),(-14,1.6))]
        camera((6,-88,98) if SHOT==4 else (-7,-86,92),(0,-1.5,0),24,roll=rad(-5 if SHOT==4 else 5))
    else:
        route([(0,17),(0,2),(4,1.6),(9.8,1.6),(9.8,-5)],.34,.5); pin(9.8,-8.2,GRE,1.2,2.4); pin(-14.2,31.8,CUE,1.2); pin(15,31.8,CUE,1.2); pin(-14,1.6,CUE,1.2); msg("a1",15,M((-6.5,-5,14.5),6,-36,-3),True,1.9); camera((3,-58,62),(1.5,3.5,2),30,roll=rad(-4))
if SHOT in(6,7,8,9):
    x0,x1=(9.2,15.2); y=-6.
    station(x0,y,True); station(x1,y,False)
    if SHOT==6: thecar(x1,y,0,.22); paint_finish(); msg("a2",4.3,M((x0+.6,y+.4,3.5),7,-3,0),True); msg("a2b",4.0,M((x1-.6,y+.6,5.3),-7,-3,0)); camera((12.2,y-17,4.6),(12.2,y,2.3),19.5)
    if SHOT==7: msg("a3",4.6,M((x0,y+.3,3.0),-10,-3,-2),True,2.3); camera((x0+2.2,y-9.6,3.7),(x0-.1,y,1.6),25)
    if SHOT==8:
        thecar(x0,y,0,.22); paint_finish(); msg("a4",4.2,M((x0,y-.5,3.55),6,-3,1),True,2.3)
        tk=[]; 
        for k in range(72):
            a=2*np.pi*k/72; R=3.62; tk.append(k)
        for grp,mm in(([k for k in tk if k<50],GRE),([k for k in tk if k>=50],mat("dim",(.05,.12,.16),.2,.4,em=.35,emc=(.2,.5,.8)))):
            V=[];
            for k in grp:
                a=np.pi/2-2*np.pi*k/72; V.append(boxes([((3.62,0,.26),(.52 if k%6==0 else .30,.09,.05))],mm,0,"tick",Matrix.Translation((x0,y,0))@Matrix.Rotation(a,4,"Z")))
        camera((x0-4.6,y-11.6,6.4),(x0,y,1.35),25)
    if SHOT==9: thecar(x0,y+.0,0,.22); paint_finish(); route([(x0,14),(x0,-2)],.05,.24); camera((x0+3.3,y-9.0,1.5),(x0+.1,y+.2,1.25),23); rain(x0,y-2,300)
    area((x0-4,y-5,4.5),(x0,y,.5),2.6,330,(.8,.9,1),.8); area((x1+3,y-4,4.5),(x1,y,.5),2.6,260,(1,.8,.62),.8); area((12,y+3,7),(12,y,0),5,420,(.55,.75,1),2)
if SHOT==10:
    boxes([((0,6,0),(60,.2,60))],mat("back",(.008,.032,.080),0,.7)); lg=lathe([(1e-3,0),(1.5,0)],mat("w",(1,1,1),0,.5),128); bpy.data.objects.remove(lg)
    pic("t/logo.png",3.1,3.1,-.02,M((0,0,1.35)),1.7)
    ph=np.linspace(0,2*np.pi*3,1600); R=1.86+.075*ph/(2*np.pi); q=np.stack([R*np.sin(ph),.05+0*ph,1.35+R*np.cos(ph)],1); cable(even(q,.012),up=(0,1,.0001),r=.036,ns=20,pitch=.42,trace=0)
    area((-3,-5,4),(0,0,1),2.4,420,(1,.92,.84)); area((4,-4,2),(0,0,1),2,220,(.6,.8,1)); area((0,4,1.2),(0,20,1.2),4,160,(.10,.34,1)); camera((0,-13.5,-.55),(0,0,-.55),26.5)
S.render.engine="CYCLES"; y_=S.cycles; y_.samples=SP; y_.use_adaptive_sampling=True; y_.adaptive_threshold=.03; y_.use_denoising=True; y_.max_bounces=6; y_.transparent_max_bounces=24; y_.sample_clamp_indirect=4; y_.caustics_reflective=False; y_.caustics_refractive=False
S.render.resolution_x=WD; S.render.resolution_y=WD*16//9; S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.render.filepath=OUT; S.render.image_settings.file_format="PNG"; bpy.ops.render.render(write_still=True)
