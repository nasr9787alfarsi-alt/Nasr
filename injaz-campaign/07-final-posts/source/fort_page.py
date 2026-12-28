from lib import *
N,G="#01203F","#7BE04A"
art='''<defs><linearGradient id="b" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#01203F"/><stop offset=".55" stop-color="#0E4A7A"/><stop offset=".8" stop-color="#01203F"/></linearGradient><linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#01203F" stop-opacity="0"/><stop offset=".26" stop-color="#01203F" stop-opacity=".93"/><stop offset=".36" stop-color="#01203F"/></linearGradient><radialGradient id="h"><stop offset=".3" stop-color="#FFC24A" stop-opacity=".6"/><stop offset="1" stop-color="#FFC24A" stop-opacity="0"/></radialGradient></defs>
<rect width="3240" height="1350" fill="url(#b)"/><circle cx="283" cy="274" r="330" fill="url(#h)"/><ellipse cx="1466" cy="735" rx="330" ry="330" fill="url(#h)" opacity=".8"/><circle cx="2570" cy="650" r="430" fill="url(#h)" opacity=".7"/><image href="fort-scene.png" width="3240" height="1350"/><rect y="975" width="3240" height="375" fill="url(#f)"/><linearGradient id="mx"><stop offset="0" stop-color="#000"/><stop offset="1" stop-color="#fff"/></linearGradient><mask id="fm" maskUnits="userSpaceOnUse" x="2020" y="900" width="1220" height="450"><rect x="2020" y="900" width="230" height="450" fill="url(#mx)"/><rect x="2249" y="900" width="1000" height="450" fill="#fff"/></mask><rect x="2020" y="905" width="1220" height="445" fill="url(#f)" mask="url(#fm)"/>'''
for l in("en","ar"):
    ar=l=="ar"; c=COPY[l]; F="reem-kufi" if ar else "josefin-sans"; B="tajawal,manrope" if ar else "manrope"; t=""
    for p in range(3):
        h=c[p]["h"]; big=[158,132,134][p] if ar else [98,87,103][p]; sm=[52,56,56][p] if ar else 46; off=440 if p==0 else 90
        t+=box(l,p,0,(40 if ar else 88)+(40 if p==0 else 0),1000,"".join(f'<p style="font:700 {big if i==1 else sm}px/{1.16 if ar else 1.06} {F};color:{"#FFC24A" if i==1 else "#FFF3E0"};white-space:nowrap;letter-spacing:{0 if ar else -.015}em">{x}</p>' for i,x in enumerate(h)),off=off)
        bs=f"font:500 {33 if ar else 29}px/{1.32 if ar else 1.38} {B};color:#E3EBF2"; nm=lambda s:f'<p style="font:700 {s}px/1.3 josefin-sans;color:{G};letter-spacing:.03em">INFINITY VOLT</p>'
        if p<2: t+=box(l,p,0,1084,735,nm(34)+f'<p style="{bs};font-weight:800;color:#fff">{c[p]["b"][0]}</p><p style="{bs}">{c[p]["b"][1]}</p>')
        else:
            q=c[2]; t+=box(l,p,0,256 if ar else 252,600,f'<p style="font:{500 if ar else 600} {30 if ar else 28}px/1.34 {B};color:#FFF3E0">{q["s"]}</p>')
            t+=box(l,p,0,1008,600,nm(32))
            for i,z in enumerate((q["t"],q["a"])): t+=box(l,p,0,1050,[358,345][i],f'<p style="font:800 {29 if ar else 26}px/1.4 {B};color:#FFC24A">{z[0]}</p><p style="font:500 {29 if ar else 27}px/1.3 {B};color:#E9F0F5">{z[1]}</p>',off=90+i*384)
            t+=box(l,p,0,1236 if ar else 1246,740,f'<p style="font:700 {42 if ar else 33}px/1.2 {F};color:#fff;white-space:nowrap">{q["c"]}</p>')
        t+=logo(l,p,1130)
    page("fort_page",l,art,t)
