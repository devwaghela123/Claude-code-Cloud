# 03 — Gaming-GPU Cloud Blueprint (**PROPOSAL / UNVERIFIED ESTIMATES — NOT A RULE**)

> **Status (2026-11-26):** Per `docs/reviews/2026-11-26_analysis_of_antigravity.md` §3 and Dev's no-auto-billing rule, **Modal remains the ONLY approved cloud provider** (ask Dev above US\$2.50/job). All GPU rates and benchmark scores below are **unverified marketplace estimates** — confirm live vendor pricing and get Dev's explicit approval before using any new cloud vendor or billing method. Frame rate (`24 / 30 / native 60 / RIFE`) also remains an Open Decision for Dev in `docs/method/README.md`.

---

## 1. Illustrative Benchmark & Cost Estimates (Unverified — Live Quote Required)

| GPU | VRAM | Blender 5.2 OptiX Score | Typical Cloud Rate | Speed vs. L40S | Cost / Frame vs. Modal L40S |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Modal `L40S`** | 48 GB | ~7,850 | ~\$1.95 / hr | `1.0×` | `1.0×` (baseline) |
| **RTX 4090** (Vast.ai / RunPod) | 24 GB | ~11,550 | \$0.38–\$0.52 / hr *(spot \$0.26)* | **`1.47×`** | **~`6.0×` cheaper** |
| **RTX 5090** (Vast.ai / RunPod) | 32 GB | ~16,100 | \$0.49–\$0.78 / hr *(spot \$0.33)* | **`2.05×`** | **~`6.0–7.5×` cheaper** |

### Full Film Cost Estimate — **3:20 (200 seconds) @ 1080p**, New Method (`48–64 spp`, adaptive `0.015`)
*(Baseline anchored to `docs/TECHNICALS.md` measured rate `\$0.00042 / frame` @ `720p, 16 spp` on `6× L40S`, adjusted for `1080p (2.25× px)`, `48–64 spp`, Light Portals, and volumes on ~15% of shots.)*

| Pipeline Option | Rendered Frames | Modal `6× L40S` | Vast.ai / RunPod (`RTX 4090 / 5090` on-demand) | Wall Time on `4× RTX 5090` |
| :--- | :---: | :---: | :---: | :---: |
| **30 fps → 60 fps** *(GPU RIFE v4.x)* | 6,000 | ~\$14.50 – \$17.50 | **~\$2.40 – \$3.20** | ~25 – 30 min |
| **Native 60 fps** *(zero interpolation!)* | 12,000 | ~\$28.50 – \$34.00 | **~\$4.80 – \$6.40** | ~45 – 60 min |
| **Native 60 fps + 25% real-world overhead** *(boot, sync, proofs)* | 12,000 | ~\$35 – \$42 | **~\$6.50 – \$8.50 TOTAL** | ~60 – 70 min |

---

## 2. The 7 Hidden Traps (And Exact Countermeasures)

1. **Never deliver 45 fps — deliver `60 fps` (or `30 → 60` via RIFE):**
   - Phones, laptops, and TVs run at 60 Hz / 120 Hz. `45 fps` causes uneven `3:2` frame judder. At `\$6.50–\$8.50` for native 60 fps on 4090/5090, either render **native 60 fps** directly or render **30 fps + GPU RIFE v4.x** (clean integer 2× doubling, ~\$0.05 on the same GPU). Drop FFmpeg `minterpolate` completely.
2. **Idle-Pod Runaway Billing (vs. Modal Serverless):**
   - Vast.ai/RunPod instances keep billing if a render crashes at 3 AM.
   - **Fix:** Always run inside [`runners/render_4gpu_worker.sh`](runners/render_4gpu_worker.sh), which binds an `EXIT` trap calling `vastai destroy instance` / `runpodctl remove pod` plus a hard `timeout` kill switch.
3. **Multi-GPU Cycles Scaling Trap:**
   - Assigning 4 or 8 GPUs to a *single* Blender process wastes 40–60% of GPU power on CPU scene sync & OIDN bottlenecks.
   - **Fix:** Rent one `4× RTX 4090` or `4× RTX 5090` node and spawn **4 independent Blender processes** (`CUDA_VISIBLE_DEVICES=0..3`), each rendering a disjoint interleaved frame slice (`-j 4`) with `persistent_data=True`. Scales ~96% linearly while sharing one fast NVMe copy of your repo & textures.
4. **RTX 5090 (Blackwell) Driver + Blender Lock:**
   - RTX 5090 OptiX **requires Blender 4.4+ (your repo targets 5.2.2) AND NVIDIA driver `>= 575`**.
   - **Fix:** Filter Vast.ai/RunPod offers strictly by `driver >= 575` (or use `RTX 4090` which works cleanly on driver `>= 535`).
5. **VRAM Cap (`24 GB` 4090 / `32 GB` 5090):**
   - Our heaviest demo scene (Living Room + 2K PNG maps + trees/furniture) peaked at **`3.3 GB`**. A full bungalow stays around **`8–12 GB`**, well inside 24 GB / 32 GB — provided you keep textures at 2K PNG (no 8K EXRs) and instance repeated geometry (slats, trees, tiles).
   - **GPU Shader Note:** On OptiX GPU, drop `ShaderNodeAmbientOcclusion` (`ao_dark=0.0`) — 5-bounce GI already traces real contact crevices and skipping AO cuts GPU frame time by ~30%.
6. **Slow Host Bandwidth & Frame Storage:**
   - Never pick an unverified \$0.25/hr home host with 40 Mbps upload.
   - **Fix:** Filter by `verified=true`, `reliability>=0.98`, `inet_down>=500`, `inet_up>=300`. Stream finished frames or 30-second lossless ProRes/CRF-14 MP4 chunks to **Cloudflare R2** or **Backblaze B2** (\$0 egress) — never commit raw PNG sequences to Git.
7. **Preemption & Resumability:**
   - Always enable Blender `-nooverwrite` (and sync completed frames to R2 every ~30 frames) so any crash or interruption resumes from the exact next frame with zero wasted spend. On a 1-hour job, paying ~\$0.15/hr extra for **on-demand** beats spot preemption friction.

---

## 3. Recommended Vast.ai Search Filter

```bash
# Verified 4x RTX 5090 (or substitute gpu_name=RTX_4090) with fast network & Blackwell-ready driver:
vastai search offers 'num_gpus=4 gpu_name=RTX_5090 verified=True reliability>0.98 inet_down>500 inet_up>300 driver_version>=575 disk_space>=60' -o 'dph+'
```
