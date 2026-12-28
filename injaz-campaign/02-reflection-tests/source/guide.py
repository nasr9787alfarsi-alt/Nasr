import sys; sys.argv=['x']
src=open('../../01-concept/source/storyboard.py').read()
CAR=src.split('CAR="')[1].split('"')[0]; WIN=src.split('WIN="')[1].split('"')[0]
Y=760; s=3.1
def car(): 
    w="".join(f'<circle cx="{c}" cy="-44" r="44" fill="#05080d"/><circle cx="{c}" cy="-44" r="30" fill="#5b6673"/>' for c in(130,510))
    return f'<path d="{CAR}" fill="#1b2a3c"/><path d="{WIN}" fill="#0a121c"/>{w}'
# facing left: flip x. car spans 628..2612
T=f'translate(2612,{Y}) scale({-s},{s})'; R=f'translate(2612,{Y}) scale({-s},{-s})'
def panel(x): return f'<g transform="translate({x},{Y+20}) rotate(32)"><rect width="250" height="20" fill="#0d2c55"/></g><rect x="{x+95}" y="{Y}" width="12" height="90" fill="#667"/>'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="3240" height="1390" viewBox="0 0 3240 1390"><defs><linearGradient id="d" x1="0" x2="1"><stop offset="0" stop-color="#cfe4f2"/><stop offset=".3" stop-color="#9cc3dd"/><stop offset=".42" stop-color="#0a2442"/><stop offset=".62" stop-color="#0a2442"/><stop offset="1" stop-color="#a9cbe0"/></linearGradient></defs>
<rect width="3240" height="{Y}" fill="#030c1a"/><rect y="{Y}" width="3240" height="640" fill="url(#d)"/>
<circle cx="330" cy="1130" r="75" fill="#fffbe8"/><g transform="{R}" opacity=".55">{car()}</g>{panel(60)}{panel(330)}
<rect x="1180" y="{Y}" width="880" height="640" fill="#0a2442" opacity=".93"/><g transform="{T}">{car()}</g><rect y="{Y-2}" width="3240" height="4" fill="#dfe9f2"/></svg>'''
open('guide.svg','w').write(svg); open('guide.html','w').write('<body style="margin:0">'+svg)
