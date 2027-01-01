"""Sound design and mix for the film. Effects and the opening pulse are synthesised here; the score comes from score.py. Every question has its own note, on the frame it enters; the freeze is a sample-exact cut to digital silence.
usage: snd.py OUT.wav [VOICE.wav cut points...]"""
import sys,json,math,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import maximum_filter1d,uniform_filter1d
SR=48000; FPS=24; NF=720; F0=150; ENT=(15,60,94,122); HITF=210; N=int(NF/FPS*SR); g=np.random.default_rng(3); tt=np.arange(N)/SR; F=lambda f:f/FPS; TZ=F(F0); TH=F(HITF); BEAT=.625
flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x); db=lambda x:10**(x/20); M={"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
hz=lambda n:440*2**((M[n[0]]+n.count("#")-n[1:].count("b")+12*(int(n[-1])+1)-69)/12)
dry=np.zeros((2,N)); wet=np.zeros((2,N)); mus=np.zeros((2,N)); musw=np.zeros((2,N))
def put(b,x,t,pan=0.,gn=1.): # pan -1..1
    j=int(t*SR); x=np.atleast_2d(x); a=max(0,-j); j=max(0,j); m=min(N-j,x.shape[1]-a)
    if m<=0: return
    l,r=np.cos((pan+1)*np.pi/4),np.sin((pan+1)*np.pi/4); b[0,j:j+m]+=gn*1.41*l*x[0,a:a+m]; b[1,j:j+m]+=gn*1.41*r*x[-1,a:a+m]
T=lambda d:np.arange(int(d*SR))/SR
def glass(f,d=.9,br=1.,drop=.0): # struck glass: a clean fundamental, a few inharmonic partials that die quickly
    t=T(d); ph=2*np.pi*np.cumsum(f*(1+drop*np.exp(-t/.012)))/SR; y=np.sin(ph)*np.exp(-t/(d*.24))
    for r,a,q in((2.0,.28,.16),(2.76,.22*br,.10),(5.40,.13*br,.05),(8.93,.06*br,.025)): y+=a*np.sin(r*ph+g.uniform(0,6))*np.exp(-t/(d*q))
    c=flt(g.normal(0,1,len(t)),[3500,11000])*np.exp(-t/.0035); return (y+.22*br*c)*np.minimum(1,t/.0012)
def air(d,f0,f1): # the slab moving through air just before its note
    t=T(d); n=g.normal(0,1,len(t)); y=sum(flt(n,[a,a*1.8])*np.exp(-.5*((t/d-c)/.22)**2) for a,c in((f0,.35),((f0*f1)**.5,.65),(f1,.9))); return y/np.abs(y).max()*np.sin(np.pi*np.minimum(1,t/d))**1.5
q1,q2,q3,q4=map(F,ENT)
for t,p,a,b in((q1,-.45,500,2600),(q2,.5,700,3400),(q3,.1,300,1500),(q4,-.4,500,4200)): put(dry,air(.34,a,b),t-.27,p,.10)
put(dry,glass(hz("A5"),.75,.8,.35),q1,-.25,.36); put(wet,glass(hz("A5"),.75,.8,.35),q1,-.25,.30)
for k,(n,v) in enumerate((("E5",.26),("B5",.34))): put(dry,glass(hz(n),.85,1.1),q2+.085*k,.35,v); put(wet,glass(hz(n),.85,1.1),q2+.085*k,.35,v*.9)
t=T(.7); low=np.sin(2*np.pi*np.cumsum(62+60*np.exp(-t/.03))/SR)*np.exp(-t/.16); put(dry,low,q3,0,.42); put(dry,glass(hz("D4"),1.3,.7),q3,.05,.46); put(wet,glass(hz("D4"),1.3,.7),q3,.05,.42); put(dry,glass(hz("A4"),1.1,.6),q3+.02,.05,.16)
for k,(n,v) in enumerate((("A4",.38),("D5",.30),("E5",.33),("G#5",.38))): put(dry,glass(hz(n),.62,1.2),q4+.06*k,-.35+.2*k,v); put(wet,glass(hz(n),.62,1.2),q4+.06*k,-.35+.2*k,v*.55)
# tension after the fourth: one unresolved note that swells into the cut
t=T(TZ-q4); e=(t/t[-1])**3.4; r=sum(np.sin(2*np.pi*hz(n)*t*(1+.0015*k))*a for k,(n,a) in enumerate((("G#4",.5),("G#5",.35),("D5",.4),("E6",.12)))); put(dry,r*e,q4,0,.13); nz=flt(g.normal(0,1,len(t)),[1200,9000])*e; put(dry,nz,q4,0,.05)
# --- street: rain, tyres
n=np.stack([g.normal(0,1,N) for _ in(0,1)]); bed=np.stack([flt(flt(c,350,"high",1),7000,"low",1)*.012+flt(c,[60,210])*.05 for c in n]); amp=np.interp(tt,[0,.8,TZ],[.3,1,1.15]); amp=np.where(tt<TZ,amp,np.interp(tt,[23.8,24.1,26.2,27.2,28.4],[0,1.25,1.1,.5,.18])); dry+=bed*amp; sp=np.interp(tt,[0,TZ-.001,TZ,23.8,24.3,25.4,26.7],[1,1,0,0,1.05,1.15,0]); mt=2*np.pi*np.cumsum(95+150*sp)/SR; dry+=(np.sin(mt)+.45*np.sin(2.01*mt)+.25*np.sin(5.02*mt))*sp*.016*np.minimum(1,tt/.3)
# --- music, part one: a pulse that tightens
def saw(f,d,det=.004,h=14): t=T(d); return sum(np.sin(2*np.pi*f*k*(1+s*det)*t+k*s)/k for k in range(1,h) for s in(-1,0,1))/3
def kick(v=1.): t=T(.32); return v*np.sin(2*np.pi*np.cumsum(46+120*np.exp(-t/.022))/SR)*np.exp(-t/.10)
for i in range(int(TZ/(BEAT/4))+1):
    t0=i*BEAT/4
    if t0>=TZ: break
    u=t0/TZ; f=hz("D2") if i%8 not in(6,) else hz("F2"); d=.13; x=saw(f,d,h=18); x=flt(x,260+1900*u**1.6,"low",4)*np.exp(-T(d)/.055)*np.minimum(1,T(d)/.002); put(mus,x,t0,0,.30+.14*u)
    if i%2==1 and u>.35: put(mus,flt(g.normal(0,1,int(.05*SR)),8000,"high")*np.exp(-T(.05)/.010),t0,.3*(-1)**(i//2),.035+.05*u)
for i in range(10):
    if i*BEAT<TZ-.01: put(mus,kick(),i*BEAT,0,.50)
for i,(a,b,ns) in enumerate(((0,2.5,"D3 A3"),(2.5,3.75,"D3 A3 F4"),(3.75,5.,"C3 G3 F4"),(5.,TZ,"D3 G#3 F4 B4"))):
    d=b-a+.15; x=sum(flt(saw(hz(q),d),500+500*i,"low",2) for q in ns.split()); w=np.minimum(1,T(d)/.35)*np.minimum(1,(d-T(d))/.15); put(mus,x*w,a,0,.045+.012*i)
# --- the climb: nothing at first, then air and a low rise, never a melody, so the return can land
J0=int(round(TZ*SR))
KEEP=dry*(tt>23.7)
for b in(dry,wet,mus,musw): b[:,J0:]=0
dry+=KEEP # nothing that began before the freeze survives it
ta=F(174); d=TH-ta; t=T(d); e=(t/d)**2.6; nn=g.normal(0,1,(2,len(t))); up=np.stack([sum(flt(c,[a,a*2])*np.exp(-.5*((t/d-p)/.25)**2) for a,p in((180,.35),(600,.65),(2200,.95))) for c in nn])*e; put(dry,up,ta,0,.16); s_=np.sin(2*np.pi*np.cumsum(36+37*(t/d)**2)/SR)*e; put(dry,s_,ta,0,.34)
rv=glass(hz("D5"),1.6,.6)[::-1]; put(wet,rv,TH-len(rv)/SR,0,.16)
for k in range(16): z=ta+.05+(d-.35)*(k/16)**.8; put(wet,glass(hz(["D7","A6","E7","F#6"][k%4]),.35,.5),z,float(g.uniform(-.8,.8)),.022+.02*k/16) # hanging drops passing the lens
# --- the return: brand resolution in D major
t=T(3.0); boom=np.sin(2*np.pi*np.cumsum(38+70*np.exp(-t/.05))/SR)*np.exp(-t/.75); put(mus,boom,TH,0,.80); im=flt(g.normal(0,1,int(1.2*SR)),[90,2400])*np.exp(-T(1.2)/.16); put(mus,im,TH,0,.16); put(musw,im,TH,0,.22)
SCORE=np.load("mus/music.npy").astype(float); mus+=SCORE*.62*(tt>8.2)
for k,q in enumerate("D5 A5 D6 F#6".split()): put(musw,glass(hz(q),1.8,.8),TH+.05*k,-.5+.33*k,.2)
def whoosh(f0,f1,a,b,p,v): x=air((f1-f0)/24,a,b); put(dry,x,F(f0),p,v); put(wet,x,F(f0),-p,v*.5)
def ding(n,f,p=0,v=.2,d=1.2,br=.7): x=glass(hz(n),d,br); put(dry,x,F(f),p,v); put(wet,x,F(f),p,v)
def thump(f,v,a=48,b=70,d=.5): t=T(d); put(dry,np.sin(2*np.pi*np.cumsum(a+b*np.exp(-t/.025))/SR)*np.exp(-t/(d*.25)),F(f),0,v)
def tick(f,p,v,n=3200.): t=T(.05); x=(np.sin(2*np.pi*n*t)*np.exp(-t/.004)+.6*np.sin(2*np.pi*n*.41*t)*np.exp(-t/.010))*np.minimum(1,t/.0006); put(dry,x,F(f),p,v); put(wet,x,F(f),p,v*.25)
def beam(f0,f1,a,b,v): # light running along the ground
    d=(f1-f0)/24; t=T(d); w=np.sin(np.pi*np.minimum(1,t/d))**.7; ph=2*np.pi*np.cumsum(a*(b/a)**(t/d))/SR; x=(np.sin(ph)+.4*np.sin(2.003*ph)+.2*np.sin(3.01*ph))*w; put(dry,x,F(f0),-.3,v); put(wet,x,F(f0),.4,v)
# 1 the panel falls, its edge opens into a ring, light runs to the station
whoosh(244,263,2600,400,-.3,.12); thump(262,.36); ding("D5",262,0,.16,1.0); beam(262,281,180,760,.055); ding("A5",280,.2,.20); ding("D6",282,.25,.16)
whoosh(306,327,500,1800,.2,.07)
# 2 one panel becomes two: a clean glass break, then two different answers
t=T(.22); cr=(flt(g.normal(0,1,len(t)),[2500,12000])*np.exp(-t/.02)); put(dry,cr,F(330),0,.13); ding("E6",330,-.1,.10,.5,1.6); ding("B6",331,.1,.08,.4,1.6); thump(330,.22,70,60,.3)
ding("A5",336,-.35,.20); ding("D6",339,-.35,.24); ding("F#4",344,.4,.20,.9,.3)
whoosh(380,403,500,2600,.2,.09)
# 3 the panel turns over; a mechanical counter runs down to its last digit
whoosh(404,420,700,3000,-.1,.12); thump(419,.20,90,60,.25); tick(420,0,.16,2100)
e=lambda p:1-(1-p)**3; fr=np.linspace(0,1,2000); val=e(fr)
for k in range(1,26): tick(412+25*np.interp(k/25,val,fr),.15*(-1)**k,.10+.05*(k==25),2600+300*(k%3))
ding("B5",437,0,.22); ding("E6",439,.1,.14)
whoosh(446,467,900,3200,-.2,.10)
# 4 the edge bends into a ring; the dial fills
t=T(.6); x=(np.sin(2*np.pi*np.cumsum(330*2**(t/.6))/SR)+.5*np.sin(2*np.pi*np.cumsum(911*2**(t/.6*.7))/SR))*np.sin(np.pi*t/.6)**1.4; put(dry,x,F(460),0,.07); put(wet,x,F(460),0,.07); thump(467,.26)
for k in range(42): z=k/42; q=.5; fk=474+32*(.5-math.sin(math.asin(1-2*z)/3)); tick(fk,.6*math.sin(k/72*6.28),.055+.035*z,1800+38*k)
ding("F#5",506,0,.20); ding("A5",508,.1,.16); ding("D6",510,.2,.12)
# the whole application
whoosh(510,538,300,1700,0,.13)
for k,n_ in enumerate(("D5","F#5","A5","D6")): ding(n_,526+3*k,(.45,-.45,.45,-.45)[k],.13,.9)
# time comes back: rain, tyres, motor
whoosh(560,602,1500,260,0,.15); thump(572,.50,40,60,.9)
ding("D4",640,0,.16,1.6,.4); beam(628,642,220,440,.05); ta2=F(646); d=28.125-ta2; t=T(d); e_=(t/d)**2; put(dry,np.stack([flt(c,[300,4000]) for c in g.normal(0,1,(2,len(t)))])*e_,ta2,0,.05); beam(644,675,147,588,.05)
t=T(1.8); put(mus,np.sin(2*np.pi*np.cumsum(38+60*np.exp(-t/.05))/SR)*np.exp(-t/.5),28.125,0,.55)
# --- space; the freeze cuts everything, tails included
L=int(1.9*SR); q=np.arange(L)/SR; ir=np.stack([flt(flt(g.normal(0,1,L),7500,"low",1),220,"high",1)*np.exp(-q/.38)*np.minimum(1,q/.006) for _ in(0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); rev=lambda x:np.stack([fftconvolve(x[c],ir[c])[:N] for c in(0,1)])
j=int(round(TZ*SR)); pre=(np.arange(N)<j)
def split(x): return x*pre,x*~pre
A=dry+0; a1,a2=split(wet); m1,m2=split(musw); W1=rev(a1+m1)*pre; W2=rev(a2+m2)
k=int(.0015*SR); cut=np.ones(N); cut[j-k:j]=np.linspace(1,0,k)
B1=(A*pre+W1*.8)*cut; B2=A*~pre+W2*.8; M1=mus*pre*cut; M2=mus*~pre
LV=len(sys.argv)>2; voice=np.load(sys.argv[2]).astype(float) if LV else np.zeros((2,N))
if LV: # music and effects step back under every phrase, most in the range where speech lives
    act=maximum_filter1d(np.abs(voice).max(0)[::48],240); act=np.repeat(uniform_filter1d(np.clip(act/.10,0,1),110),48)[:N]
    def duck(x,g_,q): d=db(-g_*act); m_=np.stack([flt(c,[700,4200]) for c in x]); return x*d-m_*d*(1-db(-q*act))
    voice=voice*(1+.15*np.interp(tt,[3.9,4.05,6.2,6.24],[0,1,1,0])); M1=duck(M1,11,6); B1=duck(B1,8,5); M2=duck(M2,8.5,5); B2=duck(B2,5,4); W_=np.ones(N)
VG=float(sys.argv[3]) if len(sys.argv)>3 else 1.3; fade=np.interp(tt,[0,.02,NF/FPS-.35,NF/FPS],[0,1,1,0]); mix=(B1+M1*.85+B2+M2*.9)*fade+voice*VG
mix*=db(-1.5); pk=np.abs(resample_poly(mix,4,1,axis=1)).max(0)[:N*4].reshape(-1,4).max(1); c=db(-1.5)
lev=np.sqrt((mix[:,tt>TH]**2).mean()); GL_=float(sys.argv[4]) if len(sys.argv)>4 else .15; mix*=GL_/lev; pk*=GL_/lev; gr=np.minimum(1,c/(pk+1e-9)); k=192; gr=uniform_filter1d(-maximum_filter1d(-gr,2*k+1),k); 
out=mix*gr; out[:,j:int((TZ+.40)*SR)]=0 if not LV else out[:,j:int((TZ+.40)*SR)]*0
wavfile.write(sys.argv[1],SR,(out.T*32767).round().astype("i2")); np.save(sys.argv[1][:-4]+"_fx.npy",(B1).astype("f4"))
if LV:
    R_=np.sqrt(uniform_filter1d(voice.mean(0)**2,4800)); on=R_>.04; bg_=mix.mean(0)-voice.mean(0)*VG*db(-1.5)*GL_/lev; print("voice above everything else, dB:",[(round(a,1),round(10*np.log10(((mix.mean(0)-bg_)[int(a*SR):int(b*SR)]**2).mean()/((bg_[int(a*SR):int(b*SR)]**2).mean()+1e-9)),1)) for a,b in((.85,2.2),(2.6,3.7),(4.1,4.9),(5.25,6.1),(8.0,8.5),(9.2,10.7),(11.6,12.4),(14.1,14.7),(15.1,15.7),(17.2,18.4),(19.7,20.8),(21.8,23.4),(24.3,25.9),(28.4,29.2))])
w=int(.25*SR); print("level per quarter second",[int(20*np.log10(np.sqrt((out[:,i:i+w]**2).mean())+1e-9)) for i in range(0,N-w,w)]); print("limiter",round(20*np.log10(gr.min()),1))
