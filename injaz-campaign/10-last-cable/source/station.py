# Revised film: one solar charging station. Layout frames for the storyboard. PRELIMINARY, coils and gap enlarged for clarity, not to scale.
# usage: SHOT=1a|1b|2a|2b|3a|3b|3c|3d|4a|4b|5 film.py station OUT WIDTH SPP 0 0
SHOT=os.environ["SHOT"]; day=SHOT in("1a","1b","2a","2b","4a","4b"); CS=1.55
SKIN=mat("skin",(.62,.66,.70),.55,.26,coat=1); GLS=mat("gls",(.006,.009,.014),.0,.06,coat=1); TRIM=mat("trim",(.02,.022,.026),.2,.4); SLAB=mat("slab",(.05,.065,.09),0,.32,coat=.3); EDGE=mat("edge",(.22,.25,.29),.8,.3); SAND=mat("sand",(.50,.32,.20),0,.85); CELL=mat("cell",(.010,.028,.085),.4,.16,coat=1); FRAME=mat("frame",(.62,.65,.68),1,.3)
CLR=mat("clear",(.93,.97,1),0,.03,trans=1); MOD=mat("module",(.10,.12,.15),.5,.38)
def glow(n,c,e): return mat(n,(.02,.03,.03),0,.5,em=e,emc=c,fog=False)
WH=glow("wh",(.80,.90,1),5); GN=glow("gn",(.30,1,.16),3.2); RD=glow("rd",(1,.05,.03),2.5); WARM=glow("warm",(1,.72,.36),6)
def ghost(n,c,k): # x-ray body: transparent face-on, bright at the silhouette
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links.new; o=N["Material Output"]; w=N.new("ShaderNodeLayerWeight"); w.inputs[0].default_value=.22; t=N.new("ShaderNodeBsdfTransparent"); e=N.new("ShaderNodeEmission"); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=k; x=N.new("ShaderNodeMixShader"); L(w.outputs["Facing"],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); return m
def loft(X,zb,zt,wd,n,taper,m,name,K=72):
    q=np.linspace(0,2*np.pi,K,endpoint=False); c,s=np.cos(q),np.sin(q); V=[]
    for x,b,t,w in zip(X,zb,zt,wd): u=np.sign(s)*np.abs(s)**(2/n); y=np.sign(c)*np.abs(c)**(2/n)*w*(1-taper*(u+1)/2); V.append(np.stack([np.full(K,x),y,(b+t)/2+u*(t-b)/2],1))
    return mesh(name,np.concatenate(V),quads(len(X),K),m)
def cyl(p,r,d,m,rot=(math.pi/2,0,0),v=96):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=d,location=p,rotation=rot); o=bpy.context.object; o.data.materials.append(m); b=o.modifiers.new("b","BEVEL"); b.width=min(.5,d*.2); b.segments=3; bpy.ops.object.shade_smooth(); return o
def crv(xs,K,w=9): y=np.array([pch(K,x) for x in xs]); return y
def car2(M,lights=WH,x_ray=None):
    B=x_ray or SKIN; G=x_ray or GLS; O=[]
    X=76*np.sin(np.linspace(-math.pi/2,math.pi/2,170)); top=crv(X,[(-76,17),(-73,21),(-60,25.5),(-36,30.5),(0,33),(40,34.5),(62,35),(73,33),(76,26)]); bot=crv(X,[(-76,13),(-70,7.5),(-55,6),(55,6),(69,8),(76,18)]); w=27.5*np.clip(1-np.abs(X/76.0)**5.5,0,1)**.5
    b=loft(X,bot,top,w,3.6,.07,B,"body"); O.append(b)
    if not x_ray:
        for x in(-46,47):
            c=cyl((x,0,12.6),14.6,70,TRIM); c.hide_render=True; c.modifiers.clear(); m=b.modifiers.new("a","BOOLEAN"); m.operation="DIFFERENCE"; m.object=c; m.solver="EXACT"; O.append(c)
        O.append(box((0,0,13),(118,40,13),TRIM,1))
    Xc=np.linspace(-41,69,120); ct=crv(Xc,[(-41,28.5),(-30,34.5),(-12,43.2),(6,46.8),(22,46.2),(44,41),(60,36.5),(69,33.5)]); cb=np.full(120,24.); cw=crv(Xc,[(-41,15),(-28,21.5),(0,24.2),(35,23.4),(58,19),(69,12)]); O.append(loft(Xc,cb,ct,cw,3.2,.36,G,"cabin"))
    if not x_ray: # painted roof rails, door lines, lamps
        for sd in(-1,1):
            u=.62; k=(slice(4,116)); hz=(ct-cb)/2; z=(cb+ct)/2+u*hz*1.0; yy=sd*cw*(1-u**3.2)**(1/3.2)*(1-.36*(u+1)/2)*1.004; p=np.stack([Xc,yy,z],1)[k]; _,a_,b_=basis(p,np.array([0,0,1.])); O.append(mesh("rail",tubes(p,a_,b_,np.full(len(p),.75),10),quads(len(p),10),SKIN))
            for x0 in(-22,12,40): xx=np.full(30,float(x0)); zz=np.linspace(11,32.5,30); i=np.interp(x0,X,np.arange(170)); bb=np.interp(x0,X,bot); tt=np.interp(x0,X,top); ww=np.interp(x0,X,w); uu=(zz-(bb+tt)/2)/((tt-bb)/2); uu=np.clip(uu,-.98,.98); yy=sd*ww*(1-np.abs(uu)**3.6)**(1/3.6)*(1-.07*(uu+1)/2); p=np.stack([xx,yy,zz],1); O.append(mesh("door",*(lambda p:(tubes(p,np.tile([1.,0,0],(30,1)),np.tile([0,1.,0],(30,1)),np.full(30,.16),6),quads(30,6)))(p),TRIM))
        for sg,m_,xe,zl in((-1,lights,0,21.5),(1,RD,0,29)):
            yy=np.linspace(-22,22,80); ii=[]; 
            for y in yy: # wrap a light blade onto the nose and tail
                xs=X[X*sg>0]; bb=np.interp(xs,X,bot); tt=np.interp(xs,X,top); ww=np.interp(xs,X,w); uu=np.clip((zl-(bb+tt)/2)/np.maximum((tt-bb)/2,.01),-1,1); h=ww*(1-np.abs(uu)**3.6)**(1/3.6)*(1-.07*(uu+1)/2); g=xs[h>=abs(y)]; ii.append((g.max() if sg>0 else g.min())+sg*.15)
            p=np.stack([np.array(ii),yy,np.full(80,zl)],1); O.append(mesh("lamp",tubes(p,np.tile([1.,0,0],(80,1)),np.tile([0,0,1.],(80,1)),np.full(80,.55),8),quads(80,8),m_))
    for x in(-46,47):
        for sd in(-1,1):
            y=sd*22.6
            if x_ray: O.append(cyl((x,y,12.6),12.6,8,x_ray)); continue
            O+= [cyl((x,y,12.6),12.8,8.4,TYRE),cyl((x,y+sd*.3,12.6),10.1,8.3,TRIM),cyl((x,y+sd*4.4,12.6),2.0,.8,EDGE)]
            bpy.ops.mesh.primitive_torus_add(major_radius=9.9,minor_radius=.42,major_segments=96,location=(x,y+sd*4.25,12.6),rotation=(math.pi/2,0,0)); t=bpy.context.object; t.data.materials.append(EDGE); O.append(t)
            for k in range(10): a=k*2*math.pi/10; O.append(box((x+5.6*math.cos(a),y+sd*4.35,12.6+5.6*math.sin(a)),(8.2,.55,1.1),EDGE,.15,(0,-a,0)))
    for o in O: o.matrix_world=M@o.matrix_world if o.matrix_world!=Matrix.Identity(4) or True else o.matrix_world
    return O
def carat(x=0,y=0,z=0,yaw=0,**k): bpy.context.view_layer.update(); O=car2(Matrix.Identity(4),**k); bpy.context.view_layer.update(); M=Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,"Z"); [setattr(o,"matrix_world",M@o.matrix_world) for o in O]; return O
def bigcoil(z,flip=False): o,w=coil(0,flip); o.scale=(CS,CS,-CS if flip else CS); o.location=(0,0,z); return o,w*CS
def ringt(r,z,m,t=.22,a0=0,a1=2*math.pi): q=np.linspace(a0,a1,240); p=np.stack([r*np.cos(q),r*np.sin(q),np.full(240,z)],1); _,a,b=basis(p,np.array([0,0,1.])); return mesh("ringt",tubes(p,a,b,np.full(240,t),10),quads(240,10),m)
def line(p,m,r=.5): p=np.asarray(p,float); _,a,b=basis(p,np.array([.01,.02,1.])); return mesh("line",tubes(p,a,b,np.full(len(p),r),10),quads(len(p),10),m)
def poly(P,n=40,rad=3): # polyline with softened corners
    P=[np.array(q,float) for q in P]; o=[P[0]]
    for i in range(1,len(P)-1): a=P[i]+(P[i-1]-P[i])/np.linalg.norm(P[i-1]-P[i])*rad; b=P[i]+(P[i+1]-P[i])/np.linalg.norm(P[i+1]-P[i])*rad; o+=[(1-t)**2*a+2*t*(1-t)*P[i]+t*t*b for t in np.linspace(0,1,14)]
    return o+[P[-1]]
def station(ring=None,fill=4,flow=None):
    box((0,0,-2),(178,82,4),SLAB,.8); box((0,0,-3.2),(184,88,1.6),EDGE,.3) # platform
    for y in(-39.6,39.6): box((0,y,.06),(170,.5,.12),WH if ring is None else ring,0)
    cyl((0,0,-.9),20.6,2.2,TRIM,(0,0,0)); (bigcoil(.55) if SHOT in('4a','4b') else cyl((0,0,.2),18.4,.7,TRIM,(0,0,0))); ringt(19,.35,ring or WH) # the coil stays covered until the story reveals it
    a=math.radians(13); n=[] ; fr=[] # canopy: 3 x 6 framed panels, tilted towards the sun
    R_=Matrix.Translation((0,14,104))@Matrix.Rotation(a,4,"X"); cells=[]
    for i in range(6):
        for j in range(3):
            x=(i-2.5)*33; y=(j-1)*34; fr.append(((x,y,0),(32,33,1.4)))
            for u in range(6):
                for v in range(6): cells.append(((x+(u-2.5)*5.05,y+(v-2.5)*5.2,.82),(4.75,4.9,.14)))
    for L,m in((fr,FRAME),(cells,CELL),([((0,-17,-2.2),(200,2.4,3)),((0,17,-2.2),(200,2.4,3))],TRIM)): o=nboxes(L,m); o.matrix_world=R_
    for x in(-62,62): box((x,52,50),(6,6,104),TRIM,.8); box((x,34,100),(5,40,4),TRIM,.8,(a,0,0))
    # storage: a cabinet drawn like a battery, six real-looking modules behind glass, filled from below
    bx,by=0,58; box((bx,by+5,34),(46,14,72),TRIM,2); box((bx,by+5,72.5),(16,9,6),EDGE,1.2)
    for k in range(6): z=7+k*10.8; box((bx,by-2.6,z),(38,3,9.2),MOD,.5); box((bx,by-4.3,z),(33,.5,1.5),(ring or GN) if k<fill else TRIM,.2); [box((bx+s*15.5,by-4.4,z+2.8),(3,.5,1),EDGE,.1) for s in(-1,1)]
    if flow: line(poly([(0,60,112),(0,60,76)]),flow,.7); line(poly([(0,52,1),(0,52,.4),(0,20,.4)],rad=.3),flow,.45)
def desert():
    n=260; gx=np.linspace(-900,900,n); gy=np.linspace(-500,1500,n); X,Y=np.meshgrid(gx,gy); d=np.hypot(X/1.6,Y); u=np.sin(X*.0062+1.2*np.sin(Y*.0045)+.9); v=np.sin(X*.011-Y*.007+2); h=(1-np.sqrt(u*u+.03))*62+(1-np.sqrt(v*v+.05))*26; Z=-4+h*sa(150,620,d)
    i,j=np.meshgrid(np.arange(n-1),np.arange(n-1),indexing="ij"); mesh("sand",np.stack([X,Y,Z],-1).reshape(-1,3),np.stack([i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j],-1).reshape(-1,4),SAND)
    fog(.0007); fogcol((.46,.36,.40)); sky([(0,(.03,.045,.08)),(.49,(.40,.27,.24)),(.505,(.95,.55,.32)),(.54,(.48,.36,.42)),(.60,(.13,.20,.38)),(.74,(.022,.065,.18)),(1,(.006,.022,.075))])
S.render.use_motion_blur=False; C.max_bounces=8; C.transmission_bounces=8; step=lambda f:None; cable=None
if day:
    desert(); back=SHOT in("2a",)
    sun((-.75,-.45,.38) if SHOT!="2a" else (.25,.90,.22),3.6 if SHOT!="2a" else 4.5,(1,.70,.45),.03); area((-70,-150,70),(0,0,15),90,90000,(.75,.86,1),40); area((0,20,92),(0,10,0),120,22000,(.85,.93,1),40)
if SHOT=="1a": station(fill=0); carat(-128,-3,-2.2); K=((-345,-108,28),(-88,2,38),34,215,.0004)
if SHOT=="1b":
    station(fill=0); carat()
    p=poly([(-34,-62,-1),(-34,-62,13),(-34,-60,20),(-34,-53,20)],rad=4); t=np.linspace(0,1,120); P_=np.array(p); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P_,axis=0),axis=1))]; P_=np.stack([np.interp(t*s[-1],s,P_[:,k]) for k in range(3)],1); line(P_,RUB,1.15); cyl((-34,-51.5,20),2.1,5,STEEL,(math.pi/2,0,0)); cyl((-34,-62,-3.4),3.8,2,EDGE,(0,0,0)); P_=0
    K=((-196,-150,38),(-4,-4,36),33,235,.0004)
if SHOT=="2a": station(fill=0); K=((-52,-120,142),(12,60,106),26,150,.0004); bpy.ops.mesh.primitive_uv_sphere_add(radius=46,location=(330,1300,215),segments=64,ring_count=32); bpy.context.object.data.materials.append(glow("sun",(1,.74,.46),9)); area((40,260,190),(0,20,104),120,900000,(1,.72,.45),60)
if SHOT=="2b": station(flow=WARM); K=((-30,-86,50),(0,50,48),27,130,.0004); area((-30,-20,60),(0,58,34),30,26000,(.8,.9,1),30)
if SHOT=="4a": station(ring=GN,fill=5); carat(lights=GN); K=((-190,-128,22),(-2,0,34),34,225,.0004)
if SHOT=="4b": station(); carat(-205,-14,-2.4,math.radians(-7)); K=((118,-62,62),(-95,8,18),29,240,.0004)
if not day:
    sky([(0,(.004,.010,.022)),(.46,(.010,.028,.062)),(.60,(.018,.055,.12)),(1,(.05,.11,.20))])
    area((-70,-90,80),(0,0,10),60,70000,(.78,.88,1),30); area((90,-40,40),(0,0,10),30,42000,(1,.78,.56),40); area((0,90,60),(0,0,20),90,60000,(.5,.72,1),40)
if SHOT=="3a": # platform seen from above: the last cable has wound itself into the lower coil
    box((0,0,-2),(178,82,4),SLAB,.8); [box((0,y,.06),(170,.5,.12),WH,0) for y in(-39.6,39.6)]; cyl((0,0,-.9),20.6,2.2,TRIM,(0,0,0)); bigcoil(.9); ringt(19,.35,WH); q=np.linspace(0,1,90); line(np.stack([15.2+30*q,-1+4*np.sin(q*3),.9+0*q],1),RUB,.95); K=((-14,-62,66),(1,2,0),40,90,.0004)
if SHOT in("3b","3c","3d"): # exploded view: platform coil below, vehicle coil above, a clear gap between
    zr=34 if SHOT=="3b" else 27
    box((0,16,-6),(110,84,10),SLAB,.6); cyl((0,0,-.9),20.6,2.4,TRIM,(0,0,0)); bigcoil(1.0); ringt(18.6,.35,WH if SHOT!="3d" else GN,.32)
    bigcoil(zr,True); PL=mat("plate",(.16,.19,.23),.7,.35); cyl((0,0,zr+2.1),18.6,2.0,PL,(0,0,0)); ringt(18.6,zr+.9,WH if SHOT!="3d" else GN,.2)
    carat(0,0,zr-2 if SHOT=="3b" else zr+2,x_ray=ghost("ghost",(.30,.52,.80),.42 if SHOT=="3b" else .16))
    area((-30,-55,12),(0,0,zr),26,16000,(1,.90,.80),6); area((40,-40,6),(0,0,zr),18,9000,(.7,.85,1),6); area((-10,-40,zr-6),(0,0,0),16,5000,(1,.92,.84),5)
    if SHOT=="3d": # the magnetic field, drawn only where it crosses the gap
        F=mat("flux",(.05,.1,.04),0,.5,em=1.1,emc=(.32,1,.18),fog=False); z=np.linspace(2.2,zr-1.4,90); u=(z-z[0])/(z[-1]-z[0]); bow=4*u*(1-u)
        for n_,r0,bw,rad in((5,2.6,1.0,.075),(11,6.0,2.4,.075)):
            for k in range(n_): a=(k+.35)*2*math.pi/n_; rr=r0+bw*bow*.6; p=np.stack([rr*math.cos(a),rr*math.sin(a),z],1); _,a_,b_=basis(p,np.array([.01,.02,1.])); mesh('flux',tubes(p,a_,b_,np.full(90,rad),10),quads(90,10),F)
    K=((-150,-172,26),(-4,0,32),32,228,.0004) if SHOT=="3b" else ((-20,-74,15.5),(0,0,14.5),35,76,.0004)
if SHOT=="5": bigcoil(.9); ringt(19,.35,WH); box((0,0,-1),(400,400,1),SLAB,0); K=((0,-.01,150),(0,0,0),50,150,.0001)
for o_ in bpy.data.objects:
    if o_.type=="LIGHT": o_.visible_camera=False
camkeys(lambda f:look(K[0],K[1],(0,0,1),K[2],K[3],K[4]),0); run(0,step)
