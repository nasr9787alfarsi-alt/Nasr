"""Second edit of the animation: revised scenes, motivated joins, clean logo reveal. Timing stays open until the voice is approved.
usage: python3 edit2.py SHOTDIR PLATES RING.png OUTDIR [scene numbers]   -> one motion test per scene, each with its way into the next one"""
import sys,os,subprocess,numpy as np,cv2
D,PL,RING,OUT=sys.argv[1:5]; W,H,FPS=540,960,24
LN=[96,88,96,112,144,120,140]; AT=[sum(LN[:i]) for i in range(8)] # scene starts; 7 = logo
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def pre(p): a=cv2.imread(p,-1).astype(np.float32); al=a[...,3:]/255 if a.shape[2]==4 else np.ones_like(a[...,:1]); a=np.concatenate([a[...,:3]*al,al],2); return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
P={k:pre(f"{PL}/{k}.png") for k in("s1","s2","s3","s4","s5","s6","tx","rx","logo","name","tag","stu","mark","bg")}; NAVY=P["bg"][...,:3]
rg=cv2.imread(RING,-1); yy,xx=np.mgrid[0:1920,0:1080]; mk=np.clip((640-np.hypot(xx-540,yy-960))/210,0,1)[...,None]; al=rg[...,3:]/255.*mk; RG=np.concatenate([rg[...,:3]*al,al],2).astype(np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); CX,CY,RS=270,370,.625
def over(b,l,o=1.): return b*(1-l[...,3:]*o)+l[...,:3]*o
def load(s,f):
    n=LN[s-1]; f=min(max(f,0),n-1)
    for g in [f]+[f+d*k for d in range(1,9) for k in(-1,1)]:
        im=cv2.imread(f"{D}/s{s}_{g:04d}.png") if g>=0 and os.path.exists(f"{D}/s{s}_{g:04d}.png") else None
        if im is not None: break
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); im=(im-127.5)*1.06+127.5; g=im@np.array([.114,.587,.299],np.float32); return np.clip(g[...,None]+(im-g[...,None])*1.08,0,255)
def warp(im,M,b=cv2.BORDER_REFLECT_101): return cv2.warpAffine(im,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderMode=b)
def zoom(cx,cy,z,tx,ty): return [[z,0,tx-cx*z],[0,z,ty-cy*z]]
def blurred(fn,f,n=9,sh=.6): return sum(fn(f+sh*(k/(n-1)-.5)) for k in range(n))/n
TH=np.radians(-58); NX,NY=np.cos(TH),np.sin(TH)
def strand(d,l):
    n=np.sqrt(np.clip(1-d*d,0,1)); a=np.arcsin(np.clip(d,-1,1)); st=abs(np.sin(a*4.2+l*.011)); sh=.25+.75*np.clip(n*.75-d*.45,0,1); sp=np.clip(n*.8-d*.6,0,1)**22; c=(.42+.58*st**.6)*sh
    return np.stack([c*88,c*132,c*214],-1)+(sp*st*150)[...,None]*np.float32([.72,.88,1.])
def whip(e,f): # 1 to 2: the camera swings from the platform to the solar field, same direction on both sides of the cut
    q=(lambda t:ss(-9,3,t-e)**1.6) if f<e else (lambda t:1-ss(-3,10,t-e)); im=load(1,f-AT[0]) if f<e else load(2,f-e); return blurred(lambda t:warp(im,[[1,0,(-520*q(t) if f<e else 520*(1-ss(-3,10,t-e)))],[0,1,0]]),f,21,.8)
DOOR=(259.,440.)
def door(e,f): # 2 to 3: through the entrance; the door frame passes close to the lens and uncovers the first storage unit
    a=load(2,f-AT[1]); b=load(3,f-e); hw=150.
    def g(t):
        k=max(0,min(1,(t-(e-18))/24)); z=1+2.6*k**2.2; im=warp(a,zoom(*DOOR,z,lerp(DOOR[0],250,k),lerp(DOOR[1],470,k))); p=lerp(W+hw+40,-hw-40,(t-(e-7))/14); d=(X-p)/hw; m=np.clip((1-abs(d))*hw/40,0,1)[...,None]; base=np.where((d>0)[...,None],b,im)
        sh=np.clip(.62-.40*d,0.15,1.)[...,None]*np.float32([150,146,140]); return base*(1-m)+sh*m
    return blurred(g,f,9,.8)
def sweep(e,f): # 3 to 4: the cable itself passes the lens and leaves the platform behind it
    a=load(3,f-AT[2]); b=load(4,f-e); HW=250.; R=560+HW
    def g(t):
        p=lerp(R,-R,(t-e+8)/16); q=(X-W/2)*NX-(Y-H/2)*NY; l=(X-W/2)*NY+(Y-H/2)*NX; d=(q-p)/HW; m=np.clip((1-abs(d))*HW/14,0,1)[...,None]; return np.where((d>0)[...,None],b,a)*(1-m)+strand(d,l+t*30)*m
    return blurred(g,f,9,.8)
C4=(250.,590.); C5=(293.,560.)
def match(e,f): # 4 to 5: daylight falls away around the finished coil, then a straight match cut
    if f<e: im=load(4,f-AT[3]); k=ss(e-14,e,f); d=np.hypot((X-C4[0])/290,(Y-C4[1])/190); m=np.clip((d-.95)/.5,0,1)[...,None]*k*.88; return im*(1-m)+NAVY*.75*m
    im=load(5,f-e); q=1-(1-ss(-6,18,f-e))/(1-ss(-6,18,0)); return warp(im,zoom(*C5,lerp(1.7,1.,q),lerp(C4[0],C5[0],q),lerp(C4[1],C5[1],q)))
def melt(e,f): k=ss(e-6,e+6,f); return load(5,f-AT[4])*(1-k)+load(6,f-e)*k # 5 to 6: the one dissolve inside the story, explanation back to reality
C6=tuple(float(v) for v in os.environ.get("C6","292,421,170,166").split(","))
def logo(e,f): # 6 to 7: the real coil turns, its inner turns leave, the last turn stays as the ring. Only then the logo appears, once
    n=f-e; g=load(6,f-AT[5]); q=ss(-22,10,n); cx,cy,rx,ry=C6; R=334*RS; sx,sy=lerp(1,R/rx,q),lerp(1,R/ry,q); tx,ty=lerp(cx,CX,q),lerp(cy,CY,q); im=warp(g,[[sx,0,tx-cx*sx],[0,sy,ty-cy*sy]]); d=np.hypot((X-tx)/(rx*sx),(Y-ty)/(ry*sy)); k=ss(-20,2,n)
    m=np.clip((d-1.0)/.10,0,1)*k; hole=lerp(.0,1.06,ss(0,24,n)); inn=np.clip((hole-d)/.10+.5,0,1) if n>-4 else 0*d; inn=np.maximum(inn*ss(-4,0,n),np.clip((.42-d)/.06,0,1)*k); m=np.maximum(m,inn)[...,None]; im=im*(1-m)+NAVY*m
    if n<=-8: return im
    an=lambda t:130*ss(-8,26,t); im=blurred(lambda t:warp(im,cv2.getRotationMatrix2D((float(tx),float(ty)),an(t),1),cv2.BORDER_REPLICATE),f-e,7,.8)
    t=ss(6,46,n); M=cv2.getRotationMatrix2D((540,960),180-60*(1-t),RS); M[0,2]+=CX-540; M[1,2]+=CY-960; ring=cv2.warpAffine(RG,M,(W,H),flags=cv2.INTER_AREA); dd=np.hypot(X-CX,Y-CY)
    pu=ss(28,40,n)*(1-ss(46,96,n)); im=im+(np.exp(-(dd/300)**2)*(16*ss(24,40,n)+46*pu))[...,None]*np.float32([.55,.85,.40])
    sw=(np.arctan2(Y-CY,X-CX)-(-2.6+ss(26,66,n)*7.2)+np.pi)%(2*np.pi)-np.pi; gl=(np.exp(-(sw/.34)**2)*ss(26,32,n)*(1-ss(56,66,n)))[...,None]; ring[...,:3]=np.minimum(ring[...,:3]*(1+1.5*gl),ring[...,3:]*255); im=over(im,ring,ss(8,24,n))
    for k_,a in(("name",40),("tag",48),("stu",58)): im=over(im,P[k_],ss(a,a+12,n))
    im=over(im,P["logo"],ss(28,42,n)); return warp(im,zoom(270,480,1+.03*ss(20,240,n)*2,270,480),cv2.BORDER_REPLICATE)
TX=[(1,"s1",8,82),(2,"s2",26,74),(3,"s3",12,86),(4,"s4",26,98),(5,"tx",58,136),(5,"rx",100,136),(5,"s5",64,136),(6,"s6",12,92)]
def frame(f):
    s=next(i for i in range(7) if AT[i]<=f<AT[i+1])+1; e=AT
    if -9<=f-e[1]<11: im=whip(e[1],f)
    elif -18<=f-e[2]<9: im=door(e[2],f)
    elif -8<=f-e[3]<9: im=sweep(e[3],f)
    elif -14<=f-e[4]<19: im=match(e[4],f)
    elif -6<=f-e[5]<7: im=melt(e[5],f)
    elif f-e[6]>=-22: im=logo(e[6],f)
    else: im=load(s,f-e[s-1])
    for k,p,a,b in TX:
        n=f-e[k-1]
        if a<=n<b: im=over(im,P[p],ss(0,9,n-a+1)*(1-ss(0,8,n-(b-8))))
    return np.clip(over(im,P["mark"],1. if f<e[6]-22 else 0.),0,255).astype(np.uint8)
def one(f): cv2.setNumThreads(1); return frame(f).tobytes()
if __name__=="__main__":
    import multiprocessing as mp; os.makedirs(OUT,exist_ok=True); names=["hero-car","solar-to-cable","battery-units","cable-becomes-coil","wireless-transfer","departure","logo-reveal"]; pre_=[0,0,0,0,0,0,40]; post=[26,24,22,30,22,0,0]
    with mp.Pool(4) as pool:
        for i in [int(a)-1 for a in sys.argv[5:]] or range(7):
            p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",f"{OUT}/motion-test-{i+1}-{names[i]}.mp4"],stdin=subprocess.PIPE)
            for b in pool.imap(one,range(AT[i]-pre_[i],AT[i+1]+post[i]),4): p.stdin.write(b)
            p.stdin.close(); p.wait()
