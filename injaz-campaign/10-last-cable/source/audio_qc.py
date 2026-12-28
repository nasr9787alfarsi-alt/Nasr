"""Phone-speaker and sync check. usage: audio_qc.py scratch.wav"""
import wave,sys,numpy as np
w=wave.open(sys.argv[1]); x=np.frombuffer(w.readframes(w.getnframes()),"<i2").reshape(-1,2).mean(1)/32768; F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/48000); y=np.fft.irfft(F*(1/(1+(300/np.maximum(f,1))**8))**.5,len(x)); db=lambda s,a,b:20*np.log10(np.sqrt((s[int(a*48000):int(b*48000)]**2).mean())+1e-9)
for k,a,b in [("skin",0,2),("chase",2,6),("hall",6,8.4),("strike",8.4,10.1),("silence",10.4,10.85),("arc",10.95,12),("transform",13,18),("snap",18.58,19.2),("click",21.58,21.68),("crossing",22.5,25),("departure",25.6,27),("logo",27.9,29.5)]: print(f"{k:10} full {db(x,a,b):6.1f}  phone {db(y,a,b):6.1f}")
hf=np.fft.irfft(F*(f>1500),len(x)); h=np.abs(hf); 
for nm,t in (("coil lands",303/24+143/24),("relay contacts",507/24+11/24),("relay opens",611/24+18/24)):
    i=int((t-.12)*48000); s=h[i:i+int(.24*48000)]; b=s.reshape(-1,48).max(1); o=np.argmax(b>.5*b.max())/1000+t-.12; print(nm,"picture",round(t,3),"sound",round(float(o),3),"offset ms",round((float(o)-t)*1000))
