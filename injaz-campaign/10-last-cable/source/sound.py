"""Temporary scratch sound, synthesised here from scratch (no samples, no licences). For rhythm and sync tests only."""
import numpy as np,wave,sys
SR=48000; n=30*SR; L=np.zeros(n);R=np.zeros(n); g=np.random.default_rng(1)
def add(x,t,a=1,p=0): i=int(t*SR); x=x[:max(0,n-i)]; L[i:i+len(x)]+=x*a*np.sqrt((1-p)/2)*1.41; R[i:i+len(x)]+=x*a*np.sqrt((1+p)/2)*1.41
T=lambda d:np.arange(int(d*SR))/SR
def env(t,a,d): return np.minimum(1,t/a)*np.exp(-t/d)
def bp(x,lo,hi): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(lo/np.maximum(f,1))**6)/(1+(f/hi)**6); return np.fft.irfft(X,len(x))
noise=lambda d:g.normal(0,1,int(d*SR))
def boom(d=1.4,f0=95,f1=34): t=T(d); return np.sin(2*np.pi*(f1*t+(f0-f1)*.09*(1-np.exp(-t/.09))))*env(t,.003,d/3.4)
def note(f,d=1.6,b=.35): t=T(d); return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*k*1.2)*b**(k-1) for k in(1,2,3,4))*env(t,.004,d/2.4)
def swell(d,lo,hi,curve=2): t=T(d); return bp(noise(d),lo,hi)*(t/d)**curve
def click(): t=T(.09); return (bp(noise(.09),1800,9000)*np.exp(-t/.004)*2+np.sin(2*np.pi*2300*t)*np.exp(-t/.012)*.5+np.sin(2*np.pi*240*t)*np.exp(-t/.02)*.7)
def seg(a,b,x,amp,fi=.4,fo=.4): t=T(b-a); x=x[:len(t)]; e=np.minimum(1,t/fi)*np.minimum(1,(b-a-t)/fo); add(x*e,a,amp)
add(boom(1.8),0,.8); seg(0,2.3,bp(noise(2.3),900,5200)*(.6+.4*np.sin(T(2.3)*9)),.30,.02,.6)
t=T(8.2); seg(.4,8.6,np.sin(2*np.pi*41*t)*.6+np.sin(2*np.pi*61.5*t+.4*np.sin(t*1.3))*.3,.34,1.6,.3); seg(1.6,6.05,bp(noise(4.5),160,900),.20,1.5,.05)
x=2.0
while x<6.0: add(boom(.35,150,58),x,.50+.05*x); add(bp(noise(.12),2500,9000)*np.exp(-T(.12)/.02),x+.0,.10,.5*np.sin(x*9)); x+=.5 if x<3.5 else .25
for i,q in enumerate(np.linspace(2.9,5.8,11)): add(bp(noise(.34),300,2400)*np.sin(np.pi*T(.34)/.34)**2,q-.17,.26,-.8 if i%2 else .8)
add(boom(1.6,70,30),6.05,.8)
sc=[146.8,174.6,220,261.6,293.7,349.2,440,523.3]
for i,q in enumerate(np.linspace(6.3,8.25,14)): add(note(sc[i%8]*(1 if i<8 else 2),1.1),q,.10,-.5 if i%2 else .5)
seg(8.2,10.15,swell(1.95,200,5000,2.6),.55,.01,.012); t=T(1.95); seg(8.2,10.15,np.sin(2*np.pi*(60*t+38*t**2.4)),.28,.2,.012)
# silence after the strike
t=T(1.1); add(np.sin(2*np.pi*1244*t)*env(t,.004,.30),10.92,.12); add(np.sin(2*np.pi*1866*t)*env(t,.004,.22),11.20,.05); seg(10.95,12.0,np.sin(2*np.pi*(180*T(1.05)+60*T(1.05)**2)),.05,.3,.3)
B=303/24
add(bp(noise(1.1),1500,8000)*np.abs(np.sin(T(1.1)*21))*np.sin(np.pi*T(1.1)/1.1),B+.15,.22)
def pch(K,q): return np.interp(q,[k[0] for k in K],[k[1] for k in K])
fr=np.linspace(24,106,2000); wi=pch([(24,0),(40,.045),(62,.24),(84,.68),(98,.95),(106,1)],fr); r0,r1=4.86,9.74; u=np.arange(1,11)/10; frac=(r0*u+(r1-r0)*u*u/2)/(r0+(r1-r0)/2)
for i,q in enumerate(np.interp(frac,wi,fr)): add(note([146.8,164.8,174.6,196,220,246.9,261.6,293.7,329.6,440][i],1.5,.45),B+q/24,.15+.012*i,(-1)**i*.4)
t=T(3.5); sp=np.minimum(1,t/2.6); ph=np.cumsum(70+190*sp**2)/SR; seg(B+1,B+4.5,np.sin(2*np.pi*ph)*.5+bp(noise(3.5),500,2600)*.5*sp,.20,.6,.25)
seg(B+4.5,B+5.88,swell(1.38,90,1600,1.6),.35,.05,.01); add(boom(2.4,130,32),B+143/24,1.25); add(note(293.7,2.4,.55),B+143/24,.30); add(bp(noise(.05),3000,12000)*np.exp(-T(.05)/.006),B+143/24,.8)
A=471/24; t=T(1.55); seg(A+.05,A+1.6,np.sin(2*np.pi*(98*t+16*t**2)),.13,.3,.1); C=507/24+11/24; add(click(),C,.9)
D=529/24; t=T(3.5); trem=1+.12*np.sin(2*np.pi*5*t); seg(D-.02,D+3.45,(np.sin(2*np.pi*293.7*t)+.5*np.sin(2*np.pi*440*t)+.3*np.sin(2*np.pi*587.3*t))*trem,.10,.7,.5); seg(D,D+3.45,np.sin(2*np.pi*55*t),.24,.9,.5)
E=611/24; seg(E,E+1.75,swell(1.75,120,1400,.7)*np.linspace(1,.1,int(1.75*SR)),.30,.15,.6); add(click(),E+18/24,.5)
F=654/24+.65
for i,f in enumerate((220,293.7,440)): add(note(f,2.0,.4),F+i*.28,.26,(i-1)*.4)
add(boom(1.8),F+.56,.6)
for d,a in((.083,.22),(.171,.15),(.29,.10)): k=int(d*SR); L[k:]+=R[:-k]*a; R[k:]+=L[:-k]*a*.9
q1,q2=int(10.16*SR),int(10.9*SR); w=np.ones(n); w[q1:q2]=np.maximum(0,1-np.arange(q2-q1)/(.22*SR)); L*=w;R*=w
def phone(x): # small speakers cannot play deep bass: add its overtones so the pulse is still heard
    l=bp(x,30,220); h=bp(np.tanh(l*5),260,1500); return x+h*.42
m0=w<1; L,R=phone(L)*w,phone(R)*w
gain=np.interp(np.arange(n)/SR,[0,8.3,10.9,11,18.2,18.5,25.3,25.6,27,27.3,30],[1.15,1.05,1,2.0,1.7,1.0,1.5,2.4,2.2,1.2,1.2]); L*=gain; R*=gain
m=max(abs(L).max(),abs(R).max()); X=np.tanh(np.stack([L,R],1)/m*2.6)*.87; X[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]
f=wave.open(sys.argv[1],"wb"); f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((X*32767).astype("<i2").tobytes()); f.close()
rms=lambda a,b:20*np.log10(np.sqrt((X[int(a*SR):int(b*SR)]**2).mean())+1e-9); print("RMS dB per section",{k:round(rms(*v),1) for k,v in dict(skin=(0,2),chase=(2,6),hall=(6,8.4),strike=(8.4,10.1),silence=(10.3,10.85),recognise=(10.9,12.6),transform=(12.6,18),snap=(18.55,19.2),click=(C,C+.1),crossing=(22.5,25),end=(27.5,29.5)).items()}); print("click",round(C,3),"snap",round(B+143/24,3))
