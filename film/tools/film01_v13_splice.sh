#!/usr/bin/env bash
# Film 01 v13: only changed frames were re-rendered; splice them into the v12 render and add the v13 mix.
#   film01_v13_splice.sh <v12_silent.mp4> <patch_dir> <drive_patch_dir> <mix.wav> <out.mp4>
# v12 reused: 0-3577 (intro..together), 4830-5708 (safe mode after its blend-in, app). Patch r03578 covers 3578-5358,
# but its drive scene (4923-5358) is replaced by the re-render with Dev's Tesla Model 3 (r04923).
set -euo pipefail
OLD=$1; P=$2; P2=$3; MIX=$4; OUT=$5
ffmpeg -v error -y -i "$OLD" -i "$P/r03578.mp4" -i "$P2/r04923.mp4" -i "$P/r06237.mp4" -i "$MIX" -filter_complex "
 [0:v]trim=start_frame=0:end_frame=3578,setpts=PTS-STARTPTS[a];
 [1:v]trim=start_frame=0:end_frame=1345,setpts=PTS-STARTPTS[b];
 [2:v]setpts=PTS-STARTPTS[b2];
 [0:v]trim=start_frame=4830:end_frame=5709,setpts=PTS-STARTPTS[c];
 [3:v]setpts=PTS-STARTPTS[d];
 [a][b][b2][c][d]concat=n=5:v=1:a=0,fps=30,format=yuv420p[v]" \
 -map "[v]" -map 4:a -c:v libx264 -preset slow -crf 20 -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
