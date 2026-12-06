set -e
cd /tmp/claude-0/s/450283400566/scratchpad/build5
node deck.js out/deck.pptx
python3 postprocess.py out/deck.pptx out/deck.anim.json out/final.pptx > out/post.log
SK=/root/.claude/skills/synced/08b08bca-ae16-4991-94fe-78d4fad40ef2_bf56dd94-1b8e-4016-aaf9-bd4f64d1b9f6/pptx/scripts
rm -rf out/qa; mkdir out/qa
timeout 400 python3 $SK/office/soffice.py --headless --convert-to pdf --outdir out/qa out/final.pptx >/dev/null 2>&1
pdftoppm -r ${DPI:-60} -png out/qa/final.pdf out/qa/s
ls -la out/final.pptx
