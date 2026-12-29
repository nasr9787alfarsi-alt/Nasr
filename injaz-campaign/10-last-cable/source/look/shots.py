"""usage: ASSETS=dir python3 shots.py SHOT(1-7) OUT.png WIDTH SPP"""
import os,sys
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"world.py")).read()) if "os" in globals() else exec(open(__file__.replace("shots.py","world.py")).read())
SH,OUT,WD,SP=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); U=.029; u=lambda p:tuple(x*U for x in p)
T=lambda x,y,r=0:Matrix.Translation((x,y,0))@Matrix.Rotation(r,4,"Z")
def campus_open(): # view towards +x, +y
    building(T(34,40),88,18,4,seed=1); building(T(96,2,-math.pi/2),84,18,5,seed=2)
    boxes([((40.28,0,.001),(75,2.50,.012))],GRAN,0,"lane"); boxes([((x,0,.002),(.35,60,.012)) for x in range(8,60,9)],GRAN,0,"bands")
    grass(5,32,8.2,14.8); grass(7,40,-13,-7); hedge(5.5,31,15.6); hedge(7.5,40,-13.8)
    for x in(-6.2,-1.2,3.8): solar_table(x,10.2+0*x)
    for i,(k,x,y,s) in enumerate([("jacaranda_tree",13,18.5,.44),("jacaranda_tree",27,19,.50),("jacaranda_tree",43,17,.42),("tree_small_02",8,12,1.25),("tree_small_02",18,11,1.45),("jacaranda_tree",56,14,.45),("jacaranda_tree",24,-10,.40),("jacaranda_tree",42,-10,.46),("jacaranda_tree",-6,21,.46),("tree_small_02",27,12,1.35),("jacaranda_tree",64,-14,.44)]): tree(k,x,y,s,i*1.9,.05)
def coil_tray(ring=WL): platform(False,ring,.040)
if SH=="1":
    daylight(238,30); paving_open(); platform(); campus_open(); car(6.0); camera(u((-140,-101,48)),u((56,-7,16)),23.5,7.0,8)
if SH=="2":
    daylight(222,34); paving(); hall(True,True); boxes([((-67,0,.002),(44,2.6,.010))],GRAN,0,"lane")
    x=np.linspace(-78,-20,6000); f=np.clip((-47-x)/12,0,1); f=f*f*(3-2*f); cable(even(np.c_[x,.40*np.sin((x+72.4)*.36)*f,np.full(6000,CR+.007)],.012),trace=3)
    for y in(4.0,8.9,13.8):
        for x in(-65.6,-60.2,-54.8):
            for s in(-1,1): solar_table(x,s*y,4,30,1.10,-math.pi/2)
    for s in(-1,1): grass(-48.6,-46.2,3.1 if s>0 else -12.1,12.1 if s>0 else -3.1); hedge(3,12.5,-46.0,.8,.6,.05,"y") if s>0 else hedge(-12.5,-3,-46.0,.8,.6,.05,"y")
    building(T(-14,34,0),70,18,4,seed=3); building(T(-14,-34,math.pi),70,18,4,seed=4)
    for i,(k,x,y,s) in enumerate([("jacaranda_tree",-43,18,.42),("jacaranda_tree",-41,-19,.45),("jacaranda_tree",-34,22,.5),("jacaranda_tree",-32,-23,.48),("tree_small_02",-49,16.5,1.4),("tree_small_02",-49,-16.8,1.5)]): tree(k,x,y,s,i*2.1)
    camera((-72.4,.12,.34),(-50,.0,1.75),22,1.6,10)
if SH=="3":
    daylight(238,34,sky=.9); bess_hall(); paving_open(); platform(); campus_open(); car(5.6)
    for x in(-30.6,-24.6,-18.6):
        for s in(-1,1): bess(x,s*3.22,math.radians(-90+s*51),.62,flip=s<0)
    x=np.linspace(-46,-4,3400); cable(even(np.c_[x,.10*np.sin((x+41)*.5),np.full(3400,CR+.004)],.012),trace=3)
    camera((-41.4,.0,1.28),(-22,0,1.20),19,9,8)
if SH=="4":
    daylight(238,34); paving_open(); coil_tray(); campus_open(); car(5.7)
    n=4.7; z=-.040+CR+.002; a=np.pi*1.0-2*np.pi*n; sp=spiral(n,z,a); e=sp[-1]; t=sp[-1]-sp[-2]; t/=np.linalg.norm(t); w=np.linspace(0,1,900)[1:,None]; p0=e; m0=t*1.5; p1=np.array([-1.9,-.62,CR+.007]); m1=np.array([-1.5,-.12,0]); h=(2*w**3-3*w*w+1)*p0+(w**3-2*w*w+w)*m0+(-2*w**3+3*w*w)*p1+(w**3-w*w)*m1; h[:,2]+=.20*np.sin(np.pi*np.clip(w[:,0]*1.0,0,1))**2; v=np.linspace(0,1,600)[1:,None]; g=p1+np.array([-1.5,-.12,0])*v*2.2
    cable(even(np.concatenate([sp,h,g]),.0045),ns=22,trace=3); q=spiral(TN,-.0385,a); q=q[len(sp):]; tt,aa,bb=frame(q); mesh("groove",*sweep(q,aa,bb,.0022,6),ALU,True)
    camera((-2.15,-.42,1.22),(.27,-.10,.13),24.5,2.2,5)
if SH=="5":
    W=bpy.data.worlds.new("w"); S.world=W; bg=next(x for x in W.node_tree.nodes if x.type=="BACKGROUND"); bg.inputs[0].default_value=(.012,.035,.075,1); bg.inputs[1].default_value=1.
    boxes([((0,0,-.36),(60,60,.7))],mat("navyfloor",(.008,.022,.050),0,.50,var=.06,Specular_IOR_Level=.22),0); boxes([((0,9,10),(60,.2,40))],mat("navyback",(.010,.035,.075),0,.8),0)
    coil_tray(GREEN); z0=-.040+CR+.002; coil(z0,trace=0); zr=.655
    car(0,clip=((-1.02,-2,-.2),(.86,2,.70))); ch=mat("chassis",(.16,.18,.21),.75,.36,var=.05)
    boxes([((-.08,0,.745),(1.86,1.80,.075))],ch,.012,"tray"); boxes([((-.08,s*.88,.715),(1.80,.05,.05)) for s in(-1,1)],ALU,.006); boxes([((x,s*.80,.703),(.05,.05,.012)) for x in np.arange(-.9,.8,.2) for s in(-1,1)],STEEL,.004)
    lathe([(1e-4,zr+.024),(RO+.05,zr+.024)],FER,256); lathe([(RO+.028,zr+.05),(RO+.028,zr-.012),(RO+.055,zr-.012),(RO+.055,zr+.05)],ALU,256,name="house"); lathe([(RO+.036,zr-.0125),(RO+.046,zr-.0125)],GREEN,256); coil(zr,up=-1,name="rx")
    boxes([((x,0,.43),(.03,1.70,.62)) for x in(-1.035,.875)],mat("bulk",(.020,.032,.055),0,.95,Specular_IOR_Level=.06),.008,"bulkhead"); boxes([((x,-.845,.43),(.045,.012,.60)) for x in(-1.035,.875)],ALU,.004,"edge")
    waves(z0+CR,zr-CR); field(z0+CR,zr-CR,power=0.,base=.05)
    glow=area((0,8.6,1.6),(0,20,1.6),9,1); bpy.data.objects.remove(glow); area((0,5.5,2.2),(0,9,1.8),5,420,(.28,.55,1),2.2)
    area((-2.4,-3.4,3.2),(0,0,.95),2.6,260,(1,.95,.88)); area((3.2,-2.6,1.6),(.8,0,.6),1.6,120,(.80,.90,1)); area((0,3.2,2.9),(0,0,.9),3.5,220,(.62,.80,1),.8)
    area((0,-1.5,.06),(0,.2,.68),2.6,9,(1,.86,.70),.5); area((0,.0,.02),(0,0,.68),.42,3.0,(1,.86,.70)); area((0,0,.625),(0,0,0),.42,1.6,(1,.86,.70)); area((0,1.7,.10),(0,0,.68),2.6,16,(1,.84,.68),.5); area((0,1.9,.60),(0,0,0),2.6,14,(1,.84,.68),.5); area((0,2.2,.55),(0,-.2,0),2.4,7,(1,.92,.84),.4)
    area((-2.9,-2.2,.7),(-1.5,-.9,.4),1.0,60,(1,.96,.9)); camera((-.20,-2.22,.345),(-.10,0,.46),13.6,1.9,11)
if SH=="6":
    daylight(238,30); paving_open(); coil_tray(); coil(-.040+CR+.002); campus_open(); car(-3.45,brake=2.5); camera((-5.3,-5.3,2.25),(-1.22,.0,.42),29,6.2,8)
if SH=="7": # copper turn that settles around the untouched logo (transparent picture, placed behind the text layout)
    W=bpy.data.worlds.new("w"); S.world=W; next(x for x in W.node_tree.nodes if x.type=="BACKGROUND").inputs[0].default_value=(.05,.08,.13,1); S.render.film_transparent=True
    th=np.linspace(0,2*np.pi*2.0,6000); r=1.0+.050*th/(2*np.pi)+.9*np.clip((th/(2*np.pi)-1.55)/.45,0,1)**2.2; a0=math.radians(-60); cable(even(np.c_[r*np.cos(a0+th),r*np.sin(a0+th),np.zeros(6000)],.006),ns=22,trace=2)
    area((-2,2.4,3),(0,0,0),1.2,170,(1,.93,.85)); area((2.6,-1.5,2),(0,0,0),1.,60,(.7,.85,1)); area((0,-3,2),(0,-1,0),2.5,60,(1,.8,.6),.4)
    c=camera((0,0,8),(0,0,0),50); c.rotation_euler=(0,0,0); c.data.type="ORTHO"; c.data.ortho_scale=1920/335.
if SH=="t":
    daylight(238,30); paving_open(); platform(); car(0); camera((-6,-5,1.5),(0,0,.4),50)
render(OUT,WD,SP)
