#!/bin/bash
# Encode Scene 01 frames + mix to the review MP4:
#   H.264 High, 1920x1080 (16:9, square pixels), 24 fps constant, yuv420p, BT.709; AAC-LC 48 kHz stereo 320 kb/s.
# Adds the on-screen accuracy captions (Inter Medium, lower left):
#   4.3-8.8 s   "Illustrative visualisation · not the actual Rabab Harweel facility layout"
#   10.0-12 s   "Illustrative cross-section · not to scale" (the cut is at f236 = 9.8 s)
# The frames are NOT scaled: the script refuses to run unless they are 1920x1080 renders.
# Usage: encode_sc01.sh FRAMES_DIR AUDIO.wav OUT.mp4
set -e
F=$1; A=$2; O=$3
FONT=/usr/share/fonts/opentype/inter/Inter-Medium.otf
SIZE=$(python3 -c "from PIL import Image; print('%dx%d' % Image.open('$F/f_0001.png').size)")
[ "$SIZE" = "1920x1080" ] || { echo "frames are $SIZE, expected 1920x1080 (re-render at 100%)"; exit 1; }
N=$(ls "$F"/f_*.png | wc -l)
[ "$N" = "288" ] || { echo "expected 288 frames, found $N"; exit 1; }
fade() { echo "if(lt(t,$1),0,if(lt(t,$1+0.4),(t-$1)/0.4,if(lt(t,$2-0.4),1,if(lt(t,$2),($2-t)/0.4,0))))*0.85"; }
CAP="fontfile=$FONT:fontsize=25:fontcolor=white:x=64:y=h-78:shadowcolor=black@0.45:shadowx=1:shadowy=1"
ffmpeg -y -loglevel error -framerate 24 -start_number 1 -i "$F/f_%04d.png" -i "$A" \
  -vf "fade=t=in:st=0:d=0.5,drawtext=$CAP:text='Illustrative visualisation · not the actual Rabab Harweel facility layout':alpha='$(fade 4.3 8.8)',drawtext=$CAP:text='Illustrative cross-section · not to scale':alpha='$(fade 10.0 12.4)',format=yuv420p,setsar=1" \
  -r 24 -c:v libx264 -preset slow -crf 16 -profile:v high -tune film \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_name,profile,width,height,sample_aspect_ratio,display_aspect_ratio,r_frame_rate,nb_frames,sample_rate,channels \
  -show_entries format=duration,size -of compact "$O"
sha256sum "$O"
