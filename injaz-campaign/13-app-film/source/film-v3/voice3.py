"""Narration for version 3. Whole phrases from relaxed takes; breaths kept, hardly any processing.
usage: voice3.py A|B film|preview OUT.npy"""
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
V,MODE,OUT=sys.argv[1:4]; SR=48000; K="../../vo/nat/"; g=np.random.default_rng(5); flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x)
# take, from, to, film time, preview gap before
P={"A":[("O_s1_1_21",.70,3.95,9.80,.4),("T_s1_1_12",3.38,5.47,16.70,1.3),("T_s1_1_12",5.60,7.42,26.00,.9),("Z_s1_1_32",.36,2.90,32.85,1.3),("Z_s1_1_32",3.36,4.40,38.40,1.0)],
"B":[("O_d1_1_22",.08,3.78,9.85,.4),("T_d1_1_12",3.16,4.98,16.70,1.3),("T_d1_1_12",5.14,6.82,26.00,.9),("Z_d1_1_32",.36,3.04,32.85,1.3),("Z_d1_1_32",3.56,4.62,38.40,1.0)]}[V]
tot=sum(b-a+q for _,a,b,_,q in P)+.6; N=int((42 if MODE=="film" else tot)*SR); vo=np.zeros(N); vt=[]; cur=0
for k,a,b,p,q in P:
    x,r=sf.read(f"{K}{k}.wav"); assert r==SR; x=x/np.sqrt((x[np.abs(x)>.03]**2).mean())*.16; y=x[int(a*SR):int(b*SR)].copy(); m=int(.025*SR); y[:m]*=np.linspace(0,1,m); m=int(.09*SR); y[-m:]*=np.linspace(1,0,m)**1.5
    cur+=q; t=p if MODE=="film" else cur; j=int(t*SR); vo[j:j+len(y)]+=y; vt.append((round(t,2),round(t+b-a,2))); cur+=b-a
vo=flt(vo,75,"high"); vo=vo+.10*flt(vo,[170,340])
e=np.sqrt(uniform_filter1d(vo**2,int(.05*SR))+1e-9); gr=np.minimum(1,(.17/e))**.35; vo*=uniform_filter1d(gr,int(.06*SR)) # a light hand on the level
L=int(.22*SR); q=np.arange(L)/SR; rm=np.stack([flt(g.normal(0,1,L),[300,5000])*np.exp(-q/.045)*(q>.010) for _ in(0,1)]); rm/=np.sqrt((rm**2).sum(1,keepdims=True)); x=np.stack([vo,vo])+.045*np.stack([fftconvolve(vo,rm[c])[:N] for c in(0,1)]); 
if V=="B" and MODE=="film": w=np.arange(N)/SR; x*=10**(np.interp(w,[18.10,18.28,18.52,18.6],[0,4.5,4.5,0])/20) # the last letter of «تحتار» is soft
x*=.78/np.abs(x).max()
np.save(OUT,x.astype("f4")); json.dump(vt,open("vt.json" if MODE=="film" else f"vt_{V}.json","w")); sf.write(OUT[:-4]+".wav",x.T,SR); print(V,MODE,vt)
