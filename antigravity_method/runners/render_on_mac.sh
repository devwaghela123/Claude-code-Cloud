#!/usr/bin/env bash
# 1-Command Apple Silicon (M1/M2/M3/M4 Metal GPU) Renderer for the AVITOR Keynote v2 New-Method Stills.
#
# Usage (from repo root):
#   bash antigravity_method/runners/render_on_mac.sh                # 5 new Keynote shots @ 1920x1080 (Metal GPU)
#   bash antigravity_method/runners/render_on_mac.sh --all          # All 8 shots (3 original + 5 new) @ 1080p
#   bash antigravity_method/runners/render_on_mac.sh --draft        # Quick 540p preview (~45s total on M1 Pro)
#   bash antigravity_method/runners/render_on_mac.sh studio_reveal cutaway  # Render specific shots only

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AM_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
REPO_DIR="$(cd "$AM_DIR/.." && pwd)"

# 1. Locate Blender automatically (macOS app bundle or PATH)
if [[ -n "${BLENDER_BIN:-}" ]]; then
  BLENDER="$BLENDER_BIN"
elif [[ -x "/Applications/Blender.app/Contents/MacOS/Blender" ]]; then
  BLENDER="/Applications/Blender.app/Contents/MacOS/Blender"
elif command -v blender >/dev/null 2>&1; then
  BLENDER="$(command -v blender)"
else
  echo "ERROR: Blender not found. Install Blender 4.2+ LTS from https://www.blender.org/download/"
  echo "       or set BLENDER_BIN=/path/to/Blender before running this script."
  exit 1
fi

MODE="1080p"
SHOTS=()
for arg in "$@"; do
  case "$arg" in
    --draft) MODE="draft" ;;
    --final) MODE="final" ;;
    --check) MODE="check" ;;
    --1080p) MODE="1080p" ;;
    --all)
      SHOTS=(living court bathroom studio_reveal bungalow_pool bedroom kitchen cutaway)
      ;;
    *)
      SHOTS+=("$arg")
      ;;
  esac
done

if [[ ${#SHOTS[@]} -eq 0 ]]; then
  SHOTS=(studio_reveal bungalow_pool bedroom kitchen cutaway)
fi

# 2. Persistent cache + clean output folder
if [[ "$(uname -s)" == "Darwin" ]]; then
  export AVITOR_WORK_DIR="${AVITOR_WORK_DIR:-$HOME/Library/Caches/avitor_new_method}"
else
  export AVITOR_WORK_DIR="${AVITOR_WORK_DIR:-/tmp/avitor_new_method_cache}"
fi
export AVITOR_RENDER_OUT="${AVITOR_RENDER_OUT:-$AM_DIR/renders/mac_${MODE}}"
mkdir -p "$AVITOR_WORK_DIR" "$AVITOR_RENDER_OUT"

echo "=================================================================="
echo " AVITOR Keynote v2 — New-Method Local GPU Render"
echo " Blender : $BLENDER"
echo " Mode    : $MODE (Apple Silicon Metal GPU auto-enabled)"
echo " Cache   : $AVITOR_WORK_DIR"
echo " Output  : $AVITOR_RENDER_OUT"
echo " Shots   : ${SHOTS[*]}"
echo "=================================================================="

# 3. Fetch CC0 2K textures & Poly Haven models once (pure Python stdlib, zero pip installs!)
echo "[1/2] Ensuring 2K CC0 PBR textures & Poly Haven models are cached..."
python3 "$AM_DIR/lib/fetch_assets.py"

# 4. Render requested shots cleanly with live timing & audit metrics
echo "[2/2] Rendering ${#SHOTS[@]} shots on Metal GPU..."
T_ALL=$(date +%s)
for s in "${SHOTS[@]}"; do
  SCRIPT="$AM_DIR/scenes/render_${s}.py"
  if [[ ! -f "$SCRIPT" ]]; then
    echo "ERROR: Unknown shot '$s' (expected $SCRIPT)"
    exit 1
  fi
  echo ""
  echo "--- Rendering: $s ($MODE) ---"
  T0=$(date +%s)
  "$BLENDER" -b --python-exit-code 1 --python "$SCRIPT" -- --mode "$MODE" \
    | grep -E "\[new_method\]|MEP CHECK|AUDIT \[|RENDERED:|Error|Traceback" || true
  T1=$(date +%s)
  echo "Done: $s in $((T1 - T0))s -> $AVITOR_RENDER_OUT/${s}_${MODE}.png"
done

T_END=$(date +%s)
echo ""
echo "=================================================================="
echo " ALL ${#SHOTS[@]} SHOTS COMPLETE in $((T_END - T_ALL))s!"
echo " Saved to: $AVITOR_RENDER_OUT"
echo "=================================================================="

# Open Finder directly to the rendered stills on macOS
if [[ "$(uname -s)" == "Darwin" ]]; then
  open "$AVITOR_RENDER_OUT" || true
fi
