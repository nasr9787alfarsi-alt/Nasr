import sys; from PIL import Image,ImageDraw
M=Image.open(sys.argv[1]).convert("RGB").resize((3240,1920),Image.LANCZOS); P="/home/user/Nasr/injaz-campaign/07-final-posts/1-the-illusion/the-illusion-AR-post%d.png"
g=6; O=Image.new("RGB",(3240+2*g,2880+g),(12,15,20))
for i in range(3):
    O.paste(M.crop((i*1080,240,i*1080+1080,1680)),(i*(1080+g),0))
    q=Image.open(P%(3-i)).convert("RGB").resize((1152,1440),Image.LANCZOS).crop((36,0,1116,1440)); O.paste(q,(i*(1080+g),1440+g))
O.save(sys.argv[2])
if len(sys.argv)>3: O.resize((1179,int(1179*O.height/O.width)),Image.LANCZOS).save(sys.argv[3],quality=95)
