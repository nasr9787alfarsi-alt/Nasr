N="#01203F";G="#329D02"
D={"1-the-nest":("nest",[["WIRELESS CHARGING","ISN’T NEW."],["WE JUST CHANGED","THE NEST."],["SETTLE IN.","IT DOES THE REST."]],["","Copper coil. Stored sunlight. Nothing to plug in.","It detects the car and starts on its own."],["الشحن اللاسلكي","ليس فكرة جديدة."],["نحن فقط","غيّرنا العُشّ."],["ما إن تستقر سيارتك…","حتى يبدأ الشحن."]),
"2-the-shadow":("shadow",[["LOOK FOR","THE CABLE."],["IT NEVER","TOUCHES."],["ONLY THE LIGHT","KNOWS IT’S THERE."]],["","Two coils. One gap. Energy crosses it.","Solar powered. Controlled by Arduino."]),
"3-the-empty-post":("empty",[["THIS…"],[],["…IS POWERING THIS."]],["Sunlight, stored in a battery.","","A solar-powered car charger with no cable."])}
S="../../01-concept/source/"
for f,d in D.items():
    o=f'<rect width="3240" height="400" fill="#D1D3D5"/><image href="{d[0]}.png" y="{0 if f[0]=="1" else 210}" width="3240" height="1350"/>'
    for p in range(3):
        x=p*1080+90
        o+="".join(f'<text x="{x}" y="{205+i*92}" font-size="82" font-weight="800" fill="{N}">{s}</text>' for i,s in enumerate(d[1][p]))
        o+=f'<text x="{x}" y="{205+92*len(d[1][p])-22}" font-size="33" font-weight="600" fill="#3d5470">{d[2][p]}</text>'
    if f[0]=="3":
        o+=f'<text x="1620" y="655" font-size="38" font-weight="700" fill="{N}" text-anchor="middle">Our invention is in this picture.</text><text x="1620" y="708" font-size="38" font-weight="500" fill="#3d5470" text-anchor="middle">You’re looking right at it.</text>'
    o+=f'<g transform="translate(3030,1130) scale(.196)"><image href="{S}logo-original.jpg" width="640" height="641" clip-path="url(#l)"/></g>'
    for p in(1,2): o+=f'<path d="M{p*1080},0 V1350" stroke="#fff" stroke-width="6"/>'
    open(f+".html","w").write(f'<meta charset=utf-8><style>@font-face{{font-family:M;font-weight:200 800;src:url({S}manrope-latin-wght-normal.woff2)}}body{{margin:0}}svg{{display:block}}text{{font-family:M;letter-spacing:-.01em}}</style><svg xmlns="http://www.w3.org/2000/svg" width="1620" height="675" viewBox="0 0 3240 1350"><defs><clipPath id="l"><circle cx="318" cy="321" r="306"/></clipPath></defs>{o}</svg>')
