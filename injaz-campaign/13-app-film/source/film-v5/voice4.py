"""Narration for version 3. Whole phrases from relaxed takes; breaths kept, hardly any processing.
usage: voice4.py B film|preview OUT.npy"""
import sys,json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
V,MODE,OUT=sys.argv[1:4]; SR=48000; K="../../vo/fus/"; NS=3.40; g=np.random.default_rng(5); flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x)
# take, from, to, film time, preview gap before. Every phrase comes from the same mood (chat c1_2); nothing is stretched or sped up
P=[("T_1_2_11",.38,3.78,9.85,.4),("M_1_2_31",.30,2.52,16.70,1.0),("D_1_2_42",2.38,5.06,25.40,.8),("Z_1_2_31",.30,NS,32.85,1.0),("X_1_2_42",6.08,7.42,38.55,.8)]
tot=sum(b-a+q for _,a,b,_,q in P)+.6; N=int((43 if MODE=="film" else tot)*SR); vo=np.zeros(N); vt=[]; cur=0
for k,a,b,p,q in P:
    x,r=sf.read(f"{K}{k}.wav"); assert r==SR; x=x/np.sqrt((x[np.abs(x)>.03]**2).mean())*.16; y=x[int(a*SR):int(b*SR)].copy(); m=int(.025*SR); y[:m]*=np.linspace(0,1,m); m=int(.09*SR); y[-m:]*=np.linspace(1,0,m)**1.5
    y*=10**({}.get(p,0)/20) # even level from line to line
    if p==38.55: w=np.arange(len(y))/SR+a; y*=10**(np.interp(w,[7.15,7.20,7.28,7.32],[0,9,9,0])/20) # the closing t of VOLT
    cur+=q; t=p if MODE=="film" else cur; j=int(t*SR); vo[j:j+len(y)]+=y; vt.append((round(t,2),round(t+b-a,2))); cur+=b-a
vo=flt(vo,75,"high"); vo=vo+.10*flt(vo,[170,340])
e=np.sqrt(uniform_filter1d(vo**2,int(.05*SR))+1e-9); gr=np.minimum(1,(.17/e))**.35; vo*=uniform_filter1d(gr,int(.06*SR)) # a light hand on the level
L=int(.22*SR); q=np.arange(L)/SR; rm=np.stack([flt(g.normal(0,1,L),[300,5000])*np.exp(-q/.045)*(q>.010) for _ in(0,1)]); rm/=np.sqrt((rm**2).sum(1,keepdims=True)); x=np.stack([vo,vo])+.045*np.stack([fftconvolve(vo,rm[c])[:N] for c in(0,1)]); 
x*=.78/np.abs(x).max()
np.save(OUT,x.astype("f4")); json.dump(vt,open("vt.json" if MODE=="film" else f"vt_{V}.json","w")); sf.write(OUT[:-4]+".wav",x.T,SR); print(V,MODE,vt)
