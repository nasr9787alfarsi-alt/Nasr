"""Original score for One Moment. Composed here; orchestral notes played by the MuseScore General sound font (MIT), electronic layers synthesised. usage: music.py OUTDIR"""
import sys,os,struct,subprocess,wave,numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
BEAT=.625; T0=[0,9.375,15,21.875,27.5,32.5,38.125,42]; HIT=38.125
mp=lambda t:float(np.interp(t,[0,8.75,11.25,13.75,16.25,18.75,21.25,23.75,25.,26.875,28.125,30.],[0,9.375,12.5,15.,18.75,21.875,25.,27.5,32.5,36.875,38.125,42.])); sn=lambda t:round(mp(t)/.3125)*.3125
O=sys.argv[1]; SF="/usr/share/sounds/sf3/MuseScore_General_Full.sf3"; SR=48000; N=42*SR; B=BEAT; g=np.random.default_rng(7)
n_=lambda s:{"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}[s[0]]+(s.count("#")-s[1:].count("b"))+12*(int(s[-1])+1)
STEMS={}
def P(st,prog,t,note,d,v,pan=64): STEMS.setdefault((st,prog,pan),[]).append((t,n_(note) if isinstance(note,str) else note,d,v))
CC={}
def swell(st,prog,pan,K): CC[(st,prog,pan)]=[(mp(a),b) for a,b in K] # expression curve (time,0..127)
def chord(st,prog,t,notes,d,v,pan=64): [P(st,prog,t+.012*i,q,d,v,pan) for i,q in enumerate(notes.split())]
R=9.375
H=[(0,9.375,"D2 A2","D4 F4 A4"),(9.375,12.5,"D2 A2","D4 F#4 A4 D5"),(12.5,15.,"B1 F#2","D4 F#4 B4"),(15.,18.75,"G1 G2","D4 G4 B4"),(18.75,21.875,"E2 B2","E4 G4 B4"),(21.875,25.,"B1 F#2","D4 F#4 B4"),(25.,27.5,"G1 G2","D4 G4 B4 D5"),(27.5,30.,"A1 A2","E4 A4 C#5"),(30.,32.5,"B1 F#2","D4 F#4 B4"),(32.5,35.,"G1 G2","D4 G4 B4 D5"),(35.,36.875,"E2 B2","E4 G4 B4"),(36.875,38.125,"A1 A2","E4 A4 C#5 E5"),(38.125,42.,"D2 A2 D3","D4 F#4 A4 D5")]
for a,b,lo,hi in H[1:]:
    chord("low",43,a,lo.split()[0],b-a+.05,86,50); chord("low",42,a,lo,b-a+.05,78,78); chord("str",49,a,hi,b-a+.12,82,58)
swell("low",43,50,[(0,0),(8.7,120),(10.2,100),(13,78),(18.7,84),(21.3,104),(23.7,88),(26.8,108),(28.1,124),(29.9,30)])
swell("low",42,78,[(0,0),(8.7,120),(10.2,100),(13,80),(18.7,84),(21.3,104),(23.7,88),(26.8,108),(28.1,124),(29.9,30)])
swell("str",49,58,[(0,0),(8.7,127),(10.2,108),(12.,74),(18.5,78),(21.2,112),(23.6,84),(25,96),(27.6,116),(28.1,126),(28.6,92),(29.9,20)])
swell("horn",60,46,[(0,118),(10.5,96),(11.4,60),(21.2,96),(23.8,70),(27.1,104),(28.1,124),(28.6,80),(29.9,16)])
swell("vln",48,70,[(0,120),(10.4,86),(11.2,60),(21.2,96),(23.6,70),(27.1,96),(28.1,122),(28.6,78),(29.9,20)])
# the reveal: the brand theme A-D-E-F#, wide; it returns with the logo
for t,q,d in((R,"D3",2.4),(R,"A3",2.4),(R,"F#4",1.2),(R+2*B,"E4",.6),(R+3*B,"D4",.65)): P("horn",60,t,q,d,104,46)
for t,q,d in((R,"A4",.6),(R+B,"D5",.6),(R+2*B,"E5",.6),(R+3*B,"F#5",1.4)): P("vln",48,t,q,d,104,70); P("vln",48,t,q[:-1]+str(int(q[-1])+1),d,82,70); P("bell",8,t,q[:-1]+str(int(q[-1])+1),d,66,72)
for i,q in enumerate("D3 A3 D4 F#4 A4 D5 F#5 A5".split()): P("harp",46,R-.5+.0625*i,q,2.4,56+5*i,84)
# four answers, four small piano turns
for t,q,v in((11.25,"F#5",56),(11.875,"D5",50),(12.5,"B4",50),(13.75,"D5",56),(14.375,"G5",56),(15.,"B5",50),(16.25,"G5",56),(16.875,"E5",50),(17.5,"B4",48),(18.75,"F#5",58),(19.375,"D5",52),(20.,"A5",58),(20.625,"F#5",52)): P("piano",0,sn(t),q,1.6,v,60)
for t,q,d in((25.,"D4",1.2),(26.25,"G4",1.2),(27.5,"E4",2.4),(30.,"D4",2.4),(32.5,"G4",2.4),(35.,"B4",1.8)): P("horn",60,t,q,d,78,46)
for t,a_,b_,d in((HIT-1.5*B,"A3","A4",.32),(HIT-B,"D4","D5",.32),(HIT-.5*B,"E4","E5",.32),(HIT,"F#4","F#5",2.8)): P("horn",60,t,a_,d,106,46); P("piano",0,t,b_,d+.6,86,60); P("bell",8,t,b_,d,82,72); P("vln",48,t,b_,d+.05,100,70)
P("horn",60,HIT,"D3",2.8,98,46); P("horn",60,HIT,"A3",2.8,90,46)
for i,q in enumerate("D5 A5 D6 F#6".split()): P("harp",46,HIT+.09*i,q,1.8,74-4*i,84)
for a,b,q in((R,12.5,"D4 F#4 A4"),(25.,27.4,"D4 G4 B4"),(30.,32.4,"D4 F#4 B4"),(HIT,41.9,"D4 F#4 A4 D5")): chord("choir",52,a,q,b-a+.1,76,64)
swell("choir",52,64,[(0,110),(9.6,90),(11.2,30),(21.2,70),(23.6,50),(28.,100),(28.6,64),(29.9,10)])
for t,v in((R,118),(R+2*B,66),(25.,86),(30.,80),(HIT-B/2,60),(HIT-B/4,76),(HIT,116)): P("timp",47,t,"D2" if t<11 or t>27 else "G1",1.8,v,64)
for a,b,lo,hi in H[2:-1]:
    c=[n_(q) for q in hi.split()]; k=0; t=a
    while t<b-.05:
        q=c[(k*2+k//3)%len(c)]
        if k%8 not in(3,6): P("pizz",45,t,q-(12 if k%4==0 else 0),.3,int(48+10*(k%4==0)+(8 if t>25 else 0)),40 if k%2 else 88)
        t+=B/2; k+=1
def smf(ev,prog,pan,cc,path):
    E=[(0,bytes([0xC0,prog])),(0,bytes([0xB0,10,pan])),(0,bytes([0xB0,91,0])),(0,bytes([0xB0,93,0])),(0,bytes([0xB0,7,110]))]; tk=lambda t:int(max(0,t)*960)
    for t,n,d,v in ev: t=max(0,t+(g.normal(0,.006) if t>.1 else 0)); v=max(1,min(127,int(v+g.integers(-3,4)))); E+= [(tk(t),bytes([0x90,n,v])),(tk(t+d),bytes([0x80,n,0]))]
    if cc: E+=[(tk(t),bytes([0xB0,11,int(np.interp(t,[c[0] for c in cc],[c[1] for c in cc]))])) for t in np.arange(0,42,.04)]
    E.sort(key=lambda e:(e[0],e[1][0]>>4!=8)); out=b""; p=0
    def vl(x):
        o=[x&127]; x>>=7
        while x: o.append(x&127|128); x>>=7
        return bytes(o[::-1])
    for t,m in E: out+=vl(t-p)+m; p=t
    out=b"\0\xff\x51\x03"+(500000).to_bytes(3,"big")+out+vl(max(0,42*960-p))+b"\xff\x2f\0"; open(path,"wb").write(b"MThd"+struct.pack(">IHHH",6,0,1,480)+b"MTrk"+struct.pack(">I",len(out))+out)
def rd(p): w=wave.open(p); x=np.frombuffer(w.readframes(-1),np.int16).reshape(-1,2).T/32768.; y=np.zeros((2,N)); m=min(N,x.shape[1]); y[:,:m]=x[:,:m]; return y
flt=lambda x,f,t,o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x)
G=dict(low=.80,str=1.0,trem=1.0,piano=1.15,horn=.72,bell=1.0,vln=.80,harp=.95,choir=1.35,timp=.62,pizz=.95) # stem levels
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
def root(t_): return next(n_(lo.split()[0]) for a,b,lo,hi in H if a<=t_<b or b>=42)
rt=np.array([440*2**((root(x)-69)/12) for x in np.arange(0,42,.005)]); f0=np.interp(t,np.arange(0,42,.005),rt); f0=np.where(f0<43,f0*2,f0); ph=2*np.pi*np.cumsum(f0)/SR
sub=np.sin(ph)*np.interp(t,[0,9.365,9.385,11.3,13,21.8,24.9,25.1,27.5,36.8,HIT,41.8],[0,0,.70,.30,.16,.16,.18,.34,.20,.22,.70,0])*.17; el+=sub
for a,b,lo,hi in H: # soft detuned saw pad, filter opens with the story
    i,j=int(a*SR),min(N,int((b+.5)*SR)); q=np.arange(j-i)/SR; e=np.minimum(1,q/.45)*np.clip((b+.5-a-q)/.6,0,1); y=np.zeros((2,j-i)); br=np.interp(a,[0,9.3,9.37,13,23,25,28,38],[4,4,14,7,8,13,9,14])
    for s in hi.split():
        f=440*2**((n_(s)-81)/12)
        for c,d in((0,-.0022),(1,.0024),(0,.0009),(1,-.0011)): y[c]+=sum(np.sin(2*np.pi*f*(1+d)*k*q+g.random()*6.28)/k*np.exp(-(k/br)**2) for k in range(1,16))
    el[:,i:j]+=y*e*.0115
k=0; x=9.375
while x<HIT-.01: # sixteenth-note plucks: density and brightness grow, the pattern moves with chord and position so it never simply loops
    a,b,lo,hi=next(h for h in H if h[0]<=x+1e-6<h[1]); c=[n_(s) for s in hi.split()]; pat=[0,2,1,2,0,1,2,1,2,0,2,1,1,2,0,2]; dens=np.interp(x,[9.3,12,14,24.9,25,30,38],[.85,.5,.34,.40,.62,.28,.45])
    if g.random()<dens:
        nt=c[pat[(k+k//16)%16]%len(c)]+(12 if (k*5)%7==0 else 0); f=440*2**((nt-69)/12); q=np.arange(int(.42*SR))/SR; br=np.interp(x,[9.3,12,14,25,38],[6.5,4,3.4,5,6.5]); y=sum(np.sin(2*np.pi*f*h*q)*np.exp(-q*(7+h*4))/h*np.exp(-(h/br)**2) for h in range(1,9))*np.minimum(1,q/.003); p=.65*np.sin(k*1.9); i=int(x*SR); m=min(N-i,len(y)); am=.034*(1 if k%4==0 else .7); el[0,i:i+m]+=y[:m]*am*(1-p)**.5; el[1,i:i+m]+=y[:m]*am*(1+p)**.5; [np.add.at(el[c_],slice(i+int(w*SR),min(N,i+int(w*SR)+m)),(y[:m]*am*v)[:max(0,min(N,i+int(w*SR)+m)-i-int(w*SR))]) for c_,w,v in((0,.469,.30),(1,.9375,.17))]
    x+=B/4; k+=1
el=flt(el,30,"high"); dry+=el; wet+=flt(el,250,"high")*.35
# --- one hall for the whole orchestra: decorrelated decaying noise, darker with time
L=int(2.6*SR); q=np.arange(L)/SR; ir=np.stack([flt(g.normal(0,1,L),6500,"low",1)*np.exp(-q/.42)+flt(g.normal(0,1,L),1800,"low",1)*np.exp(-q/.75)*.8 for _ in(0,1)])*np.minimum(1,q/.018); ir/=np.sqrt((ir**2).sum(1,keepdims=True)); wet=flt(np.stack([fftconvolve(wet[c],ir[c])[:N] for c in(0,1)]),170,"high"); mx=dry+wet*.85
mx*=np.interp(t,[0,8.87,9.12,41.1,41.97],[0,0,1,1,0]); np.save(f"{O}/music.npy",mx.astype("f4")); w=wave.open(f"{O}/music.wav","wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mx/abs(mx).max()*.9,-1,1).T*32767).astype("<i2").tobytes()); w.close()
print("stem max dB",LV,"electronics",round(20*np.log10(np.sqrt((el**2).mean())),1)); print("per scene dB",[round(20*np.log10(np.sqrt((mx[:,int(a*SR):int(b*SR)]**2).mean())),1) for a,b in zip(T0,T0[1:])],"peak",round(abs(mx).max(),2))
