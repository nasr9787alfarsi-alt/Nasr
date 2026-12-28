"""Instagram profile preview: each 4:5 post is centre-cropped to a 3:4 tile."""
from PIL import Image
g=6;t=(1012,1350);im=Image.new("RGB",(3*1012+2*g,2*1350+g),"white")
for r,l in enumerate(("en","ar")):
    m=Image.open(f"../storyboard-{l}.png").convert("RGB")
    for p in range(3): im.paste(m.crop((p*1080+34,0,p*1080+34+1012,1350)),(p*(1012+g),r*(1350+g)))
im.resize((im.width//2,im.height//2),Image.LANCZOS).save("../profile-grid-preview.png")
