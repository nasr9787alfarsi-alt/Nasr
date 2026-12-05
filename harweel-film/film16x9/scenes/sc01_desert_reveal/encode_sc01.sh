#!/bin/bash
# Encode Scene 01 frames + mix to MP4 (H.264 High, 1920x1080, 24 fps, yuv420p, BT.709; AAC-LC 48 kHz stereo 320 kb/s).
# Usage: encode_sc01.sh FRAMES_DIR AUDIO.wav OUT.mp4
set -e
F=$1; A=$2; O=$3
ffmpeg -y -loglevel error -framerate 24 -start_number 1 -i "$F/f_%04d.png" -i "$A" \
  -vf "scale=1920:1080:flags=lanczos,fade=t=in:st=0:d=0.5,fade=t=out:st=11.6:d=0.4,format=yuv420p" \
  -c:v libx264 -preset slow -crf 16 -profile:v high -tune film \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -shortest -movflags +faststart "$O"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels -show_entries format=duration -of compact "$O"
