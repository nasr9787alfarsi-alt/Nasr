#!/bin/bash
# Package the rev3 approval stills: rename, add captioned copies (same drawtext settings as encode_sc01.sh, at the
# caption's full opacity), SHA-256 list, stored (uncompressed) ZIP.
# usage: package_stills.sh RENDER_DIR OUT_DIR FRAME_A FRAME_B FRAME_C FRAME_D E_PNG
set -e
R=$1; O=$2; A=$3; B=$4; C=$5; D=$6; EP=$7
mkdir -p "$O"
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1:alpha=0.85"
T1="Illustrative visualisation · not the actual Rabab Harweel facility layout"
T2="Illustrative cross-section · not to scale"
p() { printf "%s/f_%04d.png" "$R" "$1"; }
cp "$(p $A)" "$O/HARWEEL_Sc01_rev3_FrameA_facility_f$(printf %04d $A).png"
cp "$(p $B)" "$O/HARWEEL_Sc01_rev3_FrameB_valve_f$(printf %04d $B).png"
cp "$(p $C)" "$O/HARWEEL_Sc01_rev3_FrameC_crosssection_f$(printf %04d $C).png"
cp "$(p $D)" "$O/HARWEEL_Sc01_rev3_FrameD_final_f$(printf %04d $D).png"
cp "$EP" "$O/HARWEEL_Sc01_rev3_FrameE_Sc02bridge_PROPOSAL.png"
cap() { ffmpeg -y -loglevel error -i "$1" -vf "drawtext=$CAP:text='$2'" -frames:v 1 "${1%.png}_captioned.png"; }
cap "$O/HARWEEL_Sc01_rev3_FrameA_facility_f$(printf %04d $A).png" "$T1"
cap "$O/HARWEEL_Sc01_rev3_FrameB_valve_f$(printf %04d $B).png" "$T1"
cap "$O/HARWEEL_Sc01_rev3_FrameC_crosssection_f$(printf %04d $C).png" "$T2"
cap "$O/HARWEEL_Sc01_rev3_FrameD_final_f$(printf %04d $D).png" "$T2"
cd "$O"
rm -f SHA256SUMS.txt HARWEEL_Sc01_rev3_stills.zip
python3 - <<'EOF'
from PIL import Image
import glob
for f in sorted(glob.glob("*.png")):
    im = Image.open(f)
    assert im.size == (1920, 1080), (f, im.size)
    print(f, im.size, im.mode)
EOF
sha256sum *.png > SHA256SUMS.txt
zip -0 -q HARWEEL_Sc01_rev3_stills.zip *.png SHA256SUMS.txt
sha256sum HARWEEL_Sc01_rev3_stills.zip
unzip -v HARWEEL_Sc01_rev3_stills.zip | tail -3
