"""Sound design for The Last Cable, all synthesised here (no samples). Every event is placed from the same motion curves that drive the picture. usage: sfx.py OUTDIR"""
import sys,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from tl import *
O=sys.argv[1]; SR=48000; N=30*SR; g=np.random.default_rng(3); BUS={k:np.zeros((2,N)) for k in("s1","s2","s3","s4","s5","s6","s7","trans","amb")}; SEND={"s1":.10,"s2":.22,"s3":.28,"s4":.20,"s5":.34,"s6":.08,"s7":.45,"trans":.18,"amb":0.}
T=lambda d:np.arange(int(d*SR))/SR
flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x)
nz=lambda d:g.normal(0,1,int(d*SR))
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def add(b,x,t,a=1.,p=0.):
    x=np.atleast_2d(x); i=int(round(t*SR)); j=max(0,-i); i=max(0,i); m=min(N-i,x.shape[1]-j)
    if m>0: p=np.broadcast_to(np.asarray(p,float),(x.shape[1],))[j:j+m]; L,R=(x[0],x[-1]); BUS[b][0,i:i+m]+=L[j:j+m]*a*np.sqrt((1-p)/2)*1.414; BUS[b][1,i:i+m]+=R[j:j+m]*a*np.sqrt((1+p)/2)*1.414
ex=lambda d,a,r:np.minimum(1,T(d)/a)*np.exp(-T(d)/r)
fade=lambda x,a,b:x*np.minimum(1,np.arange(x.shape[-1])/(a*SR))*np.minimum(1,(x.shape[-1]-1-np.arange(x.shape[-1]))/(b*SR))
def osc(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
from scipy.interpolate import PchipInterpolator as Q
def pch(K,t): k=np.array(K,float); return Q(k[:,0],k[:,1])(np.clip(t,k[0,0],k[-1,0]))
def boom(f0=78,f1=36,d=2.2,r=.55): t=T(d); return np.sin(2*np.pi*(f1*t+(f0-f1)*.08*(1-np.exp(-t/.08))))*ex(d,.004,r)+.35*flt(nz(d),[60,320])*ex(d,.004,.16)
def bell(f,d,r,par=((1,1),(2.01,.45),(2.99,.22),(4.17,.12),(5.43,.07))): t=T(d); return sum(a*np.sin(2*np.pi*f*k*t+k)*np.exp(-t/(r/k**.7)) for k,a in par)*np.minimum(1,t/.004)
def clunk(f=170,b=1.): d=.45; t=T(d); return np.sin(2*np.pi*f*t)*np.exp(-t/.05)+.5*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.03)*b+.30*np.sin(2*np.pi*f*7.1*t)*np.exp(-t/.05)*b+flt(nz(d),[900,5200])*np.exp(-t/.010)*.8*b
def whoosh(d,pk,lo,hi,q=1.6): # band of air whose centre follows the movement; pk: position of the pass, 0..1
    t=T(d)/d; c=np.exp(-((t-pk)/np.where(t<pk,pk*.42,(1-pk)*.36))**2); n=nz(d); a=flt(n,[lo,lo*3]); b=flt(n,[lo*3,hi]); return (a*c**.9+b*c**2.2*1.2)*np.minimum(1,(1-t)/.04)*np.minimum(1,t/.02)
frames=lambda s:np.clip((np.arange(N)/SR*FPS-AT[s-1]),0,LN[s-1]-1)*(SRC[s-1]-1)/(LN[s-1]-1) # own frame of shot s at every audio sample
tt=np.arange(N)/SR
def cut(s,a=.05,b=.08,pre=0.,post=0.): return np.clip((tt-T0[s-1]+pre)/max(a,1e-3),0,1)*np.clip((T0[s]+post-tt)/b,0,1)
def slow(f): i=np.arange(0,N,240); return np.interp(np.arange(N),i,f(i)) # curves computed at 200 Hz
def vel(fn,s,w=240): i=np.arange(0,N,w); F=frames(s)[i]; x=fn(F); v=np.abs(np.gradient(x,w/SR)); v=np.convolve(v,np.ones(9)/9,"same"); return np.interp(np.arange(N),i,v)
def ev(v,whine=1.): # electric drive: soft inverter whine, motor body and tyres follow the real speed (m/s)
    f=90+62*v; w=np.clip(v/2,0,1); wh=(osc(f*2)*.5+osc(f*3.01)*.28+osc(f*5.02)*.12)*w*whine; body=(osc(38+7*v)+.5*osc(76+14*v))*w*.55; ty=flt(nz(30),[180,900])*np.clip(v/5,0,1)*1.1+flt(nz(30),[1200,4200])*np.clip(v/8,0,1)**1.4*.45; return wh*.30,body*.5,ty*.5
# ---- air of the campus outside, clean room tone in the explanation
wind=flt(nz(30),[90,700],o=1)*(.6+.4*np.sin(tt*.9)*np.sin(tt*.37+1)); leaf=flt(nz(30),[2500,8000],o=1)*(.35+.25*np.sin(tt*1.7+2))
o_=np.interp(tt,[0,.3,3.6,4.1,6.6,7.1,9.8,10.2,14.1,14.5,20.4,20.9,24.6,25.6,30],[.6,1,1,.7,.7,.25,.25,.9,.6,0,0,1,.7,0,0]); BUS["amb"]+=np.stack([wind+leaf*.5,np.roll(wind,900)+np.roll(leaf,1700)*.5])*o_*.030
BUS["amb"]+=np.stack([flt(nz(30),[60,260]),flt(nz(30),[60,260])])*np.interp(tt,[14.2,14.6,20.3,20.8],[0,1,1,0])*.02
# ---- 1 opening: controlled impact, the car rolls in and stops where the picture stops it
add("s1",boom(70,37,2.6,.75),0,.34); add("s1",fade(whoosh(1.5,.10,220,3000),.004,.3),0,.12)
x1=lambda f:4.95+4.5*np.maximum(0,1-np.maximum(f,0)/80)**2; v=vel(x1,1); a,b,c=ev(v); m=cut(1,.12,.25); pan=np.interp(tt,[0,3.7],[.35,.10])
add("s1",(a*.55+b*.5+c*.75)*m,0,.42,pan); add("s1",flt(nz(.30),[240,900])*np.sin(np.pi*T(.30)/.30)**2,shot(1,80)-.18,.10,.1) # tyres settle
q=T(1.5); add("s1",(np.sin(2*np.pi*440*q)+.5*np.sin(2*np.pi*660*q)+.25*np.sin(2*np.pi*1320*q))*ss(0,.7,q)*np.exp(-np.maximum(0,q-.7)/.3),shot(1,55),.045) # platform ring wakes
# ---- 2 sunlight touches the cells, then the cable sets off
q=T(2.4); sh=sum(np.sin(2*np.pi*f*q+3*np.sin(q*(1.1+i*.3)+i))*np.clip(np.sin(np.pi*np.clip((q-.12*i)/1.7,0,1)),0,1)**2/(i+1.5) for i,f in enumerate((587.3,880,1174.7,1760,2349,3520))); add("s2",np.stack([sh,np.roll(sh,420)]),T0[1]-.10,.075)
q=T(1.1); add("s2",osc(90+260*(q/1.1)**1.6)*ss(0,.8,q)*np.exp(-np.maximum(0,q-.85)/.07)+flt(nz(1.1),[1800,7000])*(q/1.1)**3*np.clip((1.1-q)/.12,0,1)*.4,T0[1]+.15,.13); add("s2",bell(880,1.4,.35),T0[1]+1.05,.09,-.2); add("s2",clunk(240,.6),T0[1]+1.05,.09,-.1)
def travel(b,s,K,gain,p0,p1): # copper cable running over stone: speed-driven friction with the twist of the strands inside it
    v=vel(lambda f:pch(K,f),s); w=np.clip(v/14,0,1.3); tw=.55+.45*np.maximum(0,osc(6+v*3.2))**2; x=flt(nz(30),[900,3400])*w**.8*tw+flt(nz(30),[3400,8500])*w**1.4*.5*tw+flt(nz(30),[150,480])*w*.8+osc(150+v*17)*w*.10; add(b,x*cut(s,.06,.10),0,gain,np.interp(tt,[T0[s-1],T0[s]],[p0,p1]))
travel("s2",2,[(0,-70.1),(30,-67.),(50,-61.5),(70,-51.5),(88,-41.)],.17,-.35,.15)
# ---- 3 storage: three units take the charge together, tone and level rise with the green columns
f3=frames(3); lv=ss(20,84,f3); m=cut(3,.25,.30); hum=osc(55+0*lv)*.5+osc(110+0*lv)*.35+osc(165+0*lv)*.12; add("s3",hum*m*(.45+.55*lv),0,.16)
r0=146.83*2**(lv*12/12); rise=(osc(r0)*.5+osc(r0*1.5)*.30+osc(r0*2.003)*.22+osc(r0*3)*.08)*(.75+.25*np.sin(2*np.pi*np.cumsum(5+7*lv)/SR))*np.sqrt(np.clip(lv*1.4,0,1))*m; add("s3",np.stack([rise,np.roll(rise,350)]),0,.105)
add("s3",flt(nz(30),[3000,9000])*(.4+.6*np.abs(osc(11+14*lv)))*lv*m,0,.012)
for i,k in enumerate((.12,.32,.52,.72,.92)): # soft step each time the level passes a mark
    f=np.interp(k,ss(20,84,np.arange(20,85)),np.arange(20,85)); add("s3",bell((587.3,659.3,740,880,1174.7)[i],.9,.22),shot(3,f),.050+.006*i,(-.5,.5,-.3,.3,0)[i])
travel("s3",3,[(0,-36.2),(30,-33.4),(60,-26.5),(80,-13.),(96,-2.2)],.12,-.1,.1)
# ---- 4 winding: everything below is driven by the turning of the coil in the picture
tr=lambda f:np.where(f>22,pch([(22,0),(40,.55),(56,2.1),(72,4.7),(86,6.9),(102,8.),(112,8.)],np.maximum(f,22)),0.); f4=frames(4); n4=slow(lambda i:tr(f4[i])); v4=vel(tr,4); w=np.clip(v4/4.5,0,1.2); m=cut(4,.03,.12)
add("s4",flt(nz(30),[600,2400])*ss(0,8,f4)*(1-ss(17,22,f4))*m,0,.10,.1); lock=shot(4,22); add("s4",clunk(150),lock,.42); add("s4",bell(523,1.2,.28,((1,1),(2.76,.6),(5.4,.35),(8.93,.18))),lock+.004,.11)
ph=n4*2*np.pi; pa=.45*np.sin(ph); wl=.17*n4+.0085*n4*n4; gr=np.maximum(0,np.sin(2*np.pi*wl*150))**6 # strands of the cable pass the groove one by one: the grain rate is the length really drawn in
exc=nz(30)*(.12+gr)*np.clip(w,0,1.2)**.8; fr=sum(a_*flt(exc,[q_*.965,q_*1.035]) for q_,a_ in((410,1.1),(735,1.5),(1180,1.6),(1870,1.25),(2790,.8)))*2.2+flt(exc,[140,420])*.8+flt(exc,[3600,8000])*.10 # resonances of a copper bundle, almost no hiss
add("s4",fr*m,0,.21,pa) # copper drawn over the groove
sg=(osc(196*2**(n4/8*7/12))*.5+osc(392.8*2**(n4/8*7/12))*.28+osc(196*2.76*2**(n4/8*7/12))*.16)*np.clip(w*1.3,0,1)*(.8+.2*np.sin(ph*2)); add("s4",sg*m,0,.075,-pa*.6) # the metal sings and climbs a fifth
drum=(osc(46+9*w)+.4*osc(92+18*w))*np.clip(w*1.4,0,1); add("s4",drum*m,0,.17)
F=np.linspace(22,102,8000); C=tr(F); L=.17*C+.0085*C*C; L/=L[-1]
for i in range(1,33): # even lengths of cable click into the groove: slow, fast, slow, like the picture
    t_=shot(4,np.interp(i/33,L,F)); add("s4",clunk(300+7*i,.7)*np.exp(-T(.45)/.06),t_,.055+.02*(i%4==0),.5*np.sin(i*1.3))
    if i%4==0: add("s4",bell((293.7,329.6,349.2,392,440,523.3,587.3,659.3)[i//4-1],1.1,.30,((1,1),(2.76,.35),(5.4,.15))),t_,.055,.4*np.sin(i))
end=shot(4,102); add("s4",clunk(110),end,.38); add("s4",bell(440,1.6,.45,((1,1),(2.76,.5),(5.4,.25))),end,.10)
# ---- 5 the transfer
H5=T0[4]; add("s5",fade(boom(74,38,2.8,.9),.09,.3),H5-.05,.26); add("s5",bell(293.7,2.6,.7,((1,1),(2.0,.5),(2.76,.35),(5.4,.15))),H5,.09)
_u=np.clip((tt*FPS-340)/44,0,1)**.9; v5=np.abs(np.gradient(5.7*(1-_u*_u*(3-2*_u))))*SR; a,b,c=ev(v5); add("s5",(a*.5+b*.5+c*.8)*cut(5,.12,.1,pre=.25),0,.34,np.interp(tt,[H5-.2,H5+1.5],[.25,-.05])); f5=frames(5); op=ss(38,58,f5); gop=slow(lambda i:np.gradient(op[i])); gop/=gop.max(); add("s5",(flt(nz(30),[500,2600])*.5+osc(210+260*op)*.20)*np.sqrt(np.clip(gop,0,1)),0,.10) # the body opens
en=ss(58,70,f5)*cut(5,.02,.22,post=.12); up=ss(58,140,f5); bed=np.zeros((2,N)); bs=np.interp(tt,[0,16.80,16.95,18.67,18.83,30],[58.27,58.27,87.31,87.31,130.81,130.81]) # follows the harmony upward: Bb, F, C
for i,(k,a_) in enumerate(((1,.5),(2,.42),(3,.24),(4,.15),(6,.10),(8,.05))): # the field: two coils a hair apart in pitch, so the space between them slowly beats
    for c,d in((0,-.0035),(1,.0035)): bed[c]+=osc(bs*k*(1+d*(1+.4*i)))*a_*(.7+.3*np.sin(2*np.pi*(1.333+.11*i)*tt+i+c))
cf=np.interp(tt,[0,16.80,16.95,18.67,18.83,30],[116.54,116.54,174.61,174.61,196.,196.]); fm=np.sin(2*np.pi*np.cumsum(cf)/SR+(.9+.9*up)*np.sin(2*np.pi*np.cumsum(cf/2)/SR)); bed+=np.stack([fm,np.roll(fm,310)])*.11; add("s5",bed*en*(.55+.45*up),0,.165)
for k in range(5): # one rising sound for every wavefront: born at the ground coil, ends at the receiver, which answers
    fb=58+18*k; ta,tb=shot(5,fb),shot(5,fb+50)
    if ta>T0[5]-.4: break
    d=tb-ta+.12; q=T(d); u_=np.clip(q/(tb-ta),0,1); e=np.sin(np.pi*np.clip(u_*.96+.02,0,1))**.8*np.exp(-np.maximum(0,q-(tb-ta))/.03); rt=87.31 if ta<18.67 else 130.81; kc=2+(1400/rt-2)*u_**1.3 # nothing slides: the overtones of one low note light up one after another, from the ground coil to the receiver
    y=np.stack([sum(np.sin(2*np.pi*rt*h*q*(1+c*.0012)+h*h)*np.exp(-((h-kc)/1.7)**2)*(1.15-.03*h) for h in range(2,int(1400/rt)+3)) for c in(-1,1)]); ar=flt(nz(d),[300,1400])*(1-u_)+flt(nz(d),[1400,5000])*u_; g_=(.72,.8,.88,.95,1)[k]; add("s5",y*e*.52+ar*e*.10,ta,.15*g_); add("s5",boom(64,43,.9,.2),ta,.16*g_)
    if tb<T0[5]+.05: add("s5",bell((784.,1046.5,880.,1318.5,1760)[k],1.8,.5),tb,.085*g_,(.25,-.25,.15,-.15,0)[k]); add("s5",osc(np.full(int(.5*SR),146.8))*ex(.5,.01,.14),tb,.12*g_)
# ---- 6 departure, seen from behind: near, then away
def go(f): t=np.maximum(0,f-8)/24; return .5*2.9*t*t*np.minimum(1,t/.9)**.6
f6=frames(6); i=np.arange(0,N,240); dist=np.interp(np.arange(N),i,go(f6[i])); v=np.minimum(vel(go,6),11); a,b,c=ev(v); far=1/(1+(dist/3.2)**1.25); air=np.interp(dist,[0,6,25],[1,.6,.12]); m=cut(6,.10,.30); x=(a*1.1+b*.9)*far+(flt(c,3200,"low",1)*(1-air)+c*air)*far; add("s6",x*m,0,.62,np.interp(dist,[0,2,8,30],[-.05,-.15,-.30,-.10]))
add("s6",flt(nz(.5),[70,240])*ex(.5,.05,.12),shot(6,8),.20); add("s6",whoosh(1.7,.45,160,2600),shot(6,30),.16,np.linspace(-.1,-.4,int(1.7*SR)))
rv=shot(6,44); add("s6",boom(66,41,1.6,.4),rv,.26); add("s6",bell(587.3,2.2,.6),rv,.06,.2); add("s6",bell(880,2.,.5),rv+.16,.045,-.1); add("s6",fade(whoosh(2.2,.55,130,1500),.3,.4),shot(6,60),.09) # the coil appears, the crane rises
# ---- 7 the coil turns into the ring and the brand resolves
q=T(HIT-T0[6]+.55); sp=ss(0,1,q/q[-1]); y=osc(170*2**(sp*1.6))*.4+flt(nz(q[-1]+1/SR)[:len(q)],[900,4200])*.5*np.sin(np.pi*sp)*(.6+.4*np.sin(2*np.pi*np.cumsum(4+9*sp)/SR)); add("s7",fade(y*np.sin(np.pi*np.clip(q/q[-1],0,1))**.8,.08,.03),T0[6]-.45,.10,.6*np.sin(sp*9))
q=T(.9); add("s7",fade(flt(nz(.9),[700,7000])*(q/.9)**2.6,.05,.012),HIT-.9,.075); add("s7",boom(74,36.7,3.2,.8),HIT,.44); add("s7",clunk(220,.8),HIT,.13)
for f,a,d in((587.3,.10,0),(880,.075,.05),(1174.7,.06,.10),(1480,.055,.16),(2349.3,.03,.24)): add("s7",bell(f,3.8,1.1),HIT+d,a,np.sin(f)*.5)
q=T(1.6); add("s7",sum(np.sin(2*np.pi*f*q+i)*np.exp(-((q-.25-.16*i)/.13)**2) for i,f in enumerate((2349,2960,3520,4699,5920))),HIT+.20,.022,np.linspace(-.7,.7,len(q))) # light runs round the copper
# ---- transitions, each centred on its own cut
add("trans",whoosh(1.35,.48,240,5200),T0[1]-.66,.13,np.linspace(.2,-.2,int(1.35*SR))) # up to the light and down
add("trans",whoosh(1.7,.60,140,3800),146/FPS,.20,np.linspace(.35,-.35,int(1.7*SR))); add("trans",boom(84,46,.8,.18),T0[2]-.02,.13) # the flight to the door, the air closes in as the camera enters
add("trans",whoosh(1.45,.62,150,4600),222/FPS,.20,np.linspace(-.3,.3,int(1.45*SR))) # out of the hall along the cable
q=T(1.5); add("trans",fade(flt(nz(1.5),[180,2400])*np.sin(np.pi*q/1.5)**2,.1,.1),T0[4]-.65,.10); add("trans",fade(whoosh(1.5,.5,170,2400),.25,.25),T0[5]-.7,.10) # the light changes around the coil; the light returns
L=int(1.7*SR); q=np.arange(L)/SR; ir=np.stack([flt(g.normal(0,1,L),5500,"low",1)*np.exp(-q/.32) for _ in(0,1)])*np.minimum(1,q/.010); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); wet=sum(BUS[k]*SEND[k] for k in BUS); wet=flt(np.stack([fftconvolve(wet[c],ir[c])[:N] for c in(0,1)]),190,"high")
x=sum(BUS.values())+wet*1.1; l=flt(x,[45,170]); x=x+flt(np.tanh(l*4)/4,[190,900])*.35; x*=np.interp(tt,[0,29.2,29.97],[1,1,0]) # overtones of the low end keep impacts audible on phone speakers
np.save(f"{O}/sfx.npy",x.astype("f4")); print("scene rms dB",[round(20*np.log10(np.sqrt((x[:,int(a*SR):int(b*SR)]**2).mean())),1) for a,b in zip(T0,T0[1:])],"peak",round(abs(x).max(),2)); print("events lock %.2f end %.2f waves %s arrivals %s"%(lock,end,[round(shot(5,58+18*k),2) for k in range(5)],[round(shot(5,108+18*k),2) for k in range(3)]))
