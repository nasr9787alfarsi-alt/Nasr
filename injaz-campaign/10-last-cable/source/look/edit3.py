"""Integrated review edit of The Last Cable: 720 frames, 1080x1920, cut on the 96 bpm grid shared with music and effects (tl.py).
3D frames are drawn at 540x960 and enlarged; Arabic text and logo are placed at full 1080x1920. usage: python3 edit3.py SHOTDIR PLATES RING.png OUT.mp4 [frame,frame,.. -> stills in folder OUT]"""
import sys,os,subprocess,numpy as np,cv2
D,PL,RING,OUT=sys.argv[1:5]; W,H,FPS=1080,1920,24
LN=[90,75,75,105,150,105,120]; AT=[sum(LN[:i]) for i in range(8)] # scene starts; 7 = logo
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a,b,t): return a+(b-a)*t
def pre(p): a=cv2.imread(p,-1).astype(np.float32); al=a[...,3:]/255 if a.shape[2]==4 else np.ones_like(a[...,:1]); a=np.concatenate([a[...,:3]*al,al],2); return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
P={k:pre(f"{PL}/{k}.png") for k in("s1","s2","s3","s4","s5","s6","tx","rx","logo","name","tag","stu","mark","bg")}; NAVY=P["bg"][...,:3]
rg=cv2.imread(RING,-1); yy,xx=np.mgrid[0:1920,0:1080]; mk=np.clip((640-np.hypot(xx-540,yy-960))/210,0,1)[...,None]; al=rg[...,3:]/255.*mk; RG=np.concatenate([rg[...,:3]*al,al],2).astype(np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32); CX,CY,RS=540,740,1.25
def over(b,l,o=1.): return b*(1-l[...,3:]*o)+l[...,:3]*o
def load(s,f):
    n=LN[s-1]; f=min(max(f,0),n-1)
    for g in [f]+[f+d*k for d in range(1,9) for k in(-1,1)]:
        im=cv2.imread(f"{D}/s{s}_{g:04d}.png") if g>=0 and os.path.exists(f"{D}/s{s}_{g:04d}.png") else None
        if im is not None: break
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32); im=im+.55*(im-cv2.GaussianBlur(im,(0,0),1.6)); im=(im-127.5)*1.06+127.5; g=im@np.array([.114,.587,.299],np.float32); return np.clip(g[...,None]+(im-g[...,None])*1.08,0,255)
def warp(im,M,b=cv2.BORDER_REFLECT_101): return cv2.warpAffine(im,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderMode=b)
def zoom(cx,cy,z,tx,ty): return [[z,0,tx-cx*z],[0,z,ty-cy*z]]
def blurred(fn,f,n=9,sh=.6): return sum(fn(f+sh*(k/(n-1)-.5)) for k in range(n))/n
TH=np.radians(-58); NX,NY=np.cos(TH),np.sin(TH)
def strand(d,l):
    n=np.sqrt(np.clip(1-d*d,0,1)); a=np.arcsin(np.clip(d,-1,1)); st=abs(np.sin(a*4.2+l*.0055)); sh=.25+.75*np.clip(n*.75-d*.45,0,1); sp=np.clip(n*.8-d*.6,0,1)**22; c=(.42+.58*st**.6)*sh
    return np.stack([c*88,c*132,c*214],-1)+(sp*st*150)[...,None]*np.float32([.72,.88,1.])
def whip(e,f): # 1 to 2: one fast pan from the platform to the solar field; the two places stand side by side, melted together where they meet and streaked by the speed
    a=load(1,f-AT[0]); b=load(2,f-e); q=lambda t:ss(-8,8,t-e); ov=int(460*np.sin(np.pi*q(f))) if 0<q(f)<1 else 0; r=np.linspace(0,1,ov,dtype=np.float32); r=(r*r*(3-2*r))[None,:,None]; D_=2*W-ov
    L=np.concatenate([a[:,:W-ov],a[:,W-ov:]*(1-r)+b[:,:ov]*r,b[:,ov:]],1); o=lambda t:(W-ov)*q(t); v=.75*W*(q(f+.5)-q(f-.5)); w=int(min(560,max(0,v-6)*4.6))|1
    if w>2: w1=max(3,int(w*.62)|1); P0=cv2.copyMakeBorder(L,0,0,w,w,cv2.BORDER_REPLICATE); P0=cv2.blur(cv2.blur(P0,(w1,1)),(w1,1)); L=P0[:,w:w+D_]
    return cv2.warpAffine(L,np.float32([[1,0,-o(f)],[0,1,0]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
DOOR=(518.,880.)
def door(e,f): # 2 to 3: through the entrance; the door frame passes close to the lens and uncovers the first storage unit
    a=load(2,f-AT[1]); b=load(3,f-e); hw=300.
    def g(t):
        k=max(0,min(1,(t-(e-18))/24)); z=1+2.6*k**2.2; im=warp(a,zoom(*DOOR,z,lerp(DOOR[0],500,k),lerp(DOOR[1],940,k))); p=lerp(W+hw+80,-hw-80,(t-(e-7))/14); d=(X-p)/hw; m=np.clip((1-abs(d))*hw/26,0,1)[...,None]; base=np.where((d>0)[...,None],b,im)
        sh=np.where(d<.42,.92-.10*d,.50-.16*(d-.42))[...,None]*np.float32([205,210,212])*np.clip(1.08-Y/H*.30,0,1)[...,None]; return base*(1-m)+sh*m
    return blurred(g,f,9,.8)
def sweep(e,f): # 3 to 4: the cable itself passes the lens and leaves the platform behind it
    a=load(3,f-AT[2]); b=load(4,f-e); HW=500.; R=1120+HW
    def g(t):
        p=lerp(R,-R,(t-e+8)/16); q=(X-W/2)*NX-(Y-H/2)*NY; l=(X-W/2)*NY+(Y-H/2)*NX; d=(q-p)/HW; m=np.clip((1-abs(d))*HW/28,0,1)[...,None]; return np.where((d>0)[...,None],b,a)*(1-m)+strand(d,l+t*60)*m
    return blurred(g,f,9,.8)
C4=(500.,1180.); C5=(586.,1120.)
def match(e,f): # 4 to 5: daylight falls away around the finished coil, then a straight match cut
    if f<e: im=load(4,f-AT[3]); k=ss(e-14,e,f); d=np.hypot((X-C4[0])/580,(Y-C4[1])/380); m=np.clip((d-.95)/.5,0,1)[...,None]*k*.88; return im*(1-m)+NAVY*.75*m
    im=load(5,f-e); q=1-(1-ss(-6,18,f-e))/(1-ss(-6,18,0)); return warp(im,zoom(*C5,lerp(1.7,1.,q),lerp(C4[0],C5[0],q),lerp(C4[1],C5[1],q)))
def melt(e,f): k=ss(e-6,e+6,f); return load(5,f-AT[4])*(1-k)+load(6,f-e)*k # 5 to 6: the one dissolve inside the story, explanation back to reality
C6=tuple(float(v) for v in os.environ.get("C6","584,842,340,332").split(","))
def logo(e,f): # 6 to 7: the real coil turns, its inner turns leave, the last turn stays as the ring. Only then the logo appears, once
    n=f-e; g=load(6,f-AT[5]); q=ss(-24,4,n); cx,cy,rx,ry=C6; R=334*RS; sx,sy=lerp(1,R/rx,q),lerp(1,R/ry,q); tx,ty=lerp(cx,CX,q),lerp(cy,CY,q); im=warp(g,[[sx,0,tx-cx*sx],[0,sy,ty-cy*sy]]); d=np.hypot((X-tx)/(rx*sx),(Y-ty)/(ry*sy)); k=ss(-22,0,n)
    m=np.clip((d-1.0)/.10,0,1)*k; hole=lerp(.0,1.06,ss(-8,16,n)); inn=np.clip((hole-d)/.10+.5,0,1) if n>-12 else 0*d; inn=np.maximum(inn*ss(-12,-8,n),np.clip((.42-d)/.06,0,1)*k); m=np.maximum(m,inn)[...,None]; im=im*(1-m)+NAVY*m
    if n<=-8: return im
    an=lambda t:130*ss(-12,18,t); im=blurred(lambda t:warp(im,cv2.getRotationMatrix2D((float(tx),float(ty)),an(t),1),cv2.BORDER_REPLICATE),f-e,7,.8)
    t=ss(-4,36,n); M=cv2.getRotationMatrix2D((540,960),180-60*(1-t),RS); M[0,2]+=CX-540; M[1,2]+=CY-960; ring=cv2.warpAffine(RG,M,(W,H),flags=cv2.INTER_AREA); dd=np.hypot(X-CX,Y-CY)
    pu=ss(12,22,n)*(1-ss(28,80,n)); im=im+(np.exp(-(dd/600)**2)*(16*ss(10,24,n)+46*pu))[...,None]*np.float32([.55,.85,.40])
    sw=(np.arctan2(Y-CY,X-CX)-(-2.6+ss(14,56,n)*7.2)+np.pi)%(2*np.pi)-np.pi; gl=(np.exp(-(sw/.34)**2)*ss(14,20,n)*(1-ss(46,56,n)))[...,None]; ring[...,:3]=np.minimum(ring[...,:3]*(1+1.5*gl),ring[...,3:]*255); im=over(im,ring,ss(2,16,n))
    for k_,a in(("name",22),("tag",34),("stu",46)): im=over(im,P[k_],ss(a,a+12,n))
    im=over(im,P["logo"],ss(12,25,n)); return warp(im,zoom(540,960,1+.035*max(0,n-20)/100,540,960),cv2.BORDER_REPLICATE)
TX=[(1,"s1",8,78),(2,"s2",18,56),(3,"s3",10,66),(4,"s4",22,90),(5,"s5",66,143),(5,"tx",60,143),(5,"rx",104,143),(6,"s6",12,80)]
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
    return np.clip(im,0,255).astype(np.uint8)
def one(f): cv2.setNumThreads(1); return frame(f).tobytes()
if __name__=="__main__":
    import multiprocessing as mp
    if len(sys.argv)>5:
        os.makedirs(OUT,exist_ok=True); fs=[int(a) for a in sys.argv[5].split(",")]
        with mp.Pool(int(os.environ.get("J",3))) as pool:
            for f,b in zip(fs,pool.imap(one,fs)): cv2.imwrite(f"{OUT}/{f:04d}.jpg",np.frombuffer(b,np.uint8).reshape(H,W,3))
    else:
        p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","slow","-crf","16","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-vf","scale=out_color_matrix=bt709","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
        with mp.Pool(int(os.environ.get("J",4))) as pool:
            for b in pool.imap(one,range(720),4): p.stdin.write(b)
        p.stdin.close(); p.wait()
