#!/bin/bash
# Package the Scene 02 visual-development frames: rename, captioned copies (same caption style as Scene 01), the
# storyboard blocking sheet and the 1997-lift sheet, SHA-256 list, stored (uncompressed) ZIP.
# usage: package_sc02.sh FULL_DIR BLOCK_DIR LIFT_DIR OUT_DIR
set -e
F=$1; B=$2; LF=$3; O=$4
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
FONTB=/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
N="HARWEEL_Sc02_DEV"
T1="Illustrative · not to scale"
T2="Illustrative · field shapes and positions not to scale"
name() { case $1 in
  322) echo "${N}_F1_opening_f0322";; 420) echo "${N}_F2_1997reveal_f0420";; 636) echo "${N}_F3_2004event_f0636";;
  712) echo "${N}_F4_roadoftime_f0712";; 750) echo "${N}_F5_toScene03_f0750";; esac; }
for f in 322 420 636 712 750; do
  n=$(name $f); cp "$F/f_$(printf %04d $f).png" "$O/$n.png"
  t="$T1"; [ $f = 636 ] && t="$T2"
  ffmpeg -y -loglevel error -i "$O/$n.png" -vf "drawtext=$CAP:text='$t'" -frames:v 1 "$O/${n}_captioned.png"
done
# storyboard blocking sheet: 24 positions (every 20 frames, f300-f760), 4 rows x 6, labelled with frame, time and shot
python3 - "$B" "$O/${N}_storyboard_blocking.png" "$FONT" "$FONTB" <<'EOF'
import sys
from PIL import Image, ImageDraw, ImageFont
src, out, fr, fb = sys.argv[1:5]
frames = list(range(300, 761, 20))
shot = lambda f: "2A" if f <= 360 else "2B" if f <= 504 else "2C" if f <= 552 else "2D" if f <= 660 else "2E" if f <= 712 else "2F"
W, H = 1920, 1080
tw, th = 300, 169
canvas = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(canvas)
F1, F2, F3 = ImageFont.truetype(fb, 34), ImageFont.truetype(fr, 19), ImageFont.truetype(fr, 17)
d.text((30, 26), "Scene 02 · camera blocking (PROPOSAL)", font=F1, fill=(255, 255, 255))
d.text((30, 74), "One continuous camera, f289–768 (0:12–0:32). Blocking renders: 25% size, 8 samples, no motion blur — framing only, not final quality.", font=F2, fill=(200, 200, 205))
x0, y0, gx, gy = 30, 122, 15, 48
for i, f in enumerate(frames):
    r, c = divmod(i, 6)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
    im = Image.open(f"{src}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    canvas.paste(im, (x, y))
    t = (f - 1) / 24.0
    d.text((x, y + th + 5), f"{shot(f)}  ·  f{f}  ·  0:{t:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · rendered from the proposed Blender scene sc02.blend", font=F3, fill=(150, 150, 158))
canvas.save(out)
EOF
# the 1997 lift, eight positions
python3 - "$LF" "$O/${N}_1997_lift_sequence.png" "$FONT" "$FONTB" <<'EOF'
import sys, glob, os
from PIL import Image, ImageDraw, ImageFont
src, out, fr, fb = sys.argv[1:5]
fs = sorted(glob.glob(f"{src}/f_*.png"))
W, H = 1920, 1080
tw, th = 450, 253
canvas = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(canvas)
F1, F2, F3 = ImageFont.truetype(fb, 34), ImageFont.truetype(fr, 19), ImageFont.truetype(fr, 17)
d.text((30, 26), "Scene 02 · 1997 lifts out of the sand (shot 2B)", font=F1, fill=(255, 255, 255))
d.text((30, 74), "The year lies face-up under the sand and lifts on its baseline; the sand on its face slides off. No stroke is ever buried, and the year reads clearly from about mid-lift.", font=F2, fill=(200, 200, 205))
d.text((30, 100), "Positions from the proposed camera move; 50% size, 16 samples, motion blur on. A still sequence cannot show the timing — to be checked in an animatic.", font=F2, fill=(200, 200, 205))
x0, y0, gx, gy = 30, 150, 16, 60
for i, p in enumerate(fs[:8]):
    r, c = divmod(i, 4)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
    im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
    canvas.paste(im, (x, y))
    f = int(os.path.basename(p)[2:6])
    d.text((x, y + th + 6), f"f{f}  ·  0:{(f - 1) / 24.0:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · rendered from the proposed Blender scene sc02.blend", font=F3, fill=(150, 150, 158))
canvas.save(out)
EOF
cd "$O"
rm -f SHA256SUMS.txt "${N}_frames.zip"
python3 - <<'EOF'
from PIL import Image
import glob
for f in sorted(glob.glob("*.png")):
    im = Image.open(f)
    assert im.size == (1920, 1080), (f, im.size)
    print(f, im.size, im.mode)
EOF
sha256sum *.png > SHA256SUMS.txt
zip -0 -q "${N}_frames.zip" *.png SHA256SUMS.txt
sha256sum "${N}_frames.zip"
unzip -v "${N}_frames.zip" | tail -3
