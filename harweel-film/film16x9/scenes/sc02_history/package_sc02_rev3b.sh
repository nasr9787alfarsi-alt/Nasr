#!/bin/bash
# Package the Scene 02 revision 3b review (the director's "Director's Review — Scene 02 Revision 3, near-final refinement"):
#   1. the updated 22 s animatic;
#   2. the updated 2004 close-up: 1920x1080 stills (the oil enters, runs along the base floor, the base full under a
#      readable 2004) and the hero frame, a first-oil frame strip, and a preview (real speed, then half speed);
#   3. the corrected wide timeline frame with all five years (1920x1080, plain and captioned) and its preview;
#   4. the final Scene 02 frame, the PROPOSED Scene 03 opening frame and a side-by-side hand-off sheet (1920x1080);
#   5. the descent preview and strip; the report; an animatic contact sheet, ffprobe reports, SHA-256 list, stored ZIP.
# usage: package_sc02_rev3b.sh STILLS_DIR ANIMATIC.mp4 ANIM_FRAMES_DIR TEMP_MIX.wav REPORT.md OUT_DIR
set -e
F=$1; M=$2; AF=$3; WAV=$4; REP=$5; O=$6
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
FONTB=/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
TAG="fontfile=$FONTB:fontsize=26:fontcolor=white@0.92:x=48:y=40:shadowcolor=black@0.5:shadowx=1:shadowy=1"
N="HARWEEL_Sc02_REV3B"
T2="Illustrative · field shapes and positions not to scale"
T3="Illustrative · not to scale"
still() {   # src name caption
  cp "$F/$1" "$O/$2.png"
  [ -n "$3" ] && ffmpeg -y -loglevel error -i "$O/$2.png" -vf "drawtext=$CAP:text='$3'" -frames:v 1 "$O/${2}_captioned.png"
  return 0
}
still f_0616.png "${N}_2004closeup_A_oil_enters_f0616" "$T2"
still f_0625.png "${N}_2004closeup_B_oil_runs_along_base_f0625" "$T2"
still f_0640.png "${N}_2004closeup_C_base_full_f0640" "$T2"
still f_0660.png "${N}_2004firstoil_hero_f0660" "$T2"
still f_0710.png "${N}_wide_allyears_f0710" "$T2"
still f_0768.png "${N}_final_sc02_frame_f0768" "$T3"
cp "$F/sc03_proposal.png" "$O/${N}_PROPOSED_sc03_opening.png"
ffmpeg -y -loglevel error -i "$O/${N}_PROPOSED_sc03_opening.png" \
  -vf "drawtext=$TAG:text='PROPOSAL ONLY · Scene 03 opening frame (test render · not production)',drawtext=$CAP:text='$T3'" \
  -frames:v 1 "$O/${N}_PROPOSED_sc03_opening_labelled.png"
cp "$M" "$O/${N}_animatic_lowres.mp4"
cp "$REP" "$O/SC02_REV3B_CHANGES.md"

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
preview 2004firstoil_preview "2004 first oil" 530 676 590 664
preview wide_timeline_preview "the road ahead (crane up, wide hold)" 656 728 686 720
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
frames = [598, 604, 610, 613, 616, 619, 622, 625, 631, 640, 650, 660]
tw, th = 360, 203
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · 2004 first oil, frame by frame (f598–660)", font=F1, fill=(255, 255, 255))
d.multiline_text((30, 74), "The oil comes down the glass pipe and into the inlet (f598–613), its front runs along the floor of the base "
       "(f616–625), the oil collects until the base is full (f631–640),\nthen rises into the figures (f650–660). The glass stays "
       "clear and 2004 stays readable. Animatic frames (640×360); motion is judged in the MP4.", font=F2, fill=(200, 200, 205), spacing=8)
x0, y0, gx, gy = 30, 150, 18, 40
for i, f in enumerate(frames):
    r, c = divmod(i, 5)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
    im = Image.open(f"{af}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    cv.paste(im, (x, y))
    d.text((x, y + th + 6), f"f{f}  ·  0:{(f - 1) / 24.0:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · field shapes and positions not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_2004firstoil_strip.png")
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 → Scene 03 hand-off", font=F1, fill=(255, 255, 255))
d.multiline_text((30, 74), "Left: the last frame of Scene 02 (f768). Right: the PROPOSED Scene 03 opening frame (proposal only, not "
       "production): the same descending camera move continued about 7 m,\nwith the same heading (44°), pitch (18° down), 28 mm lens, "
       "beds and light. The beds rise through the frame as the camera keeps sinking.", font=F2, fill=(200, 200, 205), spacing=8)
for i, (fn, lab) in enumerate(((f"{o}/{N}_final_sc02_frame_f0768.png", "Scene 02 · last frame (f768)"),
                               (f"{o}/{N}_PROPOSED_sc03_opening.png", "PROPOSAL ONLY · Scene 03 opening frame"))):
    im = Image.open(fn).convert("RGB").resize((915, 515), Image.LANCZOS)
    x = 30 + i * 945
    cv.paste(im, (x, 190)); d.text((x, 190 + 515 + 12), lab, font=F2, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · 1920×1080 test renders from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_handoff_sc02_to_sc03.png")
frames = list(range(300, 761, 20))
shot = lambda f: "2A" if f <= 360 else "2B" if f <= 504 else "2C" if f <= 537 else "2D" if f <= 660 else "2E" if f <= 718 else "2F"
tw, th = 300, 169
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · revision 3b animatic, every 20 frames", font=F1, fill=(255, 255, 255))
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
zip -0 -q "${N}_review.zip" ./*.png ./*.mp4 ./*_ffprobe.txt SC02_REV3B_CHANGES.md SHA256SUMS.txt
sha256sum "${N}_review.zip"
unzip -v "${N}_review.zip" | tail -3
