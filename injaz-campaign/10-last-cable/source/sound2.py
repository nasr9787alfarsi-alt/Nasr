"""Revised mix: original synthesised effects (sound.py) retimed, a new simple music bed, the Arabic voice on top. No samples, no licences. usage: sound2.py VOICE_DIR OUT.wav"""
import sys,numpy as np,wave
from scipy.signal import resample_poly,butter,sosfilt
from rev_timeline import *
src=open(__file__.replace("sound2","sound")).read(); exec(src[src.index("SR=48000"):src.index("add(boom(1.8),0,.8)")])
import soundfile as sf
from scipy.ndimage import uniform_filter1d
uf=lambda x,k:np.maximum(uniform_filter1d(x,k),0)
def seg(a,b,x,amp,fi=.4,fo=.4): x=x[:int((b-a)*SR)]; t=np.arange(len(x))/SR; e=np.minimum(1,t/fi)*np.clip((len(x)/SR-t)/fo,0,1); add(x*e,a,amp)
VD,OUT=sys.argv[1:3]; t_=lambda f:f/24
# --- music bed: slow chords that open up as the energy reaches the car
def pad(freqs,a,b,amp,br=1.): # soft detuned voices
    t=T(b-a); x=np.zeros((2,len(t)))
    for i,f in enumerate(freqs):
        for d,s in((-.0025,0),(.0025,1),(0,2)):
            w=sum(np.sin(2*np.pi*f*(1+d)*k*t+i*1.7+s)*(.42*br)**(k-1)/k for k in(1,2,3,4,5)); x[s%2]+=w; x[1-s%2]+=w*.35
    e=np.minimum(1,t/1.1)*np.minimum(1,(b-a-t)/1.1); x*=e*amp/len(freqs); i=int(a*SR); m=min(x.shape[1],n-i); L[i:i+m]+=x[0,:m]; R[i:i+m]+=x[1,:m]
D=146.83
for ch,a,b,am,br in(((D/2,D,220,349.2),0,4.6,.22,.7),((58.27,D*.794,174.6,293.7),3.5,7.4,.20,.8),((65.4,130.8,196,329.6),6.4,10.7,.20,.9),((D/2,D,220,293.7),9.9,14.4,.16,.6),((D/2,D,220,329.6),13.4,17.2,.20,.8),((87.3,174.6,261.6,349.2,440),16.2,19.6,.27,1.),((65.4,196,261.6,329.6,392),18.7,22.2,.26,1.),((58.27,174.6,233.1,293.7,349.2),21.3,25.4,.24,.95),((D/2,D,185,220,293.7,370),24.5,30.9,.28,1.)): pad(ch,a,min(b,30),am,br)
# --- opening: car glides in, the platform lights up
t=T(3.4); seg(.1,3.4,bp(noise(3.3),110,700)*np.sin(np.pi*np.linspace(0,1,int(3.3*SR)))**1.5,.16,.3,.3); add(note(440,1.8,.4),t_(58),.10,.2); add(note(587.3,1.8,.4),t_(63),.10,-.2)
# --- cable (original pulse, passes and hall notes)
b0=t_(B0); add(boom(1.6),b0,.7); seg(b0,b0+1.4,bp(noise(1.4),900,5200)*(.6+.4*np.sin(T(1.4)*11)),.16,.02,.5); seg(b0+.3,t_(C0),bp(noise(t_(C0)-b0-.3),160,900),.12,1.0,.3)
x=b0+.5
while x<t_(C0)-.4: add(boom(.35,150,58),x,.36+.03*(x-b0)); add(bp(noise(.12),2500,9000)*np.exp(-T(.12)/.02),x+.25,.05,.4); x+=.5
for i,q in enumerate(np.linspace(b0+1.0,b0+2.8,6)): add(bp(noise(.34),300,2400)*np.sin(np.pi*T(.34)/.34)**2,q-.17,.18,-.8 if i%2 else .8)
sc=[146.8,174.6,220,261.6,293.7,349.2,440,523.3]
for i,q in enumerate(np.linspace(t_(B0+72),t_(B0+124),10)): add(note(sc[min(i,7)],1.3),q,.11,-.5 if i%2 else .5) # batteries filling: one rising scale
# --- cable to coil (original notes, whirl and landing)
c0=t_(C0); fk=[(0,3),(20,36),(60,101),(74,137),(83,152),(92,169)]; back=lambda o:c0+np.interp(o,[b for a,b in fk],[a for a,b in fk])/24
add(bp(noise(.8),1500,8000)*np.abs(np.sin(T(.8)*21))*np.sin(np.pi*T(.8)/.8),c0+.05,.16)
fr=np.linspace(24,106,2000); wi=np.interp(fr,[24,40,62,84,98,106],[0,.045,.24,.68,.95,1]); r0,r1=4.86,9.74; u=np.arange(1,11)/10; frac=(r0*u+(r1-r0)*u*u/2)/(r0+(r1-r0)/2)
for i,q in enumerate(np.interp(frac,wi,fr)): add(note([146.8,164.8,174.6,196,220,246.9,261.6,293.7,329.6,440][i],1.5,.45),back(q),.10+.008*i,(-1)**i*.4)
sn=back(143); d=sn-back(104); seg(back(104),sn,swell(d,90,1600,1.6),.22,.05,.01); add(boom(2.0,120,34),sn,.85); add(note(293.7,2.2,.5),sn,.20); add(bp(noise(.05),3000,12000)*np.exp(-T(.05)/.006),sn,.4)
# --- the transfer: calm, steady, alive
h=t_(D0+64); e=t_(E0); add(note(349.2,2.4,.4),h,.20); add(note(523.3,2.4,.4),h+.9,.16); d=e-h+.6; t=T(d); tr=1+.16*np.sin(2*np.pi*1.6*t); seg(h,h+d,(np.sin(2*np.pi*349.2*t)+.5*np.sin(2*np.pi*523.3*t)+.25*np.sin(2*np.pi*698.5*t))*tr,.045,.9,.7); seg(h,h+d,np.sin(2*np.pi*55*t),.14,.9,.6)
# --- charged, drives away
add(note(523.3,1.4,.4),e+.45,.14); add(note(698.5,1.6,.4),e+.62,.14); seg(e+1.1,e+3.3,swell(1.1,120,1400,1.2).repeat(2)*np.concatenate([np.linspace(.2,1,int(1.1*SR)),np.linspace(1,.0,int(1.1*SR))]),.18,.2,.5)
q=t_(F0+LOGO)
for i,f in enumerate((220,293.7,440)): add(note(f,2.4,.4),q-.05+i*.26,.20,(i-1)*.4)
add(boom(1.8),q+.45,.45)
for d,a in((.083,.18),(.171,.13),(.29,.09)): k=int(d*SR); L[k:]+=R[:-k]*a; R[k:]+=L[:-k]*a*.9
def phone(x): l=bp(x,30,220); return x+bp(np.tanh(l*2),260,900)*.14
M=np.stack([phone(L),phone(R)]); M/=np.percentile(abs(M),99.95); M=np.where(abs(M)<.7,M,np.sign(M)*(.7+.3*np.tanh((abs(M)-.7)/.3)))*.52; gx=np.interp(np.arange(n)/SR,[0,3.5,4,10,10.4,13.2,13.6,14.5,16.4,17.2,21,22,25.6,26.4,30],[.75,.75,.9,.95,.55,.8,1.2,.55,.6,1.15,1.25,.8,.8,1.15,1.1]); M*=gx
# --- voice: gentle low cut, warmth, levelling, small room
V=np.zeros(n)
for i,s in VO:
    x,sr=sf.read(f"{VD}/v{i}.wav"); x=x/abs(x).max(); rr=np.sqrt(uf(x*x,480)); on=np.where(rr>.018)[0]; x=x[max(0,on[0]-480):on[-1]+int(.12*sr)]; x[-int(.1*sr):]*=np.linspace(1,0,int(.1*sr)); x=resample_poly(x,SR//1000,sr//1000); x=sosfilt(butter(2,70,"hp",fs=SR,output="sos"),x); x=x+.35*sosfilt(butter(1,[110,240],"bp",fs=SR,output="sos"),x)+.22*sosfilt(butter(1,[2600,5200],"bp",fs=SR,output="sos"),x)
    en=np.sqrt(uf(x*x,2400))+1e-4; g_=np.minimum((.13/en)**.45,2.2)*(en>.004); g_=uf(g_,1200); x=x*g_; x*=.62/np.sqrt((x[abs(x)>.02]**2).mean())/3.2; k=int(s*SR); m=min(len(x),n-k); V[k:k+m]+=x[:m]; print("voice",i,round(s,2),"to",round(s+len(x)/SR,2))
wet=np.zeros(n); r_=np.random.default_rng(4)
for d in(.011,.019,.027,.041,.058,.079): k=int(d*SR); wet[k:]+=V[:-k]*.16*np.exp(-d*14)
lv=np.sqrt(uf(V*V,9600)); du=1-.5*np.clip(lv/.05,0,1); du=uf(uf(du,7000),7000)
X=M*du+np.stack([V+wet,V+np.roll(wet,190)]); fa=np.ones(n); fa[-int(.5*SR):]=np.linspace(1,0,int(.5*SR)); X*=fa; X*=.98/np.percentile(abs(X),99.98); X=np.where(abs(X)<.75,X,np.sign(X)*(.75+.13*np.tanh((abs(X)-.75)/.13))); sf.write(OUT,X.T,SR,subtype="PCM_16")
vm=lv>.03; rm=lambda z:20*np.log10(np.sqrt((z**2).mean())); print("voice over music while speaking, dB",round(rm(V[vm])-rm((M*du)[:,vm]),1))
if len(sys.argv)>3: Y=np.stack([V+wet,V+np.roll(wet,190)]); sf.write(sys.argv[3],(Y*.85/abs(Y).max()).T,SR,subtype="PCM_16") # voice alone
