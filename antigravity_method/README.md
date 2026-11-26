# Antigravity New Method — Original Showcase Pack (Merged into Canonical Repo Standard on 2026-11-26)

> **Canonical standard lives in [`docs/method/README.md`](../docs/method/README.md).**
> `lib/new_method.py` has been merged into `assets/standard/_lib/std.py`, `assets/standard/arch_kit/archkit.py`, `film/lib/lookdev.py`, `film/lib/preflight.py`, and `film/tools/light_check.py` (leaving `lib/new_method.py` as a zero-logic compatibility facade so the 8 showcase scenes in `scenes/` and `runners/render_on_mac.sh` keep running cleanly with ONE underlying codebase).

---

## Folder Map

| Path | What It Contains |
| :--- | :--- |
| [`01_METHODOLOGY.md`](01_METHODOLOGY.md) | Complete visual, material, lighting, physical air/water flow, compositor, and lookdev methodology |
| [`02_REGULATIONS_AND_MAPPING.md`](02_REGULATIONS_AND_MAPPING.md) | Proposed enforceable rules + 1:1 mapping against your existing `CLAUDE.md`, `QUALITY_STANDARD.md`, `TECHNICALS.md`, and `INSPECTION.md` |
| [`03_GPU_CLOUD_BLUEPRINT.md`](03_GPU_CLOUD_BLUEPRINT.md) | **Proposal (unverified estimates, NOT a rule):** RTX 4090/5090 cloud cost comparison — Modal remains sole approved cloud |
| [`../docs/reviews/2026-11-26_method_review.md`](../docs/reviews/2026-11-26_method_review.md) | Full 15-flaw evidence-backed audit of Keynote v2 & Enrich v4 |
| [`lib/new_method.py`](lib/new_method.py) | Reusable Cycles library: calibrated 2K PBR builder, shadow-transparent glass, IES downlights, Light Portals, linear HDR compositor, clean Poly Haven loader, automated `audit_frame()` |
| [`lib/fetch_assets.py`](lib/fetch_assets.py) | Reproducible downloader for CC0 Poly Haven 2K PNG maps & `.blend` props + LM-63 `.ies` & gallery canvas generators |
| [`lib/make_boards.py`](lib/make_boards.py) | Generates side-by-side BEFORE vs. AFTER boards with quantitative luma / clipping / colourfulness metrics |
| [`scenes/render_living.py`](scenes/render_living.py) | Shot 1: Mumbai Living Room + repo `cassette_4way` + physical Coandă cool-air mist & motes |
| [`scenes/render_court.py`](scenes/render_court.py) | Shot 2: 1:1 repo `STD_avitor__5tr_closed` + `hw_tank` 500 L + `film/lib/mep.py` (`0 problems`) + directional pipe flow waves |
| [`scenes/render_bathroom.py`](scenes/render_bathroom.py) | Shot 3: Enclosed Master Bathroom + refractive `IOR 1.333` hot rain shower + backlit rising steam |
| [`scenes/render_studio_reveal.py`](scenes/render_studio_reveal.py) | Shot 4 (`[one]`, 0:38–0:47): Apple-Keynote obsidian studio reveal of exact 1:1 `STD_avitor__5tr_closed` |
| [`scenes/render_bungalow_pool.py`](scenes/render_bungalow_pool.py) | Shot 5 (`[property]`, 1:56–2:14): Blue-hour 2-storey luxury Mumbai bungalow + illuminated steaming turquoise infinity pool + AVITOR court |
| [`scenes/render_bedroom.py`](scenes/render_bedroom.py) | Shot 6 (`[property]`, 1:58): Enclosed dusk Master Bedroom + fluted teak headboard + opal pendants + linear-slot Coandă cool airflow |
| [`scenes/render_kitchen.py`](scenes/render_kitchen.py) | Shot 7 (`[property]`, 2:05): Pietra Grey marble waterfall island kitchen + brushed-brass gooseneck tap pouring refractive `IOR 1.333` hot water + rising steam |
| [`scenes/render_cutaway.py`](scenes/render_cutaway.py) | Shot 8 (`[omt]`, 2:49–2:53): Apple-style engineering cutaway (`STD_avitor__5tr_open`) + `film/lib/mep.py` water-only headers (`0 problems`) |
| [`ies/`](ies/) | Real LM-63-1995 photometric IES profiles (`downlight_36deg.ies`, `downlight_55deg.ies`, `sconce_updown.ies`) |
| [`art/`](art/) | Minimalist textured gallery art canvases (`gallery_art_01.png`, `gallery_art_02.png`) + AVITOR brand decals |
| [`runners/render_on_mac.sh`](runners/render_on_mac.sh) | **1-command Apple Silicon Metal GPU runner** (renders all 5 new Keynote shots at `1920×1080 @ 80–96 spp` on M1/M2/M3/M4 Mac) |
| [`runners/render_4gpu_worker.sh`](runners/render_4gpu_worker.sh) | Multi-GPU Linux worker script (1 Blender process per GPU, `-nooverwrite` checkpointing, Blackwell driver check, auto-destroy trap) |
| [`renders/standalone/`](renders/standalone/) | Clean `1280×720` New-Method renders (`living_final.png`, `court_final.png`, `bathroom_final.png`) |
| [`renders/comparisons/`](renders/comparisons/) | High-res side-by-side BEFORE vs. AFTER boards (`compare_01_*.jpg` – `compare_03_*.jpg`) |

---

## Quick Start on MacBook Pro (Apple Silicon Metal GPU)

`new_method.py` automatically selects Apple Silicon **Metal GPU** (with GPU OIDN denoising) on macOS and **OptiX/CUDA** on NVIDIA Linux.

```bash
# Render the 5 new Keynote v2 shots at full 1920x1080 (~3-4 min total on M1 Pro Metal GPU):
bash antigravity_method/runners/render_on_mac.sh

# Or render ALL 8 shots (3 original + 5 new) at full 1920x1080:
bash antigravity_method/runners/render_on_mac.sh --all

# Or render specific shots only:
bash antigravity_method/runners/render_on_mac.sh studio_reveal cutaway
```

Outputs land in `antigravity_method/renders/mac_1080p/` and open automatically in Finder on macOS.

