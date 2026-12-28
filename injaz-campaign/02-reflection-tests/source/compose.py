G="#329D02";GL="#6FDB3A";N="#01203F"
C={"en":dict(h1=["WHAT IF YOUR CAR","COULD CHARGE","WITHOUT A PLUG?"],h2=["THE POWER IS THERE.","YOU JUST CAN’T SEE IT."],
 s2=["Sunlight, stored. Then sent across","the gap by a magnetic field."],h3=["NO CABLES.","JUST A SMARTER","WAY FORWARD."],
 s3=["It detects your car, checks the voltage","and starts on its own. Controlled by Arduino."],nx=["Next: remote monitoring. Stronger transfer. Smart parking."],
 end=["THE FUTURE OF CHARGING","IS WIRELESS."],l=["Receiver coil","Magnetic field","Transmitter coil","Stored sunlight"]),
"ar":dict(h1=["ماذا لو شُحنت سيارتك","دون أي سلك؟"],h2=["الطاقة موجودة…","حتى وإن لم ترَها."],
 s2=["ضوء شمس مُخزَّن، ينقله","مجال مغناطيسي عبر الفراغ."],h3=["لا أسلاك…","بل طريق أذكى","نحو المستقبل."],
 s3=["يكتشف سيارتك، ويفحص الجهد، ويبدأ الشحن","تلقائياً. بتحكم Arduino."],nx=["القادم: مراقبة عن بُعد، ونقل أكثر كفاءة، ومواقف ذكية."],
 end=["مستقبل الشحن…","بلا أسلاك."],l=["ملف الاستقبال","المجال المغناطيسي","ملف الإرسال","ضوء شمس مُخزَّن"])}
def page(k,L):
    c=C[L];ar=L=="ar"
    side=k<3; W=741 if side else 800
    cx,rx=(1590,655) if side else (1780,772); sc=.80 if side else .56
    def T(x,y,lines,size,lh,w,f,left=False,mid=False):
        d="rtl" if ar else "ltr"; a="middle" if mid else("end" if ar and left else "start")
        return "".join(f'<text x="{x}" y="{y+i*lh}" font-size="{size}" font-weight="{w}" fill="{f}" direction="{d}" text-anchor="{a}">{s}</text>' for i,s in enumerate(lines))
    e=lambda p,m=90:p*1080+(1080-m if ar else m)
    hw=700 if ar else 800; w=1200*sc;h=1000*sc; x0=cx-w/2; y0=rx-330*sc; tx=y0+665*sc
    o=f'''<svg xmlns="http://www.w3.org/2000/svg" width="3240" height="1350"><defs>
<radialGradient id="d"><stop offset="0" stop-color="#020f20" stop-opacity=".97"/><stop offset=".62" stop-color="#03142a" stop-opacity=".9"/><stop offset="1" stop-color="#03142a" stop-opacity="0"/></radialGradient>
<linearGradient id="t" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#020a16" stop-opacity=".55"/><stop offset="1" stop-color="#020a16" stop-opacity="0"/></linearGradient>
<linearGradient id="slab" x1="0" x2="1"><stop offset="0" stop-color="#9fb2c4"/><stop offset=".06" stop-color="#243a52"/><stop offset=".9" stop-color="#0b1c30"/><stop offset="1" stop-color="#3b536c"/></linearGradient>
<linearGradient id="bat" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#7d93a8"/><stop offset=".12" stop-color="#1b344f"/><stop offset="1" stop-color="#06182c"/></linearGradient>
<linearGradient id="run" gradientUnits="userSpaceOnUse" x1="300" x2="1300" y1="0" y2="0"><stop offset="0" stop-color="{GL}" stop-opacity="0"/><stop offset=".25" stop-color="{GL}"/><stop offset="1" stop-color="{GL}"/></linearGradient>
<radialGradient id="mf"><stop offset=".55" stop-color="#fff"/><stop offset=".97" stop-color="#000"/></radialGradient><mask id="m"><ellipse cx="{cx}" cy="{(rx+tx)/2}" rx="{w*.5}" ry="{h*.46}" fill="url(#mf)"/></mask><linearGradient id="fd" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{W}" y2="{W+120}"><stop offset="0" stop-color="#fff" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="mr"><rect y="{W}" width="3240" height="140" fill="url(#fd)"/></mask><filter id="b"><feGaussianBlur stdDeviation="22"/></filter><filter id="b2"><feGaussianBlur stdDeviation="7"/></filter><clipPath id="lc"><circle cx="318" cy="321" r="306"/></clipPath><clipPath id="under"><rect y="{W+4}" width="3240" height="700"/></clipPath></defs>
<image href="p{k}.jpg" width="3240" height="1350"/><rect width="3240" height="560" fill="url(#t)"/>'''
    # depth beneath the car
    o+=f'<g clip-path="url(#under)"><ellipse cx="{cx}" cy="{(tx+60 if side else tx+10)}" rx="{690 if side else 520}" ry="{560 if side else 270}" fill="url(#d)"/></g>'
    # sunlight -> storage battery -> transmitter
    by=tx-6; bx=cx-(375 if side else 330); sx=(470 if side else 560); sy=(W+6 if side else 930)
    path=f'M{sx-160},{sy} L{sx},{sy} ' + (f'H{bx-60} Q{bx},{sy} {bx},{sy+60} V{by-44}' if side else f'C{sx+260},{sy+60} {bx-260},{by+30} {bx-62},{by}')
    o+=f'<path d="{path}" stroke="{GL}" stroke-width="9" fill="none" opacity=".6" filter="url(#b2)"/>'
    for q in(-5,0,5): o+=f'<path d="{path}" transform="translate(0,{q*.7})" stroke="{"#E8FFE0" if q==0 else "url(#run)"}" stroke-width="{1.6 if q==0 else 2.2}" fill="none" opacity=".95"/>'
    o+=f'<path d="M{bx+62},{by} H{cx-295*sc}" stroke="{GL}" stroke-width="5"/><rect x="{bx-62}" y="{by-42}" width="124" height="84" rx="9" fill="url(#bat)" stroke="#8fa5ba" stroke-width="1.5"/>'+"".join(f'<rect x="{bx-48+i*25}" y="{by-22}" width="19" height="48" rx="3" fill="{GL if i<3 else "#24405c"}"/>' for i in range(4))
    # coils + field
    o+=f'<g mask="url(#m)"><image href="coils.png" x="{x0}" y="{y0}" width="{w}" height="{h}" filter="url(#b)" opacity=".55"/><image href="coils.png" x="{x0}" y="{y0}" width="{w}" height="{h}"/></g>'
    # labels
    lx=cx+300*sc+(56 if side else 34); sh=c["l"] if side else (["الاستقبال","المجال","الإرسال"] if ar else ["Receiver","Field","Transmitter"]); la=[(rx,sh[0]),(rx+168*sc,sh[1]),(tx,sh[2])]
    for y,s in la: o+=f'<path d="M{lx-(46 if side else 28)},{y} H{lx-12}" stroke="#fff" stroke-width="2"/><circle cx="{lx-(46 if side else 28)}" cy="{y}" r="4.5" fill="#fff"/>'+f'<g style="paint-order:stroke" stroke="#020f20" stroke-width="8" stroke-linejoin="round">{T(lx,y+9,[s],27,0,700,"#fff",True)}</g>'
    o+=T(bx,by+76,[c["l"][3]],25,0,700,"#fff",mid=True)
    # display post, wording from the project's own Arduino program
    px=2960; ph=250 if side else 270
    post=f'<rect x="{px}" y="{W-ph}" width="150" height="{ph}" rx="8" fill="url(#slab)"/><rect x="{px+13}" y="{W-ph+16}" width="124" height="66" rx="4" fill="#0d3a78" stroke="#000" stroke-width="3"/><text x="{px+20}" y="{W-ph+43}" font-size="15.5" font-weight="700" fill="#dff0ff">Car Detected</text><text x="{px+20}" y="{W-ph+67}" font-size="12.5" font-weight="700" fill="#dff0ff">Car Charging Now</text><circle cx="{px+75}" cy="{W-40}" r="6" fill="{GL}"/>'
    o+=f'<g mask="url(#mr)"><g transform="translate(0,{2*W}) scale(1,-1)">{post}</g></g>'+post
    # type
    o+=T(e(0),196 if not ar else 206,c["h1"],74 if not ar else 88,82 if not ar else 104,hw,"#fff")
    if side: o+=T(e(1),1140,c["h2"],58 if not ar else 66,68 if not ar else 80,hw,"#fff")+T(e(1),1262 if not ar else 1282,[c["s2"][0]+" "+c["s2"][1]],24,0,500,"#C9D8E6")
    else: o+=T(e(1),176,c["h2"],66 if not ar else 78,76 if not ar else 94,hw,"#fff")+T(e(1),304 if not ar else 330,[c["s2"][0]+" "+c["s2"][1]],28,0,500,"#C9D8E6")
    hx=3150 if ar else (2640 if side else 2250)
    o+=T(hx,176,c["h3"],(56 if side else 72) if not ar else (62 if side else 82),(64 if side else 80) if not ar else (78 if side else 98),hw,"#fff")
    X3=3150 if ar else (2600 if side else 2330)
    s3=c["s3"] if (ar or not side) else ["It detects your car, checks the","voltage and starts on its own.","Controlled by Arduino."]
    en=c["end"] if (ar or not side) else ["THE FUTURE","OF CHARGING","IS WIRELESS."]
    nx=["القادم: مراقبة عن بُعد، ونقل أكثر كفاءة،","ومواقف ذكية."] if ar else ["Next: remote monitoring.","Stronger transfer. Smart parking."]
    y=(1290-24*1-30-58*(len(en)-1)-60) if not ar else 1130
    o+=T(X3,y-62-38*len(s3)+20,s3,27,38,700,N)+T(X3,y,en,(50 if not ar else 58),(56 if not ar else 68),hw,N)+T(X3,1236 if not ar else 1254,nx,23,31,600,"#143458")
    for p in range(3):
        if p==1 and side and not ar: X=1080+894
        elif p==2 and ar: X=2600 if side else 2330
        else: X=p*1080+(90 if ar else 880)
        Y=(1128 if side or p!=1 else 1160); K=104/612
        o+=f'<g transform="translate({X-12*K},{Y-15*K}) scale({K})"><image href="logo-original.jpg" width="640" height="641" clip-path="url(#lc)"/></g>'
    return o+"</svg>"
FF="".join(f"@font-face{{font-family:P;font-weight:{w};src:url(ibm-plex-sans-arabic-arabic-{w}-normal.woff2)}}" for w in(400,500,700))
for k,L in((1,"en"),(2,"en"),(3,"en"),(2,"ar"),(3,"ar")):
    fam="M,P" if L=="en" else "P,M"
    open(f"t{k}-{L}.html","w").write(f'<meta charset=utf-8><style>@font-face{{font-family:M;font-weight:200 800;src:url(manrope-latin-wght-normal.woff2)}}{FF}body{{margin:0}}svg{{display:block}}text{{font-family:{fam}}}</style>'+page(k,L))
