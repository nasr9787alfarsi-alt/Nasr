"""Hand-inked hen, straw nest and field lines as variable-width brush strokes."""
import math,random
random.seed(11)
def bz(p,n=24):
    out=[p[0]]
    for i in range(1,len(p)-2,3):
        a,b,c,d=p[i-1],p[i],p[i+1],p[i+2]
        for k in range(1,n+1):
            u=k/n;v=1-u; out.append(tuple(v**3*a[j]+3*v*v*u*b[j]+3*v*u*u*c[j]+u**3*d[j] for j in(0,1)))
    return out
def brush(P,w,col="#01203F",lo=.18,op=1,ends=1):
    L=[];R=[];n=len(P)
    for i,(x,y) in enumerate(P):
        a=P[max(0,i-1)];b=P[min(n-1,i+1)];dx,dy=b[0]-a[0],b[1]-a[1];q=math.hypot(dx,dy) or 1
        t=i/(n-1); k=w/2*(lo+(1-lo)*(math.sin(math.pi*t)**.6 if ends else 1))*(1+.10*math.sin(i*.9))
        L.append((x-dy/q*k,y+dx/q*k));R.append((x+dy/q*k,y-dx/q*k))
    return f'<path d="M'+" L".join(f"{x:.1f},{y:.1f}" for x,y in L+R[::-1])+f'Z" fill="{col}" opacity="{op}"/>'
def fill(P,c): return '<path d="M'+" L".join(f"{x:.1f},{y:.1f}" for x,y in P)+f'Z" fill="{c}"/>'
PAPER="#F1F3F1"; N="#01203F"; G="#329D02"
def straw(cx,cy,rx,ry,h,n,front,w=3.2):
    o=""
    for _ in range(n):
        u=random.random(); s=.80+.2*u; y=cy-h*u; f=random.randint(3,6); ph=random.random()*6.28
        a0=(random.uniform(-.15,2.2) if front else random.uniform(3.1,5.0)); L=random.uniform(.7,1.7); a1=min(a0+L,3.3 if front else 6.4)
        o+=brush([(cx+rx*s*math.cos(a)*(1+.018*math.sin(f*a+ph)),y+ry*s*math.sin(a)+5*math.sin(f*a*1.4+ph)) for a in[a0+(a1-a0)*i/26 for i in range(27)]],random.uniform(w*.55,w*1.35),N,op=random.uniform(.6,1))
    return o
def hen(cx,cy,s=1):
    T=lambda P:[(cx+x*s,cy+y*s) for x,y in P]
    B=bz([(128,-330),(98,-262),(62,-214),(-16,-196),(-92,-184),(-138,-214),(-176,-262),(-206,-190),(-214,-96),(-150,-36),(-104,16),(-20,34),(112,22),(206,0),(248,-104),(226,-196),(218,-236),(216,-262),(220,-300),(214,-352),(150,-366),(128,-330)])
    o=""
    # tail plumes
    for i in range(7):
        k=i/6; tip=(-296+k*150,-226-math.sin(.35+k*1.35)*128); c=bz([(-150+k*30,-110-k*50),(-215+k*50,-130-k*50),(tip[0]-24,tip[1]+66),tip],20); d=bz([tip,(tip[0]+38,tip[1]+26),(-168+k*44,-165-k*40),(-110+k*30,-120-k*50)],20)
        o+=fill(T(c+d),N if i%2==0 else PAPER)+brush(T(c),5)+brush(T(d),4)
    o+=fill(T(B),"#FFFFFF")
    # scalloped feathers, denser toward the back
    import bisect
    def inside(x,y):
        z=False;j=len(B)-1
        for i in range(len(B)):
            if (B[i][1]>y)!=(B[j][1]>y) and x<(B[j][0]-B[i][0])*(y-B[i][1])/(B[j][1]-B[i][1])+B[i][0]: z=not z
            j=i
        return z
    r=0;y=-300
    while y<20:
        g=11+(y+300)*.045; x=-215+(g if r%2 else 0)
        while x<240:
            if all(inside(x+dx,y+dy) for dx,dy in((-g,0),(g,0),(0,g*1.3),(0,-g))) and random.random()<.93-.0022*max(0,x+40):
                o+=brush(T([(x+g*math.cos(a),y+g*1.15*math.sin(a)) for a in[math.pi*i/10 for i in range(11)]]),2.6,op=.9)
            x+=2*g
        y+=g*1.02;r+=1
    # wing
    W1=bz([(108,-150),(70,-204),(-40,-196),(-150,-118),(-176,-98),(-196,-84),(-214,-76)]); W2=bz([(-214,-76),(-120,-20),(70,-8),(108,-150)])
    o+=fill(T(W1+W2),"#FFFFFF")+brush(T(W1),6)+brush(T(W2),6)
    for i in range(7):
        k=i/6; o+=brush(T(bz([(84-k*66,-138+k*8),(40-k*60,-70-k*8),(-60-k*40,-52-k*12),(-128-k*62,-40-k*32)],18)),7-3*k)
    for r in range(3):
        for i in range(7-r):
            x=70-i*21-r*6;y=-158+r*17+i*3; o+=brush(T([(x+11*math.cos(a),y+13*math.sin(a)) for a in[math.pi*j/8 for j in range(9)]]),3)
    o+=brush(T(B),8,lo=.55)
    # comb, beak, wattle, eye
    C=bz([(134,-342),(116,-376),(134,-398),(148,-374),(150,-412),(174,-416),(176,-380),(190,-406),(212,-396),(204,-350)]); o+=fill(T(C),N)
    K=bz([(217,-318),(240,-318),(256,-308),(266,-296),(248,-290),(232,-288),(219,-290)]); o+=fill(T(K),N)
    o+=fill(T(bz([(206,-284),(232,-270),(226,-226),(206,-232),(190,-240),(194,-268),(206,-284)])),N)
    ex,ey=T([(186,-318)])[0]; o+=f'<circle cx="{ex}" cy="{ey}" r="{8*s}" fill="{N}"/><circle cx="{ex+2.5*s}" cy="{ey-3*s}" r="{2.6*s}" fill="#fff"/>'
    return o
def egg(x,y,h,rot=0,c=G): # pointed end up
    P=[]
    for i in range(48):
        a=2*math.pi*i/48; P.append((h*.38*math.sin(a)*(1+.16*math.cos(a+math.pi)),-h*.5*math.cos(a)))
    r=math.radians(rot); return fill([(x+p*math.cos(r)-q*math.sin(r),y+p*math.sin(r)+q*math.cos(r)) for p,q in P],c)
def post1():
    cx,cy=570,826
    o=straw(cx,cy,300,74,78,70,False)+egg(cx-214,cy-84,112,-12)+hen(cx+12,cy-28,.98)
    F=[(cx+296*math.cos(a),cy+4+78*math.sin(a)) for a in[math.pi*i/40 for i in range(41)]]; F2=[(cx-262*math.cos(a),cy-62+58*math.sin(a)) for a in[math.pi*i/40 for i in range(41)]]
    o+=fill(F+F2,PAPER)+straw(cx,cy,300,76,74,210,True)
    return o
def line1(yy,x1):
    # strokes keep apart, then each tapers to a point over the copper wire it turns into
    o=""
    for i,(y,e) in enumerate(zip(yy,(1105,1040,1165))):
        P=[(x,y+7*math.sin(x/150+i*2.1)*max(0,1-x/x1)) for x in range(-40,e,12)]; n=len(P)
        L=[];R=[]
        for j,(x,yy_) in enumerate(P):
            w=3.4*(1+.12*math.sin(j*.7+i))*min(1,(n-1-j)/16); L.append((x,yy_-w));R.append((x,yy_+w))
        o+=fill(L+R[::-1],N)
    return o
def field(cx,cy):
    o=""
    for i in range(5):
        a=36+i*40; b=56+i*36
        for sg in(-1,1):
            P=[(cx+sg*(12+i*4+a*(1-math.cos(t))),cy-b*math.sin(t)*1.15) for t in[math.pi*j/40 for j in range(41)]]
            o+=brush(P,4.4-.45*i,G,op=.95-.10*i)
    return o
