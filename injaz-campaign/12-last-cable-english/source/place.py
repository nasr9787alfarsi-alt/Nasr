"""English narration alone on the film's timeline: one continuous take, only the pauses between lines are lengthened. Same voice finishing as the Arabic mix (mix8.py), without its two Arabic word repairs.
usage: place.py TAKE.wav OUT.wav"""
import sys,wave,subprocess,re,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
from scipy.ndimage import maximum_filter1d,uniform_filter1d
V,OUT=sys.argv[1:3]; SR=48000; N=30*SR; g=np.random.default_rng(5)
flt=lambda x,f,t="band",o=2:sosfilt(butter(o,f,t,fs=SR,output="sos"),x); db=lambda x:10**(x/20)
v,r=sf.read(V); assert r==SR; k=480; e=20*np.log10(np.sqrt((v[:len(v)//k*k].reshape(-1,k)**2).mean(1))+1e-7); e-=np.percentile(e,97)
P=[.60,4.05,7.02,11.62,15.95,21.32,26.10,27.55]; W=[0,3.08,5.32,8.04,10.80,14.52,18.54,19.86]; S=[]
for w in W: # the pause nearest the recogniser's word start: cut = its quietest middle, first = first sound after it
    if w==0: S.append((0.,np.argmax(e>-32)/100)); continue
    c=[];i=0
    while i<len(e):
        if e[i]<-32:
            j=i
            while j<len(e) and e[j]<-32: j+=1
            if j-i>=10: c.append((i/100,j/100))
            i=j
        else: i+=1
    a,b=min(c,key=lambda q:abs(q[1]-w)); S.append((max(a+.08,b-.12),b))
vo=np.zeros(N)
for i,((c,s),p) in enumerate(zip(S,P)):
    f=S[i+1][0] if i+1<len(S) else len(v)/SR; x=v[int(c*SR):int(f*SR)].copy(); q=int(.04*SR); w_=.5-.5*np.cos(np.pi*np.arange(q)/q)
    if i: x[:q]*=w_
    x[-q:]*=w_[::-1]; j=int((p-(s-c))*SR); m=min(N-j,len(x)); vo[j:j+m]+=x[:m]; print(f"line {i+1}: in take {s:.2f}, in film {p:.2f}, piece ends {j/SR+m/SR:.2f}, clipped {len(x)-m}")
vo=flt(vo,100,"high"); vo=vo+.12*flt(vo,[180,330])+.08*flt(vo,[2200,4200])+.08*flt(vo,9500,"high",1)-.08*flt(vo,[380,650])
def env(x,a,r):
    p=np.sqrt(uniform_filter1d(x**2,int(.012*SR))+1e-12)[::48]; y=np.empty_like(p); s=0.; ka,kr=np.exp(-1/(a*1000)),np.exp(-1/(r*1000))
    for i,q in enumerate(p): k=ka if q>s else kr; s=k*s+(1-k)*q; y[i]=s
    return np.interp(np.arange(len(x)),np.arange(len(p))*48,y)
def comp(x,th,ra,a,r): e=20*np.log10(env(x,a,r)+1e-9); return x*db(-np.maximum(0,e-th)*(1-1/ra))
vo/=np.percentile(np.abs(vo[np.abs(vo)>.02]),99); vo*=.5; ref=20*np.log10(np.sqrt((vo[np.abs(vo)>.03]**2).mean())); vo=comp(vo,ref-1,2.,.012,.16); vo=comp(vo,ref+3,3.,.003,.07)
sb=flt(vo,[5800,11500]); se=env(sb,.002,.05); th=np.percentile(se[se>1e-4],93); vo-=sb*(1-np.minimum(1,(th/(se+1e-9))**.6))
L=int(.30*SR); q=np.arange(L)/SR; rm=np.stack([flt(flt(g.normal(0,1,L),5000,"low",1),300,"high",1)*np.exp(-q/.055)*(q>.012) for _ in(0,1)]); rm/=np.sqrt((rm**2).sum(1,keepdims=True)); x=np.stack([vo,vo])+.10*np.stack([fftconvolve(vo,rm[c])[:N] for c in(0,1)])
np.save(OUT[:-4]+"_dry.npy",x.astype("f4"))
def meter(p): t=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr; t=t[t.rindex("Summary"):]; return [float(re.search(k+r":\s+(-?[\d.]+)",t).group(1)) for k in("I","Peak")]
sf.write(OUT,x.T,SR,subtype="PCM_24"); I,_=meter(OUT); x*=db(-16-I); c=db(-1.5); pk=np.abs(resample_poly(x,4,1,axis=1)).max(0)[:N*4].reshape(-1,4).max(1); gr=np.minimum(1,c/(pk+1e-9)); k=192; gr=uniform_filter1d(-maximum_filter1d(-gr,2*k+1),k); sf.write(OUT,(x*gr).T,SR,subtype="PCM_24"); print("loudness %.1f LUFS, peak %.1f dBTP"%tuple(meter(OUT)),"most limiting %.1f dB"%(20*np.log10(gr.min())))
