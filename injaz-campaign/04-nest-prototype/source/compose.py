from PIL import Image
from ink import *
im=Image.open('nest.png').convert('RGB'); T=(241,243,241); r=[T[i]/(217,218,219)[i] for i in range(3)]
Image.merge('RGB',[c.point([min(255,int(v*r[i]+.5)) for v in range(256)]) for i,c in enumerate(im.split())]).resize((3240,1350),Image.LANCZOS).save('art.jpg',quality=94)
MUT="#3D5470"
# every block: (text lines, size, line-height, weight, colour, first-baseline y)
C={"en":[
 [(["NATURE NEVER NEEDED"],60,0,700,N,176),(["A PLUG"],176,0,800,N,328,"egg"),(["Electric cars still do."],40,0,800,N,1046),(["We’re INFINITY VOLT, a student company","from Oman, working to change that."],32,44,500,MUT,1104)],
 [(["SO WE BUILT"],60,0,700,N,176),(["A NEST"],176,0,800,N,328,"egg"),(["A solar-powered pad that charges"," electric cars without a cable."],40,50,800,N,1046)],
 [(["SETTLE IN"],150,0,800,N,280,"egg"),(["THE REST IS ON US."],60,0,700,N,362),(["Our working prototype detects the car,","checks the voltage and starts by itself."],34,46,800,N,1040),(["Next: remote monitoring, stronger","transfer, smart parking."],27,37,500,MUT,1144),(["THE FUTURE OF CHARGING IS WIRELESS."],28,0,800,G,1230)]],
"ar":[
 [(["الطبيعة لم تحتج يوماً"],70,0,500,N,176),(["إلى قابس"],172,0,700,N,358,"egg"),(["أما السيارات الكهربائية، فما زالت تحتاجه."],40,0,700,N,1046),(["نحن INFINITY VOLT، شركة طلابية من عُمان","نعمل على تغيير ذلك."],33,48,500,MUT,1106)],
 [(["فبنينا لها"],70,0,500,N,176),(["عشّاً"],184,0,700,N,378,"egg"),(["منصة تعمل بالطاقة الشمسية، تشحن","السيارات الكهربائية دون أي سلك."],41,56,700,N,1046)],
 [(["استقرّ"],180,0,700,N,300,"egg"),(["والباقي علينا."],74,0,500,N,420),(["نموذجنا الأولي يكتشف السيارة، ويفحص","الجهد، ويبدأ الشحن تلقائياً."],35,50,700,N,1040),(["القادم: مراقبة عن بُعد، ونقل أكثر كفاءة،","ومواقف ذكية."],28,40,500,MUT,1144),(["مستقبل الشحن… بلا أسلاك."],33,0,700,G,1234)]]}
LAB={"en":[("Sunlight in",1905,476,"end"),("Stored in a battery",2070,976,"end"),("Carried by a magnetic field",1170,536,"start")],
"ar":[("ضوء الشمس",1905,476,"end"),("يُخزَّن في بطارية",2070,978,"end"),("وينتقل عبر مجال مغناطيسي",1170,536,"start")]}
def page(L):
    ar=L=="ar"; d="rtl" if ar else "ltr"
    o='<image href="art.jpg" width="3240" height="1350"/>'
    # the ink line that becomes copper at the first seam
    o+=f'<rect x="985" y="900" width="60" height="45" fill="{PAPER}" opacity="0"/>'+line1((916,924,933),1000)+post1()+field(1553,812)
    for p,bl in enumerate(C[L]):
        x=p*1080+(990 if ar else 90)
        for b in bl:
            t,sz,lh,w,c,y=b[:6]; big=len(b)>6; ls=0 if ar else(-.035 if big else(.045 if sz==60 or sz==28 else -.005))
            for i,s in enumerate(t): o+=f'<text {"data-egg=1" if big else ""} x="{x}" y="{y+i*lh}" font-size="{sz}" font-weight="{w}" fill="{c}" direction="{d}" letter-spacing="{ls}em">{s.strip()}</text>'
    for s,x,y,a in LAB[L]:
        a2={"start":"end","end":"start"}[a] if ar else a
        o+=f'<text x="{x}" y="{y}" font-size="27" font-weight="700" fill="{MUT}" direction="{d}" text-anchor="{a2}">{s}</text>'
    # official logo, untouched, same place and size on all three posts
    for p in range(3):
        X=p*1080+(90 if ar else 858); k=132/612; o+=f'<g transform="translate({X-12*k},{1110-15*k}) scale({k})"><image href="logo-original.jpg" width="640" height="641" clip-path="url(#lc)"/></g>'
    ff="".join(f"@font-face{{font-family:P;font-weight:{w};src:url(ibm-plex-sans-arabic-arabic-{w}-normal.woff2)}}" for w in(400,500,700))
    js='''document.fonts.ready.then(()=>{document.querySelectorAll('[data-egg]').forEach(t=>{const b=t.getBBox(),s=+t.getAttribute('font-size'),y=+t.getAttribute('y'),h=s*.235,rtl=%s;const x=rtl?b.x-h*.62:b.x+b.width+h*.42;const P=[];for(let i=0;i<48;i++){const a=2*Math.PI*i/48;P.push([x+h*.38*Math.sin(a)*(1-.16*Math.cos(a)),y-h/2-h*.5*Math.cos(a)])}const e=document.createElementNS('http://www.w3.org/2000/svg','path');e.setAttribute('d','M'+P.map(p=>p.join(',')).join('L')+'Z');e.setAttribute('fill','#329D02');t.parentNode.appendChild(e)});document.title='ok'})'''%("true" if ar else "false")
    open(L+".html","w").write(f'<meta charset=utf-8><style>@font-face{{font-family:M;font-weight:200 800;src:url(manrope-latin-wght-normal.woff2)}}{ff}body{{margin:0}}svg{{display:block}}text{{font-family:{"P,M" if ar else "M"}}}</style><svg xmlns="http://www.w3.org/2000/svg" width="3240" height="1350"><defs><clipPath id="lc"><circle cx="318" cy="321" r="306"/></clipPath></defs>{o}</svg><script>{js}</script>')
random.seed(11); page("en"); random.seed(11); page("ar")
