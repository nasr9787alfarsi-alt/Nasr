#!/bin/bash
# Package the Scene 02 revision 2 review (the director's review of the motion animatic):
#   the revised 22 s animatic, a dedicated preview of the final 1.5 s descent (real speed, then half speed) and its
#   frame strip, the wide frame with all five years and the 2004 first-oil frames (1920x1080, plain and captioned in
#   the Scene 01 caption style), an animatic contact sheet, the spacing diagram, the corrections report, ffprobe
#   reports, SHA-256 list and a stored (uncompressed) ZIP.
# usage: package_sc02_rev2.sh STILLS_DIR ANIMATIC.mp4 ANIM_FRAMES_DIR DESCENT_DIR TEMP_MIX.wav SPACING.png REPORT.md OUT_DIR
set -e
F=$1; M=$2; AF=$3; DD=$4; WAV=$5; SP=$6; REP=$7; O=$8
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
FONTB=/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
N="HARWEEL_Sc02_REV2"
T2="Illustrative · field shapes and positions not to scale"
name() { case $1 in
  636) echo "${N}_2004firstoil_f0636";; 664) echo "${N}_2004firstoil_f0664";; 708) echo "${N}_wide_allyears_f0708";; esac; }
for f in 636 664 708; do
  n=$(name $f); cp "$F/f_$(printf %04d $f).png" "$O/$n.png"
  ffmpeg -y -loglevel error -i "$O/$n.png" -vf "drawtext=$CAP:text='$T2'" -frames:v 1 "$O/${n}_captioned.png"
done
cp "$M" "$O/${N}_animatic_lowres.mp4"
cp "$SP" "$O/${N}_timeline_spacing.png"
cp "$REP" "$O/SC02_REV2_CORRECTIONS.md"

# ---- the final 1.5 s (f733-768, 36 frames): real speed with the temp mix, then the same frames at half speed
LAB="fontfile=$FONTB:fontsize=22:fontcolor=white@0.9:x=28:y=24:shadowcolor=black@0.5:shadowx=1:shadowy=1"
FR="fontfile=$FONT:fontsize=20:fontcolor=white@0.85:x=w-tw-28:y=24:shadowcolor=black@0.5:shadowx=1:shadowy=1"
TMP=$(mktemp -d)
ffmpeg -y -loglevel error -framerate 24 -start_number 733 -i "$DD/f_%04d.png" \
  -ss 18.5 -t 1.5 -i "$WAV" \
  -vf "scale=1280:720:flags=lanczos,drawtext=$LAB:text='Scene 02 · final descent · REAL SPEED',drawtext=$FR:text='f%{eif\:n+733\:d}'" -frames:v 36 \
  -c:v libx264 -pix_fmt yuv420p -profile:v high -crf 14 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k -ar 48000 -shortest "$TMP/a.mp4"
ffmpeg -y -loglevel error -framerate 12 -start_number 733 -i "$DD/f_%04d.png" \
  -f lavfi -t 3.0 -i anullsrc=r=48000:cl=stereo \
  -vf "scale=1280:720:flags=lanczos,fps=24,drawtext=$LAB:text='Scene 02 · final descent · HALF SPEED (no sound)',drawtext=$FR:text='f%{eif\:trunc(n/2)+733\:d}'" -frames:v 72 \
  -c:v libx264 -pix_fmt yuv420p -profile:v high -crf 14 -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 256k -ar 48000 -shortest "$TMP/b.mp4"
printf "file '%s'\nfile '%s'\n" "$TMP/a.mp4" "$TMP/b.mp4" > "$TMP/l.txt"
ffmpeg -y -loglevel error -f concat -safe 0 -i "$TMP/l.txt" -c copy -movflags +faststart "$O/${N}_descent_f0733-0768.mp4"
rm -f "$TMP/a.mp4" "$TMP/b.mp4" "$TMP/l.txt"; rmdir "$TMP"

# ---- descent strip (every 4 frames) and animatic contact sheet (every 20 frames)
python3 - "$DD" "$AF" "$O" "$N" "$FONT" "$FONTB" <<'EOF'
import sys
from PIL import Image, ImageDraw, ImageFont
dd, af, o, N, fr, fb = sys.argv[1:7]
F1, F2, F3 = ImageFont.truetype(fb, 34), ImageFont.truetype(fr, 19), ImageFont.truetype(fr, 17)
W, H = 1920, 1080
# descent strip: f733 ... f768, 10 frames, 5 x 2
frames = [733, 737, 741, 745, 749, 753, 757, 761, 765, 768]
tw, th = 360, 203
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · the final 1.5 s descent (f733–768), every 4 frames", font=F1, fill=(255, 255, 255))
d.text((30, 74), "Angled dive (about 37° down) through the throat into the chamber; it ends 35° below the horizon on the far "
       "layered wall. 960×540 render frames; motion is judged in the MP4.", font=F2, fill=(200, 200, 205))
x0, y0, gx, gy = 30, 150, 18, 70
for i, f in enumerate(frames):
    r, c = divmod(i, 5)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy + 150)
    im = Image.open(f"{dd}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    cv.paste(im, (x, y))
    d.text((x, y + th + 6), f"f{f}  ·  0:{(f - 1) / 24.0:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_descent_strip.png")
# animatic contact sheet
frames = list(range(300, 761, 20))
shot = lambda f: "2A" if f <= 360 else "2B" if f <= 504 else "2C" if f <= 552 else "2D" if f <= 660 else "2E" if f <= 718 else "2F"
tw, th = 300, 169
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · revised motion animatic, every 20 frames", font=F1, fill=(255, 255, 255))
d.text((30, 74), "Frames of the animatic itself (640×360, 8 samples, motion blur on). One continuous camera, f289–768 (0:12–0:32). "
       "The motion is judged in the MP4, not here.", font=F2, fill=(200, 200, 205))
x0, y0, gx, gy = 30, 122, 15, 48
for i, f in enumerate(frames):
    r, c = divmod(i, 6)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
    im = Image.open(f"{af}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    cv.paste(im, (x, y))
    d.text((x, y + th + 5), f"{shot(f)}  ·  f{f}  ·  0:{(f - 1) / 24.0:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_animatic_contact_sheet.png")
EOF

cd "$O"
rm -f SHA256SUMS.txt "${N}_review.zip" "${N}_animatic_ffprobe.txt" "${N}_descent_ffprobe.txt"
python3 - <<'EOF'
from PIL import Image
import glob
for f in sorted(glob.glob("*.png")):
    im = Image.open(f)
    assert im.size[0] >= 1920, (f, im.size)
    print(f, im.size, im.mode)
EOF
for v in animatic_lowres descent_f0733-0768; do
  k=${v%%_*}
  ffprobe -v error -show_entries stream=codec_name,profile,width,height,sample_aspect_ratio,display_aspect_ratio,r_frame_rate,nb_frames,sample_rate,channels \
    -show_entries format=duration,size -of compact "${N}_${v}.mp4" > "${N}_${k}_ffprobe.txt"
  cat "${N}_${k}_ffprobe.txt"
done
sha256sum *.png *.mp4 *.txt *.md > SHA256SUMS.txt
zip -0 -q "${N}_review.zip" *.png *.mp4 *_ffprobe.txt SC02_REV2_CORRECTIONS.md SHA256SUMS.txt
sha256sum "${N}_review.zip"
unzip -v "${N}_review.zip" | tail -3
