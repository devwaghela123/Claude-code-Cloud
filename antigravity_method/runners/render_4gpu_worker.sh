#!/usr/bin/env bash
# Production multi-GPU Cycles render worker for Vast.ai / RunPod (4x RTX 4090 or 4x RTX 5090).
# Key design principles:
#   1. Spawns 1 independent Blender process per GPU (CUDA_VISIBLE_DEVICES=i) with interleaved frame stride (-j N)
#      for ~96% linear multi-GPU scaling (far faster than giving 4 GPUs to 1 Blender process).
#   2. Mandatory EXIT trap destroys the rented cloud pod automatically on finish OR crash (zero idle billing!).
#   3. Verifies NVIDIA driver >= 575 automatically if RTX 5090 (Blackwell) is detected.
#   4. Uses -nooverwrite frame checkpointing + optional rclone sync to Cloudflare R2 / S3.
#
# Usage:
#   BLENDER_BIN=/opt/blender/blender \
#   BLEND_FILE=/workspace/scene.blend \
#   OUT_DIR=/workspace/out/shot01 \
#   START_FRAME=1 END_FRAME=1800 \
#   RCLONE_REMOTE=r2:avitor-renders/shot01 \
#   AUTO_DESTROY=1 \
#   bash antigravity_method/runners/render_4gpu_worker.sh

set -euo pipefail

BLENDER_BIN="${BLENDER_BIN:-blender}"
BLEND_FILE="${BLEND_FILE:?Set BLEND_FILE=/path/to/scene.blend}"
OUT_DIR="${OUT_DIR:-/workspace/out}"
START_FRAME="${START_FRAME:-1}"
END_FRAME="${END_FRAME:-300}"
MAX_RUNTIME="${MAX_RUNTIME:-90m}"
RCLONE_REMOTE="${RCLONE_REMOTE:-}"
AUTO_DESTROY="${AUTO_DESTROY:-0}"

mkdir -p "$OUT_DIR"

cleanup() {
    local rc=$?
    echo "[worker] Exiting with code $rc..."
    if [[ -n "$RCLONE_REMOTE" ]] && command -v rclone >/dev/null 2>&1; then
        echo "[worker] Final sync to $RCLONE_REMOTE..."
        rclone copy "$OUT_DIR" "$RCLONE_REMOTE" --transfers 16 --checkers 16 || true
    fi
    if [[ "$AUTO_DESTROY" == "1" ]]; then
        if [[ -n "${VAST_CONTAINERLABEL:-}" ]] && command -v vastai >/dev/null 2>&1; then
            local id="${VAST_CONTAINERLABEL#C.}"
            echo "[worker] Destroying Vast.ai instance $id..."
            vastai destroy instance "$id" || true
        elif [[ -n "${RUNPOD_POD_ID:-}" ]] && command -v runpodctl >/dev/null 2>&1; then
            echo "[worker] Removing RunPod pod $RUNPOD_POD_ID..."
            runpodctl remove pod "$RUNPOD_POD_ID" || true
        fi
    fi
}
trap cleanup EXIT

# Detect GPU count & verify Blackwell driver version if RTX 5090 is present
NUM_GPUS=$(nvidia-smi --query-gpu=name --format=csv,noheader | wc -l)
GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -n1)
DRV_VER=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -n1 | cut -d. -f1)
echo "[worker] Detected $NUM_GPUS x $GPU_NAME (driver $DRV_VER)"

if [[ "$GPU_NAME" == *"5090"* ]] && (( DRV_VER < 575 )); then
    echo "[worker] ERROR: RTX 5090 requires NVIDIA driver >= 575 for Blender Cycles OptiX (found $DRV_VER)."
    exit 1
fi

# Launch 1 independent Blender process per GPU (interleaved frames: start+i, step=NUM_GPUS)
PIDS=()
for (( i=0; i<NUM_GPUS; i++ )); do
    SF=$(( START_FRAME + i ))
    if (( SF > END_FRAME )); then continue; fi
    echo "[worker] Launching GPU $i: frames $SF..$END_FRAME step $NUM_GPUS"
    CUDA_VISIBLE_DEVICES="$i" timeout "$MAX_RUNTIME" \
        "$BLENDER_BIN" -b "$BLEND_FILE" \
        --python-expr "import bpy; r=bpy.context.scene.render; r.use_overwrite=False; r.use_placeholder=True" \
        -o "$OUT_DIR/frame_######.png" \
        -s "$SF" -e "$END_FRAME" -j "$NUM_GPUS" -a \
        -- --cycles-device OPTIX \
        > "$OUT_DIR/gpu_${i}.log" 2>&1 &
    PIDS+=($!)
done

# Wait for all GPU workers
FAIL=0
for pid in "${PIDS[@]}"; do
    if ! wait "$pid"; then
        FAIL=1
    fi
done

echo "[worker] All GPU workers finished (fail=$FAIL). Frames rendered: $(ls -1 "$OUT_DIR"/frame_*.png 2>/dev/null | wc -l)"
exit "$FAIL"
