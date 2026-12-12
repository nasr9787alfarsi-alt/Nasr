#!/bin/bash
# Package the Scene 02 FINAL CORRECTIONS (the director's "Director's Review — Scene 02 Final Animatic / Final Focused
# Corrections Required"): one corrected animatic and the updated key frames.
#   1. 1997: a still of the whole year in frame, a frame strip of f466-512 and a preview (real speed, then half speed);
#   2. 2004 first oil: 1920x1080 stills of the oil coming up and running the pipe, the pour along the base, the base
#      full, the level rising and the hero; a frame strip and a preview;
#   3. the wide timeline at f710 (1920x1080) and a preview;
#   4. the descent: stills (the dark neck, the chamber lighting up, the last frame), a frame strip and a preview;
#   5. the corrected 22 s animatic, before/after frames taken from the previous and the corrected animatic MP4s, a
#      contact sheet, the report, ffprobe reports, SHA-256 list and a stored ZIP.
# usage: package_sc02_corrections.sh STILLS_DIR ANIMATIC.mp4 ANIM_FRAMES_DIR TEMP_MIX.wav REPORT.md OUT_DIR PREV_ANIMATIC.mp4
set -e
F=$1; M=$2; AF=$3; WAV=$4; REP=$5; O=$6; PREV=$7
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
FONTB=/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
N="HARWEEL_Sc02_CORRECTED"
T2="Illustrative · field shapes and positions not to scale"
T3="Illustrative · not to scale"
still() {   # src name caption
  cp "$F/$1" "$O/$2.png"
  [ -n "$3" ] && ffmpeg -y -loglevel error -i "$O/$2.png" -vf "drawtext=$CAP:text='$3'" -frames:v 1 "$O/${2}_captioned.png"
  return 0
}
still f_0494.png "${N}_1_1997_whole_in_frame_f0494" "$T3"
still f_0600.png "${N}_2_2004_A_oil_comes_up_and_runs_the_pipe_f0600" "$T2"
still f_0610.png "${N}_2_2004_B_oil_front_reaches_the_inlet_f0610" "$T2"
still f_0628.png "${N}_2_2004_C_oil_runs_along_the_base_f0628" "$T2"
still f_0640.png "${N}_2_2004_D_base_full_f0640" "$T2"
still f_0652.png "${N}_2_2004_E_level_rises_in_figures_f0652" "$T2"
still f_0660.png "${N}_2_2004_hero_f0660" "$T2"
still f_0710.png "${N}_3_wide_allyears_f0710" "$T2"
still f_0734.png "${N}_4_descent_A_dive_f0734" "$T3"
still f_0746.png "${N}_4_descent_B_dark_neck_f0746" "$T3"
still f_0754.png "${N}_4_descent_C_chamber_lights_up_f0754" "$T3"
still f_0768.png "${N}_4_final_sc02_frame_f0768" "$T3"
cp "$M" "$O/${N}_animatic_lowres.mp4"
cp "$REP" "$O/SC02_FINAL_CORRECTIONS.md"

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
preview 1_1997_preview "1997 (framing, exit along the seam)" 440 545 466 520
preview 2_2004firstoil_preview "2004 first oil" 552 672 576 664
preview 3_wide_timeline_preview "the road ahead (crane up, wide hold)" 656 728 686 720
preview 4_descent_preview "descent into the rock" 712 768 718 768

# ---- before/after frames taken from the two animatic MP4s (exactly what is seen in review, subtitles included)
BA=$(mktemp -d)
for f in 494 504 606 630 710 744 751; do
  t=$(python3 -c "print(($f - 241 + 0.5) / 24.0)")
  ffmpeg -y -loglevel error -ss "$t" -i "$PREV" -frames:v 1 "$BA/prev_$f.png"
  ffmpeg -y -loglevel error -ss "$t" -i "$M" -frames:v 1 "$BA/new_$f.png"
done

# ---- strips, before/after sheet and contact sheet
python3 - "$AF" "$O" "$N" "$FONT" "$FONTB" "$BA" <<'EOF'
import sys
from PIL import Image, ImageDraw, ImageFont
af, o, N, fr, fb, ba = sys.argv[1:7]
F1, F2, F3 = ImageFont.truetype(fb, 34), ImageFont.truetype(fr, 19), ImageFont.truetype(fr, 17)
W, H = 1920, 1080


def strip(frames, title, text, foot, out, gy=40):
    tw, th = 360, 203
    cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
    d.text((30, 26), title, font=F1, fill=(255, 255, 255))
    d.multiline_text((30, 74), text, font=F2, fill=(200, 200, 205), spacing=8)
    x0, y0, gx = 30, 150, 18
    for i, f in enumerate(frames):
        r, c = divmod(i, 5)
        x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
        im = Image.open(f"{af}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
        cv.paste(im, (x, y))
        d.text((x, y + th + 6), f"f{f}  ·  0:{(f - 241) / 24.0:04.1f} in the animatic", font=F3, fill=(230, 230, 235))
    d.text((30, H - 40), foot, font=F3, fill=(150, 150, 158))
    cv.save(f"{o}/{N}_{out}.png")


strip([466, 476, 486, 494, 500, 504, 507, 510, 516, 528],
      "Scene 02 · 1997, frame by frame (f466–528, about 9.3–11.9 s)",
      "The camera eases back and up as the year finishes rising, so the whole of 1997 stays in frame with clear margins (f466–504); then it turns\n"
      "east along the seam and 1997 leaves on the left as a whole (f506–511). Shutter 0.25 here, so nothing smears. Animatic frames (640×360).",
      "Illustrative · not to scale · rendered from sc02.blend", "1_1997_strip")
strip([584, 592, 596, 600, 604, 608, 612, 616, 622, 628, 634, 640, 646, 652, 660],
      "Scene 02 · 2004 first oil, frame by frame (f584–660, about 14.3–17.5 s)",
      "Side-on to the pipe: the oil comes up out of the ground at the well (f591) and runs the whole pipe behind a warm lit front (f591–616); it pours into\n"
      "the base and runs along its floor as the camera comes round square on (f616–639); the base fills (f640) and the level rises in the figures (f646–660).",
      "Illustrative · field shapes and positions not to scale · rendered from sc02.blend", "2_2004firstoil_strip", gy=34)
strip([712, 720, 726, 732, 738, 742, 746, 748, 750, 752, 754, 756, 758, 762, 768],
      "Scene 02 · the descent, frame by frame (f712–768, about 19.6–21.9 s)",
      "One steady dive from the wide hold: the distance to the neck shrinks at an even rate (f726–745), the camera goes down through the dark neck\n"
      "(f746–752) and lifts its eyes as the chamber's light comes up (f750–758), ending on the layered rock (f761–768, unchanged).",
      "Illustrative · not to scale · rendered from sc02.blend", "4_descent_strip", gy=34)

# before / after (frames of the two animatic MP4s, 1280x720 each, scaled)
rows = [(494, "1 · 1997 at about 10.5 s"), (606, "2 · 2004 first oil at about 15.2 s"), (710, "3 · the wide view at about 19.5 s"),
        (744, "4 · the neck at about 20.9 s")]
tw, th = 448, 252
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Previous animatic → corrected animatic (the same frames, taken from the two MP4s)", font=F1, fill=(255, 255, 255))
d.text((30, 74), "Left of each pair: the previous animatic (final polish). Right: the corrected animatic. Subtitles and captions as they appear in review.",
       font=F2, fill=(200, 200, 205))
for i, (f, lab) in enumerate(rows):
    r, c = divmod(i, 2)
    x, y = 30 + c * 945, 120 + r * (th + 200)
    for j, k in enumerate(("prev", "new")):
        im = Image.open(f"{ba}/{k}_{f}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
        cv.paste(im, (x + j * (tw + 12), y))
    d.text((x, y + th + 8), f"{lab}  (f{f})", font=F2, fill=(230, 230, 235))
    d.text((x, y + th + 36), "previous", font=F3, fill=(150, 200, 255))
    d.text((x + tw + 12, y + th + 36), "corrected", font=F3, fill=(150, 200, 255))
d.text((30, H - 40), "Illustrative · not to scale · animatic frames (640×360 renders, scaled to 1280×720 in the MP4)", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_compare_previous_vs_corrected.png")

frames = list(range(300, 761, 20))
shot = lambda f: "2A" if f <= 360 else "2B" if f <= 504 else "2C" if f <= 537 else "2D" if f <= 660 else "2E" if f <= 718 else "2F"
tw, th = 300, 169
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · corrected animatic, every 20 frames", font=F1, fill=(255, 255, 255))
d.text((30, 74), "Frames of the animatic itself (640×360, 8 samples, motion blur on). One continuous camera, f289–768 (2.0–22.0 s in the animatic). "
       "The motion is judged in the MP4.", font=F2, fill=(200, 200, 205))
x0, y0, gx, gy = 30, 122, 15, 48
for i, f in enumerate(frames):
    r, c = divmod(i, 6)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
    im = Image.open(f"{af}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    cv.paste(im, (x, y))
    d.text((x, y + th + 5), f"{shot(f)}  ·  f{f}  ·  {(f - 241) / 24.0:04.1f} s", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_animatic_contact_sheet.png")
EOF
rm -f "$BA"/*.png; rmdir "$BA"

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
for v in animatic_lowres 1_1997_preview 2_2004firstoil_preview 3_wide_timeline_preview 4_descent_preview; do
  ffprobe -v error -show_entries stream=codec_name,profile,width,height,sample_aspect_ratio,display_aspect_ratio,r_frame_rate,nb_frames,sample_rate,channels \
    -show_entries format=duration,size -of compact "${N}_${v}.mp4" > "${N}_${v}_ffprobe.txt"
  cat "${N}_${v}_ffprobe.txt"
done
sha256sum ./*.png ./*.mp4 ./*.txt ./*.md | sed 's# \./# #' > SHA256SUMS.txt
zip -0 -q "${N}_review.zip" ./*.png ./*.mp4 ./*_ffprobe.txt SC02_FINAL_CORRECTIONS.md SHA256SUMS.txt
sha256sum "${N}_review.zip"
unzip -v "${N}_review.zip" | tail -3
