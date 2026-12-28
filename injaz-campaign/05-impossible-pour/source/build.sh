# compose -> triptychs -> six 1080x1350 posts -> profile-grid preview (3:4 crop)
cd "$(dirname "$0")" && python3 compose.py && node -e "
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();await Promise.all(['en','ar'].map(async l=>{const p=await b.newPage({viewport:{width:3240,height:1350}});await p.goto('file://'+process.cwd()+'/'+l+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:'../triptych-'+l+'.png'})}));await b.close()})()" && python3 - <<'P'
from PIL import Image
g=Image.new('RGB',(3048,2712),'white')
for r,l in enumerate(('en','ar')):
    m=Image.open(f'../triptych-{l}.png').convert('RGB')
    for c in range(3):
        t=m.crop((c*1080,0,c*1080+1080,1350)); n=c+1 if l=='en' else 3-c; t.save(f'../post-{n}-{l}.png'); assert t.size==(1080,1350)
        g.paste(t.crop((34,0,1046,1350)),(c*1018,r*1362))
g.resize((1524,1356),Image.LANCZOS).save('../profile-grid-preview.png')
P
