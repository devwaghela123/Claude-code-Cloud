#!/usr/bin/env bash
# Film 01 v13: only the changed frames were re-rendered; splice them into the v12 render, add the v13 mix.
#   film01_v13_splice.sh <v12_silent.mp4> <patch_dir> <mix.wav> <out.mp4>
# v12 frames reused: 0-3577 (intro..together) and 4830-5708 (safe mode after its blend-in, the app scene).
set -euo pipefail
OLD=$1; P=$2; MIX=$3; OUT=$4
ffmpeg -v error -y -i "$OLD" -i "$P/r03578.mp4" -i "$P/r06237.mp4" -i "$MIX" -filter_complex "
 [0:v]trim=start_frame=0:end_frame=3578,setpts=PTS-STARTPTS[a];
 [1:v]setpts=PTS-STARTPTS[b];
 [0:v]trim=start_frame=4830:end_frame=5709,setpts=PTS-STARTPTS[c];
 [2:v]setpts=PTS-STARTPTS[d];
 [a][b][c][d]concat=n=4:v=1:a=0,fps=30,format=yuv420p[v]" \
 -map "[v]" -map 3:a -c:v libx264 -preset slow -crf 20 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
