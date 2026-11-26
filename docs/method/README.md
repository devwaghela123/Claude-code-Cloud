# AVITOR New Method — Standard Reference (`docs/method/`)

> **One way of working, not two.** On **2026-11-26**, the findings from the ruthless visual audit ([`2026-11-26_method_review.md`](../reviews/2026-11-26_method_review.md)) and our internal verification ([`2026-11-26_analysis_of_antigravity.md`](../reviews/2026-11-26_analysis_of_antigravity.md)) were merged into the repo's single shared codebase, enforced gates, and regulations.

---

## Why We Changed (The 4 Root Causes of the "2017 Android Game" Look)

1. **Albedo collapse & UV-less boxes:** `archkit._tex_mat()` multiplied dark 1K diffuse maps (`white_plaster_02` linear mean `0.24`) by dark tints (`0.76` → `0.14–0.21` linear, vs. real plaster `0.68–0.72`) and projected tangent normal maps onto UV-less boxes. Interiors collapsed into dim, muddy "brown bunkers".
2. **Windows blocked daylight:** `kit_glass` used Principled `Transmission = 1.0` while `concepts.py` disabled refractive caustics (`caustics_refractive = False`), blocking 100% of HDRI sky & sun light. Rooms were then "rescued" with giant `1.2–2.5 m` invisible ceiling area slabs that wiped out architectural shadows.
3. **Naive flow & plastic assets:** 2D post hacks (`heat_haze()`, `flow()`, `cool_air()`) painted blurred ovals/dots on 8-bit frames with no depth occlusion; `fx_airflow` / `fx_waterflow` / `flow_ribbons` read as neon dioramas; 98.8% of standard assets had no image textures and hid behind tiny 3-variant proof tiles.
4. **Builder judged its own work:** Without automated scene preflight (`coplanar`, `enclosure`, `sightline`), broken geometry (Z-fighting floor, open sky in bathroom mirrors, screen bars across AVITOR, floating nightstand) shipped as "a little dim".

---

## The One Canonical Stack (Never Build a Second Library)

| Layer | Canonical Code | What It Owns |
|---|---|---|
| **Materials, UVs, Glass, Asset Proofs & Loader** | [`assets/standard/_lib/std.py`](../../assets/standard/_lib/std.py) | `pbr_mat()` (auto-calibrated albedo `0.03–0.80`, 2K-first, metric UVs, macro anti-tiling, 2-sample crevice AO), `arch_glass()`, `metal_mat()`, `rbox()` with UVs, `load_polyhaven_blend()`, per-variant HDRI + 1:1 crop `proof()` |
| **Architectural Kit** | [`assets/standard/arch_kit/archkit.py`](../../assets/standard/arch_kit/archkit.py) | Real-geometry brick/plaster/stone/window/slider/canopy parts using `std.pbr_mat()`, `std.arch_glass()`, Light Portals, and IES soffit downlights |
| **IES Profiles** | [`assets/standard/_lib/ies/`](../../assets/standard/_lib/ies/README.md) | Canonical LM-63-1995 profiles (`downlight_36deg`, `downlight_55deg`, `sconce_updown`, peak `1000 cd`) |
| **Cycles, Compositor, Lighting & Physical Flow** | [`film/lib/lookdev.py`](../../film/lib/lookdev.py) | `setup_cycles()` (auto METAL/OptiX/CPU, AgX, Light Tree, OIDN Accurate), `setup_compositor()` (linear HDR before AgX), `setup_hdri_world()`, `add_window_portal()`, `add_recessed_downlight()`, `pipe_flow_material()` (`mep.py` UV + `pu/pk/pd` AOVs), `add_coanda_airflow()`, `add_water_stream_and_steam()` |
| **MEP Pipes (Untouched)** | [`film/lib/mep.py`](../../film/lib/mep.py) | All HVAC / water pipe routing (`mep.check() == []` mandatory) |
| **Enforced Preflight Gate** | [`film/lib/preflight.py`](../../film/lib/preflight.py) | Blocks render on coplanar Z-fighting, missing interior walls, blocked subjects, ungrounded props, Rule 7b violations, or `mep.check()` errors |
| **Enforced Frame Audit** | [`film/tools/light_check.py`](../../film/tools/light_check.py) | Blocks delivery on clipped highlights (`>= 1%`), lifted blacks, flat colourfulness (`< 25`), crushed ceilings (`< 0.08`), temporal boiling (`>= 0.30`), with a `--mode stage` dark-stage exception |

---

## Navigation & Context Trail

- **[`NEW_WAYS.md`](NEW_WAYS.md)** — Full craft playbook: *why* each technique works, exact API calls, documented constants, and proof links.
- **[`RETIRED_PATTERNS.md`](RETIRED_PATTERNS.md)** — Every retired pattern, its measured failure, replacement, and enforcing check.
- **[`DONT.md`](DONT.md)** — One-page do-not checklist linked directly to proof frames.
- **[`proofs/INDEX.md`](proofs/INDEX.md)** — Contextual proof gallery linking existing before/after renders (zero duplicated media) plus freshly re-rendered proofs through the merged library.
- **Background audits (context kept in repo):**
  - Full 15-flaw diagnostic audit: [`docs/reviews/2026-11-26_method_review.md`](../reviews/2026-11-26_method_review.md)
  - Verification & gap analysis: [`docs/reviews/2026-11-26_analysis_of_antigravity.md`](../reviews/2026-11-26_analysis_of_antigravity.md)
  - 8 standalone 720p showcase renders: [`docs/films/img/antigravity_renders_720p/00_contact_sheet.jpg`](../films/img/antigravity_renders_720p/00_contact_sheet.jpg)
  - GPU cloud proposal (estimate only, NOT a rule): [`antigravity_method/03_GPU_CLOUD_BLUEPRINT.md`](../../antigravity_method/03_GPU_CLOUD_BLUEPRINT.md)

---

## Open Decisions for Dev (Not Decided Here — Pending Dev's Call)

| # | Decision | Options | Current Standing Default |
|---|---|---|---|
| 1 | **Delivery frame rate** | Native `24 fps` · Native `30 fps` (both with `0.5` motion blur) · Native `60 fps` · `30 → 60 fps` via optical-flow RIFE (never ffmpeg `minterpolate`) | Keep current workflow until Dev picks one |
| 2 | **GPU cloud vendor / billing** | Stay on Modal (free credits, no auto-billing) vs. prepaid/per-hour RTX 4090/5090 cloud (Vast.ai / RunPod — proposal only, live quotes required) | **Modal only** (ask above US\$2.50/job) |
| 3 | **BlenderKit / Sketchfab for soft goods** | Use Dev's free keys (tested 10 Nov, `DECISIONS.md` L145) for hero sofas/fabrics/curtains vs. Poly Haven CC0 only | Keys stay with Dev; Poly Haven CC0 used by default |
| 4 | **Paid music & Foley library** | Licensed paid library (Epidemic / Artlist / Boom) vs. CC0/generated stems | Free / generated until Dev approves spend |
| 5 | **Keynote v2 script conflicts** | Original verbatim script says **"six models"** (now seven: 3–20 TR) and **"comprehensive"** warranty (banned; must be "3-year warranty on the outdoor unit\*") | Script kept verbatim per Dev 26 Nov; Dev to decide exact fix on those 2 lines before VO/edit |
