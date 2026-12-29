"""Joins the animation test: shots + text layers + ending + guide voice. usage: python3 edit.py SHOTDIR PLATES RING.png VOICE.wav OUT.mp4 [step]"""
import sys,os,subprocess,wave,numpy as np,cv2
D,PL,RING,VO,OUT=sys.argv[1:6]; ST=int(sys.argv[6]) if len(sys.argv)>6 else 1; W,H=540,960; FPS=24
SHOTS=[("1",0,96),("2",96,72),("3",168,96),("4",264,96),("5",360,162),("6",522,102)]; END=624; TOT=720; XF=16 # every join has its own motive: sun tilt, doorway, cable past the lens, match cut on the coil, wavefront, coil becomes the logo ring
VOICE=[(.375,3.70,.35),(4.11,6.60,4.15),(6.99,10.20,7.10),(11.35,13.80,11.45),(15.98,20.58,16.60),(20.99,25.21,21.45),(25.75,27.42,26.00),(27.65,29.62,27.80)] # source from, to -> new start; provisional
TX=[("s1",6,86),("s2",111,161),("s3",181,259),("s4",290,352),("tx",432,516),("arrow",446,516),("rx",458,516),("s5",438,518),("s6",534,602),("name",629,999),("tag",636,999),("stu",643,999)]
def ss(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def pre(p): a=cv2.imread(p,-1).astype(np.float32); al=a[...,3:]/255 if a.shape[2]==4 else np.ones_like(a[...,:1]); a=np.concatenate([a[...,:3]*al,al],2); return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA) # premultiplied
P={k:pre(f"{PL}/{k}.png") for k in("s1","s2","s3","s4","s5","s6","tx","rx","arrow","logo","name","tag","stu","mark","bg")}
rg=cv2.imread(RING,-1); assert rg.shape[2]==4; yy,xx=np.mgrid[0:1920,0:1080]; rr=np.hypot(xx-540,yy-960); mk=np.clip((640-rr)/210,0,1)[...,None]; al=rg[...,3:]/255.*mk; RG=np.concatenate([rg[...,:3]*al,al],2).astype(np.float32)
def over(b,l,o): return b*(1-l[...,3:]*o)+l[...,:3]*o
def load(sh,f):
    for g in [f]+[f+d*s for d in range(1,5) for s in(-1,1)]:
        p=f"{D}/s{sh}_{g:04d}.png"
        im=cv2.imread(p) if g>=0 and os.path.exists(p) else None
        if im is not None: break
    im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC).astype(np.float32); im=(im-127.5)*1.06+127.5; g=im@np.array([.114,.587,.299],np.float32); return np.clip(g[...,None]+(im-g[...,None])*1.08,0,255)
def warp(im,M,b=cv2.BORDER_REFLECT_101): return cv2.warpAffine(im,np.float32(M),(W,H),flags=cv2.INTER_LINEAR,borderMode=b)
def zoom(cx,cy,z,tx,ty): return [[z,0,tx-cx*z],[0,z,ty-cy*z]] # point (cx,cy) lands on (tx,ty)
def lerp(a,b,t): return a+(b-a)*t
Y,X=np.mgrid[0:H,0:W].astype(np.float32); NAVY=P["bg"][...,:3]
CX,CY,RS=270,370,.625 # logo centre and ring scale at 540x960
C6=(259.,439.,140.,128.) # last coil in scene 6 (centre, outer radii of the copper), see edit notes
C4=(238.,595.); C5=(293.,554.) # coil centres either side of the match cut
DOOR=(272.,473.,103.,139.) # doorway at the end of scene 2: centre, width, height
def blurred(fn,f,n=7,sh=.6): return sum(fn(f+sh*(k/(n-1)-.5)) for k in range(n))/n
def sun(im,k): d=np.hypot(X-300,Y-250); g=np.exp(-(d/lerp(120,520,k))**2)[...,None]*k; return im+(255-im)*np.clip(g*1.05,0,1)*np.float32([.80,.93,1.])
def sky(im): # open sky above the frame, continued from its own top edge
    t=cv2.GaussianBlur(np.repeat(im[:6].mean(0,keepdims=True),8,0),(0,0),70); up=np.repeat(t[:1],980,0); k=np.linspace(0,1,70)[:,None,None]; im=im.copy(); im[:70]=im[:70]*k+t[:1]*(1-k); return np.vstack([up,im])
def tilt(f): # 1 to 2: look up at the sun, come down on the solar field
    k=ss(82,97,f) if f<96 else 1-ss(95,112,f); im=load("1",min(f,96)) if f<96 else load("2",f-96); tall=sky(im)
    def g(t): q=ss(82,97,t)**1.3 if f<96 else (1-ss(95,112,t))**1.3; return warp(tall,[[1,0,0],[0,1,q*930-980]])
    return sun(blurred(g,f,17,.6),k)
def door(f): # 2 to 3: the camera follows the cable through the doorway
    im=load("2",min(f-96,81)); hall=load("3",max(0,f-168)); cx,cy,dw,dh=DOOR; zf=1.06*H/dh
    def g(t):
        u=min(1,max(0,(t-154)/24)); e=u*u*(3-2*u); z=zf**e; tx,ty=lerp(cx,270,e),lerp(cy,480,e); b=warp(im,zoom(cx,cy,z,tx,ty))
        if f<168: return b
        a=max(dw*z/W,dh*z/H); s=(a**-6+1)**(-1/6); s*=1+(1/(((dw*zf/W)**-6+1)**(-1/6))-1)*e; h=warp(hall,zoom(270,480,s,tx,ty))
        m=np.clip((dw*z/2-abs(X-tx))/3+.5,0,1)*np.clip((dh*z/2-abs(Y-ty))/3+.5,0,1); return b*(1-m[...,None]*o)+h*m[...,None]*o
    o=ss(166,171,f); return blurred(g,f,7,.6)
TH=np.radians(-58); NX,NY=np.cos(TH),np.sin(TH)
def strand(d,l): # copper litz cable very close to the lens: d across (-1..1), l along
    n=np.sqrt(np.clip(1-d*d,0,1)); a=np.arcsin(np.clip(d,-1,1)); ph=a*4.2+l*.011; st=abs(np.sin(ph)); sh=.25+.75*np.clip(n*.75-d*.45,0,1); sp=np.clip(n*.8-d*.6,0,1)**22
    c=(.42+.58*st**.6)*sh; return np.stack([c*88,c*132,c*214],-1)+(sp*st*150)[...,None]*np.float32([.72,.88,1.])
def cable(f): # 3 to 4: the cable itself sweeps past the lens and leaves the platform behind it
    a=load("3",min(f-168,105)); b=load("4",max(0,f-264)); HW=250.; R=560+HW
    def g(t):
        u=(t-256)/16; p=lerp(R,-R,u); q=(X-W/2)*NX+(Y-H/2)*-NY; l=-(X-W/2)*-NY+(Y-H/2)*NX; d=(q-p)/HW
        e=np.clip((1-abs(d))*HW/14,0,1)[...,None]; base=a if f<264 else np.where((d>0)[...,None],b,a); return base*(1-e)+strand(d,l+t*30)*e
    return blurred(g,f,9,.8)
def match(f): # 4 to 5: daylight falls away around the coil, then a hard cut with both coils in the same place
    if f<360: im=load("4",f-264); k=ss(346,360,f); d=np.hypot((X-C4[0])/285,(Y-C4[1])/160); m=np.clip((d-.95)/.5,0,1)[...,None]*k*.88; return im*(1-m)+NAVY*.75*m
    im=load("5",f-360); e=1-(1-ss(-6,18,f-360))/(1-ss(-6,18,0)); z=lerp(1.9,1.,e); return warp(im,zoom(*C5,z,lerp(C4[0],C5[0],e),lerp(C4[1],C5[1],e)))
def wave(f): # 5 to 6: one more wavefront leaves the coils and opens the next scene
    a=load("5",min(f-360,171)); b=load("6",f-522); u=(f-521)/12; r=lerp(5,1120,u**1.7); asp=lerp(.55,1.,min(1,u*1.3)); d=np.hypot(X-280,(Y-515)/asp)-r; so=lerp(34,120,u)
    m=np.clip(.5-d/so,0,1)[...,None]; m=m*m*(3-2*m)*ss(520,526,f); g=(np.exp(-(d/(so*.33))**2)*.34*(1-.6*u))[...,None]; im=a*(1-m)+b*m; return im+(np.float32([190,255,200])-im)*g
def coil(f): # 6 to 7: the last coil turns, unwinds into the copper ring, and the logo lands on the spoken name
    n=f-(END-XF); g=load("6",min(f-522,101)); e=ss(602,622,f); cx,cy,rx,ry=C6; R=334*RS; sx,sy=lerp(1,R/rx,e),lerp(1,R/ry,e); tx,ty=lerp(cx,CX,e),lerp(cy,CY,e)
    M=np.float32([[sx,0,tx-cx*sx],[0,sy,ty-cy*sy]]); im=warp(g,M); d=np.hypot((X-tx)/(rx*sx),(Y-ty)/(ry*sy)); k=ss(604,617,f); m=(np.clip((d-1.0)/.12,0,1)*k)[...,None]; inn=(np.clip((.42-d)/.06,0,1)*k)[...,None]; im=im*(1-m)+NAVY*m; im=im*(1-inn)+NAVY*inn
    if n<=0: return im
    an=95*ss(610,630,f)**1.5
    if f<630: im=blurred(lambda t:warp(im,cv2.getRotationMatrix2D((float(tx),float(ty)),-an-(t-f)*7*ss(608,616,f),1),cv2.BORDER_REPLICATE),f,7,.8)
    o=ss(612,625,f); t=1-(1-min(1,max(0,(f-610)/34)))**3; sc=(.90+.10*t)*RS; M=cv2.getRotationMatrix2D((540,960),180-110*(1-t),sc); M[0,2]+=CX-540; M[1,2]+=CY-960
    e_=NAVY; ring=cv2.warpAffine(RG,M,(W,H),flags=cv2.INTER_AREA)
    # light runs once around the copper and a soft green breath opens behind the logo
    dd=np.hypot(X-CX,Y-CY); pu=ss(619,626,f)*(1-ss(630,668,f)); e_=e_+(np.exp(-(dd/300)**2)*(16*ss(618,632,f)+62*pu))[...,None]*np.float32([.55,.85,.40])
    ang=np.arctan2(Y-CY,X-CX); sw=(ang-(-2.6+ss(620,652,f)*7.2)+np.pi)%(2*np.pi)-np.pi; gl=(np.exp(-(sw/.34)**2)*ss(620,626,f)*(1-ss(644,654,f)))[...,None]; ring=ring.copy(); ring[...,:3]=np.minimum(ring[...,:3]*(1+1.5*gl),ring[...,3:]*255)
    e_=over(e_,ring,1.); im=im*(1-o)+e_*o
    q=min(1,max(0,(f-618)/13)); s=1-.34*(1-q)**3*np.cos(q*2.2) # settles, never overshoots; the artwork itself is untouched
    L=warp(P["logo"],zoom(CX,CY,s,CX,CY),cv2.BORDER_CONSTANT); return over(im,L,ss(617,625,f))
def frame(f):
    if 82<=f<113: im=tilt(f)
    elif 154<=f<178: im=door(f)
    elif 256<=f<273: im=cable(f)
    elif 346<=f<378: im=match(f)
    elif 522<=f<534: im=wave(f)
    elif f>=602: im=coil(f)
    else: sh,a,n=next(s for s in SHOTS if s[1]<=f<s[1]+s[2]); im=load(sh,f-a)
    for k,a,b in TX:
        if a<=f<b: im=over(im,P[k],ss(0,9,f-a+1)*(1-ss(0,7,f-(b-8)) if b<900 else 1))
    if f>=626: im=warp(im,zoom(270,480,1+.035*(f-626)**2/((f-626)+20)/82,270,480),cv2.BORDER_REPLICATE) # the end card keeps breathing: one slow push, never a freeze
    return np.clip(over(im,P["mark"],1 if f<END-XF else 0),0,255).astype(np.uint8)
if __name__=="__main__":
    w=wave.open(VO); sr=w.getframerate(); v=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,w.getnchannels()).mean(1)/32768; a=np.zeros(30*sr)
    for s,e,t in VOICE: x=v[int(s*sr):int(e*sr)].copy(); n=int(.012*sr); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); i=int(t*sr); x=x[:len(a)-i]; a[i:i+len(x)]+=x
    w=wave.open(OUT+".wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a/abs(a).max()*.8*32767).astype(np.int16).tobytes()); w.close()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS/ST),"-i","-","-i",OUT+".wav","-c:v","libx264","-crf","17","-preset","medium","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-t","30","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
    for f in range(0,TOT,ST): p.stdin.write(frame(f).tobytes())
    p.stdin.close(); p.wait(); os.remove(OUT+".wav")
