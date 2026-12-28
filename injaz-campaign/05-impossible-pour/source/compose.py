"""Type and drawn layer. English reads left to right; Arabic mirrors the whole scene and reads right to left."""
import math
from PIL import Image,ImageOps
N="#01203F"; W="#FFFFFF"; S="#D5DFE8"; G="#329D02"; GL="#6FDB3A"; Y="#F5A300"
# (text, size, weight, colour, x inside post measured from the reading edge, baseline, tracking em)
EN=[[("WE’RE TAKING",54,700,N,90,152,.02),("THE CABLE",118,800,N,86,262,-.035),("OUT OF CHARGING.",54,700,N,90,334,.02),
 ("INFINITY VOLT",50,800,W,90,1102,.02),("A student company from Oman.",31,700,S,90,1152,0),("Our goal: a station that charges electric",31,500,S,90,1196,0),("cars wirelessly, using solar energy.",31,500,S,90,1240,0)],
[("ENERGY CROSSES.",54,700,N,90,152,.02),("NOTHING TOUCHES.",96,800,N,86,254,-.035),
 ("INFINITY VOLT",28,800,GL,90,1088,.06),("Wired charging needs a physical connection.",31,700,W,90,1138,0),("Ours crosses a gap: one coil creates a magnetic",31,500,S,90,1182,-.005),("field, the other turns it back into electricity.",31,500,S,90,1226,-.005)],
[("OUR DIFFERENCE IS",54,700,N,90,152,.02),("WHAT’S MISSING.",112,800,N,86,260,-.035),("Solar power, storage, wireless transfer and",31,600,N,90,322,0),("Arduino control in one system.",31,600,N,90,364,0),
 ("INFINITY VOLT",28,800,GL,90,1006,.06),("TODAY",28,800,W,90,1062,.06),("Our small-scale prototype",27,500,S,90,1102,0),("detects the car, checks the",27,500,S,90,1138,0),("voltage and starts by itself.",27,500,S,90,1174,0),
 ("OUR AMBITION",28,800,W,486,1062,.06),("Remote monitoring, more",27,500,S,486,1102,0),("efficient coils, public",27,500,S,486,1138,0),("stations, smart parking.",27,500,S,486,1174,0),("THE FUTURE OF CHARGING IS WIRELESS.",33,800,GL,90,1250,.01)]]
AR=[[("شحن السيارات الكهربائية",56,500,N,90,158,0),("بلا كابل.",150,700,N,90,316,0),
 ("INFINITY VOLT",50,800,W,90,1102,.02),("شركة طلابية من عُمان.",33,700,S,90,1154,0),("هدفنا: محطة تشحن السيارات الكهربائية",33,500,S,90,1200,0),("لاسلكياً بالطاقة الشمسية.",33,500,S,90,1246,0)],
[("الطاقة تعبر.",60,500,N,90,150,0),("ولا شيء يتلامس.",124,700,N,90,282,0),
 ("INFINITY VOLT",28,800,GL,90,1088,.06),("الشحن السلكي يحتاج إلى توصيل مباشر.",33,700,W,90,1138,0),("أما محطتنا فتنقل الطاقة عبر الفراغ: ملفّ يولّد",33,500,S,90,1184,0),("مجالاً مغناطيسياً، وآخر يحوّله إلى كهرباء.",33,500,S,90,1230,0)],
[("ما يميّزنا…",60,500,N,90,146,0),("هو ما لا تراه.",124,700,N,90,266,0),("طاقة شمسية وتخزين ونقل لاسلكي",32,500,N,90,336,0),("وتحكّم بنظام Arduino، في منظومة واحدة.",32,500,N,90,380,0),
 ("INFINITY VOLT",28,800,GL,90,1006,.06),("اليوم",32,700,W,90,1062,0),("نموذجنا المصغّر يكتشف",29,500,S,90,1104,0),("السيارة، ويفحص الجهد،",29,500,S,90,1142,0),("ويبدأ الشحن تلقائياً.",29,500,S,90,1180,0),
 ("طموحنا",32,700,W,486,1062,0),("مراقبة عن بُعد، وملفّات",29,500,S,486,1104,0),("أكثر كفاءة، ومحطات عامة،",29,500,S,486,1142,0),("ومواقف ذكية.",29,500,S,486,1180,0),("مستقبل الشحن… بلا أسلاك.",38,700,GL,90,1254,0)]]
# object labels: text, scene x, y, anchor (scene coordinates before mirroring)
LAB={"en":[("Battery",350,604,"middle"),("Solar panel",1014,806,"end"),("Magnetic field",1170,408,"start"),("Not needed here",3150,574,"end")],"ar":[("بطارية",350,602,"middle"),("لوح شمسي",980,806,"end"),("مجال مغناطيسي",1170,408,"start"),("لا حاجة إليه هنا",3150,574,"end")]}
def brush(P,w,c,taper=True):
    L=[];R=[];n=len(P)
    for i,(x,y) in enumerate(P):
        a,b=P[max(0,i-1)],P[min(n-1,i+1)]; dx,dy=b[0]-a[0],b[1]-a[1]; q=math.hypot(dx,dy) or 1; k=w/2*(math.sin(math.pi*min(1,(i+.6)/n))**.7 if taper else 1); L.append((x-dy/q*k,y+dx/q*k)); R.append((x+dy/q*k,y-dx/q*k))
    return '<path d="M'+" L".join(f"{x:.1f},{y:.1f}" for x,y in L+R[::-1])+f'Z" fill="{c}"/>'
def drawn():
    o="" # engraved rays round the melting sun
    for i in range(27):
        a=math.radians(-8+i*196/26); r0=152+(i%2)*6; r1=r0+(74 if i%2==0 else 40)
        if 74<math.degrees(a)<106: continue
        if math.cos(a)>0: r1=min(r1,150/max(.01,math.cos(a)))
        if r1<r0+22: continue
        o+=brush([(912+(r0+(r1-r0)*u/8)*math.cos(a),20+(r0+(r1-r0)*u/8)*math.sin(a)) for u in range(9)],5,Y)
    o+=brush([(1370+i*(1640-1370)/20,400+ (560-400)*(i/20)**1.7) for i in range(21)],3.2,G) # label to field
    # the missing cable: a dashed ghost of what used to be there
    o+=f'<g fill="none" stroke="{N}" stroke-width="4.5" stroke-dasharray="12 11" stroke-linecap="round"><path d="M3002 606 h50 a12 12 0 0 1 12 12 v36 a12 12 0 0 1 -12 12 h-50 z M3000 622 h-28 M3000 650 h-28"/><path d="M3066 626 C3150 628 3166 690 3150 760 C3134 846 3170 884 3262 884 M3066 648 C3126 650 3142 700 3128 756 C3106 866 3160 908 3262 908"/></g>'
    return o
def page(l):
    ar=l=="ar"; C=AR if ar else EN; d="rtl" if ar else "ltr"
    o=f'<g{" transform=\"translate(3240 0) scale(-1 1)\"" if ar else ""}><image href="scene.png" width="3240" height="1350"/>{drawn()}</g>'
    for p in range(3):
        X=(2-p)*1080 if ar else p*1080
        for t,s,w,c,x,y,ls in C[p]:
            latin=t=="INFINITY VOLT"; o+=f'<text x="{X+1080-x if ar else X+x}" y="{y}" font-size="{s}" font-weight="{w}" fill="{c}" letter-spacing="{ls}em" '+(f'text-anchor="end" style="font-family:M"' if ar and latin else f'direction="{d}"')+f'>{t}</text>'
        k=136/612; lx=X+(90 if ar else 854); o+=f'<g transform="translate({lx-12*k},{1118-15*k}) scale({k})"><image href="logo-original.jpg" width="640" height="641" clip-path="url(#lc)"/></g>'
    for t,x,y,a in LAB[l]:
        if not y: continue
        if ar: x=3240-x
        o+=f'<text x="{x}" y="{y}" font-size="{30 if ar else 28}" font-weight="700" fill="{N}" direction="{d}" text-anchor="{a}">{t}</text>'
    ff="".join(f"@font-face{{font-family:P;font-weight:{w};src:url(ibm-plex-sans-arabic-arabic-{w}-normal.woff2)}}" for w in(400,500,700))
    open(l+".html","w").write(f'<meta charset=utf-8><style>@font-face{{font-family:M;font-weight:200 800;src:url(manrope-latin-wght-normal.woff2)}}{ff}body{{margin:0}}svg{{display:block}}text{{font-family:{"P,M" if ar else "M"}}}</style><svg xmlns="http://www.w3.org/2000/svg" width="3240" height="1350"><defs><clipPath id="lc"><circle cx="318" cy="321" r="306"/></clipPath></defs>{o}</svg>')
page("en"); page("ar")
