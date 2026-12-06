set -e
cd /tmp/claude-0/s/450283400566/scratchpad/build4
SK=/root/.claude/skills/synced/08b08bca-ae16-4991-94fe-78d4fad40ef2_bf56dd94-1b8e-4016-aaf9-bd4f64d1b9f6/pptx/scripts
mkdir -p out/p1; rm -rf out/p1/*
PASS1=1 node deck.js out/p1/deck.pptx >/dev/null
python3 postprocess.py out/p1/deck.pptx out/p1/deck.anim.json out/p1/post.pptx > /dev/null
cp out/p1/post.pptx out/p1/strip.pptx
timeout 400 python3 $SK/office/soffice.py --headless --convert-to pdf --outdir out/p1 out/p1/strip.pptx >/dev/null 2>&1
node -e "const L=require('./lib.js');for(const [k,id] of Object.entries(L.OPENER)) console.log(k, L.SLIDE_NO[id])" > out/p1/map.txt
while read k n; do
  pdftoppm -f $n -l $n -scale-to-x 1280 -scale-to-y 720 -jpeg -jpegopt quality=82 -singlefile out/p1/strip.pdf assets/thumb_$k
done < out/p1/map.txt
cat out/p1/map.txt; ls -la assets/thumb_*
