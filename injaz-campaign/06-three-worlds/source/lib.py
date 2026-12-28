"""Approved copy (locked, word for word) + shared page/export helpers."""
import glob,re,os,math
EN=[dict(h=["WE’RE TAKING","THE CABLE","OUT OF CHARGING."],b=["A student company from Oman.","Our goal: a station that charges electric cars wirelessly, using solar energy."]),
 dict(h=["ENERGY CROSSES.","NOTHING TOUCHES."],b=["Wired charging needs a physical connection.","Ours crosses a gap: one coil creates a magnetic field, the other turns it back into electricity."]),
 dict(h=["OUR DIFFERENCE IS","WHAT’S MISSING."],s="Solar power, storage, wireless transfer and Arduino control in one system.",t=("TODAY","Our small-scale prototype detects the car, checks the voltage and starts by itself."),a=("OUR AMBITION","Remote monitoring, more efficient coils, public stations, smart parking."),c="THE FUTURE OF CHARGING IS WIRELESS.")]
AR=[dict(h=["شحن السيارات الكهربائية","بلا كابل."],b=["شركة طلابية من عُمان.","هدفنا: محطة تشحن السيارات الكهربائية لاسلكياً بالطاقة الشمسية."]),
 dict(h=["الطاقة تعبر.","ولا شيء يتلامس."],b=["الشحن السلكي يحتاج إلى توصيل مباشر.","أما محطتنا فتنقل الطاقة عبر الفراغ: ملفّ يولّد مجالاً مغناطيسياً، وآخر يحوّله إلى كهرباء."]),
 dict(h=["ما يميّزنا…","هو ما لا تراه."],s="طاقة شمسية وتخزين ونقل لاسلكي وتحكّم بنظام Arduino، في منظومة واحدة.",t=("اليوم","نموذجنا المصغّر يكتشف السيارة، ويفحص الجهد، ويبدأ الشحن تلقائياً."),a=("طموحنا","مراقبة عن بُعد، وملفّات أكثر كفاءة، ومحطات عامة، ومواقف ذكية."),c="مستقبل الشحن… بلا أسلاك.")]
COPY={"en":EN,"ar":AR}
def faces():
    o=""
    for f in glob.glob("fonts/*.woff2"):
        n=os.path.basename(f); m=re.match(r"(.+)-(latin|arabic)-(\w+)-normal",n); fam,w=m[1],m[3]
        ur="unicode-range:U+0600-06FF,U+0750-077F,U+FB50-FEFF;" if m[2]=="arabic" else ""
        o+=f"@font-face{{font-family:'{fam}';font-weight:{'200 800' if w=='wght' else w};src:url({f});{ur}}}"
    return o
def box(l,p,side,y,w,html,style="",off=90):
    """absolutely placed text block. side = reading-edge margin inside post p; Arabic posts run right to left"""
    ar=l=="ar"; X=(2-p)*1080 if ar else p*1080
    x=X+1080-off-w if ar else X+off
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{w}px;direction:{"rtl" if ar else "ltr"};{style}">{html}</div>'
def logo(l,p,y,d=136,off=90):
    ar=l=="ar"; X=(2-p)*1080 if ar else p*1080; x=X+off if ar else X+1080-off-d; k=d/612
    return f'<div style="position:absolute;left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;overflow:hidden"><img src="logo-original.jpg" style="position:absolute;width:{640*k}px;left:{-12*k}px;top:{-15*k}px"></div>'
def page(name,l,art,txt,css=""):
    flip=' transform="translate(3240 0) scale(-1 1)"' if l=="ar" else ""
    open(f"{name}-{l}.html","w").write(f'<!DOCTYPE html><meta charset=utf-8><style>{faces()}body{{margin:0;position:relative;width:3240px;height:1350px;overflow:hidden}}p{{margin:0}}{css}</style><svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="3240" height="1350" style="position:absolute;left:0;top:0"><g{flip}>{art}</g></svg>{txt}')
