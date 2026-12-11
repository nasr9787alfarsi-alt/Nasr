#!/bin/bash
# Package the Scene 02 revision 3 review (the director's "Final Director's Order — Scene 02 Revision 3"):
#   1. the revised 22 s animatic;
#   2. a dedicated 2004 first-oil preview (real speed with the temp sound, then the core at half speed) and 1920x1080
#      stills of the close-up, the filling and the hero frame;
#   3. the wide timeline frame with all five years (1920x1080, plain and captioned);
#   4. the revised descent (real speed, then half speed) and its frame strip;
#   5. the final Scene 02 frame and the PROPOSED Scene 03 opening frame (1920x1080);
#   6. the technical report; plus an animatic contact sheet, ffprobe reports, SHA-256 list and a stored ZIP.
# usage: package_sc02_rev3.sh STILLS_DIR ANIMATIC.mp4 ANIM_FRAMES_DIR TEMP_MIX.wav REPORT.md OUT_DIR
set -e
F=$1; M=$2; AF=$3; WAV=$4; REP=$5; O=$6
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
FONTB=/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
TAG="fontfile=$FONTB:fontsize=26:fontcolor=white@0.92:x=48:y=40:shadowcolor=black@0.5:shadowx=1:shadowy=1"
N="HARWEEL_Sc02_REV3"
T2="Illustrative · field shapes and positions not to scale"
T3="Illustrative · not to scale"
still() {   # src name caption
  cp "$F/$1" "$O/$2.png"
  [ -n "$3" ] && ffmpeg -y -loglevel error -i "$O/$2.png" -vf "drawtext=$CAP:text='$3'" -frames:v 1 "$O/${2}_captioned.png"
  return 0
}
still f_0620.png "${N}_2004firstoil_closeup_f0620" "$T2"
still f_0644.png "${N}_2004firstoil_filling_f0644" "$T2"
still f_0660.png "${N}_2004firstoil_hero_f0660" "$T2"
still f_0710.png "${N}_wide_allyears_f0710" "$T2"
still f_0768.png "${N}_final_sc02_frame_f0768" "$T3"
cp "$F/sc03_proposal.png" "$O/${N}_PROPOSED_sc03_opening.png"
ffmpeg -y -loglevel error -i "$O/${N}_PROPOSED_sc03_opening.png" \
  -vf "drawtext=$TAG:text='PROPOSAL ONLY · Scene 03 opening frame (test render · not production)',drawtext=$CAP:text='$T3'" \
  -frames:v 1 "$O/${N}_PROPOSED_sc03_opening_labelled.png"
cp "$M" "$O/${N}_animatic_lowres.mp4"
cp "$REP" "$O/SC02_REV3_CHANGES.md"

# ---- previews from the animatic's own frames (640x360, scaled 2x): real speed with the temp mix, then half speed
LAB="fontfile=$FONTB:fontsize=22:fontcolor=white@0.9:x=28:y=24:shadowcolor=black@0.5:shadowx=1:shadowy=1"
FR="fontfile=$FONT:fontsize=20:fontcolor=white@0.85:x=w-tw-28:y=24:shadowcolor=black@0.5:shadowx=1:shadowy=1"
ENC="-c:v libx264 -pix_fmt yuv420p -profile:v high -crf 14 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -ar 48000"
preview() {   # name title a b ha hb   (real speed a..b with sound, half speed ha..hb without)
  local name=$1 title=$2 a=$3 b=$4 ha=$5 hb=$6 TMP; TMP=$(mktemp -d)
  local n1=$((b - a + 1)) n2=$((2 * (hb - ha + 1)))
  local ss; ss=$(python3 -c "print(($a - 289) / 24.0)")
  local d1; d1=$(python3 -c "print($n1 / 24.0)")
  local d2; d2=$(python3 -c "print($n2 / 24.0)")
  ffmpeg -y -loglevel error -framerate 24 -start_number "$a" -i "$AF/f_%04d.png" -ss "$ss" -t "$d1" -i "$WAV" \
    -vf "scale=1280:720:flags=lanczos,drawtext=$LAB:text='Scene 02 · $title · REAL SPEED',drawtext=$FR:text='f%{eif\:n+$a\:d}'" \
    -frames:v "$n1" $ENC -shortest "$TMP/a.mp4"
  ffmpeg -y -loglevel error -framerate 12 -start_number "$ha" -i "$AF/f_%04d.png" -f lavfi -t "$d2" -i anullsrc=r=48000:cl=stereo \
    -vf "scale=1280:720:flags=lanczos,fps=24,drawtext=$LAB:text='Scene 02 · $title · HALF SPEED (no sound)',drawtext=$FR:text='f%{eif\:trunc(n/2)+$ha\:d}'" \
    -frames:v "$n2" $ENC -shortest "$TMP/b.mp4"
  printf "file '%s'\nfile '%s'\n" "$TMP/a.mp4" "$TMP/b.mp4" > "$TMP/l.txt"
  ffmpeg -y -loglevel error -f concat -safe 0 -i "$TMP/l.txt" -c copy -movflags +faststart "$O/${N}_${name}.mp4"
  rm -f "$TMP/a.mp4" "$TMP/b.mp4" "$TMP/l.txt"; rmdir "$TMP"
}
preview 2004firstoil_preview "2004 first oil" 530 676 584 662
preview wide_timeline_preview "the road ahead (crane up, wide hold)" 656 728 690 720
preview descent_preview "descent into the rock" 718 768 718 768

# ---- descent strip (every 5 frames) and animatic contact sheet (every 20 frames)
python3 - "$AF" "$O" "$N" "$FONT" "$FONTB" <<'EOF'
import sys
from PIL import Image, ImageDraw, ImageFont
af, o, N, fr, fb = sys.argv[1:6]
F1, F2, F3 = ImageFont.truetype(fb, 34), ImageFont.truetype(fr, 19), ImageFont.truetype(fr, 17)
W, H = 1920, 1080
frames = [718, 724, 730, 736, 742, 746, 750, 756, 762, 768]
tw, th = 360, 203
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · the descent (f718–768)", font=F1, fill=(255, 255, 255))
d.multiline_text((30, 74), "From the wide hold, an angled dive steepening to about 60° through the hourglass neck, then the camera lifts "
       "and turns to the chamber's cliff,\nending 18° below the horizon. Animatic frames (640×360); motion is judged in the MP4.",
       font=F2, fill=(200, 200, 205), spacing=8)
x0, y0, gx, gy = 30, 150, 18, 70
for i, f in enumerate(frames):
    r, c = divmod(i, 5)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy + 150)
    im = Image.open(f"{af}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    cv.paste(im, (x, y))
    d.text((x, y + th + 6), f"f{f}  ·  0:{(f - 1) / 24.0:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_descent_strip.png")
frames = list(range(300, 761, 20))
shot = lambda f: "2A" if f <= 360 else "2B" if f <= 504 else "2C" if f <= 537 else "2D" if f <= 660 else "2E" if f <= 718 else "2F"
tw, th = 300, 169
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · revision 3 animatic, every 20 frames", font=F1, fill=(255, 255, 255))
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
rm -f SHA256SUMS.txt "${N}_review.zip" ./*_ffprobe.txt
python3 - <<'EOF'
from PIL import Image
import glob
for f in sorted(glob.glob("*.png")):
    im = Image.open(f)
    assert im.size[0] >= 1920, (f, im.size)
    print(f, im.size, im.mode)
EOF
for v in animatic_lowres 2004firstoil_preview wide_timeline_preview descent_preview; do
  ffprobe -v error -show_entries stream=codec_name,profile,width,height,sample_aspect_ratio,display_aspect_ratio,r_frame_rate,nb_frames,sample_rate,channels \
    -show_entries format=duration,size -of compact "${N}_${v}.mp4" > "${N}_${v}_ffprobe.txt"
  cat "${N}_${v}_ffprobe.txt"
done
sha256sum ./*.png ./*.mp4 ./*.txt ./*.md | sed 's# \./# #' > SHA256SUMS.txt
zip -0 -q "${N}_review.zip" ./*.png ./*.mp4 ./*_ffprobe.txt SC02_REV3_CHANGES.md SHA256SUMS.txt
sha256sum "${N}_review.zip"
unzip -v "${N}_review.zip" | tail -3
