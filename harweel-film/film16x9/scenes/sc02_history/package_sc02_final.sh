#!/bin/bash
# Package the Scene 02 FINAL POLISH (the director's "Director's Decision — Scene 02 Revision 3B / Conditional Final
# Approval": three small refinements, then the master render):
#   1. 2004 first oil: 1920x1080 stills (the lit front runs along the base, the base full, the level rising in the
#      figures, the hero), a first-oil frame strip and a preview (real speed, then half speed);
#   2. the wide timeline at f710 (1920x1080, plain and captioned), a Revision 3B / final comparison and a preview;
#   3. the Scene 03 opening-frame continuity PROPOSAL: the last Scene 02 frame, the proposed Scene 03 frame 1 (the
#      next frame of the same move) and frame 48 (the move at rest), a hand-off sheet and the hand-off numbers (JSON);
#   4. the updated 22 s animatic, the descent preview and strip, the report, a contact sheet, ffprobe reports,
#      SHA-256 list, stored ZIP.
# usage: package_sc02_final.sh STILLS_DIR ANIMATIC.mp4 ANIM_FRAMES_DIR TEMP_MIX.wav REPORT.md OUT_DIR REV3B_STILLS_DIR SC03_DIR
set -e
F=$1; M=$2; AF=$3; WAV=$4; REP=$5; O=$6; OLD=$7; S3=$8
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
FONTB=/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
TAG="fontfile=$FONTB:fontsize=26:fontcolor=white@0.92:x=48:y=40:shadowcolor=black@0.5:shadowx=1:shadowy=1"
N="HARWEEL_Sc02_FINAL"
T2="Illustrative · field shapes and positions not to scale"
T3="Illustrative · not to scale"
still() {   # src name caption
  cp "$F/$1" "$O/$2.png"
  [ -n "$3" ] && ffmpeg -y -loglevel error -i "$O/$2.png" -vf "drawtext=$CAP:text='$3'" -frames:v 1 "$O/${2}_captioned.png"
  return 0
}
still f_0618.png "${N}_2004firstoil_A_lit_front_runs_f0618" "$T2"
still f_0625.png "${N}_2004firstoil_B_oil_runs_along_base_f0625" "$T2"
still f_0640.png "${N}_2004firstoil_C_base_full_f0640" "$T2"
still f_0648.png "${N}_2004firstoil_D_level_rises_in_figures_f0648" "$T2"
still f_0660.png "${N}_2004firstoil_hero_f0660" "$T2"
still f_0710.png "${N}_wide_allyears_f0710" "$T2"
still f_0768.png "${N}_final_sc02_frame_f0768" "$T3"
for n in 001 048; do
  cp "$S3/sc03_f$n.png" "$O/${N}_PROPOSED_sc03_opening_f$n.png"
  ffmpeg -y -loglevel error -i "$O/${N}_PROPOSED_sc03_opening_f$n.png" \
    -vf "drawtext=$TAG:text='PROPOSAL ONLY · Scene 03 frame $n (test render · not production)',drawtext=$CAP:text='$T3'" \
    -frames:v 1 "$O/${N}_PROPOSED_sc03_opening_f${n}_labelled.png"
done
cp "$S3/sc03_handoff_spec.json" "$O/${N}_sc03_handoff_spec.json"
cp "$M" "$O/${N}_animatic_lowres.mp4"
cp "$REP" "$O/SC02_FINAL_POLISH.md"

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
python3 - "$AF" "$O" "$N" "$FONT" "$FONTB" "$OLD" "$F" "$S3" <<'EOF'
import sys
from PIL import Image, ImageDraw, ImageFont
af, o, N, fr, fb, old, new, s3 = sys.argv[1:9]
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
d.multiline_text((30, 74), "The oil comes down the glass pipe and into the inlet (f598–613), its lit front runs along the floor of the base "
       "(f616–625), the oil collects until the base is full (f631–640),\nthen rises into the figures behind a thin bright line (f650–660). "
       "The glass stays clear and 2004 stays readable. Animatic frames (640×360); motion is judged in the MP4.", font=F2, fill=(200, 200, 205), spacing=8)
x0, y0, gx, gy = 30, 150, 18, 40
for i, f in enumerate(frames):
    r, c = divmod(i, 5)
    x, y = x0 + c * (tw + gx), y0 + r * (th + gy)
    im = Image.open(f"{af}/f_{f:04d}.png").convert("RGB").resize((tw, th), Image.LANCZOS)
    cv.paste(im, (x, y))
    d.text((x, y + th + 6), f"f{f}  ·  0:{(f - 1) / 24.0:04.1f}", font=F3, fill=(230, 230, 235))
d.text((30, H - 40), "Illustrative · field shapes and positions not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_2004firstoil_strip.png")
import json
spec = json.load(open(f"{s3}/sc03_handoff_spec.json"))
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 → Scene 03 hand-off · continuity PROPOSAL (not production)", font=F1, fill=(255, 255, 255))
d.multiline_text((30, 74), "Scene 03 frame 1 is the next frame of Scene 02's last move: the camera keeps sinking along the cliff at the speed of the cut "
       f"({spec['speed_m_per_frame']:.2f} m per frame), with the same heading,\npitch, 28 mm lens, focus, light and dust, then eases to rest over "
       f"2 s ({spec['frames']['sc03_f048']['travelled_from_cut_m']:.1f} m). The cut is invisible: there is no change of angle, lens, light or colour.",
       font=F2, fill=(200, 200, 205), spacing=8)
for i, (fn, lab) in enumerate(((f"{o}/{N}_final_sc02_frame_f0768.png", "Scene 02 · last frame (f768)"),
                               (f"{o}/{N}_PROPOSED_sc03_opening_f001.png", "PROPOSAL · Scene 03 frame 1 (+1 frame of the same move)"),
                               (f"{o}/{N}_PROPOSED_sc03_opening_f048.png", "PROPOSAL · Scene 03 frame 48 (the move at rest)"))):
    im = Image.open(fn).convert("RGB").resize((608, 342), Image.LANCZOS)
    x = 30 + i * 628
    cv.paste(im, (x, 175)); d.text((x, 175 + 342 + 10), lab, font=F3, fill=(230, 230, 235))
rows = [("Camera position at the cut (m, world)", ", ".join(f"{v:.2f}" for v in spec["camera_position_world_m"])),
        ("View direction", f"heading {spec['view_heading_deg_from_+x']:.1f}° from +x · {spec['view_pitch_deg_below_horizon']:.1f}° below the horizon"),
        ("Motion at the cut", f"{spec['speed_m_per_frame']:.3f} m/frame along ({', '.join(f'{v:.3f}' for v in spec['motion_direction'])}) · sinking along the cliff"),
        ("Lens / focus / sensor", f"{spec['lens_mm']:.0f} mm · focus {spec['focus_distance_m']:.2f} m · {spec['sensor_width_mm']:.0f} mm sensor"),
        ("Picture", f"{spec['resolution'][0]}×{spec['resolution'][1]} · {spec['fps']} fps · {spec['view_transform']} ({spec['look']}) · shutter {spec['shutter']}"),
        ("Proposed Scene 03 opening move", spec["proposed_scene03_move"])]
y = 575
for k, v in rows:
    d.text((30, y), k, font=F2, fill=(150, 200, 255)); d.text((520, y), v, font=F2, fill=(230, 230, 235)); y += 34
strip = sorted(__import__("glob").glob(f"{s3}/strip/sc03_f*.png"))
lead = [f"{af}/f_{f:04d}.png" for f in (756, 762, 768)]
tw, th = 200, 113
d.text((30, 790), "Across the cut (animatic resolution): Scene 02 f756 · f762 · f768  |  proposed Scene 03 " +
       " · ".join("f" + p.split("_f")[-1][:3] for p in strip), font=F3, fill=(200, 200, 205))
for i, p in enumerate(lead + strip):
    im = Image.open(p).convert("RGB").resize((tw, th), Image.LANCZOS)
    x = 30 + i * (tw + 10) + (16 if i >= len(lead) else 0)
    cv.paste(im, (x, 822))
d.line((30 + len(lead) * (tw + 10) + 3, 815, 30 + len(lead) * (tw + 10) + 3, 822 + th + 6), fill=(255, 200, 80), width=3)
d.text((30, H - 40), "Illustrative · not to scale · rendered from sc02.blend (Scene 03 has not been built) · numbers: …_sc03_handoff_spec.json",
       font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_handoff_sc02_to_sc03.png")
# Revision 3B / final comparison (1920x1080 stills of both)
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Revision 3B → final polish (1920×1080 stills, same frames)", font=F1, fill=(255, 255, 255))
d.text((30, 74), "Left: Revision 3B. Right: final. Crops at 100 % or enlarged, as labelled.", font=F2, fill=(200, 200, 205))
pairs = [("f625 · the oil running along the base", "f_0625.png", (0, 600, 1920, 1000)),
         ("f640 · the base full", "f_0640.png", (0, 600, 1920, 1000)),
         ("f710 · 1997 in the wide view", "f_0710.png", (230, 640, 450, 790)),
         ("f710 · 2014 / 2019 / 2024", "f_0710.png", (1270, 120, 1770, 330))]
y = 116
hh = 195
for lab, fn, box in pairs:
    for j, src_dir in enumerate((old, new)):
        im = Image.open(f"{src_dir}/{fn}").convert("RGB").crop(box)
        k = min(hh / im.size[1], 915 / im.size[0])
        im = im.resize((int(im.size[0] * k), int(im.size[1] * k)), Image.LANCZOS)
        cv.paste(im, (30 + j * 945, y))
    d.text((30, y + hh + 2), f"{lab}  ({k:.1f}× of the 1920×1080 frame)", font=F3, fill=(230, 230, 235))
    y += hh + 26
cv = cv.crop((0, 0, W, H))
d.text((30, H - 40), "Illustrative · not to scale · rendered from sc02.blend", font=F3, fill=(150, 150, 158))
cv.save(f"{o}/{N}_compare_rev3b_vs_final.png")
frames = list(range(300, 761, 20))
shot = lambda f: "2A" if f <= 360 else "2B" if f <= 504 else "2C" if f <= 537 else "2D" if f <= 660 else "2E" if f <= 718 else "2F"
tw, th = 300, 169
cv = Image.new("RGB", (W, H), (20, 22, 28)); d = ImageDraw.Draw(cv)
d.text((30, 26), "Scene 02 · final-polish animatic, every 20 frames", font=F1, fill=(255, 255, 255))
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
sha256sum ./*.png ./*.mp4 ./*.txt ./*.md ./*.json | sed 's# \./# #' > SHA256SUMS.txt
zip -0 -q "${N}_review.zip" ./*.png ./*.mp4 ./*_ffprobe.txt ./*.json SC02_FINAL_POLISH.md SHA256SUMS.txt
sha256sum "${N}_review.zip"
unzip -v "${N}_review.zip" | tail -3
