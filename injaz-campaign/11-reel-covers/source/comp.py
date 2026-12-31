"""2D layer: post rings carried up into the covers, sun colour, supplied logo (untouched), Arabic title. usage: comp.py RENDER OUT SCALE"""
import cv2,numpy as np,sys
R,OUT,Q=sys.argv[1],sys.argv[2],float(sys.argv[3])
W,H=int(3240*Q),int(1920*Q); im=cv2.imread(R).astype(np.float32); im=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC if im.shape[1]<W else cv2.INTER_AREA)
hx=lambda s:np.array([int(s[i:i+2],16) for i in(5,3,1)],np.float32)
N,L,Y,P=map(hx,("#01203F","#6FDB3A","#FFB40A","#F6F5EF"))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=(xx+.5)/Q; Yp=(yy+.5)/Q
sm=lambda a,b,t:(lambda u:u*u*(3-2*u))(np.clip((t-a)/(b-a),0,1))
# --- rings: exact continuation of the published posts at the join (y=1680), slimmer with height until they dissolve into the floor
F=1440/1350; J=1680; CY=J+375*F; off=1080*F-(1080*F-1080)/2-1080 # each 4:5 post is trimmed 33.75 px a side by the 3:4 grid
h=np.maximum(J-Yp,0); k=1-sm(0,330,h); s=off*k # true post centre at the join, shared centre higher up
t=np.clip((X//1080).astype(int),0,2)
cx=np.where(t==0,1080+s,np.where(t==2,2160-s,np.where(X<1620,1080-s,2160+s)))
r=np.hypot(X-cx,Yp-CY)/F; ph=(r-20+13.5)%27-13.5 # navy stroke centred on 20+27n, 13.5 wide; colour in between
d_col=np.abs(np.abs(ph)-13.5) # distance to the middle of a colour band (post px)
top=float(__import__('os').environ.get("TOP","400")); g=1-sm(0,1,h/top)
half=6.75*(np.clip(1-h/top,0,1)**1.15)
mid=(t==1)&(r>510); half=np.where(mid,np.where(Yp>J,17,6.75+10.25*np.clip(1-h/190,0,1)**1.3)*np.clip(1-h/top,0,1)**1.15,half)
a=np.clip((half-d_col)*F*Q+.5,0,1)*(half>.05)
col=np.where((t==0)[...,None],L,np.where((t==2)[...,None],Y,P))
bw=sm(60,320,h)*300+1e-3; m1=sm(-1,1,(X-1080)/bw)[...,None]; m2=sm(-1,1,(X-2160)/bw)[...,None]; col=np.where(h[...,None]>0,(L*(1-m1)+P*m1)*(1-m2)+Y*m2,col)
base=sm(0,1,1-h/ (top*.62))[...,None] # navy ground of the posts, melting into the 3D floor
MASK=cv2.imread(R.replace(".png","_m.png"),0) if __import__('os').path.exists(R.replace(".png","_m.png")) else np.zeros((4,4),np.uint8)
MASK=cv2.resize(cv2.medianBlur(np.clip((MASK.astype(np.float32)-90)*2.2,0,255).astype(np.uint8),3),(W,H),interpolation=cv2.INTER_LINEAR); keep=1-(MASK.astype(np.float32)/255) # objects stand in front of the lines
sh=np.clip(im.mean(2)/60,.55,1.15)
im=im*(1-base*keep[...,None])+N*base*keep[...,None]
a=a*keep; im=im*(1-a[...,None])+col*a[...,None]
# --- sun: same place as in the 3D scene, exact campaign yellow
K1=415.4; D=12.; Z=3.7; FY=1390; oy=FY-Z*K1; pj=lambda x,y,z:(1620+x*K1*D/(D+y),oy+(Z-z)*K1*D/(D+y)); u,v=pj(2.95,1.6,.42); f=K1*D/(D+1.6); fl=pj(0,1.6,0)[1]
rr=np.hypot(X-u,Yp-v)/f; al=np.clip((.50-rr)*f*Q+.5,0,1); p=.0690
for i in range(12): c=.50+p*(i+1); w=p*(.62*(1-i/12.)**.9+.05); al=np.maximum(al,np.clip((w/2-np.abs(rr-c))*f*Q+.5,0,1))
al*=np.clip((fl-Yp)*Q+.5,0,1); im=im*(1-al[...,None])+Y*al[...,None]
# --- phone screen: PLACEHOLDER, only the supplied logo on white; SCREEN=picture puts a real app screenshot here
import os
f=K1*D/(D-.36-.0045); w,hh=.93-.072,1.95-.072; lx=1620; ly=oy+(Z-1.95/2)*f; rc=.100*f; w*=f; hh*=f
qx=np.maximum(np.abs(X-lx)-(w/2-rc),0); qy=np.maximum(np.abs(Yp-ly)-(hh/2-rc),0); al=np.clip((rc-np.hypot(qx,qy))*Q+.5,0,1)[...,None]
im=im*(1-al)+255*al
def put(path,cw,cx,cy,sx,sy):
    lg=cv2.imread(path,-1).astype(np.float32); k=cw*Q/sx; n=(int(round(lg.shape[1]*k)),int(round(lg.shape[0]*k)))
    if lg.shape[2]==4: lg[...,:3]*=lg[...,3:]/255
    lg=cv2.resize(lg,n,interpolation=cv2.INTER_AREA); x0=int(round(cx*Q-n[0]/2)); y0=int(round(cy*Q-n[1]*sy)); z=im[y0:y0+n[1],x0:x0+n[0]]; la=lg[...,3:]/255 if lg.shape[2]==4 else 1
    z[:]=z*(1-la)+lg[...,:3]
if os.environ.get("SCREEN"): raise SystemExit("screenshot placement is added when the real screens arrive")
put("logo-supplied.png",w*.90,lx,ly,1155,.49)
hd=np.clip((11-np.hypot(X-lx,Yp-(ly-hh/2+30)))*Q+.5,0,1)[...,None]; im=im*(1-hd)+np.array([14,10,8],np.float32)*hd
T=__import__('os').environ.get("TITLE")
if T: tt=cv2.resize(cv2.imread(T,-1).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); ta=tt[...,3:]/255; im=im*(1-ta)+tt[...,:3]*ta
cv2.imwrite(OUT,np.clip(im,0,255).astype(np.uint8))
