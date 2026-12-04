import json, random, math, os
from PIL import Image, ImageOps, ImageFilter, ImageDraw, ImageEnhance, ImageChops
import numpy as np
S='/tmp/claude-0/s/450283400566/scratchpad/'
OUT=S+'build3/assets/'; AR=S+'arch/'; R=S+'v2/d/'; B2=S+'build2/assets/'
W,H=1920,1080
rng=np.random.default_rng(7)
def save(im,name,q=84):
    p=OUT+name
    if name.endswith('.png'): im.save(p,optimize=True)
    else: im.convert('RGB').save(p,quality=q,optimize=True,progressive=True)
def hexc(h): return tuple(int(h[i:i+2],16) for i in (0,2,4))
def radial(c0,c1,cx=0.5,cy=0.45,k=1.0):
    y,x=np.mgrid[0:H,0:W]; d=np.sqrt(((x/W-cx)*1.6)**2+((y/H-cy))**2)*k; d=np.clip(d,0,1)[...,None]
    a=np.array(hexc(c0),float); b=np.array(hexc(c1),float)
    return a*(1-d)+b*d
def noise(arr,amt):
    return np.clip(arr+rng.normal(0,amt,arr.shape[:2])[...,None],0,255)
# ---------- textures ----------
# paper
p=radial('F4ECDC','D9CBB0',0.5,0.5,0.9)
n=Image.fromarray(rng.normal(0,1,(H//4,W//4)).astype('float32')).resize((W,H),Image.BICUBIC)
p=p+np.array(n)[...,None]*5
p=noise(p,5)
paper=Image.fromarray(p.astype('uint8'))
d=ImageDraw.Draw(paper)
for i in range(260):  # fibres
    x,y=rng.integers(0,W),rng.integers(0,H); L=rng.integers(8,40); a=rng.uniform(0,math.pi)
    c=tuple(int(v) for v in (rng.integers(150,190),rng.integers(135,170),rng.integers(110,140)))
    d.line([(x,y),(x+L*math.cos(a),y+L*math.sin(a))],fill=c,width=1)
paper=paper.filter(ImageFilter.GaussianBlur(0.6)); save(paper,'tex_paper.jpg')
# blueprint
b=radial('1B4E7A','0E2E4C',0.5,0.45,1.0); b=noise(b,3); bp=Image.fromarray(b.astype('uint8')); d=ImageDraw.Draw(bp)
g=48
for x in range(0,W,g): d.line([(x,0),(x,H)],fill=(52,104,150) if x%(g*5) else (74,128,176),width=1)
for y in range(0,H,g): d.line([(0,y),(W,y)],fill=(52,104,150) if y%(g*5) else (74,128,176),width=1)
save(bp,'tex_blueprint.jpg')
# scope
sc=radial('0A1A10','020503',0.5,0.5,1.1); sc=noise(sc,2.5); scope=Image.fromarray(sc.astype('uint8')); d=ImageDraw.Draw(scope)
for y in range(0,H,4): d.line([(0,y),(W,y)],fill=(0,0,0),width=1)
scope=Image.blend(Image.fromarray(sc.astype('uint8')),scope,0.35); save(scope,'tex_scope.jpg')
# studio
st=radial('2A2F33','0B0D0F',0.62,0.38,1.0); st=noise(st,2); save(Image.fromarray(st.astype('uint8')),'tex_studio.jpg')
# visor
v=radial('10213A','03060C',0.5,0.5,1.0); v=noise(v,2); visor=Image.fromarray(v.astype('uint8')); d=ImageDraw.Draw(visor)
for r in range(200,1400,120): d.ellipse([W/2-r*1.6,H/2-r,W/2+r*1.6,H/2+r],outline=(16,34,56),width=1)
save(visor,'tex_visor.jpg')
# hub map table
hb=radial('23272A','111315',0.5,0.4,1.0); hb=noise(hb,2.5); hub=Image.fromarray(hb.astype('uint8')); d=ImageDraw.Draw(hub)
for i in range(18):  # contour-like rings
    cx,cy=rng.integers(0,W),rng.integers(0,H)
    for r in range(40,400,34): d.ellipse([cx-r*1.3,cy-r,cx+r*1.3,cy+r],outline=(40,45,48),width=1)
hub=hub.filter(ImageFilter.GaussianBlur(0.8)); save(hub,'tex_hub.jpg')
# dusk (prologue)
du=np.zeros((H,W,3)); yy=np.linspace(0,1,H)[:,None,None]
du=np.array(hexc('0D1622'),float)*(1-yy)+np.array(hexc('2B2A33'),float)*yy
glow=radial('E08B3C','0D1622',0.78,1.05,1.25); du=du*0.7+glow*0.3; du=noise(du,2)
dusk=Image.fromarray(du.astype('uint8')); save(dusk,'tex_dusk.jpg')
# ---------- prints ----------
def tone(im,dark,light):
    g=ImageOps.grayscale(im); g=ImageOps.autocontrast(g,cutoff=1)
    return ImageOps.colorize(g,dark,light)
def prt(src,name,crop=None,mode='sepia',maxw=1100,border=0.035,bc=(247,243,234)):
    im=Image.open(src).convert('RGB')
    if crop: w,h=im.size; im=im.crop((int(crop[0]*w),int(crop[1]*h),int(crop[2]*w),int(crop[3]*h)))
    im.thumbnail((maxw,maxw))
    if mode=='sepia': im=tone(im,'#2a1d12','#efe2c8')
    elif mode=='cold': im=tone(im,'#0c1a2a','#e6eef5')
    elif mode=='grey': im=tone(im,'#101214','#e9ecee')
    elif mode=='soft': im=ImageEnhance.Color(im).enhance(0.8)
    if border:
        bw=int(im.width*border); f=Image.new('RGB',(im.width+2*bw,im.height+2*bw),bc); f.paste(im,(bw,bw)); im=f
    save(im,name); return im.size
info={}
info['p_wright']=prt(AR+'wright.jpg','p_wright.jpg',(0.02,0.08,0.98,0.95))
info['p_taube']=prt(AR+'taube.jpg','p_taube.jpg',(0.05,0.12,0.97,0.9))
info['p_gavotti']=prt(AR+'gavotti.jpg','p_gavotti.jpg',maxw=400)
info['p_wwi']=prt(AR+'wwi.jpg','p_wwi.jpg')
info['p_spitfire']=prt(AR+'spitfire.jpg','p_spitfire.jpg',(0.1,0.12,0.95,0.92))
info['p_zero']=prt(AR+'zero.jpg','p_zero.jpg',(0.0,0.3,1.0,1.0))
info['p_phantom']=prt(AR+'phantom.jpg','p_phantom.jpg',(0.0,0.0,1.0,1.0))
info['p_mig21']=prt(AR+'mig21.jpg','p_mig21.jpg',(0.0,0.0,1.0,1.0))
info['p_douhet']=prt(AR+'douhet.jpg','p_douhet.jpg',(0,0,1,0.85),mode='cold',maxw=500)
info['p_guernica']=prt(AR+'guernica.jpg','p_guernica.jpg',mode='cold',maxw=800)
info['p_dresden']=prt(AR+'dresden.jpg','p_dresden.jpg',(0,0.1,1,0.9),mode='cold',maxw=800)
info['p_hiroshima']=prt(AR+'hiroshima.jpg','p_hiroshima.jpg',(0,0,0.5,1),mode='cold',maxw=600)
info['p_b29']=prt(AR+'b29.jpg','p_b29.jpg',(0,0.05,1,0.95),mode='cold',maxw=1000)
info['p_f117']=prt(AR+'f117.jpg','p_f117.jpg',mode='grey',maxw=1000,border=0)
info['p_helmet']=prt(AR+'helmet.jpg','p_helmet.jpg',(0.33,0,1,1),mode='soft',maxw=500,border=0)
info['p_adir']=prt(AR+'adir.jpg','p_adir.jpg',mode='soft',maxw=960,border=0)
info['p_vara']=prt(B2+'var_a.jpg','p_vara.jpg',(0,0.1,1,0.9),mode='soft',maxw=900,border=0)
info['p_varb']=prt(B2+'var_b.jpg','p_varb.jpg',(0,0,1,0.62),mode='soft',maxw=900,border=0)
# ---------- renders (crop to alpha) ----------
def rcrop(src,name,maxw=1600,bright=1.0):
    im=Image.open(src).convert('RGBA'); im=im.crop(im.getchannel('A').getbbox()); im.thumbnail((maxw,maxw))
    if bright!=1.0:
        a=im.getchannel('A'); im=ImageEnhance.Brightness(im.convert('RGB')).enhance(bright).convert('RGBA'); im.putalpha(a)
    save(im,name); return im.size
info['r_plan']=rcrop(R+'plan.png','r_plan.png',1100)
info['r_front']=rcrop(R+'front.png','r_front.png',1600)
info['r_ghost']=rcrop(R+'ghost.png','r_ghost.png',1800,0.62)
info['r_hero']=rcrop(B2+'hero.png','r_hero.png',1600)
info['r_side']=rcrop(B2+'side_full.png','r_side.png',1600)
# ---------- planform outline + facets from plan render ----------
im=Image.open(R+'plan.png'); bb=im.getchannel('A').getbbox(); a=np.array(im.getchannel('A').crop(bb))>100
h,w=a.shape
rows=[0.0,0.03,0.08,0.15,0.24,0.33,0.40,0.45,0.50,0.56,0.62,0.66,0.70,0.75,0.80,0.86,0.91,0.95,0.985]
L=[];Rr=[]
for f in rows:
    y=min(h-1,int(f*h)); xs=np.where(a[y])[0]
    if len(xs)==0: y=min(h-1,y+3); xs=np.where(a[y])[0]
    L.append([xs.min()/w,y/h]); Rr.append([(xs.max()+1)/w,y/h])
cx=0.5
L[0]=[cx,0];Rr[0]=[cx,0]
outline=L+Rr[::-1]
tris=[]
C=[[cx,p[1]] for p in L]
for i in range(len(rows)-1):
    for side in (L,Rr):
        tris.append([side[i],C[i],side[i+1]]); tris.append([C[i],C[i+1],side[i+1]])
tris=[t for t in tris if abs((t[1][0]-t[0][0])*(t[2][1]-t[0][1])-(t[2][0]-t[0][0])*(t[1][1]-t[0][1]))>1e-5]
info['plan_aspect']=w/h
# finer outline for the silhouette / marker (60 rows); facets keep the coarse rows
L2=[];R2=[]
for f in np.linspace(0,0.995,70):
    y=min(h-1,int(f*h)); xs=np.where(a[y])[0]
    if len(xs)==0: continue
    L2.append([xs.min()/w,y/h]); R2.append([(xs.max()+1)/w,y/h])
L2[0]=[0.5,0]; R2[0]=[0.5,0]
outline=L2+R2[::-1]
json.dump({'outline':outline,'tris':tris,'aspect':w/h},open(OUT+'planform.json','w'))
json.dump(info,open(OUT+'info.json','w'),indent=1)
print(info)
# ---------- chapter covers (used full-bleed on chapter openers AND as hub cards: same file, so Morph can zoom) ----------
K=144  # px per inch at 1920 wide
def place(bg,src,x,y,w,rot=0,alpha=1.0,shadow=False):
    im=Image.open(OUT+src).convert('RGBA'); hh=int(w*K*im.height/im.width); im=im.resize((int(w*K),hh),Image.LANCZOS)
    if alpha<1: a=im.getchannel('A').point(lambda v:int(v*alpha)); im.putalpha(a)
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    if shadow:
        sh=Image.new('RGBA',im.size,(0,0,0,0)); sa=im.getchannel('A').point(lambda v:int(v*0.35)); sh.putalpha(sa)
        sh=Image.composite(Image.new('RGBA',im.size,(40,25,10,255)),sh,sa).filter(ImageFilter.GaussianBlur(10)); bg.alpha_composite(sh,(int(x*K)+8,int(y*K)+12))
    bg.alpha_composite(im,(int(x*K),int(y*K)))
def cov(tex,name,fn):
    bg=Image.open(OUT+tex).convert('RGBA'); fn(bg); save(bg,name,q=86)
cov('tex_dusk.jpg','cov_smile.jpg',lambda b: place(b,'r_hero.png',5.5,2.0,7.6))
cov('tex_paper.jpg','cov_duel.jpg',lambda b: place(b,'p_wright.jpg',0.55,1.75,3.9,rot=2.5,shadow=True))
cov('tex_blueprint.jpg','cov_bomber.jpg',lambda b: place(b,'p_douhet.jpg',0.6,1.85,2.25,shadow=True))
def radar(b):
    d=ImageDraw.Draw(b); cx,cy=3.0*K,4.3*K
    for r in (0.6,1.2,1.8,2.4): d.ellipse([cx-r*K,cy-r*K,cx+r*K,cy+r*K],outline=(30,110,60,255),width=2)
    d.line([cx-2.5*K,cy,cx+2.5*K,cy],fill=(22,80,44,255),width=1); d.line([cx,cy-2.5*K,cx,cy+2.5*K],fill=(22,80,44,255),width=1)
cov('tex_scope.jpg','cov_radar.jpg',radar)
cov('tex_studio.jpg','cov_ghost.jpg',lambda b: place(b,'r_ghost.png',3.2,0.7,10.2,alpha=0.42))
cov('tex_visor.jpg','cov_gamer.jpg',lambda b: place(b,'r_plan.png',2.05,1.35,3.5))
def dot(b):
    d=ImageDraw.Draw(b); b.paste((0,0,0,255),[0,0,W,H]); r=0.07*K; d.ellipse([W/2-r,H/2-r,W/2+r,H/2+r],fill=(255,255,255,255))
cov('tex_studio.jpg','cov_question.jpg',dot)
print('covers ok')
