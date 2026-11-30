#!/bin/bash
# Mac (Apple Silicon, Metal) render job. Reads the newest render/mac/*.json changed by the triggering push:
#   {"name": "hotel_v1", "script": "film/hotel/hotel_stills.py", "frames": "1,2,3", "width": 1920, "spp": 96}
# Python + bpy 5.2.2 live in ~/avitor_bpyenv (created once with uv if missing); CC0 maps/models cached in
# ~/avitor_new_method_cache. Results: render/results/mac/<name>/ (PNGs, 1:1 crops, log).
set -euo pipefail
REPO="$(pwd)"
JOB=$(git diff --name-only HEAD~1 HEAD -- 'render/mac/*.json' | tail -1)
[ -n "$JOB" ] || { echo "no job file in this push"; exit 0; }
val() { /usr/bin/python3 -c "import json,sys;print(json.load(open('$JOB')).get('$1','$2'))"; }
NAME=$(val name job); SCRIPT=$(val script film/hotel/hotel_stills.py); FRAMES=$(val frames 1)
WIDTH=$(val width 1920); SPP=$(val spp 96)
echo "$NAME" > "$RUNNER_TEMP/job_name"
OUT="$REPO/render/results/mac/$NAME"; mkdir -p "$OUT"
exec > >(tee "$OUT/job.log") 2>&1                    # every line (including failures) is pushed back with the results
echo "job $JOB on $(hostname) $(sw_vers -productVersion 2>/dev/null) $(uname -m) · $(date)"
trap 'echo "FAILED at line $LINENO (exit $?)" | tee "$OUT/FAILED.txt"' ERR
PY="$HOME/avitor_bpyenv/bin/python"
if [ ! -x "$PY" ] || ! "$PY" -c "import bpy; assert bpy.app.version >= (5, 2, 0)" 2>/dev/null; then
  if ! command -v uv >/dev/null 2>&1 && [ ! -x "$HOME/.local/bin/uv" ]; then
    curl -LsSf https://astral.sh/uv/install.sh | sh
  fi
  UV=$(command -v uv || echo "$HOME/.local/bin/uv")
  rm -rf "$HOME/avitor_bpyenv"
  "$UV" venv --python 3.13 "$HOME/avitor_bpyenv"
  VIRTUAL_ENV="$HOME/avitor_bpyenv" "$UV" pip install bpy==5.2.2 numpy
fi
"$PY" -c "import PIL" 2>/dev/null || { UV=$(command -v uv || echo "$HOME/.local/bin/uv"); VIRTUAL_ENV="$HOME/avitor_bpyenv" "$UV" pip install pillow 2>/dev/null || "$PY" -m pip install -q pillow; }
export AVITOR_WORK_DIR="$HOME/avitor_new_method_cache"
"$PY" "$REPO/antigravity_method/lib/fetch_assets.py" > "$OUT/fetch.log" 2>&1 || { tail -20 "$OUT/fetch.log"; exit 1; }
cd /tmp
START=$(date +%s)
"$PY" "$REPO/$SCRIPT" --preview "$FRAMES" "$OUT" "$WIDTH" "$SPP" 2>&1 | tee "$OUT/render.log" | grep -E "BUILD|PREFLIGHT|  - |MEP CHECK|FAIL \[|PASS \[|ISSUE|Device|METAL|Error|Traceback|Time:" || true
END=$(date +%s)
echo "device: $(grep -m1 -oE 'METAL|CPU' "$OUT/render.log" || echo '?') · frames $FRAMES at ${WIDTH}px ${SPP} spp · $((END - START)) s" | tee "$OUT/summary.txt"
