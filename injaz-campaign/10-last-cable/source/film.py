"""The Last Cable: rough animated previews. PRELIMINARY. usage: film.py chase|coil OUT WIDTH SPP first last [comma,frames]
1 unit is about 3 cm: the 'giant' cable is an ordinary charging cable seen from very close."""
exec(open(__file__.replace('film.py','scene.py')).read())
import os
from mathutils import Matrix
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def sa(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def pch(K,t): # monotone cubic through (time,value) keys
    x=np.array([k[0] for k in K],float); y=np.array([k[1] for k in K],float); h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x))
    for i in range(1,len(x)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    t=min(max(t,x[0]),x[-1]); i=min(int(np.searchsorted(x,t,side="right"))-1,len(h)-1); u=(t-x[i])/h[i]
    return float((2*u**3-3*u*u+1)*y[i]+(u**3-2*u*u+u)*h[i]*m[i]+(-2*u**3+3*u*u)*y[i+1]+(u**3-u*u)*h[i]*m[i+1])
RUB=mat("rubber",(.006,.007,.009),0,.34,coat=.25); STEEL=mat("steel",(.70,.72,.75),1,.2); PAINT=mat("paint",(.004,.006,.010),.3,.22,coat=1); TYRE=mat("tyre",(.01,.01,.012),0,.7); HUB=mat("hub",(.012,.014,.018),.3,.45); GLASS=mat("floor",(.004,.009,.018),0,.17); CONC=mat("concrete",(.10,.105,.12),0,.75,bump=.6)
def sun(d,power,col,ang):
    l=bpy.data.lights.new("s","SUN"); l.energy=power; l.color=col; l.angle=ang; o=bpy.data.objects.new("s",l); o.rotation_euler=(-Vector(d)).to_track_quat("-Z","Y").to_euler(); S.collection.objects.link(o)
def nboxes(L,m,rx=0): # many boxes in one mesh
    b=np.array([[x,y,z] for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); q=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]]); c,s=math.cos(rx),math.sin(rx); V=[]
    for ce,si,*off in L:
        v=b*np.array(si)+(np.array(off[0]) if off else 0); v=np.stack([v[:,0],v[:,1]*c-v[:,2]*s,v[:,1]*s+v[:,2]*c],1); V.append(v+np.array(ce))
    return mesh("boxes",np.concatenate(V),(q[None]+8*np.arange(len(L))[:,None,None]).reshape(-1,4),m,False)
def car(M): # dark placeholder silhouette, NOT the final vehicle
    X=np.linspace(-75,75,140); H=np.interp(X,[-75,-71,-52,-28,2,32,58,70,75],[21,28,32,45,48,42,32,27,18]); H=np.convolve(np.pad(H,6,mode="edge"),np.ones(13)/13,"valid"); Wd=26*(1-np.abs(X/79)**5)**.6; q=np.linspace(0,2*np.pi,56,endpoint=False); V=[]
    for x,h,w in zip(X,H,Wd):
        zc=(h+6)/2; hz=(h-6)/2; c,s=np.cos(q),np.sin(q); y=np.sign(c)*np.abs(c)**.55*w; z=zc+np.sign(s)*np.abs(s)**.6*hz; y=y*(1-.34*sa(26,48,z)); V.append(np.stack([np.full(56,x),y,z],1))
    i,j=np.meshgrid(np.arange(139),np.arange(56),indexing="ij"); a=i*56; b=(i+1)*56; o=[mesh("car",np.concatenate(V),np.stack([a+j,a+(j+1)%56,b+(j+1)%56,b+j],-1).reshape(-1,4),PAINT)]
    for x in(-46,46):
        for y in(-22,22):
            for r,d,m in((16.5,9,TYRE),(11.6,9.5,STEEL),(11.25,9.8,HUB)): bpy.ops.mesh.primitive_cylinder_add(vertices=72,radius=r,depth=d,location=(x,y,16.5),rotation=(math.pi/2,0,0)); w=bpy.context.object; w.data.materials.append(m); o.append(w)
    for k in o: k.matrix_world=M@k.matrix_world
    return o
def basis(p,up):
    t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; a=np.cross(t,up); a/=np.linalg.norm(a,axis=1)[:,None]+1e-9; return t,a,np.cross(a,t)
def tubes(c,a,b,r,k): # c (n,3), radius array r -> (n*k,3)
    q=np.linspace(0,2*np.pi,k,endpoint=False); return (c[:,None]+r[:,None,None]*(np.cos(q)[None,:,None]*a[:,None]+np.sin(q)[None,:,None]*b[:,None])).reshape(-1,3)
def quads(n,k,copies=1):
    i,j=np.meshgrid(np.arange(n-1),np.arange(k),indexing="ij"); j2=(j+1)%k; f=np.stack([i*k+j,i*k+j2,(i+1)*k+j2,(i+1)*k+j],-1).reshape(-1,4); return (f[None]+(np.arange(copies)*n*k)[:,None,None]).reshape(-1,4)
class Live: # mesh whose vertices are a function of time; a shape key carries it to the next frame for true motion blur
    def __init__(s,name,m): s.n=name; s.m=m; s.o=None
    def set(s,v0,v1,f,fr):
        if s.o: me=s.o.data; bpy.data.objects.remove(s.o); bpy.data.meshes.remove(me)
        s.o=mesh(s.n,v0,f,s.m); s.o.shape_key_add(name="b"); k=s.o.shape_key_add(name="n"); k.data.foreach_set("co",np.asarray(v1,np.float32).ravel()); k.slider_min=-1; k.slider_max=2
        k.value=-1; k.keyframe_insert("value",frame=fr-1); k.value=1; k.keyframe_insert("value",frame=fr+1)
        try: fc=s.o.data.shape_keys.animation_data.action.fcurves
        except AttributeError: fc=[c for l in s.o.data.shape_keys.animation_data.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves]
        for c in fc:
            for kp in c.keyframe_points: kp.interpolation="LINEAR"
def jacket(p,sm,r,up,flare=None): # woven sleeve
    t,a,b=basis(p,up); n=24; rr=np.full(len(p),r) if flare is None else r*flare; out=[tubes(p,a,b,rr*.94,24)]; ph=sm/(r*5.)*np.pi
    for d in(1,-1):
        for i in range(n): q=2*np.pi*i/n+d*ph; w=rr*(.965+.02*np.sin(q*n/2)); c=p+(np.cos(q)*w)[:,None]*a+(np.sin(q)*w)[:,None]*b; out.append(tubes(c,a,b,np.full(len(p),r*.056),5))
    return np.concatenate(out),np.concatenate([quads(len(p),24),quads(len(p),5,2*n)+len(p)*24])
def look(p,t,up,lens,focus,k):
    p,t,up=Vector(p),Vector(t),Vector(up); z=(p-t).normalized(); x=up.cross(z).normalized(); y=z.cross(x); m=Matrix((x,y,z)).transposed().to_4x4(); m.translation=p; return m,lens,focus,k
def camkeys(fn,N):
    last=None
    for f in range(-1,N+2):
        m,lens,fo,k=fn(f); co.location=m.translation; e=m.to_euler() if last is None else m.to_euler("XYZ",last); last=e; co.rotation_euler=e; cam.lens=lens; cam.dof.focus_distance=fo; cam.dof.aperture_fstop=lens/1000/(2*k*fo)
        for o,pn in((co,"location"),(co,"rotation_euler"),(cam,"lens"),(cam.dof,"focus_distance"),(cam.dof,"aperture_fstop")): o.keyframe_insert(pn,frame=f)
S.render.use_motion_blur=True; S.render.motion_blur_shutter=.5; C.max_bounces=5; C.glossy_bounces=3; C.adaptive_threshold=.04
def fogcol(c):
    for m in bpy.data.materials:
        if m.node_tree:
            for n in m.node_tree.nodes:
                if n.type=="EMISSION": n.inputs[0].default_value=(*c,1)
def run(N,step):
    X=[int(a) for a in sys.argv[7].split(",")] if len(sys.argv)>7 else (range(FR[0],FR[1]+1) if FR[1]>=FR[0] else range(FR[0],FR[1]-1,-1))
    for f in X:
        o=f"{OUT}{f:04d}.png"
        if os.path.exists(o): continue
        step(f); go(o,f)
exec(open(__file__.replace('film.py',MODE+'.py')).read())
