# crop the Blender renders into deck assets; exploded parts keep their frame-relative boxes
import json, sys
from PIL import Image
R = sys.argv[1]; A = 'assets/'
def bbox(im): return im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
for src, dst in [('hero_all', 'r_hero'), ('top_all', 'r_top'), ('front_all', 'r_front'), ('side_all', 'r_side'), ('p_all', 'r_iso')]:
    im = Image.open(f'{R}/{src}.png'); im.crop(bbox(im)).save(A + dst + '.png'); print(dst, im.crop(bbox(im)).size)
order = ['nozzle', 'stabR', 'wingR', 'body', 'tailR', 'stabL', 'tailL', 'wingL', 'cockpit', 'nose']
parts = {}
for k in order:
    im = Image.open(f'{R}/p_{k}.png'); b = bbox(im); parts[k] = list(b); im.crop(b).save(A + f'x_{k}.png')
json.dump({'frame': list(Image.open(f'{R}/p_all.png').size), 'parts': parts, 'order': order}, open(A + 'explode.json', 'w'))
# radar-absorbing-material tint for slide 23: corporate teal wash at 55 %
iso = Image.open(A + 'r_iso.png').convert('RGBA'); t = Image.new('RGBA', iso.size, (8, 154, 162, 255))
a = iso.getchannel('A').point(lambda v: int(v * 0.55)); t.putalpha(a)
g = Image.blend(iso.convert('RGB'), Image.new('RGB', iso.size, (8, 154, 162)), 0.55).convert('RGBA'); g.putalpha(a); g.save(A + 'r_iso_ram.png')
print(parts)
