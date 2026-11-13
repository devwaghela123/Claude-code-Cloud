#!/usr/bin/env bash
# Fetch the film fonts from Fontshare (ITF Free Font License: video + broadcast allowed; do not redistribute; never commit the files).
# Apple SF Pro + New York (internal films only, Dev 13 Nov): devimages-cdn.apple.com/design/resources/download/{SF-Pro,NY}.dmg; unpack with 7z: dmg > pkg > Payload > cpio.
set -euo pipefail; D=${1:-$HOME/.fonts_avitor}; mkdir -p "$D"
for f in clash-grotesk general-sans satoshi gambetta boska cabinet-grotesk; do
  curl -sSfL "https://api.fontshare.com/v2/fonts/download/$f" -o "$D/$f.zip" && unzip -qo "$D/$f.zip" -d "$D/$f" && rm "$D/$f.zip"; done; echo "$D"
