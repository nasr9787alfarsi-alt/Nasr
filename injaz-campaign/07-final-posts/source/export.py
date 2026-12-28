"""Cut each triptych into six posts and build a profile-grid preview (3:4 crop, as Instagram shows it)."""
import os,sys
from PIL import Image
for a,b in(('illusion','1-the-illusion'),('leopard','2-the-leopard'),('fort_page','3-the-impossible-fort')):
    d=f'../{b}'; os.makedirs(d,exist_ok=True); g=Image.new('RGB',(3048,2712),'white')
    for r,l in enumerate(('en','ar')):
        m=Image.open(f'../{a}-{l}.png').convert('RGB'); os.remove(f'../{a}-{l}.png')
        for c in range(3):
            t=m.crop((c*1080,0,c*1080+1080,1350)); assert t.size==(1080,1350); t.save(f'{d}/{b[2:]}-{l.upper()}-post{c+1 if l=="en" else 3-c}.png'); g.paste(t.crop((34,0,1046,1350)),(c*1018,r*1362))
    g.resize((1524,1356),Image.LANCZOS).save(f'{d}/profile-grid-preview.png')
