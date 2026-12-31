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
MASK=cv2.imread(R.replace(".png","_m.png"))[...,2] if __import__('os').path.exists(R.replace(".png","_m.png")) else np.zeros((4,4),np.uint8)
MASK=cv2.resize(cv2.medianBlur(np.clip(MASK.astype(np.float32),0,255).astype(np.uint8),3),(W,H),interpolation=cv2.INTER_LINEAR); keep=1-(MASK.astype(np.float32)/255)*(Yp<1440) # objects stand in front of the lines
sh=np.clip(im.mean(2)/60,.55,1.15)
im=im*(1-base*keep[...,None])+N*base*keep[...,None]
a=a*keep; im=im*(1-a[...,None])+col*a[...,None]
# --- sun: same place as in the 3D scene, exact campaign yellow
K1=415.4; D=12.; Z=3.7; FY=1390; oy=FY-Z*K1; pj=lambda x,y,z:(1620+x*K1*D/(D+y),oy+(Z-z)*K1*D/(D+y)); 
mc=cv2.resize(cv2.imread(R.replace(".png","_m.png")).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); al=np.clip((mc[...,0]-mc[...,1])/255,0,1)[...,None]*(X>2160)[...,None] # sun discs, seen past the skyline and the car
im=im*(1-al)+Y*al
# --- phone screen in true perspective. PLACEHOLDER: campaign rings and the supplied logo; SCREEN=picture puts a real app screenshot here
import os,math
SW,SH_=1080,int(round(1080*(1.385-.058)/(.665-.058)))
if os.environ.get("SCREEN"):
    sc=cv2.imread(os.environ["SCREEN"]).astype(np.float32); k=max(SW/sc.shape[1],SH_/sc.shape[0]); sc=cv2.resize(sc,None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[:SH_,:SW]
else:
    v,u_=np.mgrid[0:SH_,0:SW].astype(np.float32); dd=np.hypot(u_-SW/2,v-SH_*.41); sc=np.zeros((SH_,SW,3),np.float32)+N
    ph=np.abs((dd-455+27)%54-27); wd=13*np.clip(1-(dd-455)/900,0,1)**1.1; al=(np.clip(wd-ph+.5,0,1)*(dd>468))[...,None]; sc=sc*(1-al*.5)+L*al*.5
    lg=cv2.imread("logo-original.jpg").astype(np.float32); rl=299.; k=436/rl; Ml=np.float32([[k,0,SW/2-318.5*k],[0,k,SH_*.41-320.5*k]]); lw=cv2.warpAffine(lg,Ml,(SW,SH_),flags=cv2.INTER_CUBIC); al=np.clip(436-dd+.5,0,1)[...,None]; sc=sc*(1-al)+lw*al # the original round logo, as in the posts and the film
    pl=cv2.resize(cv2.imread("screen.png",-1).astype(np.float32),(SW,SH_)); al=pl[...,3:]/255; sc=sc*(1-al)+pl[...,:3]*al
def rot(ax,d):
    a=math.radians(d); c_,s_=math.cos(a),math.sin(a); return np.array({"X":[[1,0,0],[0,c_,-s_],[0,s_,c_]],"Y":[[c_,0,s_],[0,1,0],[-s_,0,c_]],"Z":[[c_,-s_,0],[s_,c_,0],[0,0,1]]}[ax])
E_=lambda k,d:float(os.environ.get(k,d)); RM=rot("Z",E_("YAW2",27))@rot("X",E_("PIT",-9))@rot("Y",E_("ROLL",15)); T0=np.array([E_("PX",-.27),E_("PY",-.62),E_("PZ",1.13)])
q=np.float32([pj(*(RM@np.array([a*(.665-.058)/2,-.0045,b*(1.385-.058)/2])+T0)) for a,b in((-1,1),(1,1),(1,-1),(-1,-1))])*Q
Hm=cv2.getPerspectiveTransform(np.float32([[0,0],[SW,0],[SW,SH_],[0,SH_]]),q); k=2 # drawn at double size, then reduced, for clean edges
wp=cv2.warpPerspective(sc,np.diag([k,k,1.])@Hm,(W*k,H*k),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); wp=cv2.resize(wp,(W,H),interpolation=cv2.INTER_AREA)
mc=cv2.resize(cv2.imread(R.replace(".png","_m.png")).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); al=np.clip((mc[...,2]-mc[...,1])/255,0,1)[...,None]
refl=im*al; im=im*(1-al)+al*(wp*.97+refl*(1-wp/255)*1.0) # picture under glass: the rendered reflection lies on top
print("phone corners px",(q/Q).round())
T=__import__('os').environ.get("TITLE")
if T: tt=cv2.resize(cv2.imread(T,-1).astype(np.float32),(W,H),interpolation=cv2.INTER_AREA); ta=tt[...,3:]/255; im=im*(1-ta)+tt[...,:3]*ta
cv2.imwrite(OUT,np.clip(im,0,255).astype(np.uint8))
