from lib import *
N,G,L,Y,P="#01203F","#329D02","#6FDB3A","#FFB40A","#F6F5EF"; H=750
C1,C2=(1080,375),(2160,375); PITCH=27; SW=13.5
def rings(c,rmax,col,r0=20): 
    r=r0; o=""
    while r<rmax: o+=f'<circle cx="{c[0]}" cy="{c[1]}" r="{r:.1f}"/>'; r+=PITCH
    return f'<g fill="none" stroke="{col}" stroke-width="{SW}">{o}</g>'
# shapes that are never drawn, only left out
cable='<g transform="translate(0 -25)"><path d="M-40 560 C150 560 170 250 340 250 C500 250 470 470 600 470" fill="none" stroke="#000" stroke-width="84"/><path d="M590 368 h120 a30 30 0 0 1 30 30 v144 a30 30 0 0 1 -30 30 h-120 q-46 0 -46 -46 v-112 q0 -46 46 -46z M736 404 h120 v38 h-120z M736 498 h120 v38 h-120z" fill="#000"/></g>'
bolt='<path d="M1222 459 L1838 151 L1758 347 L2020 291 L1403 599 L1483 403 Z" fill="#000"/>'
def carshape(x,y,s): # side view, nose right
    return f'<g transform="translate({x} {y}) scale({s})"><path d="M8 196 C2 150 14 122 62 112 C140 100 178 78 238 44 C300 10 390 0 470 4 C556 8 610 40 668 84 C740 92 812 104 856 128 C888 146 894 172 890 204 C888 222 876 228 858 228 L806 228 A88 88 0 0 0 630 228 L298 228 A88 88 0 0 0 122 228 L40 228 C20 228 12 220 8 196 Z M210 98 C264 60 316 36 392 32 L398 98 Z M424 32 C500 32 552 52 602 98 L430 98 Z" fill="#000" fill-rule="evenodd"/></g>'
CX,CY,CS=2228,268,1.02
def wheel(cx,cy): return "".join(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{L}" stroke-width="9"/>' for r in(12,30,48,66))
def art():
    d='<defs>'+"".join(f'<mask id="{i}" maskUnits="userSpaceOnUse" x="0" y="0" width="3240" height="1350"><rect width="3240" height="1350" fill="#fff"/>{s}</mask>' for i,s in(("m1",cable),("m2",bolt),("m3",carshape(CX,CY,CS)+"".join(f'<circle cx="{CX+w*CS}" cy="{CY+232*CS}" r="84" fill="#000"/>' for w in(210,718)))))
    d+="".join(f'<clipPath id="c{i}"><rect x="{i*1080}" y="0" width="1080" height="{H}"/></clipPath>' for i in range(3))+'</defs>'
    o=d+f'<rect width="1080" height="1350" fill="{Y}"/><rect x="1080" width="1080" height="1350" fill="{P}"/><rect x="2160" width="1080" height="1350" fill="{N}"/>'
    o+=f'<g clip-path="url(#c0)"><g mask="url(#m1)">{rings(C1,1260,N)}</g></g><g clip-path="url(#c1)"><g mask="url(#m2)">{rings(C1,510,N)}{rings(C2,510,N)}</g></g><g clip-path="url(#c2)"><g mask="url(#m3)">{rings(C2,1260,L)}</g>{wheel(CX+210*CS,CY+232*CS)}{wheel(CX+718*CS,CY+232*CS)}</g>'
    return o
for l in("en","ar"):
    ar=l=="ar"; c=COPY[l]; F="alexandria" if ar else "unbounded"; B="alexandria" if ar else "manrope"; t=""
    big=[(108,118),(80,84),(82,92)]
    for p in range(3):
        col=N if p<2 else "#fff"; k=p==0; y=[806,812,772][p]; h=c[p]["h"]
        sm=f"font:600 {42 if ar else 36}px/1.3 {F};color:{col}"; bg=f"font:{900 if ar else 800} {[132,92,88][p] if ar else [104,73,77][p]}px/{1.3 if ar else 1.06} {F};letter-spacing:{0 if ar else -.045}em;color:{col};white-space:nowrap"
        t+=box(l,p,0,y-(8 if ar else 0),900,"".join(f'<p style="{bg if i==1 else sm}">{x}</p>' for i,x in enumerate(h)))
        bs=f"font:500 {31 if ar else 29}px/1.42 {B};color:{col}"; 
        nm=f'<p style="font:800 {30}px/1.5 unbounded;color:{G if p==1 else (N if p==0 else L)};letter-spacing:-.01em">INFINITY VOLT</p>'
        if p<2: t+=box(l,p,0,1064 if p==0 else 1026,728,nm+f'<p style="{bs};font-weight:800">{c[p]["b"][0]}</p><p style="{bs}">{c[p]["b"][1]}</p>')
        else:
            q=c[2]; tx=f"font:500 {28 if ar else 27}px/1.33 {B};color:#E6EEF4"
            t+=box(l,p,0,948 if ar else 922,900,f'<p style="font:800 26px/1.3 unbounded;color:{L}">INFINITY VOLT</p><p style="font:700 {22 if ar else 24}px/1.5 {B};color:#fff;white-space:nowrap">{q["s"]}</p>')
            for i,z in enumerate((q["t"],q["a"])): t+=box(l,p,0,1034 if ar else 1016,[352,345][i],f'<p style="font:800 {27 if ar else 25}px/1.45 {B if ar else F};color:{L}">{z[0]}</p><p style="{tx}">{z[1]}</p>',off=90+i*382)
            t+=box(l,p,0,1220 if ar else 1228,760,f'<p style="font:800 {34 if ar else 26}px/1.3 {F};color:#fff;white-space:nowrap;letter-spacing:{0 if ar else -.02}em">{q["c"]}</p>')
        t+=logo(l,p,1130)
    page("illusion",l,art(),t)
