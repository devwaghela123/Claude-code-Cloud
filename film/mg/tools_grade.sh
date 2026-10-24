#!/bin/sh
# Final post-processing for the keynote: 1080p60 master with a clean "tech" grade and mastered audio.
#   sh tools_grade.sh <in.mp4> <master.mp4> <share.mp4>
# Grade: lanczos upscale; soft highlight glow (bright areas blurred at half res, screen-blended at 22%);
# contrast + gentle S-curve (clean deep blacks, crisp highlights); cool cyan-blue shadows, neutral-warm highlights so
# white type stays white; +vibrance; light luma sharpening; fine temporal dither so the navy gradients never band.
# Audio: -14 LUFS integrated, -1 dBTP (streaming standard). Share copy: ~3.6 Mbps so it stays under 100 MB.
set -e
G="[0:v]scale=1920:1080:flags=lanczos,format=gbrp,split[base][hl];[hl]scale=960:540,curves=all='0/0 0.62/0 1/1',gblur=sigma=11,scale=1920:1080[glow];[base][glow]blend=all_mode=screen:all_opacity=0.22,eq=contrast=1.09:brightness=0.004,curves=m='0/0 0.05/0.03 0.25/0.225 0.5/0.505 0.78/0.81 0.95/0.97 1/1',colorbalance=rs=-0.04:gs=-0.005:bs=0.048:rm=-0.01:bm=0.018:rh=0.012:gh=0.006:bh=-0.01,vibrance=intensity=0.22,unsharp=5:5:0.5:5:5:0.0,format=yuv420p,noise=c0s=2:c0f=t[v]"
ffmpeg -v error -stats -y -i "$1" -filter_complex "$G" -map "[v]" -map 0:a -c:v libx264 -preset medium -crf 17 -profile:v high -pix_fmt yuv420p -r 60 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart -af "loudnorm=I=-14:TP=-1.0:LRA=11" -ar 48000 -c:a aac -b:a 256k "$2"
ffmpeg -v error -stats -y -i "$2" -c:v libx264 -preset fast -b:v 3.6M -maxrate 5M -bufsize 10M -pix_fmt yuv420p \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a copy -movflags +faststart "$3"
