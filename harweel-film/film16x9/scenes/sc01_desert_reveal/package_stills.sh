#!/bin/bash
# Package the Scene 01 approval stills: rename, add captioned copies (same drawtext settings as encode_sc01.sh, at the
# caption's full opacity), a Scene 01 -> Scene 02 connection board (Frame D beside Frame E), SHA-256 list, stored
# (uncompressed) ZIP.
# usage: [REV=rev3b] package_stills.sh RENDER_DIR OUT_DIR FRAME_A FRAME_B FRAME_C FRAME_D E_PNG
set -e
R=$1; O=$2; A=$3; B=$4; C=$5; D=$6; EP=$7
REV=${REV:-rev3}
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
T1="Illustrative visualisation · not the actual Rabab Harweel facility layout"
T2="Illustrative cross-section · not to scale"
N="HARWEEL_Sc01_${REV}"
p() { printf "%s/f_%04d.png" "$R" "$1"; }
FA="${N}_FrameA_facility_f$(printf %04d $A).png"
FB="${N}_FrameB_valve_f$(printf %04d $B).png"
FC="${N}_FrameC_crosssection_f$(printf %04d $C).png"
FD="${N}_FrameD_final_f$(printf %04d $D).png"
FE="${N}_FrameE_Sc02opening_PROPOSAL.png"
cp "$(p $A)" "$O/$FA"; cp "$(p $B)" "$O/$FB"; cp "$(p $C)" "$O/$FC"; cp "$(p $D)" "$O/$FD"; cp "$EP" "$O/$FE"
cap() { ffmpeg -y -loglevel error -i "$O/$1" -vf "drawtext=$CAP:text='$2'" -frames:v 1 "$O/${1%.png}_captioned.png"; }
cap "$FA" "$T1"; cap "$FB" "$T1"; cap "$FC" "$T2"; cap "$FD" "$T2"
# connection board: the last frame of Scene 01 beside the proposed first frame of Scene 02 (same camera)
L="fontfile=$FONT:fontcolor=white"
ffmpeg -y -loglevel error -i "$O/$FD" -i "$O/$FE" -filter_complex "\
[0]scale=944:531[a];[1]scale=944:531[b];\
color=c=0x14161c:s=1920x1080:d=1[bg];\
[bg][a]overlay=x=16:y=220[t];[t][b]overlay=x=960:y=220,\
drawtext=$L:fontsize=34:x=16:y=96:text='Scene 01 → Scene 02 · connection (same camera, continuous action)',\
drawtext=$L@0.75:fontsize=22:x=16:y=150:text='Left\: last frame of Scene 01 (frame 288, 0\:12). Right\: proposed first frame of Scene 02 — rendered from the same Blender scene and camera.',\
drawtext=$L:fontsize=26:x=16:y=772:text='Scene 01 · end (f288)',\
drawtext=$L:fontsize=26:x=960:y=772:text='Scene 02 · opening (PROPOSAL)',\
drawtext=$L@0.75:fontsize=21:x=16:y=820:text='The section is open, the glowing line runs along the lip,',\
drawtext=$L@0.75:fontsize=21:x=16:y=852:text='sand pours, dust hangs in the light, a pulse of light',\
drawtext=$L@0.75:fontsize=21:x=16:y=884:text='travels along the line into the distance.',\
drawtext=$L@0.75:fontsize=21:x=960:y=820:text='The pulse travels on. Where it has passed, year markers',\
drawtext=$L@0.75:fontsize=21:x=960:y=852:text='rise from the line (years from the production fact list;',\
drawtext=$L@0.75:fontsize=21:x=960:y=884:text='spacing not to scale). 1997 ignites first and the camera',\
drawtext=$L@0.75:fontsize=21:x=960:y=916:text='follows the line towards it.',\
drawtext=$L@0.55:fontsize=19:x=16:y=1020:text='Illustrative visualisation · not to scale · stills from the production Blender scene (sc01.blend)'" \
  -frames:v 1 "$O/${N}_Sc01-to-Sc02_connection_board.png"
cd "$O"
rm -f SHA256SUMS.txt "${N}_stills.zip"
python3 - <<'EOF'
from PIL import Image
import glob
for f in sorted(glob.glob("*.png")):
    im = Image.open(f)
    assert im.size == (1920, 1080), (f, im.size)
    print(f, im.size, im.mode)
EOF
sha256sum *.png > SHA256SUMS.txt
zip -0 -q "${N}_stills.zip" *.png SHA256SUMS.txt
sha256sum "${N}_stills.zip"
unzip -v "${N}_stills.zip" | tail -3
