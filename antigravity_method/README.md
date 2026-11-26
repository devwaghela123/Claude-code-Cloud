# Antigravity New Method — AVITOR Cycles Rendering Pack

This folder is a **completely separate, self-contained package** documenting the visual audit, new rendering methodology, proposed regulations, reusable Cycles library, proof-of-concept scenes, standalone renders, comparison boards, and gaming-GPU cloud blueprint created on **2026-11-26**.

**Zero existing repo files, rules, assets, or scenes were modified or deleted.**

---

## Folder Map

| Path | What It Contains |
| :--- | :--- |
| [`01_METHODOLOGY.md`](01_METHODOLOGY.md) | Complete visual, material, lighting, physical air/water flow, compositor, and lookdev methodology |
| [`02_REGULATIONS_AND_MAPPING.md`](02_REGULATIONS_AND_MAPPING.md) | Proposed enforceable rules + 1:1 mapping against your existing `CLAUDE.md`, `QUALITY_STANDARD.md`, `TECHNICALS.md`, and `INSPECTION.md` |
| [`03_GPU_CLOUD_BLUEPRINT.md`](03_GPU_CLOUD_BLUEPRINT.md) | Consultant guide & cost math for **3:20 @ 1080p60** on **Vast.ai / RunPod RTX 4090 & RTX 5090** GPUs (~6× cheaper than Modal L40S) |
| [`../docs/reviews/2026-11-26_method_review.md`](../docs/reviews/2026-11-26_method_review.md) | Full 15-flaw evidence-backed audit of Keynote v2 & Enrich v4 |
| [`lib/new_method.py`](lib/new_method.py) | Reusable Cycles library: calibrated 2K PBR builder, shadow-transparent glass, IES downlights, Light Portals, linear HDR compositor, clean Poly Haven loader, automated `audit_frame()` |
| [`lib/fetch_assets.py`](lib/fetch_assets.py) | Reproducible downloader for CC0 Poly Haven 2K PNG maps & `.blend` props + LM-63 `.ies` & gallery canvas generators |
| [`lib/make_boards.py`](lib/make_boards.py) | Generates side-by-side BEFORE vs. AFTER boards with quantitative luma / clipping / colourfulness metrics |
| [`scenes/render_living.py`](scenes/render_living.py) | Shot 1: Mumbai Living Room + repo `cassette_4way` + physical Coandă cool-air mist & motes |
| [`scenes/render_court.py`](scenes/render_court.py) | Shot 2: 1:1 repo `STD_avitor__5tr_closed` + `hw_tank` 500 L + `film/lib/mep.py` (`0 problems`) + directional pipe flow waves |
| [`scenes/render_bathroom.py`](scenes/render_bathroom.py) | Shot 3: Enclosed Master Bathroom + refractive `IOR 1.333` hot rain shower + backlit rising steam |
| [`ies/`](ies/) | Real LM-63-1995 photometric IES profiles (`downlight_36deg.ies`, `downlight_55deg.ies`, `sconce_updown.ies`) |
| [`art/`](art/) | Minimalist textured gallery art canvases (`gallery_art_01.png`, `gallery_art_02.png`) |
| [`runners/render_4gpu_worker.sh`](runners/render_4gpu_worker.sh) | Multi-GPU worker script (1 Blender process per GPU, `-nooverwrite` checkpointing, Blackwell driver check, auto-destroy trap) |
| [`renders/standalone/`](renders/standalone/) | Clean `1280×720` New-Method renders (`living_final.png`, `court_final.png`, `bathroom_final.png`) |
| [`renders/comparisons/`](renders/comparisons/) | High-res side-by-side BEFORE vs. AFTER boards (`compare_01_*.jpg` – `compare_03_*.jpg`) |

---

## Quick Start (Reproduce Locally or on GPU)

```bash
# 1. Fetch CC0 Poly Haven 2K textures + props into /tmp/avitor_new_method_cache
python3 antigravity_method/lib/fetch_assets.py

# 2. Run fast 12-spp exposure & composition check (~20-30s on CPU, ~1s on GPU)
blender -b --python antigravity_method/scenes/render_living.py -- --mode check

# 3. Render final 1280x720 still (or set AVITOR_RENDER_OUT=/path/to/out)
blender -b --python antigravity_method/scenes/render_living.py -- --mode final
blender -b --python antigravity_method/scenes/render_court.py -- --mode final
blender -b --python antigravity_method/scenes/render_bathroom.py -- --mode final
```
