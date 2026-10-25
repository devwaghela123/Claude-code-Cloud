#!/bin/sh
# Machine film, final assembly at 720p30: the tag layer over the 3D render (no grade pass: kept quick), then the sound
# (mastered to -16 LUFS integrated, peaks limited).
#   sh finish.sh <3d.mp4> <overlay.mov (1920x1080 alpha)> <sound.wav> <out.mp4>
set -e
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex \
"[1:v]scale=1280:720:flags=lanczos,format=yuva444p[o];[0:v][o]overlay=format=auto:shortest=1,format=yuv420p[v];\
[2:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.6:attack=0.5:release=40:level=false,aresample=48000[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
-c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$4"
