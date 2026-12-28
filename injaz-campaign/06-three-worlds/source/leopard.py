from lib import *
import random
random.seed(5)
N,INK="#01203F","#0A1730"; GO,GOd,GOl="#FFB81C","#EE8412","#FFE27A"
def P(d,**k): return f'<path d="{d}" '+" ".join(f'{a.replace("_","-")}="{v}"' for a,v in k.items())+'/>'
def cubic(pts,n=24):
    out=[]
    for i in range(0,len(pts)-1,3):
        a,b,c,d=pts[i:i+4]
        for k in range(n):
            t=k/n;u=1-t; out.append(tuple(u**3*a[j]+3*u*u*t*b[j]+3*u*t*t*c[j]+t**3*d[j] for j in(0,1)))
    return out+[pts[-1]]
def ribbon(L,wf):
    A=[];B=[];n=len(L)
    for i,(x,y) in enumerate(L):
        p,q=L[max(0,i-1)],L[min(n-1,i+1)]; dx,dy=q[0]-p[0],q[1]-p[1]; h=math.hypot(dx,dy) or 1; w=wf(i/(n-1))/2; A.append((x-dy/h*w,y+dx/h*w)); B.append((x+dy/h*w,y-dx/h*w))
    return "M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in A+B[::-1])+"Z"
def inside(p,poly):
    x,y=p; c=False; j=len(poly)-1
    for i in range(len(poly)):
        if (poly[i][1]>y)!=(poly[j][1]>y) and x<(poly[j][0]-poly[i][0])*(y-poly[i][1])/(poly[j][1]-poly[i][1])+poly[i][0]: c=not c
        j=i
    return c
def rosette(x,y,r,op=1):
    n=3; a0=random.random()*6; o=f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{r*.55:.0f}" ry="{r*.5:.0f}" fill="#D9720C" opacity="{op*.8}"/>'
    for k in range(n):
        a=a0+k*2*math.pi/n; L=[(x+r*1.1*math.cos(a+t*1.45/9),y+r*.92*math.sin(a+t*1.45/9)) for t in range(10)]
        o+=P(ribbon(L,lambda t:r*.62*math.sin(math.pi*(.12+.76*t))),fill=INK,opacity=op)
    return o
def spots(poly,step,rf,op=lambda x:1,seed=3):
    random.seed(seed); xs=[p[0] for p in poly]; ys=[p[1] for p in poly]; o=""; y=min(ys); row=0
    while y<max(ys):
        x=min(xs)+(step/2 if row%2 else 0)
        while x<max(xs):
            q=(x+random.uniform(-.17,.17)*step,y+random.uniform(-.15,.15)*step); r=rf(*q); v=op(q[0])
            if v>.05 and random.random()<v and all(inside((q[0]+a*r*1.1,q[1]+b*r*1.1),poly) for a,b in((1,0),(-1,0),(0,1),(0,-1))):
                o+=rosette(*q,r) if r>13 else f'<ellipse cx="{q[0]:.0f}" cy="{q[1]:.0f}" rx="{r:.0f}" ry="{r*.8:.0f}" fill="{INK}" transform="rotate({random.randint(-40,40)} {q[0]:.0f} {q[1]:.0f})"/>'
            x+=step
        y+=step*.84; row+=1
    return o
def poly(L): return "M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in L)+"Z"
# ---------- leopard, rear half; the front half has already crossed
near=cubic([(1330,500),(1180,480),(980,540),(850,566),(760,585),(690,622),(655,690),(625,745),(560,765),(500,800),(455,822),(420,818),(392,838),(330,872),(270,905),(212,948),(180,972),(186,1012),(226,1014),(270,1016),(300,1000),(330,978),(390,945),(450,925),(520,908),(600,905),(690,890),(752,850),(800,822),(850,800),(905,792),(1050,800),(1200,800),(1330,792),(1372,730),(1372,560),(1330,500)])
far=cubic([(800,640),(740,700),(700,790),(620,850),(570,890),(530,890),(505,915),(460,965),(415,1010),(372,1062),(352,1090),(370,1122),(408,1116),(450,1106),(470,1080),(496,1050),(540,1005),(590,975),(650,955),(740,930),(830,880),(900,780)])
tail=cubic([(705,640),(600,560),(500,640),(400,600),(300,555),(270,450),(330,400),(385,358),(450,395),(430,440)])
def cat():
    o='<clipPath id="nb"><path d="%s"/></clipPath><clipPath id="fb"><path d="%s"/></clipPath>'%(poly(near),poly(far))
    o+=P(poly(far),fill="#E07A10")+f'<g clip-path="url(#fb)">{spots(far,46,lambda x,y:11,seed=8)}</g>'+P(poly(far),fill="none",stroke=INK,stroke_width=9,stroke_linejoin="round")
    tw=lambda t:(56-14*t)*(1 if t<.97 else .8); o+=P(ribbon(tail,tw),fill=GO,stroke=INK,stroke_width=9,stroke_linejoin="round")
    n=len(tail)
    for k in range(9):
        a=int(n*(.20+k*.088)); b=min(n-1,a+max(4,int(n*(.030 if k<8 else .09)))); o+=P(ribbon(tail[a:b+1],lambda t,a=a:(56-14*a/n)*.98),fill=INK)
    o+=P(poly(near),fill=GO)+'<g clip-path="url(#nb)">'
    o+=P("M1400 700 C1150 730 980 700 880 740 C790 775 740 830 640 850 C540 866 440 880 300 960 L200 1030 L1400 1030Z",fill=GOd)
    o+=P("M1400 480 L700 560 L650 700 C700 640 780 612 860 596 C1000 566 1160 520 1400 534Z",fill=GOl)
    o+=P("M1400 772 C1180 786 1040 776 900 786 L880 830 L1400 830Z",fill="#FFF0C9")
    o+=spots(near,72,lambda x,y:(25 if x>690 and y<790 else (12 if y<900 else 8)))+'</g>'
    o+=P(poly(near),fill="none",stroke=INK,stroke_width=10,stroke_linejoin="round")
    for d in("M900 640 C840 680 800 730 790 800","M860 770 C830 800 800 812 770 818","M215 975 L240 992","M240 955 L268 975"): o+=P(d,fill="none",stroke=INK,stroke_width=7,stroke_linecap="round")
    return o
# ---------- coils as portals
def coil(cx,cy,side):
    o=f'<ellipse cx="{cx}" cy="{cy}" rx="84" ry="244" fill="url(#portal)"/>'
    for k in range(7):
        rx,ry=88+k*11,250+k*14; o+=f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{INK}" stroke-width="17"/><ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#C9682C" stroke-width="10"/>'
        o+=f'<ellipse cx="{cx-1.5}" cy="{cy-2}" rx="{rx}" ry="{ry}" fill="none" stroke="#FFC08A" stroke-width="4" pathLength="100" stroke-dasharray="17 33 12 38" stroke-dashoffset="{-52-k}"/>'
    return o
# ---------- car, front half; the rear has not crossed yet
T=lambda x,y:(1985+x*1.22,462+y*1.2+x*.07)
def tr(p): return [T(*q) for q in p]
body=cubic(tr([(0,36),(90,24),(190,38),(300,120),(330,138),(420,136),(520,146),(640,160),(740,184),(776,220),(792,240),(794,262),(786,290),(782,318),(770,326),(744,328),(500,332),(250,330),(0,328),(-34,250),(-34,110),(0,36)]))
glass=cubic(tr([(0,62),(80,52),(170,62),(262,136),(170,140),(90,140),(-28,138),(-32,110),(-22,84),(0,62)]))
def car():
    o='<clipPath id="cb"><path d="%s"/></clipPath><clipPath id="gl"><path d="%s"/></clipPath>'%(poly(body),poly(glass)); wx,wy=T(612,318); R=98
    o+=P(poly(body),fill=GO)+'<g clip-path="url(#cb)">'
    a=[T(-60,232),T(300,238),T(600,214),T(800,238),T(800,400),T(-60,400)]; o+=P(poly(a),fill=GOd)
    o+=P(poly(cubic(tr([(300,122),(420,130),(640,150),(790,205),(700,190),(520,166),(330,158)]))+[T(300,122)]),fill=GOl)
    o+=spots([T(0,150),T(560,150),T(560,322),T(0,322)],72,lambda x,y:24,lambda x:max(0,1-(x-2150)/430),seed=4)
    o+=f'<circle cx="{wx:.0f}" cy="{wy:.0f}" r="{R+22}" fill="{INK}"/></g>'
    o+=P(poly(glass),fill="#12406F",stroke=INK,stroke_width=8,stroke_linejoin="round")+f'<g clip-path="url(#gl)">'+P(poly(tr([(40,30),(90,30),(30,170),(-20,170)])),fill="#8FD3F2")+P(poly(tr([(110,30),(128,30),(68,170),(50,170)])),fill="#8FD3F2")+'</g>'
    for p in([(6,150),(250,150)],[(262,140),(275,230),(262,324)],[(150,176),(200,178)],[(0,300),(490,306)]): o+=P("M"+" L".join("%.0f %.0f"%T(*q) for q in p),fill="none",stroke=INK,stroke_width=7,stroke_linecap="round",stroke_linejoin="round")
    o+=P(poly(body),fill="none",stroke=INK,stroke_width=10,stroke_linejoin="round")
    o+=P(poly(cubic(tr([(700,196),(740,196),(775,214),(784,238),(750,240),(715,228),(700,196)]))),fill="#fff",stroke=INK,stroke_width=7)
    o+=f'<circle cx="{wx:.0f}" cy="{wy:.0f}" r="{R}" fill="#1B2A44" stroke="{INK}" stroke-width="9"/><circle cx="{wx:.0f}" cy="{wy:.0f}" r="{R*.62:.0f}" fill="#E9EEF2" stroke="{INK}" stroke-width="7"/>'
    for r in(16,31,46): o+=f'<circle cx="{wx:.0f}" cy="{wy:.0f}" r="{r}" fill="none" stroke="#C9682C" stroke-width="7"/>'
    return o
# ---------- sky
def cloud(cx,base,w,h,seed,cols,n=70,solid=True):
    random.seed(seed); C=[]
    for i in range(n):
        u=random.uniform(-1,1); top=(1-abs(u)**1.7)*h; v=random.random()**.6; r=(.22+.16*random.random())*min(h,300)*(1.2-.6*v)+12; C.append((cx+u*w/2,base-top*v,r))
    C.sort(key=lambda c:c[1]); g=lambda dx,dy,k,f:f'<g fill="{f}">'+"".join(f'<circle cx="{x+dx*r:.0f}" cy="{y+dy*r:.0f}" r="{r*k:.0f}"/>' for x,y,r in C)+f'</g>'
    return g(0,0,1,cols[0])+(f'<ellipse cx="{cx}" cy="{base+60}" rx="{w*.56}" ry="130" fill="{cols[0]}"/>')+g(-.12,-.13,.84,cols[1])+g(-.22,-.24,.62,cols[2])
def streak(x,y,L,w,c,op): return P(ribbon([(x+L*t/12,y-L*t/12*.10) for t in range(13)],lambda t:w*math.sin(math.pi*t)**.8),fill=c,opacity=op)
def art():
    o='''<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#07305F"/><stop offset=".34" stop-color="#0F62A6"/><stop offset=".62" stop-color="#46B1DB"/><stop offset=".8" stop-color="#C9F0EC"/></linearGradient>
<radialGradient id="portal"><stop offset="0" stop-color="#D8FFB8"/><stop offset=".35" stop-color="#6FDB3A"/><stop offset=".8" stop-color="#1C7A1A"/><stop offset="1" stop-color="#083C1C"/></radialGradient>
<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="235" cy="985" r="1750"><stop offset=".15" stop-color="#FFE58A" stop-opacity=".34"/><stop offset="1" stop-color="#FFE58A" stop-opacity="0"/></radialGradient><radialGradient id="halo"><stop offset=".3" stop-color="#FFF3B0" stop-opacity=".95"/><stop offset="1" stop-color="#FFD24A" stop-opacity="0"/></radialGradient></defs><rect width="3240" height="1350" fill="url(#sky)"/>'''
    sx,sy=235,985
    for i in range(44):
        a=-math.pi*(.02+.96*i/43); a2=a+.022; o+=P(f"M{sx+330*math.cos(a):.0f} {sy+330*math.sin(a):.0f} L{sx+3400*math.cos(a-.012):.0f} {sy+3400*math.sin(a-.012):.0f} L{sx+3400*math.cos(a2):.0f} {sy+3400*math.sin(a2):.0f}Z",fill="url(#ray)",opacity=.5 if i%2 else .95)
    far=("#8FCBE6","#B9E3F0","#D6F1F6"); mid=("#B4CDEB","#E6F0FA","#FFFFFF")
    o+=cloud(1560,960,560,330,2,far)+cloud(2600,1000,760,230,9,far)+cloud(3130,980,520,520,14,mid,80)+cloud(880,1010,620,170,21,far)
    o+=f'<circle cx="{sx}" cy="{sy}" r="560" fill="url(#halo)"/><circle cx="{sx}" cy="{sy}" r="300" fill="#FFF2B8"/><circle cx="{sx}" cy="{sy}" r="272" fill="#FFCF3A"/><circle cx="{sx-18}" cy="{sy-18}" r="236" fill="#FFDF66"/>'
    random.seed(12)
    for _ in range(20): o+=streak(random.uniform(420,1050),random.uniform(470,930),random.uniform(160,420),random.uniform(4,9),"#fff",.75)
    # the field: drawn thinly from coil to coil, never a solid link
    for k in range(-4,5):
        L=[(1395+(1905-1395)*t/40,642+k*(30+26*math.sin(math.pi*t/40))) for t in range(41)]; o+=P("M"+" L".join(f"{x:.0f} {y:.0f}" for x,y in L),fill="none",stroke="#D9FFC2",stroke_width=5,stroke_linecap="round",stroke_dasharray=f"{34+abs(k)*6} 26",stroke_dashoffset=k*17,opacity=.95)
    o+=coil(1330,642,-1)+coil(1970,642,1)+cat()+car()
    # ends of both bodies curve with the coil they pass through
    for cx,y0,y1 in((1330,495,797),(1985,500,860)): pass
    o+=cloud(330,1130,1250,175,31,mid,110)+cloud(1330,1135,1250,140,32,mid,110)+cloud(2250,1130,1250,150,33,mid,110)+cloud(3080,1130,800,180,36,mid,90)
    o+='<rect y="1085" width="3240" height="265" fill="#fff"/>'
    return o
for l in("en","ar"):
    ar=l=="ar"; c=COPY[l]; F="lalezar" if ar else "dela-gothic-one"; B="tajawal,manrope" if ar else "manrope"; t=""
    for p in range(3):
        h=c[p]["h"]; big=[176,128,146][p] if ar else [112,70,77][p]; sm=60 if ar else 44
        t+=box(l,p,0,60 if ar else 78,960,"".join(f'<p style="font:400 {big if i==1 else sm}px/{1.02 if ar else 1.14} {F};color:{"#FFD23F" if i==1 else "#fff"};white-space:nowrap;letter-spacing:{0 if ar else -.02}em">{x}</p>' for i,x in enumerate(h)))
        bs=f"font:500 {31 if ar else 27}px/{1.35 if ar else 1.4} {B};color:{N}"; nm=f'<p style="font:400 30px/1.35 dela-gothic-one;color:{G if 0 else "#329D02"}">INFINITY VOLT</p>'
        if p<2: t+=box(l,p,0,1098,700,nm+f'<p style="{bs};font-weight:800">{c[p]["b"][0]}</p><p style="{bs}">{c[p]["b"][1]}</p>')
        else:
            q=c[2]; t+=box(l,p,0,1076,600,'<p style="font:400 26px/1.3 dela-gothic-one;color:#329D02">INFINITY VOLT</p>'); t+=box(l,p,0,(292 if ar else 246),640,f'<p style="font:700 {31 if ar else 27}px/1.4 {B};color:#fff">{q["s"]}</p>')
            for i,z in enumerate((q["t"],q["a"])): t+=box(l,p,0,1112,345,f'<p style="font:800 {25 if ar else 22}px/1.4 {B};color:#329D02">{z[0]}</p><p style="font:{500 if ar else 600} {23 if ar else 21}px/1.32 {B};color:{N}">{z[1]}</p>',off=90+i*368)
            t+=box(l,p,0,1246 if ar else 1252,740,f'<p style="font:400 {44 if ar else 26}px/1.1 {F};color:{N};white-space:nowrap">{q["c"]}</p>')
        t+=logo(l,p,1130)
    page("leopard",l,art(),t)
