import sys,os,subprocess
from PIL import Image,ImageDraw,ImageFilter
T=sys.argv[1]; what=sys.argv[2]; D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); O=lambda k:Image.open(f'{T}/o-{k}.png').convert('RGBA')
def still(src,k,out): a=Image.open(f'{T}/fin/{src}.png').convert('RGBA'); a.alpha_composite(O(k)); a.convert('RGB').save(f'{D}/{out}.png')
def enc(frames,out,size):
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%size,'-r','24','-i','-','-c:v','libx264','-crf','15','-preset','slow','-pix_fmt','yuv420p','-movflags','+faststart',f'{D}/{out}.mp4'],stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.convert('RGB').tobytes())
    p.stdin.close(); p.wait()
fade=lambda im,a:Image.composite(im,Image.new('RGBA',im.size),im.getchannel('A').point(lambda v:int(v*a))) if a>=1 else Image.merge('RGBA',(*im.split()[:3],im.getchannel('A').point(lambda v:int(v*a))))
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
if what=='stills': still('world','l1','test-1-copper-world'); still('coils','l2','test-2a-two-coils'); still('gap','l2b','test-2b-inside-the-gap')
if what=='reveal':
    l=O('l3').resize((720,1280),Image.LANCZOS)
    def g():
        for i in list(range(121))+[120]*24:
            a=Image.open(f'{T}/fin/r{i:04d}.png').convert('RGBA').resize((720,1280),Image.LANCZOS); a.alpha_composite(l); yield a
    enc(g(),'test-3-hero-reveal-preview',(720,1280))
if what=='logo':
    W,H=1080,1920; navy=Image.new('RGB',(W,H),(1,32,63)); m=Image.new('L',(W//8,H//8)); ImageDraw.Draw(m).ellipse((-30,40,W//8+30,H//8-40),fill=90); m=m.filter(ImageFilter.GaussianBlur(24)).resize((W,H),Image.BICUBIC); bg=Image.composite(Image.new('RGB',(W,H),(24,66,108)),navy,m); blk=Image.new('RGB',(W,H),(0,4,10)); lo,na,ta,la=O('logo'),O('name'),O('tag'),O('l4')
    def g():
        for i in range(132):
            if i<34: a=Image.open(f'{T}/fin/t{i:04d}.png').convert('RGB'); a=Image.blend(a,blk,sm(27,33,i))
            else: a=Image.blend(blk,bg,sm(38,56,i))
            a=a.convert('RGBA')
            for im,s,e in((lo,38,54),(na,60,72),(ta,70,82)):
                k=sm(s,e,i)
                if k>0: a.alpha_composite(im if k>=1 else fade(im,k))
            a.alpha_composite(la); 
            if i==110: a.convert('RGB').save(f'{D}/test-4-brand-end-frame.png')
            yield a
    enc(g(),'test-4-brand-reveal',(W,H))
