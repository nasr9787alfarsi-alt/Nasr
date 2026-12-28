#!/bin/bash
# finish.sh FRAMES_ROOT : label and encode both previews, collect storyboard frames, print the PDF
set -e; T=$1; H=$(cd "$(dirname "$0")"; pwd); O=$H/..; mkdir -p $H/frames; cd $H
lab(){ convert -size 720x1280 xc:none -font DejaVu-Sans-Bold -pointsize 18 -fill 'rgba(255,255,255,.88)' -annotate +38+78 "ROUGH ANIMATED PREVIEW · NOT FINAL" -font DejaVu-Sans -pointsize 16 -annotate +38+104 "$1" $T/$2.png; }
lab "The chase. Car and environment are placeholders." lh; lab "Cable to coil. Car and dimensions are placeholders." lc
enc(){ ffmpeg -y -loglevel error -framerate 24 -i $T/f/$1%04d.png -i $T/$2.png -filter_complex "[0]scale=720:1280:flags=lanczos,tpad=stop_mode=clone:stop_duration=0.8[a];[a][1]overlay" -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart $O/$3.mp4; }
enc h lh preview-1-cable-chase; enc c lc preview-2-cable-to-coil
for f in h0014 h0066 h0104 h0150 h0178 h0206 h0236 h0251 c0010 c0034 c0036 c0056 c0066 c0104 c0122 c0128 c0166; do convert $T/f/$f.png -quality 90 frames/$f.jpg; done
for k in under slit contact leave align; do convert $T/b/$k.png -quality 90 frames/$k.jpg; done
convert $T/f/h0251.png -colorspace Gray -contrast-stretch 1%x1% -attenuate .25 +noise Gaussian -colorspace Gray +level-colors '#070001','#ff5a4a' -quality 90 frames/ir.jpg
python3 storyboard.py
node -e "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file://$H/board.html');await p.evaluate(()=>document.fonts.ready);console.log(await p.evaluate(()=>[...document.querySelectorAll('.p')].map(e=>{const B=e.getBoundingClientRect();let m=0;e.querySelectorAll('p,.row,td,.f').forEach(x=>m=Math.max(m,x.getBoundingClientRect().bottom));return Math.round(B.bottom-m)}).join(' ')));await p.pdf({path:'$O/storyboard-the-last-cable.pdf',preferCSSPageSize:true,printBackground:true});await b.close()})()"
rm board.html
