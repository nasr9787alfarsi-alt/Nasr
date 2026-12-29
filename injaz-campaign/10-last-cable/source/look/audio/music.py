"""Original score for The Last Cable. Composed here; orchestral notes played by the MuseScore General sound font (MIT), electronic layers synthesised. usage: music.py OUTDIR"""
import sys,os,struct,subprocess,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from tl import *
O=sys.argv[1]; SF="/usr/share/sounds/sf3/MuseScore_General_Full.sf3"; SR=48000; N=30*SR; B=BEAT; g=np.random.default_rng(7)
n_=lambda s:{"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}[s[0]]+(s.count("#")-s[1:].count("b"))+12*(int(s[-1])+1)
STEMS={}
def P(st,prog,t,note,d,v,pan=64): STEMS.setdefault((st,prog,pan),[]).append((t,n_(note) if isinstance(note,str) else note,d,v))
CC={}
def swell(st,prog,pan,K): CC[(st,prog,pan)]=K # expression curve (time,0..127)
def chord(st,prog,t,notes,d,v,pan=64): [P(st,prog,t+.012*i,q,d,v,pan) for i,q in enumerate(notes.split())]
S=T0
# --- strings: harmony changes with the scenes, register opens upward through the film
H=[(0,3.75,"D2 A2","D4 E4 A4"),(3.75,6.875,"Bb1 F2","D4 F4 A4"),(6.875,8.75,"F2 C3","C4 F4 A4"),(8.75,10.,"C2 G2","C4 E4 G4"),(10.,11.875,"G1 G2","Bb3 D4 G4"),(11.875,13.125,"A1 A2","A3 D4 E4"),(13.125,14.375,"A1 A2","A3 C#4 E4 A4"),(14.375,16.875,"Bb1 F2 Bb2","D4 F4 A4 D5"),(16.875,18.75,"F2 C3","C4 F4 A4 C5"),(18.75,20.625,"C2 G2 C3","E4 G4 C5 E5"),(20.625,22.5,"D2 A2","F4 A4 D5"),(22.5,23.75,"Bb1 Bb2","F4 Bb4 D5"),(23.75,25.,"A1 A2","E4 A4 D5"),(25.,HIT,"A1 A2","E4 G4 C#5"),(HIT,30.,"D2 A2 D3","F#4 A4 D5 F#5")]
for a,b,lo,hi in H:
    chord("low",43,a,lo.split()[0],b-a+.05,82,50); chord("low",42,a,lo,b-a+.05,74,78); chord("str",49,a,hi,b-a+.12,78,58)
swell("low",43,50,[(0,60),(4,64),(10,72),(14.2,100),(14.6,112),(20.6,96),(24.,92),(25.5,118),(28,96),(29.9,30)])
swell("low",42,78,[(0,56),(4,60),(10,74),(14.2,104),(14.6,112),(20.6,96),(24.,92),(25.5,120),(28,96),(29.9,30)])
swell("str",49,58,[(0,30),(3.7,62),(6.9,66),(10,72),(13,92),(14.3,116),(16,100),(18.7,104),(20.4,104),(21,78),(24,92),(25.6,124),(25.95,112),(26.2,66),(28,62),(29.9,20)])
swell("horn",60,46,[(0,100),(14.3,118),(15.7,112),(16.1,70),(20.2,72),(20.6,84),(21.3,66),(24,70),(24.6,104),(25.6,124),(25.95,112),(26.15,58),(28.,50),(29.9,16)])
swell("vln",48,70,[(24.6,90),(25.6,122),(25.95,108),(26.15,56),(29.9,20)])
# tension under the winding: tremolo strings
for a,q in((11.875,"D4 A4"),(13.125,"E4 C#5")): chord("trem",44,a,q,1.25,70,70)
swell("trem",44,70,[(11.8,20),(14.3,110)])
# --- the brand theme A-D-E-F(#): a question at the start, half answered in the middle, resolved in major with the logo
for i,(q,b) in enumerate((("A4",0),("D5",1),("E5",2),("A4",3.5))): P("piano",0,.30+b*B*.95,q,1.8,58-3*i,60)
P("piano",0,.30,"D3",3.2,48,60)
for t,q,v in((3.75,"F5",54),(4.375,"A5",50),(5.,"D5",46),(5.9375,"C6",44),(6.875,"A4",50),(7.8125,"C5",48),(8.75,"G5",52),(9.6875,"E5",44)): P("piano",0,t,q,1.8,v,60)
for t,q,d in((14.375,"A3",.62),(15.,"D4",.62),(15.625,"E4",1.2),(16.875,"F4",1.8),(18.75,"G4",1.8)): P("horn",60,t,q,d,84,46)
for t,q,d in((14.375,"D3",2.4),(16.875,"C3",1.8),(18.75,"E3",1.8)): P("horn",60,t,q,d,70,46)
for t,q,d in((21.25,"D4",.6),(21.875,"E4",.6),(22.5,"D4",1.2),(23.75,"A3",.9)): P("horn",60,t,q,d,64,46)
TH=[(HIT-1.5*B,"A3","A4",.32),(HIT-B,"D4","D5",.32),(HIT-.5*B,"E4","E5",.32),(HIT,"F#4","F#5",4.)]
for t,a,b,d in TH: P("horn",60,t,a,d,104,46); P("piano",0,t,b,d+.6,84,60); P("bell",8,t,b,d,82,72); P("vln",48,t,b,d+.05,98,70)
P("horn",60,HIT,"D3",4,96,46); P("horn",60,HIT,"A3",4,88,46)
for i,q in enumerate("D5 A5 D6 F#6".split()): P("harp",46,HIT+.09*i,q,3,72-4*i,84)
for i,q in enumerate("D3 F3 Bb3 D4 F4 A4 D5".split()): P("harp",46,14.375-.63+.09*i,q,2,48+5*i,84)
for t,q in((HIT+2*B,"A5"),(HIT+3*B,"D6"),(HIT+4*B,"E6"),(HIT+5*B,"F#6")): P("bell",8,t,q,1.6,46,72)
# choir only where the energy crosses and at the end
for a,b,q in((14.6,16.875,"D4 F4 A4"),(16.875,18.75,"C4 F4 A4"),(18.75,20.7,"C4 E4 G4"),(HIT,29.9,"D4 F#4 A4 D5")): chord("choir",52,a,q,b-a+.1,72,64)
swell("choir",52,64,[(14.5,10),(16.5,62),(20.4,88),(25.5,70),(25.9,96),(26.3,58),(28.2,56),(29.9,10)])
# timpani: few, placed on structure
for t,v in((14.375,98),(18.75,62),(HIT-B/2,58),(HIT-B/4,74),(HIT,112)): P("timp",47,t,"D2" if t>20 else "Bb1",1.8,v,64)
for i in range(18): P("timp",47,13.125+i*1.25/18,"A1",.12,18+int(3.4*i),64)
# pizzicato pulse: enters with the stored energy, varies with each chord
for a,b,lo,hi in H:
    if a<6.8 or a>=25 or 14<a<14.4: continue
    c=[n_(q) for q in hi.split()]; k=0; t=a
    while t<b-.05:
        q=c[(k*2+k//3)%len(c)]
        if k%8 not in(3,6): P("pizz",45,t,q-(12 if k%4==0 else 0),.3,int(50+10*(k%4==0)+(8 if 13<a<20.6 else 0)),40 if k%2 else 88)
        t+=B/2; k+=1
def smf(ev,prog,pan,cc,path):
    E=[(0,bytes([0xC0,prog])),(0,bytes([0xB0,10,pan])),(0,bytes([0xB0,91,0])),(0,bytes([0xB0,93,0])),(0,bytes([0xB0,7,110]))]; tk=lambda t:int(max(0,t)*960)
    for t,n,d,v in ev: t=max(0,t+(g.normal(0,.006) if t>.1 else 0)); v=max(1,min(127,int(v+g.integers(-3,4)))); E+= [(tk(t),bytes([0x90,n,v])),(tk(t+d),bytes([0x80,n,0]))]
    if cc: E+=[(tk(t),bytes([0xB0,11,int(np.interp(t,[c[0] for c in cc],[c[1] for c in cc]))])) for t in np.arange(0,30,.04)]
    E.sort(key=lambda e:(e[0],e[1][0]>>4!=8)); out=b""; p=0
    def vl(x):
        o=[x&127]; x>>=7
        while x: o.append(x&127|128); x>>=7
        return bytes(o[::-1])
    for t,m in E: out+=vl(t-p)+m; p=t
    out=b"\0\xff\x51\x03"+(500000).to_bytes(3,"big")+out+vl(max(0,30*960-p))+b"\xff\x2f\0"; open(path,"wb").write(b"MThd"+struct.pack(">IHHH",6,0,1,480)+b"MTrk"+struct.pack(">I",len(out))+out)
def rd(p): w=wave.open(p); x=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).T/32768.; y=np.zeros((2,N)); m=min(N,x.shape[1]); y[:,:m]=x[:,:m]; return y
flt=lambda x,f,t,o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x)
G=dict(low=.80,str=1.0,trem=1.0,piano=1.15,horn=.72,bell=1.0,vln=.80,harp=.95,choir=1.3,timp=.85,pizz=1.9) # stem levels
SEND=dict(low=.10,str=.30,trem=.30,piano=.32,horn=.40,bell=.45,vln=.34,harp=.42,choir=.45,timp=.26,pizz=.28)
ps=[]
for (st,pr,pan),ev in STEMS.items(): f=f"{O}/m_{st}_{pr}_{pan}"; smf(ev,pr,pan,CC.get((st,pr,pan)),f+".mid"); ps.append((st,f,None)); not os.path.exists(f+".wav") and subprocess.run(["fluidsynth","-ni","-q","-g","0.6","-R","0","-C","0","-r",str(SR),"-F",f+".wav",SF,f+".mid"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
dry=np.zeros((2,N)); wet=np.zeros((2,N)); LV={}
for st,f,p in ps:
    x=rd(f+".wav")*G[st]
    if st=="low": x=flt(x,42,"high")
    if st in("str","vln"): x=x+.20*flt(x,5200,"high",1)
    if st=="piano": x=flt(x,120,"high",1)
    dry+=x; wet+=x*SEND[st]; r=np.sqrt((x**2).mean(0)); LV[st]=round(20*np.log10(np.sqrt(np.convolve(r**2,np.ones(SR//2)/(SR//2),"same").max())+1e-9),1)
# --- electronics: sub, breathing pad, evolving arpeggio
t=np.arange(N)/SR; el=np.zeros((2,N))
def root(t_): return next(n_(lo.split()[0]) for a,b,lo,hi in H if a<=t_<b or b>=30)
rt=np.array([440*2**((root(x)-69)/12) for x in np.arange(0,30,.005)]); f0=np.interp(t,np.arange(0,30,.005),rt); f0=np.where(f0<43,f0*2,f0); ph=2*np.pi*np.cumsum(f0)/SR
sub=np.sin(ph)*np.interp(t,[0,.05,1.2,6.8,10,14.2,14.4,20.6,21.5,25,HIT,28.4,29.8],[0,.5,.24,.26,.36,.44,.72,.62,.42,.44,.80,.55,0])*.20; el+=sub
for a,b,lo,hi in H: # soft detuned saw pad, filter opens with the story
    i,j=int(a*SR),min(N,int((b+.5)*SR)); q=np.arange(j-i)/SR; e=np.minimum(1,q/.45)*np.clip((b+.5-a-q)/.6,0,1); y=np.zeros((2,j-i)); br=np.interp(a,[0,10,14,20,24,26],[4,6,11,13,8,14])
    for s in hi.split():
        f=440*2**((n_(s)-81)/12)
        for c,d in((0,-.0022),(1,.0024),(0,.0009),(1,-.0011)): y[c]+=sum(np.sin(2*np.pi*f*(1+d)*k*q+g.random()*6.28)/k*np.exp(-(k/br)**2) for k in range(1,16))
    el[:,i:j]+=y*e*.0115
k=0; x=6.875
while x<HIT-.01: # sixteenth-note plucks: density and brightness grow, the pattern moves with chord and position so it never simply loops
    a,b,lo,hi=next(h for h in H if h[0]<=x+1e-6<h[1]); c=[n_(s) for s in hi.split()]; pat=[0,2,1,2,0,1,2,1,2,0,2,1,1,2,0,2]; dens=np.interp(x,[6.8,10,14.3,14.4,20.6,20.7,23.7,25.6],[.42,.62,.98,.90,.96,.45,.55,.95])
    if g.random()<dens and not 14.2<x<14.38:
        nt=c[pat[(k+k//16)%16]%len(c)]+(12 if (k*5)%7==0 else 0); f=440*2**((nt-69)/12); q=np.arange(int(.42*SR))/SR; br=np.interp(x,[7,14,20,21,25.6],[2.2,5,6.5,3,6.5]); y=sum(np.sin(2*np.pi*f*h*q)*np.exp(-q*(7+h*4))/h*np.exp(-(h/br)**2) for h in range(1,9))*np.minimum(1,q/.003); p=.65*np.sin(k*1.9); i=int(x*SR); m=min(N-i,len(y)); am=.050*(1 if k%4==0 else .7); el[0,i:i+m]+=y[:m]*am*(1-p)**.5; el[1,i:i+m]+=y[:m]*am*(1+p)**.5; [np.add.at(el[c_],slice(i+int(w*SR),min(N,i+int(w*SR)+m)),(y[:m]*am*v)[:max(0,min(N,i+int(w*SR)+m)-i-int(w*SR))]) for c_,w,v in((0,.469,.30),(1,.9375,.17))]
    x+=B/4; k+=1
el=flt(el,30,"high"); dry+=el; wet+=flt(el,250,"high")*.35
# --- one hall for the whole orchestra: decorrelated decaying noise, darker with time
L=int(2.6*SR); q=np.arange(L)/SR; ir=np.stack([flt(g.normal(0,1,L),6500,"low",1)*np.exp(-q/.42)+flt(g.normal(0,1,L),1800,"low",1)*np.exp(-q/.75)*.8 for _ in(0,1)])*np.minimum(1,q/.018); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); wet=flt(np.stack([fftconvolve(wet[c],ir[c])[:N] for c in(0,1)]),170,"high"); mx=dry+wet*.85
mx*=np.interp(t,[0,.02,29.2,29.97],[0,1,1,0]); np.save(f"{O}/music.npy",mx.astype("f4")); w=wave.open(f"{O}/music.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx/abs(mx).max()*.9,-1,1).T*32767).astype("<i2").tobytes()); w.close()
print("stem max dB",LV,"electronics",round(20*np.log10(np.sqrt((el**2).mean())),1)); print("per scene dB",[round(20*np.log10(np.sqrt((mx[:,int(a*SR):int(b*SR)]**2).mean())),1) for a,b in zip(T0,T0[1:])],"peak",round(abs(mx).max(),2))
