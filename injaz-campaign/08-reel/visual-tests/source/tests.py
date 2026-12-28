exec(open(__file__.replace('tests.py','scene.py')).read())
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
if MODE=="world":   # storyboard shot 1: the copper sky slides over the copper ground
    sky(HORIZON); coil(0); coil(G,True,(4.6,-2.2)); lathe([(0,-.02-wr),(60,-.02-wr)],DARK)
    dust(2600,wr*.6,G*.8); fog(.016)
    area((-24,26,4),(0,0,1),9,3000,(1,.70,.42),3); area((-9,-7,.9),(1,-4,G),3,130,(1,.60,.34)); area((-2,-14,2.2),(0,-6,0),4,40,(1,.66,.42))
    aim((-1.2,-9.55,wr+.50),(.2,-3.6,1.62),14,3.0,.003); go(OUT)
if MODE=="coils":   # Tx + Rx, neutral technical view
    sky(STUDIO); base(); coil(0); coil(G,True); leads(0,1); leads(G,1); box((0,0,-P["base_h"]-.5),(400,400,1),DARK,0); field(0,26,.13,.026)
    area((-30,-26,34),(0,0,0),20,15000,(1,.95,.9)); area((34,22,16),(0,0,1),16,5000,(.55,.75,1)); area((0,34,9),(0,0,1),30,4000,(1,.75,.5),6); area((-10,-44,6),(0,0,1.5),14,3800,(1,.85,.7),5)
    aim((-22,-92,37),(1.6,0,-.2),60,97,.0035); go(OUT)
if MODE=="gap":     # storyboard shot 4: energy crossing, seen from inside
    sky(HORIZON); coil(0); coil(G,True); lathe([(0,-.02-wr),(60,-.02-wr)],DARK); field(0,26,.075,.015); dust(500,wr*.6,G*.7); fog(.014)
    area((-24,26,4),(0,0,1),9,2600,(1,.70,.42),3); area((-7,-13,1.5),(0,0,1.5),3,330,(1,.62,.36),1.5); area((10,-10,1.5),(0,0,1.5),3,160,(.6,.8,1),1.5)
    aim((-.6,-9.3,1.18),(0,0,1.62),17,6.3,.003); go(OUT)
if MODE in("reveal","blk"):
    sky(HORIZON); tx,_=coil(0); rx,_=coil(G,True); tx.rotation_euler.z=rx.rotation_euler.z=math.pi; base(); leads(0,-1); leads(G,-1); fl=field(0,26,.085,.016); dust(900,wr*.6,G*.7,.004,.011)
    zf=-P["base_h"]; PLC=mat("placeholder",(.30,.33,.37),0,.55); PLT=mat("tyre",(.022,.024,.028),0,.75); YEL=mat("yellow",(.85,.52,.01),0,.5); BLK=mat("black",(.01,.01,.012),0,.5); SGN=mat("sign",(.33,.35,.38),0,.6); SCR=mat("screen",(.01,.03,.3),0,.2,em=1.2,emc=(.02,.08,.9))
    ACR=mat("acrylic",(.80,.90,.96),0,.06,alpha=.06,coat=1)
    box((0,-12,zf-.6),(400,400,1.2),DARK,0); box((0,-14,zf-.2),(58,92,.5),BLK,.1)
    for x in(-27.6,27.6):
        for i in range(12): box((x,-56+i*7.4,zf+.15),(2.8,3.7,.3),YEL,.05)
    for i in range(7): box((-23+i*7.6,30.5,zf+.15),(3.8,2.8,.3),YEL,.05)
    box((0,37,16),(34,1.2,40),SGN,.3); box((0,36.2,26),(24,.6,10),BLK,.2); box((0,35.8,26),(20,.3,7),SCR,.05)
    hz=G+2.2; box((0,-11,hz+.4),(26,60,.7),ACR,.3); box((0,-11,hz+6),(20,40,.6),ACR,.3)
    for x in(-9,9):
        for y in(-28,6): box((x,y,hz+3.2),(1.1,1.1,5.4),PLC,.1)
    box((0,-26,hz+8.2),(17,13,3.6),PLC,.6); box((0,-3,hz+7.4),(13,17,1.6),PLC,.3)
    R=P["wheel_r"]
    for x in(-P["track"],P["track"]):
        for y in P["wheel_y"]:
            bpy.ops.mesh.primitive_torus_add(major_radius=R-2.0,minor_radius=2.0,major_segments=96,minor_segments=24,location=(x,y,zf+R),rotation=(0,math.pi/2,0)); t=bpy.context.object; t.scale=(1,1,1.7); bpy.ops.object.shade_smooth(); t.data.materials.append(PLT)
            bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=R-2.6,depth=3.4,location=(x,y,zf+R),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(PLC)
            for i in range(30): a=i*2*math.pi/30; box((x,y+(R-.12)*math.sin(a),zf+R+(R-.12)*math.cos(a)),(5.0,.75,.5),PLT,.08,(-a,0,0))
    lights=[area((-24,26,4),(0,0,1),9,2600,(1,.70,.42),3),area((13,-5,1.6),(0,0,1.5),3,420,(1,.62,.36),1.5)]
    stu=[area((60,-70,90),(0,-8,0),40,90000,(1,.95,.9)),area((-80,30,50),(0,-5,5),40,42000,(.45,.68,1)),area((90,30,20),(0,-5,4),24,24000,(1,.72,.45)),area((40,-10,4),(0,0,1),8,2600,(1,.8,.6),3)]; pw=[l.data.energy for l in stu]
    N=132; dl=P["R_out"]
    def pose(f):
        u=f/119; e=ss(0,1,u); e=.22*u+.78*e
        # travel from C grows exponentially, so apparent speed stays constant while scale changes
        d=8.1*(182/8.1)**(e**1.75); g=math.log(d/8.1)/math.log(182/8.1); az=lerp(-6,10.6,ss(.02,.27,g)); az=lerp(az,-50,ss(.47,1,g)); el=lerp(0,23,ss(.47,1,g))
        z0=lerp(wr+.33,1.5,ss(.0,.34,u)); a=math.radians(az); h=math.radians(el)
        p=(d*math.cos(h)*math.cos(a),d*math.cos(h)*math.sin(a),z0+d*math.sin(h))
        ty=lerp(0,-3,ss(.66,1,u)); tz=lerp(1.25,1.5,ss(0,.4,u)); tz=lerp(tz,9,ss(.68,1,u)); lens=lerp(14,20,ss(.1,.45,g)); lens=lerp(lens,40,ss(.45,1,g))
        foc=lerp(1.3,max(d-7,1.5),ss(0,.42,u)); return p,(0,ty,tz),lens,foc,lerp(.002,.0085,ss(.42,.8,u))*(1-.45*ss(.85,1,u)),u
    S.render.use_motion_blur=True; S.render.motion_blur_shutter=.45
    def key(o,p,f): o.keyframe_insert(p,frame=f)
    for f in range(N):
        p,t,l,fo,k,u=pose(f); prev=co.rotation_euler.copy(); aim(p,t,l,fo,k)
        if f: co.rotation_euler.make_compatible(prev)
        key(co,"location",f);key(co,"rotation_euler",f);key(cam,"lens",f);key(cam.dof,"focus_distance",f);key(cam.dof,"aperture_fstop",f)
    import os; print('POSE',[(f,[round(c,1) for c in pose(f)[0]]) for f in range(0,120,8)],flush=True) if FR[0]==0 else None
    X=sorted(int(a) for a in sys.argv[7].split(",")) if len(sys.argv)>7 else range(FR[0],FR[1]+1)
    C.max_bounces=5; C.glossy_bounces=3; C.adaptive_threshold=.04
    if FR[1]<FR[0]: X=range(FR[0],FR[1]-1,-1)   # second worker runs backwards; both skip finished frames
    for f in X:
        import os
        o=f"{OUT}{f:04d}.png"
        if os.path.exists(o): continue
        u=min(1,f/119); fog(.014*(1-ss(.30,.56,u))); s=ss(.36,.72,u)
        sky([(a,tuple(lerp(x,y,s) for x,y in zip(c,c2))) for (a,c),c2 in zip(HORIZON,[(.002,.005,.012),(.004,.011,.026),(.008,.022,.05),(.011,.03,.065),(.014,.036,.078),(.02,.05,.1),(.02,.05,.11)])])
        for l,p in zip(stu,pw): l.data.energy=1.7*p*ss(.36,.66,u)+.001
        lights[0].data.energy=2600*(1-s); lights[1].data.energy=420*(1-ss(.3,.5,u))+.001
        go(o,f)
if MODE=="top":     # storyboard shot 8: coil from above; one soft light sweep, then dark
    for f in range(FR[0],FR[1]+1):
        if f==FR[0]:
            sky([(0,(.001,.012,.05)),(1,(.001,.012,.05))]); W.node_tree.nodes["Background"].inputs[1].default_value=.35; coil(0); NAVY=mat("navy",(.0004,.0137,.0497),0,.8,fog=False); box((0,0,-wr-.5),(400,400,1),NAVY,0)
            key=area((0,0,30),(0,0,0),8,1,(1,.9,.8),30); cam.dof.use_dof=False; cam.lens=85; co.location=(0,0,100*1.0); co.rotation_euler=(0,0,0); cam.type="ORTHO"; cam.ortho_scale=20*1920/WANT if (WANT:=612) else 0
        t=f/33; a=lerp(-1.05,1.05,t); key.location=(34*math.sin(a),-10,34*math.cos(a)); key.rotation_euler=(Vector((0,0,0))-key.location).to_track_quat("-Z","Y").to_euler(); key.data.energy=6500*math.sin(math.pi*min(1,.12+t*.88))**.7
        go(f"{OUT}{f:04d}.png")
