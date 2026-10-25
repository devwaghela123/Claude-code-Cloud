#!/bin/sh
# Machine film, final assembly at 720p30: light grade on the 3D render, then the label layer on top (so type stays
# crisp white), then the sound (mastered to -16 LUFS, -1 dBTP).
#   sh finish.sh <3d.mp4> <overlay.mov (1920x1080 alpha)> <sound.wav> <out.mp4>
set -e
ffmpeg -v error -y -i "$1" -i "$2" -i "$3" -filter_complex \
"[0:v]eq=contrast=1.06:saturation=1.04,curves=m='0/0 0.06/0.045 0.5/0.505 0.94/0.96 1/1',colorbalance=rs=-0.02:bs=0.03:rh=0.01:bh=-0.005,unsharp=5:5:0.35:5:5:0.0,format=yuv444p[g];\
[1:v]scale=1280:720:flags=lanczos,format=yuva444p[o];[g][o]overlay=format=auto:shortest=1,format=yuv420p,noise=c0s=2:c0f=t[v];\
[2:a]loudnorm=I=-16:TP=-2:LRA=11,aresample=192000,alimiter=limit=0.6:attack=0.5:release=40:level=false,aresample=48000[a]" \
-map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -r 30 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
-c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest "$4"
