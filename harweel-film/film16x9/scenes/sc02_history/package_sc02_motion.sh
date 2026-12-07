#!/bin/bash
# Package the Scene 02 motion-stage review: the low-resolution animatic, the updated 1920x1080 frames (plain and
# captioned, same caption style as Scene 01), an animatic contact sheet, the time-spacing diagram, ffprobe report,
# SHA-256 list and a stored (uncompressed) ZIP.
# usage: package_sc02_motion.sh FULL_DIR ANIMATIC.mp4 ANIM_FRAMES_DIR SPACING.png OUT_DIR
set -e
F=$1; M=$2; AF=$3; SP=$4; O=$5
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
FONTB=/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
N="HARWEEL_Sc02_MOTION"
T1="Illustrative · not to scale"
T2="Illustrative · field shapes and positions not to scale"
name() { case $1 in
  330) echo "${N}_F1_timering_f0330";; 420) echo "${N}_F2_1997reveal_f0420";; 636) echo "${N}_F3_2004firstoil_f0636";;
  724) echo "${N}_F4_roadoftime_f0724";; 750) echo "${N}_F5_hourglass_f0750";; 768) echo "${N}_F6_toScene03_f0768";; esac; }
for f in 330 420 636 724 750 768; do
  n=$(name $f); cp "$F/f_$(printf %04d $f).png" "$O/$n.png"
  t="$T1"; { [ $f = 636 ] || [ $f = 724 ]; } && t="$T2"
  ffmpeg -y -loglevel error -i "$O/$n.png" -vf "drawtext=$CAP:text='$t'" -frames:v 1 "$O/${n}_captioned.png"
done
cp "$M" "$O/${N}_animatic_lowres.mp4"
cp "$SP" "$O/${N}_timeline_spacing.png"
# contact sheet: the animatic every 20 frames (f300-f760), 4 rows x 6, labelled with shot, frame and film time
python3 - "$AF" "$O/${N}_animatic_contact_sheet.png" "$FONT" "$FONTB" <<'EOF'
import sys
from PIL import Image, ImageDraw, ImageFont
src, out, fr, fb = sys.argv[1:5]
frames = list(range(300, 761, 20))
shot = lambda f: "2A" if f <= 360 else "2B" if f <= 504 else "2C" if f <= 552 else "2D" if f <= 660 else "2E" if f <= 724 else "2F"
W, H = 1920, 1080
tw, th = 300, 169
canvas = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(canvas)
F1, F2, F3 = ImageFont.truetype(fb, 34), ImageFont.truetype(fr, 19), ImageFont.truetype(fr, 17)
d.text((30, 26), "Scene 02 · motion animatic, every 20 frames", font=F1, fill=(255, 255, 255))
d.text((30, 74), "Frames of the animatic itself (640×360, 8 samples, motion blur on). One continuous camera, f289–768 (0:12–0:32). The motion is judged in the MP4, not here.", font=F2, fill=(200, 200, 205))
x0, y0, gx, gy = 30, 122, 15, 48
for i, f in enumerate(frames):
    r, c = divmod(i, 6)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
    im = Image.open(f"{src}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    canvas.paste(im, (x, y))
    d.text((x, y + th + 5), f"{shot(f)}  ·  f{f}  ·  0:{(f - 1) / 24.0:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
canvas.save(out)
EOF
cd "$O"
rm -f SHA256SUMS.txt "${N}_review.zip" "${N}_animatic_ffprobe.txt"
python3 - <<'EOF'
from PIL import Image
import glob
for f in sorted(glob.glob("*.png")):
    im = Image.open(f)
    assert im.size[0] >= 1920, (f, im.size)
    print(f, im.size, im.mode)
EOF
ffprobe -v error -show_entries stream=codec_name,profile,width,height,sample_aspect_ratio,display_aspect_ratio,r_frame_rate,nb_frames,sample_rate,channels \
  -show_entries format=duration,size -of compact "${N}_animatic_lowres.mp4" > "${N}_animatic_ffprobe.txt"
cat "${N}_animatic_ffprobe.txt"
sha256sum *.png *.mp4 *.txt > SHA256SUMS.txt
zip -0 -q "${N}_review.zip" *.png *.mp4 "${N}_animatic_ffprobe.txt" SHA256SUMS.txt
sha256sum "${N}_review.zip"
unzip -v "${N}_review.zip" | tail -3
