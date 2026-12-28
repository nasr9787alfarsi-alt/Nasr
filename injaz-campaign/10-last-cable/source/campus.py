# technology campus: glass buildings with integrated solar, stone paving, trees, hedges and water. All built here, no bought assets.
def foliage(name,cl,n,size,m,seed=1): # leaves scattered on the shells of overlapping clumps: cl = (x,y,z,rx,ry,rz)
    g=np.random.default_rng(seed); cl=np.array(cl,float); w=(cl[:,3]*cl[:,4]*cl[:,5])**(2/3); k=g.choice(len(cl),n,p=w/w.sum()); d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1)[:,None]; p=cl[k,:3]+d*cl[k,3:]*(g.random(n)**.35)[:,None]
    nr=d+g.normal(0,.6,(n,3)); nr/=np.linalg.norm(nr,axis=1)[:,None]; a=np.cross(nr,g.normal(size=(n,3))); a/=np.linalg.norm(a,axis=1)[:,None]; b=np.cross(nr,a); s=size*g.uniform(.6,1.3,n)[:,None]
    v=np.stack([p-a*s,p+b*s*.55,p+a*s,p-b*s*.55],1).reshape(-1,3); f=np.arange(4*n).reshape(-1,4); return mesh(name,v,f,m,False)
CAMP=[]
def cmat(*a,**k): m=mat(*a,**k); CAMP.append(m); return m
def campus():
    STONE=cmat("stone",(.40,.41,.42),0,.42,bump=.02); SEAM=cmat("seam_",(.16,.17,.18),0,.7); LAWN=cmat("lawn",(.055,.13,.035),0,.85); LEAF=cmat("leaf",(.075,.17,.045),0,.55); LEAF2=cmat("leaf2",(.10,.20,.055),0,.55); BARK=cmat("bark",(.13,.095,.07),0,.85)
    GWALL=cmat("gwall",(.035,.075,.11),.55,.045,coat=1); MULL=cmat("mull",(.55,.58,.61),.9,.3); WHT=cmat("white",(.74,.75,.75),0,.38); INT=cmat("interior",(.3,.25,.2),0,.5,em=.55,emc=(1,.80,.56)); WAT=cmat("water",(.010,.035,.05),0,.035,coat=1); PVB=cmat("pvb",(.012,.030,.085),.4,.15,coat=1); ROAD=cmat("road",(.13,.14,.15),0,.5,bump=.03); CURB=cmat("curb",(.62,.63,.63),0,.45)
    box((0,0,-5),(6000,6000,2),STONE,0); L=[]
    for k in range(-14,15): L.append(((k*60,0,-3.97),(.5,1800,.06)))
    for k in range(-15,16): L.append(((0,k*60,-3.97),(1700,.5,.06)))
    nboxes(L,SEAM); box((-640,-6,-3.95),(1040,96,.16),ROAD,0); box((520,-6,-3.95),(780,96,.16),ROAD,0)
    for y in(-56,44): box((-640,y,-3.2),(1040,3,1.8),CURB,.3); box((560,y,-3.2),(700,3,1.8),CURB,.3)
    def building(cx,cy,w,d,h,fl,rot=0,solar=True): # curtain wall facing -y
        M=Matrix.Translation((cx,cy,-4))@Matrix.Rotation(rot,4,"Z"); O=[nboxes([((0,0,h/2),(w,d,h))],GWALL)]; fh=h/fl
        O.append(nboxes([((0,-d*.03-5,k*fh),(w+26,d+22,7)) for k in range(1,fl+1)],WHT)); O.append(nboxes([((x,-d/2-1.2,h/2),(1.6,3.2,h)) for x in np.arange(-w/2,w/2+1,44)]+[((0,-d/2-1.2,k*fh+fh*.62),(w,2.4,1.2)) for k in range(fl)],MULL))
        O.append(nboxes([((x,-d/2-.35,k*fh+fh*.80),(37,.4,fh*.10)) for k in range(fl) for x in np.arange(-w/2+22,w/2-10,44) if rng.random()<.72],INT))
        if solar: # solar glass built into the spandrels and a tilted solar roof
            O.append(nboxes([((x,-d/2-2.2,k*fh-13),(41,.8,17)) for k in range(1,fl+1) for x in np.arange(-w/2+22,w/2-10,44)],PVB)); O.append(nboxes([((x,-d*.12+j*46,h+24),(56,42,1.6)) for x in np.arange(-w/2+34,w/2-20,62) for j in range(3)],PVB,.30)); O.append(nboxes([((x,-d*.12+46,h+10),(3,3,24)) for x in np.arange(-w/2+34,w/2-20,124)],MULL))
        O.append(nboxes([((x,-d/2-16,h/2),(4.5,4.5,h)) for x in np.arange(-w/2+22,w/2,176)],WHT))
        for o in O: o.matrix_world=M
    building(250,640,1150,260,300,3); building(-820,700,620,280,430,4,.10); building(-1650,-60,900,260,340,3,math.pi/2-.05); building(1500,150,820,260,300,3,-math.pi/2+.1)
    for c,s in(((60,330,-3.4),(760,120,2.6)),((-430,250,-3.4),(330,150,2.6)),((-620,-220,-3.4),(720,170,2.6)),((560,260,-3.4),(300,130,2.6))): box(c,s,LAWN,.8); box((c[0],c[1],-3.9),(s[0]+8,s[1]+8,1.8),CURB,.4)
    box((60,215,-3.6),(620,64,1.2),WAT,0); box((60,215,-3.9),(630,74,1.4),CURB,.3)
    tr=[(0,0,0,1)]; cl=[(0,0,128,46,46,38),(-26,12,108,34,32,26),(28,-10,112,34,34,27),(4,26,150,30,30,26),(-10,-24,146,30,28,24),(16,8,168,24,24,20)]
    t1=foliage("tree1",cl,9000,3.4,LEAF,1); t2=foliage("tree2",[(a*.8,b*.9,c*.94,d*.9,e_*.9,f*1.1) for a,b,c,d,e_,f in cl],8000,3.2,LEAF2,2); q=np.linspace(0,1,14); tk=line(np.stack([2*np.sin(q*4),1.5*np.sin(q*3),q*112],1),BARK,3.0)
    pos=[(-300,300),(-130,352),(80,338),(250,350),(400,330),(560,300),(690,270),(-470,300),(-560,240),(-420,-190),(-600,-215),(-790,-195),(-960,-215),(-700,120),(-900,125),(-1080,120),(-1150,-190),(760,-190),(930,-170),(860,230)]
    for i,(x,y) in enumerate(pos):
        for src in((t1,t2)[i%2],tk): o=src.copy(); S.collection.objects.link(o); s=.85+.4*((i*37)%10)/10; o.location=(x,y,-3); o.rotation_euler=(0,0,i*1.7); o.scale=(s,s,s*1.04)
    for o in(t1,t2,tk): o.location=(0,0,-2000)
    h=foliage("hedge",[(x,0,3+2.5*math.sin(x),16,10,9) for x in range(-150,151,14)],14000,2.0,LEAF2,3)
    for x,y in((60,268),(-430,166),(560,186),(-500,-128),(-800,-128),(400,268)): o=h.copy(); S.collection.objects.link(o); o.location=(x,y,-2)
    h.location=(0,0,-2000)
    for x in range(-1100,900,170): # slim path lights
        if abs(x)>150: box((x,72,8),(2.4,2.4,24),MULL,.3); box((x,72,19),(2.6,2.6,2.2),INT,.2)
SKYD=[(0,(.10,.13,.17)),(.49,(.55,.60,.66)),(.505,(.98,.86,.74)),(.54,(.66,.76,.90)),(.62,(.27,.46,.78)),(.76,(.085,.22,.52)),(1,(.03,.10,.32))]
def daylight():
    campus(); fog(0); [setattr([n for n in m.node_tree.nodes if n.type=="MATH" and n.operation=="MULTIPLY" and not n.inputs[1].is_linked][0].inputs[1],"default_value",-.00028) for m in CAMP]; fogcol((.70,.78,.90)); sky(SKYD)
    sun((-.80,-.46,.42),4.4,(1,.80,.60),.03); area((-120,-170,90),(0,0,15),110,90000,(.80,.89,1),50); area((0,20,92),(0,10,0),120,12000,(.88,.94,1),40)
def campus_fade(f0,f1,NF,ss): # the campus recedes into clean navy so only the technology remains
    A=[[q.color[i] for i in range(3)] for q in E]; B=[(.004,.012,.028),(.016,.042,.085),(.022,.058,.115),(.020,.060,.125),(.022,.066,.14),(.026,.078,.165),(.03,.09,.19)]
    T_=[([n for n in m.node_tree.nodes if n.type=="MATH" and n.operation=="MULTIPLY" and not n.inputs[1].is_linked][0],[n for n in m.node_tree.nodes if n.type=="EMISSION"][0]) for m in CAMP]; c0=(.70,.78,.90); c1=(.018,.050,.10)
    for f in range(-1,NF+2):
        u=ss(f0,f1,f)
        for q,a,b in zip(E,A,B): q.color=(*[a[i]*(1-u)+b[i]*u for i in range(3)],1); q.keyframe_insert("color",frame=f)
        for mu,ec in T_:
            for s_,v in((mu.inputs[1],-.00028-.12*u**3),(ec.inputs[0],(*[c0[i]*(1-u)+c1[i]*u for i in range(3)],1)),(ec.inputs[1],.75+.25*u)): s_.default_value=v; s_.keyframe_insert("default_value",frame=f)
