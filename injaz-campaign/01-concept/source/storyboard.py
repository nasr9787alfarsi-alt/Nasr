"""Storyboard blockout (NOT final art): one 3240x1350 scene, two languages."""
import math, sys
N,G,W="#01203F","#329D02","#FFFFFF"; GL="#5CC928"; MUT="#4A5F78"; Y=850
CAR="M18,-60 C10,-90 12,-118 22,-128 C60,-140 110,-160 160,-174 C215,-190 300,-196 350,-185 C400,-173 440,-147 472,-127 C532,-121 590,-108 615,-86 C630,-72 632,-50 626,-34 C622,-26 612,-24 600,-24 L558,-24 A52 52 0 1 0 462,-24 L178,-24 A52 52 0 1 0 82,-24 L40,-26 C26,-28 20,-42 18,-60 Z"
WIN="M118,-137 C180,-166 250,-181 318,-180 C368,-177 408,-153 438,-129 L300,-130 Z"
def car(x,s,mode):
    o=f'<g transform="translate({x},{Y}) scale({s})">'
    if mode=="solid":
        o+=f'<ellipse cx="320" cy="2" rx="330" ry="9" fill="{N}" opacity=".22"/><path d="{CAR}" fill="url(#body)"/><path d="{WIN}" fill="#BFD0DF"/><path d="M290,-181 L300,-130" stroke="{N}" stroke-width="7"/><path d="M30,-112 C200,-122 420,-116 606,-88" stroke="#fff" stroke-opacity=".28" stroke-width="2.5" fill="none"/><path d="M585,-96 L616,-82 L598,-82Z" fill="#fff"/><path d="M19,-112 l26,-3 v8 l-26,2z" fill="{GL}"/>'
    else:
        o+=f'<path d="{CAR}" fill="#fff" fill-opacity=".72" stroke="{N}" stroke-width="3.5"/><path d="{WIN}" fill="#DCE6EE" stroke="{N}" stroke-width="2"/><path d="M376,-87 H400" stroke="{GL}" stroke-width="6"/><rect x="200" y="-104" width="180" height="34" rx="6" fill="{N}"/><rect x="208" y="-96" width="118" height="18" rx="3" fill="{GL}"/><rect x="400" y="-100" width="36" height="26" rx="4" fill="#fff" stroke="{N}" stroke-width="3"/>'
    for c in (130,510): o+=f'<circle cx="{c}" cy="-44" r="44" fill="#0B1726"/><circle cx="{c}" cy="-44" r="28" fill="#D5DDE5"/><circle cx="{c}" cy="-44" r="8" fill="{N}"/>'
    return o+'</g>'
def solar(x):
    o=f'<path d="M{x+88},{Y} L{x+88},{Y-95} M{x+30},{Y} L{x+110},{Y}" stroke="{MUT}" stroke-width="9"/>'
    return o+f'<g transform="translate({x},{Y-22}) rotate(-52)"><rect width="235" height="17" rx="3" fill="{N}"/><rect y="-5" width="235" height="6" fill="#6F8FB0"/></g>'
def totem(x):
    return f'<rect x="{x}" y="{Y-215}" width="74" height="215" rx="6" fill="#C9D3DC"/><rect x="{x+9}" y="{Y-200}" width="56" height="46" rx="4" fill="{N}"/><path d="M{x+18},{Y-184} h30 M{x+18},{Y-171} h20" stroke="{GL}" stroke-width="5"/><circle cx="{x+37}" cy="{Y-34}" r="6" fill="{N}"/>'
def pad(cx,w): return f'<rect x="{cx-w/2}" y="{Y-7}" width="{w}" height="14" rx="4" fill="#fff" stroke="{N}" stroke-width="3"/>'
def coil(cx,y,w,n=6):
    return "".join(f'<ellipse cx="{cx-w/2+i*w/(n-1)}" cy="{y}" rx="13" ry="11" fill="none" stroke="{GL}" stroke-width="6"/>' for i in range(n))
def lem():
    pts=[]
    for i in range(241):
        t=i/240*2*math.pi; a=1500; d=1+math.sin(t)**2
        pts.append((1620+a*math.cos(t)/d, Y+1000*math.sin(t)*math.cos(t)/d))
    return "M"+" L".join(f"{x:.0f},{y:.0f}" for x,y in pts)+"Z"
C={"en":dict(
 h1=["POWERING","A GREENER","TOMORROW"],s1=["Introducing a smarter approach","to electric vehicle charging."],
 b1=["We are INFINITY VOLT, a student-led company","exploring the future of sustainable mobility through","solar-powered wireless charging technology."],
 t1="A cleaner energy source. A smarter charging experience.",
 h2=["ENERGY","WITHOUT WIRES"],s2=["How does it work?"],
 l=["Solar panels","Charge controller","Storage battery","Transmitter coil","Magnetic field","Receiver coil","Convert + regulate"],
 a="Arduino",a2=["monitors voltage","detects the vehicle","controls charging"],t2="From sunlight to wireless energy transfer.",
 h3=["INNOVATION","IN MOTION"],s3=["What makes our project different?"],
 now="WORKING IN OUR PROTOTYPE",nx="WHERE WE GO NEXT",
 f=["Solar-powered energy","Contactless wireless charging","Automatic vehicle detection","Voltage and status monitoring","Arduino-based control"],
 n=["IoT remote monitoring","Better transfer efficiency","Smart parking and","EV infrastructure"],
 t3="ENGINEERING A SMARTER, GREENER TOMORROW."),
"ar":dict(
 h1=["نحو مستقبل","أكثر استدامة"],s1=["نهج أكثر ذكاءً","لشحن المركبات الكهربائية."],
 b1=["نحن INFINITY VOLT، شركة طلابية تستكشف مستقبل","التنقل المستدام من خلال تطوير تقنية شحن لاسلكي","للمركبات الكهربائية تعمل بالطاقة الشمسية."],
 t1="مصدر طاقة أنظف، وتجربة شحن أكثر ذكاءً.",
 h2=["طاقة تنتقل","دون أسلاك"],s2=["كيف يعمل المشروع؟"],
 l=["الألواح الشمسية","منظم الشحن","بطارية التخزين","ملف الإرسال","المجال المغناطيسي","ملف الاستقبال","تحويل وتنظيم"],
 a="Arduino",a2=["يراقب الجهد","يكتشف المركبة","يتحكم بالشحن"],t2="من أشعة الشمس إلى نقل الطاقة لاسلكياً.",
 h3=["ابتكار","يمضي بنا قُدماً"],s3=["ما الذي يميز مشروعنا؟"],
 now="ما يعمل في نموذجنا اليوم",nx="ما نطمح إليه لاحقاً",
 f=["الاعتماد على الطاقة الشمسية","نقل الطاقة دون توصيل مباشر","اكتشاف المركبة تلقائياً","مراقبة الجهد وحالة الشحن","تحكم ذكي باستخدام Arduino"],
 n=["مراقبة عن بُعد عبر إنترنت الأشياء","رفع كفاءة النقل اللاسلكي","مواقف ذكية وبنية تحتية","لشحن المركبات"],
 t3="نبتكر اليوم من أجل مستقبل أكثر ذكاءً واستدامة.")}
def build(L):
    c=C[L]; ar=L=="ar"
    def T(x,y,s,size,w=500,f=N,left=None,extra=""):
        # left=True pins the LEFT edge at x in both languages; default follows reading direction
        d='rtl' if ar else 'ltr'; an='end' if (ar and left) else 'start'
        return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" fill="{f}" direction="{d}" text-anchor="{an}" {extra}>{s}</text>'
    def block(p,xs,y,lines,size,lh,w,f): 
        x=p*1080+(1080-90 if ar else 90)
        return "".join(T(x,y+i*lh,s,size,w,f) for i,s in enumerate(lines))
    hs,hl=(104,122) if ar else (92,98)
    o=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="3240" height="1350" viewBox="0 0 3240 1350"><defs>
<linearGradient id="sky" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#EDF2F5"/><stop offset="1" stop-color="#E1E9EF"/></linearGradient>
<linearGradient id="soil" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#052B52"/><stop offset="1" stop-color="#01182F"/></linearGradient>
<linearGradient id="body" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#1D4670"/><stop offset="1" stop-color="{N}"/></linearGradient>
<clipPath id="a"><rect width="3240" height="{Y}"/></clipPath><clipPath id="b"><rect y="{Y}" width="3240" height="500"/></clipPath>
<clipPath id="lc"><circle cx="318" cy="321" r="306"/></clipPath></defs>
<rect width="3240" height="{Y}" fill="url(#sky)"/><rect y="{Y}" width="3240" height="500" fill="url(#soil)"/>
<path d="{lem()}" fill="none" stroke="#BCCCD9" stroke-width="86" clip-path="url(#a)" opacity=".42"/>
<path d="{lem()}" fill="none" stroke="#14406B" stroke-width="86" clip-path="url(#b)" opacity=".55"/>
<circle cx="800" cy="545" r="150" fill="#fff" opacity=".5"/><circle cx="800" cy="545" r="108" fill="#fff" opacity=".7"/><circle cx="800" cy="545" r="72" fill="#fff"/>'''
    # the unbroken line: sun -> array -> controller -> battery -> TX coil | gap | RX -> car -> road -> future
    st=f'fill="none" stroke="{GL}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"'
    o+="".join(f'<path d="M{868+i*22},{602-i*34} l62,48" fill="none" stroke="{GL}" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 13"/>' for i in range(3))
    o+=car(70,1.12,"solid")+pad(430,250)+solar(880)+solar(1115)
    o+=f'<path d="M968,{Y} V892 H1203 M1203,{Y} V950 M1203,1010 V1090 M1262,1125 H1584 V{Y+68}" {st}/>'
    # panel 2
    cx=1664
    for i,(rx,ry) in enumerate(((60,62),(105,92),(155,122))):
        for sg in(-1,1): o+=f'<ellipse cx="{cx+sg*(rx)}" cy="{Y-5}" rx="{rx}" ry="{ry}" fill="none" stroke="{GL}" stroke-width="{4-i*.8}" opacity="{.95-i*.25}"/>'
    o+=totem(2036)+car(1306,1.12,"xray")+pad(cx,330)
    o+=f'<rect x="{cx-100}" y="{Y-52}" width="200" height="30" rx="8" fill="#fff" stroke="{N}" stroke-width="3"/>'+coil(cx,Y-37,150)
    o+=f'<rect x="{cx-112}" y="{Y+32}" width="224" height="36" rx="8" fill="#0B355F" stroke="#fff" stroke-width="2.5"/>'+coil(cx,Y+50,170)
    o+=f'<rect x="1152" y="950" width="102" height="60" rx="8" fill="#0B355F" stroke="#fff" stroke-width="3"/><rect x="1144" y="1090" width="118" height="72" rx="8" fill="#0B355F" stroke="#fff" stroke-width="3"/><rect x="1156" y="1102" width="70" height="48" rx="3" fill="{GL}"/>'
    o+=f'<path d="M1832,1000 H1730 V{Y+76}" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="3 10" stroke-linecap="round"/><rect x="1840" y="965" width="118" height="70" rx="8" fill="#fff"/><path d="M1966,1000 H2073 V{Y+6}" fill="none" stroke="#fff" stroke-width="3" stroke-dasharray="3 10" stroke-linecap="round"/><rect x="1858" y="982" width="46" height="36" rx="4" fill="{N}"/><circle cx="1930" cy="1000" r="8" fill="{GL}"/>'
    def num(x,y,n,s,dark=False):
        f=W if dark else N
        return f'<circle cx="{x}" cy="{y}" r="19" fill="{G}"/><text x="{x}" y="{y+8}" font-size="23" font-weight="700" fill="#fff" text-anchor="middle">{n}</text>'+T(x+32,y+10,s,29,700 if ar else 650,f,True)
    l=c["l"]
    o+=num(1160,570,1,l[0])+num(1284,980,2,l[1],1)+num(1284,1090,3,l[2],1)+num(1286,905,4,l[3],1)
    o+=num(1515,570,6,l[5])+num(1774,570,7,l[6])
    o+=f'<path d="M1515,592 V{Y-37} H1562 M1774,592 V{Y-114}" fill="none" stroke="{N}" stroke-width="2.5"/>'
    o+=num(1806,912,5,l[4],1)
    o+=T(1840,1072,c["a"],29,700,W,True)
    o+="".join(T(1840,1104+i*31,s,25,500,"#C6D4E1",True) for i,s in enumerate(c["a2"]))
    # panel 3: line leaves as road, then becomes dotted = not built yet
    o+=f'<path d="M1970,{Y+4} H2690" {st}/><path d="M2880,{Y-6} C3000,{Y-20} 3130,{Y-110} 3240,590" fill="none" stroke="{GL}" stroke-width="8" stroke-dasharray="1 22" stroke-linecap="round"/>'
    for i,x in enumerate((2890,3010,3130)): o+=f'<g opacity="{.55-.13*i}" fill="none" stroke="{MUT}" stroke-width="3" stroke-dasharray="9 8"><path d="M{x},{Y} V{Y-250+i*22} M{x},{Y-250+i*22} h110"/></g>'
    o+=car(2215,1.0,"solid")
    # type
    o+=block(0,0,215,c["h1"],hs,hl,800 if not ar else 700,N)+block(0,0,215+hl*len(c["h1"])-28,c["s1"],36,48,500,MUT)
    o+=block(1,0,215,c["h2"],hs,hl,800 if not ar else 700,N)+block(1,0,215+hl*2-28,c["s2"],36,48,500,MUT)
    o+=block(2,0,215,c["h3"],hs,hl,800 if not ar else 700,N)+block(2,0,215+hl*2-28,c["s3"],36,48,500,MUT)
    o+=block(0,0,985,c["b1"],35,52,500,W)+block(0,0,1215,[c["t1"]],31,0,700,GL)
    o+=block(1,0,1215,[c["t2"]],31,0,700,GL)
    xa,xb=(3150,2660) if ar else (2250,2790)
    o+=T(xa,922,c["now"],25,700,GL)+T(xb,922,c["nx"],25,700,"#C6D4E1")
    sg=-1 if ar else 1
    for i,s in enumerate(c["f"]): o+=f'<circle cx="{xa+sg*9}" cy="{966+i*44}" r="8" fill="{GL}"/>'+T(xa+sg*32,976+i*44,s,29,600,W)
    for i,s in enumerate(c["n"]):
        if i<3: o+=f'<circle cx="{xb+sg*9}" cy="{966+i*44}" r="7" fill="none" stroke="#C6D4E1" stroke-width="2.5" stroke-dasharray="4 3"/>'
        o+=T(xb+sg*32,976+i*44,s,27,500,"#C6D4E1")
    o+=block(2,0,1215,[c["t3"]],34 if ar else 33,0,700,W)
    for p in range(3): o+=block(p,0,1270,["تصوّر فني مبني على نموذج طلابي فعلي" if ar else "Concept visualisation based on a working student prototype"],22,0,500,"#8FA6BC")
    for p in range(3):
        x=p*1080+(90 if ar else 870); k=120/612
        o+=f'<g transform="translate({x-12*k},{135-15*k}) scale({k})"><image href="logo-original.jpg" width="640" height="641" clip-path="url(#lc)"/></g>'
    return o+'</svg>'
FF="".join(f"@font-face{{font-family:P;font-weight:{w};src:url(ibm-plex-sans-arabic-arabic-{w}-normal.woff2)}}" for w in(400,500,700))
for L in C:
    fam="M,P" if L=="en" else "P,M"
    open(f"{L}.html","w").write(f'<meta charset=utf-8><style>@font-face{{font-family:M;font-weight:200 800;src:url(manrope-latin-wght-normal.woff2)}}{FF}body{{margin:0}}svg{{display:block}}text{{font-family:{fam}}}</style>'+build(L))
