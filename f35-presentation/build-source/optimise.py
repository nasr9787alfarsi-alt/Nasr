# size budget for Outlook: resize to on-screen resolution; renders stay lossless RGBA
import glob, os
from PIL import Image
tot = 0
for f in sorted(glob.glob('assets/*.png') + glob.glob('assets/shards/*.png') + glob.glob('assets/*.jpg')):
    rel = f[7:]
    if rel.startswith('logo'): continue            # official logo files: never touched
    im = Image.open(f)
    if rel.startswith('x_'): cap = 760
    elif rel.startswith('r_'): cap = 1300
    elif rel.startswith(('thumb_', 'shards')): cap = 1280
    else: cap = 1400
    if max(im.size) > cap:
        r = cap / max(im.size); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    if f.endswith('.png'):
        im = im.convert('RGBA')
        if rel.startswith(('r_', 'x_')): im.save(f, optimize=True)
        else: im.quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG).save(f, optimize=True)
    else:
        im.convert('RGB').save(f, quality=82, optimize=True, progressive=True)
    tot += os.path.getsize(f)
print('assets bytes', tot)
